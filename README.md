# finrobot-plugin

Claude Code and Codex Agent-native plugin for safer AI4Finance FinRobot workflows.

This plugin turns FinRobot into a controlled local research workflow:

```text
report request -> run folder -> config validation -> upstream commands
-> output audit -> provenance record -> hardening checklist
```

It does not vendor FinRobot, does not include API keys, and does not run live API calls by default.

## Install In Codex

```bash
codex plugin marketplace add nutdnuy/finrobot-plugin
```

Then install `finrobot-plugin` from the Codex plugin UI.

The Codex plugin manifest is `.codex-plugin/plugin.json`; the GitHub marketplace manifest is `.agents/plugins/marketplace.json`.

## Install In Claude Code

Add this GitHub repository as a marketplace:

```text
/plugin marketplace add https://github.com/nutdnuy/finrobot-plugin
/plugin install finrobot-plugin
```

The Claude plugin manifest is `.claude-plugin/plugin.json`; the marketplace manifest is `.claude-plugin/marketplace.json`.

## Skill

Main skill: `finrobot-financial-research`

Example prompts:

```text
Use finrobot-financial-research to set up a FinRobot report for NVDA.
Use finrobot-financial-research to audit this FinRobot report output folder.
Use finrobot-financial-research to scan my FinRobot clone before deployment.
```

## Commands

Claude Code slash-command workflows:

- `/finrobot-setup`
- `/finrobot-init-report`
- `/finrobot-build-commands`
- `/finrobot-audit-output`
- `/finrobot-harden-check`

The same command files are usable as Codex workflow prompts when the plugin is installed in Codex.

## Local Helper CLI

The bundled helper uses only the Python standard library.

```bash
python3 scripts/finrobot_plugin.py init-run \
  --ticker NVDA \
  --company-name "NVIDIA Corporation" \
  --peers AMD INTC \
  --output-root ./outputs

python3 scripts/finrobot_plugin.py validate-config \
  --config /path/to/FinRobot/finrobot_equity/core/config/config.ini \
  --require-openai

python3 scripts/finrobot_plugin.py build-commands \
  --run-dir ./outputs/<run_id> \
  --finrobot-root /path/to/FinRobot

python3 scripts/finrobot_plugin.py harden-check \
  --finrobot-root /path/to/FinRobot

python3 scripts/finrobot_plugin.py audit-output \
  --run-dir ./outputs/<run_id>
```

## Upstream FinRobot

Upstream project: https://github.com/AI4Finance-Foundation/FinRobot

Use a source checkout for current `finrobot_equity` features. PyPI may lag behind the GitHub release.

## Development

```bash
python3 -m pytest
python3 /Users/nuthdanai/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py .
```

## License

Apache-2.0. See `LICENSE` and `NOTICE`.

