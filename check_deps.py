"""
Mini inherited-supply-chain-risk check (beginner version).

For each PyPI package in PACKAGES it:
  1. finds the default (latest) version,
  2. lists its dependencies (direct and indirect),
  3. looks up each dependency's source repo, its OpenSSF Scorecard score,
     and how many known security advisories it has,
  4. writes everything to results.csv and prints a short summary.

Data source: the free deps.dev API (https://docs.deps.dev). No installs needed.
Run:  python check_deps.py
"""

import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.deps.dev/v3"

# Change these to any PyPI packages you like (keep it to about 5).
PACKAGES = ["requests", "flask", "django", "pandas", "scikit-learn"]

LOW_SCORE = 5.0  # below this we call a dependency "low-scoring"


def get_json(url, quiet=False):
    """Download a URL and return parsed JSON, or None if it fails."""
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        if not quiet:
            print("  HTTP error", err.code, "for", url)
    except Exception as err:  # network problems, bad JSON, etc.
        print("  Problem with", url, "->", err)
    return None


def q(text):
    """URL-encode one piece of a path."""
    return urllib.parse.quote(text, safe="")


def candidate_versions(name, how_many=6):
    """Newest versions first (default version first), so we can fall back."""
    data = get_json(f"{BASE}/systems/pypi/packages/{q(name)}")
    if not data:
        return []
    versions = data.get("versions", [])
    versions.sort(key=lambda v: v.get("publishedAt", ""), reverse=True)
    ordered = [v["versionKey"]["version"] for v in versions if v.get("isDefault")]
    ordered += [v["versionKey"]["version"] for v in versions
                if v["versionKey"]["version"] not in ordered]
    return ordered[:how_many]


def dependencies(name, version):
    url = f"{BASE}/systems/pypi/packages/{q(name)}/versions/{q(version)}:dependencies"
    data = get_json(url, quiet=True)
    result = []
    if not data:
        return result
    for node in data.get("nodes", []):
        if node.get("relation") == "SELF":
            continue
        key = node["versionKey"]
        result.append((key["name"], key["version"], node.get("relation", "")))
    return result


def dependency_info(name, version):
    """Return (github_project, scorecard_score, advisory_count) for one dependency."""
    data = get_json(f"{BASE}/systems/pypi/packages/{q(name)}/versions/{q(version)}")
    if not data:
        return "", None, 0
    advisories = len(data.get("advisoryKeys", []))
    project_id = ""
    for rel in data.get("relatedProjects", []):
        pid = rel.get("projectKey", {}).get("id", "")
        if pid.startswith("github.com/"):
            project_id = pid
            break
    score = None
    if project_id:
        proj = get_json(f"{BASE}/projects/{q(project_id)}")
        if proj and proj.get("scorecard"):
            score = proj["scorecard"].get("overallScore")
    return project_id, score, advisories


def main():
    rows = []
    for pkg in PACKAGES:
        print("Checking", pkg)
        version, deps = None, []
        for candidate in candidate_versions(pkg):
            deps = dependencies(pkg, candidate)
            if deps:
                version = candidate
                break
            print(f"  no dependency data for {candidate}, trying an older version")
        if not version:
            print("  no dependency data found for this package, skipping")
            continue
        parent_project, parent_score, parent_adv = dependency_info(pkg, version)
        print(f"  version {version}, {len(deps)} dependencies")
        for dep_name, dep_version, relation in deps[:60]:
            project, score, adv = dependency_info(dep_name, dep_version)
            rows.append({
                "package": pkg,
                "package_version": version,
                "package_scorecard": parent_score,
                "dependency": dep_name,
                "dependency_version": dep_version,
                "relation": relation,
                "dependency_github": project,
                "dependency_scorecard": score,
                "dependency_advisories": adv,
            })
            time.sleep(0.2)  # be polite to the API

    if not rows:
        print("No data collected. Check your internet connection and try again.")
        return

    with open("results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("\n=== SUMMARY ===")
    for pkg in PACKAGES:
        mine = [r for r in rows if r["package"] == pkg]
        if not mine:
            continue
        total = len(mine)
        no_score = sum(1 for r in mine if r["dependency_scorecard"] is None)
        low = sum(1 for r in mine
                  if r["dependency_scorecard"] is not None
                  and r["dependency_scorecard"] < LOW_SCORE)
        with_adv = sum(1 for r in mine if r["dependency_advisories"] > 0)
        score = mine[0]["package_scorecard"]
        print(f"{pkg}: Scorecard={score}, dependencies={total}, "
              f"no score={no_score}, low score (<{LOW_SCORE})={low}, "
              f"with known advisories={with_adv}")
    print("\nSaved results.csv")


if __name__ == "__main__":
    main()
