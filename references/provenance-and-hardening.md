# Provenance And Hardening

## Provenance Checklist

Capture these fields for each material report run:

- `run_id`
- `created_at`
- `company_ticker`
- `company_name`
- `peer_tickers`
- `finrobot_repo_url`
- `finrobot_commit`
- `data_sources`
- `config_file_path`
- `model_name`
- `prompt_version`
- `forecast_assumptions`
- `sections_generated_by_ai`
- `sections_generated_by_code`
- `fallbacks_used`
- `output_files`
- `human_review_status`

## Hardening Checklist

Before any shared deployment:

- Bind the web app to `127.0.0.1` unless a real deployment review is complete.
- Remove API-key fields from request models or redact them before logging.
- Disable request body persistence for sensitive endpoints.
- Use bcrypt or Argon2 password hashing.
- Add CSRF and secure cookie settings if exposed beyond localhost.
- Validate ticker, company, peer, and path inputs.
- Prevent path traversal in all file tools and report download routes.
- Run agent code execution in a restricted workspace; prefer containers for untrusted tasks.
- Add report provenance JSONL and output audit.
- Replace generic fallback narrative with explicit missing-data states.

## Report Framing

FinRobot reports should be framed as research, scenario analysis, and assumption testing. They are not price predictions, live trading instructions, or analyst-grade recommendations unless a human analyst validates the data, model, and assumptions.

