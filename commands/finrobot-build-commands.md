---
name: finrobot-build-commands
description: Build shell commands for running the upstream FinRobot equity report pipeline.
---

Use the `finrobot-financial-research` skill. Generate a shell script from an existing run folder and upstream FinRobot clone:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py build-commands \
  --run-dir <RUN_DIR> \
  --finrobot-root <FINROBOT_ROOT>
```

Review the generated script before running. Ensure:

- it points to the intended upstream clone
- it does not contain API key values
- output paths stay inside the run directory
- the user explicitly asked before live API calls are executed

