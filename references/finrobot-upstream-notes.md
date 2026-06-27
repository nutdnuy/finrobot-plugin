# FinRobot Upstream Notes

Source: https://github.com/AI4Finance-Foundation/FinRobot

Inspection baseline used to design this plugin: `master` commit `6a8161ff5cfa66ec3df9c11a0bf7a84a1ac11f01`, checked on 2026-06-27.

## What FinRobot Provides

- `finrobot/`: AutoGen-based finance agent wrapper, tool registration, data-source utilities, and notebooks.
- `finrobot_equity/`: equity research report generator with FMP data, forecasts, peer comparison, LLM-written sections, charts, HTML/PDF output, and a FastAPI local web app.

## Install Preference

Use source install for current equity research functionality:

```bash
git clone https://github.com/AI4Finance-Foundation/FinRobot.git
cd FinRobot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-equity.txt
```

PyPI `FinRobot` was at `0.1.5` in the 2026-06-27 inspection, while GitHub has a newer `v1.0.0` equity research release.

## Required Services

- Financial Modeling Prep: required for the equity report pipeline.
- OpenAI or compatible API: required for generated report narratives.
- Adanos Finance: optional retail sentiment layer.
- Finnhub, Yahoo Finance, SEC API: used by broader examples and utility modules.

## Known Design Gaps To Check

- AutoGen code workflows default to local execution and require workspace boundaries.
- Request body logging can capture sensitive inputs if left unchanged.
- Password hashing should use bcrypt or Argon2, not unsalted SHA-256.
- Generic fallback report text can hide failed data or model paths.
- Valuation logic is simplified and should be treated as scenario analysis.
- License metadata is inconsistent across repository and package metadata; repository `LICENSE` is Apache-2.0.

## Plugin Policy

This plugin does not vendor FinRobot source code. It prepares safer local workflows around an upstream FinRobot clone and records provenance/hardening state.

