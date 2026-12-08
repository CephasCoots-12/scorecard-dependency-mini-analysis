<div align="center">

# 🔍 Inherited Dependency Risk

**Do well-scored projects still inherit risk from their dependencies?**
A small, reproducible experiment on five popular PyPI packages.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Data](https://img.shields.io/badge/data-deps.dev-4285F4)
![Metric](https://img.shields.io/badge/metric-OpenSSF%20Scorecard-1f6feb)
![Packages](https://img.shields.io/badge/packages-5-success)
![Dependencies](https://img.shields.io/badge/dependencies-21-informational)
![Dependencies](https://img.shields.io/badge/no%20installs-stdlib%20only-lightgrey)

</div>

> Prepared as part of my application to the OpenSSF **BEAR Mentorship Project: Measuring Inherited Supply Chain Risk Across Open Source Ecosystems**. This is a pilot of the question the project asks, not a finished study.

---

## ✨ Key findings

| | |
|---|---|
| **5** packages, **21** dependencies | requests, flask, django, pandas, scikit-learn |
| **6.7 – 9.4** | Scorecard range of the five parent packages |
| **4 of 21** dependencies | score below 5.0 |
| **3 of 21** dependencies | have no Scorecard result in deps.dev |
| **7 of 21** (about one third) | are low-scoring or unscored, even though every parent scores well |
| **0** | known advisories for the resolved dependency versions |

**Takeaway:** a healthy parent score does not tell you about the repos underneath it. Even in this tiny sample, one dependency in three is either weak or unmeasured.

---

## 📊 Results by package

| Package | Version | Scorecard | Dependencies | Low (< 5.0) | No data |
|---|---|:---:|:---:|:---:|:---:|
| requests | 2.34.2 | 8.2 | 4 | 0 | 1 |
| flask | 3.1.3 | 7.1 | 6 | 0 | 1 |
| django | 5.2.19 | 6.7 | 2 | 1 | 0 |
| pandas | 3.1.1 | 7.1 | 3 | 1 | 0 |
| scikit-learn | 1.9.1 | 9.4 | 6 | 2 | 1 |
| **Total** | | | **21** | **4** | **3** |

### 🚩 Flagged dependencies

| Parent | Dependency | Repository | Scorecard |
|---|---|---|:---:|
| scikit-learn | threadpoolctl | joblib/threadpoolctl | 🔴 4.2 |
| django | asgiref | django/asgiref | 🔴 4.3 |
| pandas | python-dateutil | dateutil/dateutil | 🔴 4.4 |
| scikit-learn | cloudpickle | cloudpipe/cloudpickle | 🔴 4.4 |
| requests | charset-normalizer | jawah/charset_normalizer | ⚪ no data |
| flask | blinker | pallets-eco/blinker | ⚪ no data |
| scikit-learn | narwhals | narwhals-dev/narwhals | ⚪ no data |

🔴 = Scorecard below 5.0  ·  ⚪ = no Scorecard result in deps.dev (this means *unmeasured*, not *unsafe*)

---

## ⚙️ How it works

```mermaid
flowchart LR
    A[PyPI package] --> B[Find latest version<br/>with dependency data]
    B --> C[List direct and<br/>indirect dependencies]
    C --> D[Look up source repo,<br/>Scorecard score, advisories]
    D --> E[(results.csv)]
    E --> F[Summary:<br/>low score, no data, advisories]
```

Everything comes from the free [deps.dev API](https://docs.deps.dev). The script uses only Python's standard library, so there is nothing to install.

---

## 🚀 Run it yourself

```bash
git clone https://github.com/CephasCoots-12/scorecard-dependency-mini-analysis
cd scorecard-dependency-mini-analysis
python3 check_deps.py
```

It prints a summary and writes `results.csv` (one row per dependency). To test other packages, edit the `PACKAGES` list at the top of `check_deps.py`.

<details>
<summary><b>📁 Files</b></summary>

| File | Purpose |
|---|---|
| `check_deps.py` | Collects dependencies, Scorecard scores and advisory counts |
| `results.csv` | Raw data, one row per dependency |

</details>

---

## ⚠️ Limitations

- **Small sample:** 5 packages, one ecosystem (PyPI), so nothing here is statistically representative.
- **Missing data in the source:** deps.dev had no dependency data for the newest Django and pandas versions, so the script fell back to Django 5.2.19 and pandas 3.1.1.
- **Stored scores:** results use the Scorecard data deps.dev already holds. I did not run Scorecard, Syft or GUAC directly.
- **"No data" is ambiguous:** it may mean Scorecard was never run on that repo, not that the project is weak.
- **Advisories:** the count covers only the specific resolved dependency versions.

---

## 🔭 With more time

- [ ] Choose a larger, fairer sample (for example using Criticality Score)
- [ ] Add more ecosystems (npm, Go, Maven, crates.io)
- [ ] Generate real SBOMs with Syft and link them in GUAC
- [ ] Compare overall score against individual Scorecard checks to settle on thresholds
- [ ] Count how many projects share the same weak packages
- [ ] Report findings at the package level, not by naming individual maintainers

---

<div align="center">

Built by **Cephas Coots S V** · Final-year ECE, St. Joseph's College of Engineering, Chennai

*Data: [deps.dev](https://deps.dev) · Metric: [OpenSSF Scorecard](https://github.com/ossf/scorecard)*

</div>
