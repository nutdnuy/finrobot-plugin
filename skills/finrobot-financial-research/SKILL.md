---
name: finrobot-financial-research
description: Use when the user wants to study, run, adapt, harden, or build on AI4Finance FinRobot for finance LLM agents, equity research reports, valuation/report workflows, or Claude Code/Codex plugin workflows.
version: 0.1.0
---

# FinRobot Financial Research

This skill adapts AI4Finance FinRobot into safe, auditable Claude Code and Codex workflows. Treat FinRobot as an upstream project, not as bundled code. Use this skill to create local report run folders, generate commands, inspect outputs, and harden a FinRobot clone before any shared deployment.

## Required Read Order

1. Read `references/finrobot-upstream-notes.md`.
2. Read `references/provenance-and-hardening.md`.
3. For report runs, inspect `templates/report-request.json`.

Resolve these paths relative to this skill directory.

## Operating Rules

- Separate facts, assumptions, interpretations, and recommendations.
- Do not imply price, return, or rating certainty.
- Do not put API keys in chat, shell history, logs, request bodies, or committed files.
- Do not run live FinRobot report generation unless the user explicitly asks and a local config is present.
- Prefer source installation of FinRobot because current GitHub releases are newer than PyPI.
- Keep FinRobot outputs as scenario/research artifacts, not live trading advice.
- Preserve provenance: data source, timestamp, API endpoint when known, model name, prompt version, assumptions, and fallback status.
- Before exposing any web app or agent code tools, run a hardening pass for request logging, password hashing, workspace path traversal, secret handling, and local bind address.

## Main Workflow

1. Clarify the target only if required: study, report generation, hardening, or plugin development.
2. If the user wants a report workflow, create a run folder:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py init-run \
  --ticker NVDA \
  --company-name "NVIDIA Corporation" \
  --peers AMD INTC \
  --output-root ./outputs
```

3. Ask the user to place API keys only in a local FinRobot `config.ini`, then validate key presence without printing values:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py validate-config \
  --config /path/to/FinRobot/finrobot_equity/core/config/config.ini \
  --require-openai
```

4. Generate a shell script that calls the upstream FinRobot CLI:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py build-commands \
  --run-dir ./outputs/<run_id> \
  --finrobot-root /path/to/FinRobot
```

5. After a report run, audit outputs:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py audit-output \
  --run-dir ./outputs/<run_id>
```

6. Before shared deployment or web exposure, scan a FinRobot clone:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/finrobot_plugin.py harden-check \
  --finrobot-root /path/to/FinRobot
```

## When Building On FinRobot

- Vendor only small, necessary adapter code written for this plugin.
- Keep upstream attribution and Apache-2.0 compatibility.
- Add explicit missing-data states instead of generic fallback investment prose.
- Add tests for path boundaries, secret redaction, output audit, and command generation.
- Keep the FastAPI app local-only until auth, logging, and credentials are hardened.

