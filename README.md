# Inherited dependency risk: a mini analysis

A small experiment inspired by the OpenSSF BEAR mentorship project on measuring
inherited supply chain risk.

## What I did
Used the deps.dev API to check the dependencies of 5 PyPI packages (requests,
flask, django, pandas, scikit-learn): 21 dependencies in total. For each
dependency I recorded its source repo, OpenSSF Scorecard score and known advisories.

## Findings
- Parent packages score 6.7 to 9.4 on Scorecard.
- 4 of 21 dependencies score below 5.0 (asgiref, python-dateutil, cloudpickle,
  threadpoolctl).
- 3 of 21 have no Scorecard result in deps.dev (charset-normalizer, blinker, narwhals).
- No known advisories for the resolved dependency versions.

## Limitations
- Small sample, one ecosystem.
- deps.dev had no dependency data for the newest Django and pandas versions, so
  I used Django 5.2.19 and pandas 3.1.1.
- Uses deps.dev's stored Scorecard data, not a fresh Scorecard, Syft or GUAC run.

## With more time
Larger and fairer sampling (e.g. Criticality Score), more ecosystems, Syft
SBOMs, GUAC linking, and a thresholds analysis.

## Run it
`python3 check_deps.py` (Python 3, no installs needed)
