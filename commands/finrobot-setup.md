---
name: finrobot-setup
description: Prepare a local upstream FinRobot checkout and safe config workflow.
---

Use the `finrobot-financial-research` skill. Help the user set up an upstream FinRobot source checkout without storing secrets in the plugin.

Steps:

1. Confirm or choose a local FinRobot source path.
2. Prefer source install from `https://github.com/AI4Finance-Foundation/FinRobot.git`.
3. Create or point to `finrobot_equity/core/config/config.ini` from the upstream template.
4. Tell the user to keep keys local and never paste them into chat.
5. Run `validate-config` only after the user confirms the config file exists.
6. Do not run a live report until explicitly requested.

