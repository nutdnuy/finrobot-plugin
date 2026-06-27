---
name: finrobot-harden-check
description: Scan an upstream FinRobot checkout for known deployment and agent safety risks.
---

Use the `finrobot-financial-research` skill. Run:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py harden-check \
  --finrobot-root <FINROBOT_ROOT>
```

Report findings ordered by severity. Treat high-severity issues as blockers before exposing the app beyond local trusted use.

