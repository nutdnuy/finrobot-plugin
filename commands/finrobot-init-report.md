---
name: finrobot-init-report
description: Create a FinRobot equity report run folder with request and provenance files.
---

Use the `finrobot-financial-research` skill. Create a report run folder with the bundled CLI:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py init-run \
  --ticker <TICKER> \
  --company-name "<COMPANY_NAME>" \
  --peers <PEER1> <PEER2> \
  --output-root ./outputs
```

After creation, summarize:

- run directory
- request file
- config template
- provenance log
- next command to validate config or build run commands

Do not include or request API key values.

