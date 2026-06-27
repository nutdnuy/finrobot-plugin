---
name: finrobot-audit-output
description: Audit a FinRobot report output folder for expected artifacts and provenance gaps.
---

Use the `finrobot-financial-research` skill. Run:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py audit-output \
  --run-dir <RUN_DIR>
```

Summarize:

- expected files present or missing
- report files found
- provenance file status
- remaining human review items

Do not treat the generated report as an investment recommendation.

