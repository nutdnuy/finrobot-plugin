#!/usr/bin/env python3
"""Safe helper CLI for the FinRobot Claude Code/Codex plugin."""

from __future__ import annotations

import argparse
import configparser
import datetime as dt
import json
import os
import re
import shlex
import sys
from pathlib import Path
from typing import Any


REPO_URL = "https://github.com/AI4Finance-Foundation/FinRobot"
PLACEHOLDER_MARKERS = ("YOUR_", "REPLACE_ME", "TODO", "TEST_KEY", "<")
REQUIRED_CONFIG_KEYS = ("fmp_api_key",)
OPENAI_CONFIG_KEYS = ("openai_api_key",)
OPTIONAL_CONFIG_KEYS = ("openai_base_url", "openai_model", "adanos_api_key", "adanos_base_url")


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def local_run_id(ticker: str) -> str:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{stamp}-{ticker.lower()}"


def normalize_ticker(ticker: str) -> str:
    ticker = ticker.strip().upper()
    if not re.fullmatch(r"[A-Z0-9.\-]{1,20}", ticker):
        raise SystemExit(f"Invalid ticker: {ticker!r}")
    return ticker


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def append_jsonl(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(data, sort_keys=True) + "\n")


def shell_join(parts: list[str]) -> str:
    return " ".join(shlex.quote(str(part)) for part in parts)


def ensure_run_dir(path: Path) -> Path:
    path = path.expanduser().resolve()
    if not path.exists():
        raise SystemExit(f"Run directory does not exist: {path}")
    if not (path / "request.json").exists():
        raise SystemExit(f"Missing request.json in run directory: {path}")
    return path


def command_init_run(args: argparse.Namespace) -> int:
    ticker = normalize_ticker(args.ticker)
    peers = [normalize_ticker(peer) for peer in (args.peers or [])]
    output_root = Path(args.output_root).expanduser().resolve()
    run_dir = output_root / local_run_id(ticker)
    suffix = 2
    while run_dir.exists():
        run_dir = output_root / f"{local_run_id(ticker)}-{suffix}"
        suffix += 1

    analysis_dir = run_dir / "analysis"
    report_dir = run_dir / "report"
    logs_dir = run_dir / "logs"
    for folder in (analysis_dir, report_dir, logs_dir):
        folder.mkdir(parents=True, exist_ok=True)

    request = {
        "company_ticker": ticker,
        "company_name": args.company_name.strip(),
        "peer_tickers": peers,
        "years_limit": args.years_limit,
        "generate_text_sections": not args.no_text,
        "generate_pdf": not args.no_pdf,
        "forecast_assumptions": {
            "revenue_growth_2025": args.revenue_growth_2025,
            "revenue_growth_2026": args.revenue_growth_2026,
            "revenue_growth_2027": args.revenue_growth_2027,
            "margin_improvement": args.margin_improvement,
        },
        "upstream": {
            "repo_url": REPO_URL,
            "finrobot_root": None,
            "finrobot_commit": None,
        },
        "notes": "Research/scenario run. Keep API keys in upstream FinRobot config.ini, not in this file.",
    }
    write_json(run_dir / "request.json", request)

    config_example = """[API_KEYS]
fmp_api_key = YOUR_FMP_API_KEY
openai_api_key = YOUR_OPENAI_API_KEY
openai_base_url = https://api.openai.com/v1
openai_model = gpt-4.1-mini
adanos_api_key = YOUR_ADANOS_API_KEY
adanos_base_url = https://api.adanos.org
"""
    (run_dir / "config.ini.example").write_text(config_example, encoding="utf-8")

    append_jsonl(
        run_dir / "provenance.jsonl",
        {
            "event": "run_created",
            "created_at": utc_now_iso(),
            "run_dir": str(run_dir),
            "company_ticker": ticker,
            "company_name": args.company_name.strip(),
            "peer_tickers": peers,
            "finrobot_repo_url": REPO_URL,
        },
    )

    readme = f"""# FinRobot Run: {ticker}

Company: {args.company_name.strip()}

## Files

- `request.json` - report request and assumptions
- `config.ini.example` - template only; do not commit real keys
- `provenance.jsonl` - append-only run provenance
- `analysis/` - expected FinRobot analysis outputs
- `report/` - expected HTML/PDF report outputs
- `logs/` - optional local logs

## Next Steps

1. Prepare an upstream FinRobot clone from {REPO_URL}.
2. Put API keys in the upstream `finrobot_equity/core/config/config.ini`.
3. Validate config with this plugin.
4. Build the run script with `build-commands`.
"""
    (run_dir / "README.md").write_text(readme, encoding="utf-8")

    print(str(run_dir))
    return 0


def config_value_is_placeholder(value: str) -> bool:
    value = (value or "").strip()
    if not value:
        return True
    return any(marker in value for marker in PLACEHOLDER_MARKERS)


def command_validate_config(args: argparse.Namespace) -> int:
    config_path = Path(args.config).expanduser().resolve()
    if not config_path.exists():
        print(f"missing config: {config_path}", file=sys.stderr)
        return 2

    parser = configparser.ConfigParser()
    parser.read(config_path)
    if not parser.has_section("API_KEYS"):
        print("missing [API_KEYS] section", file=sys.stderr)
        return 2

    required = list(REQUIRED_CONFIG_KEYS)
    if args.require_openai:
        required.extend(OPENAI_CONFIG_KEYS)

    errors: list[str] = []
    for key in required:
        if not parser.has_option("API_KEYS", key):
            errors.append(f"missing key: {key}")
            continue
        if config_value_is_placeholder(parser.get("API_KEYS", key)):
            errors.append(f"placeholder or empty value: {key}")

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    present_optional = [
        key
        for key in OPTIONAL_CONFIG_KEYS
        if parser.has_option("API_KEYS", key)
        and not config_value_is_placeholder(parser.get("API_KEYS", key))
    ]
    print(
        json.dumps(
            {
                "status": "ok",
                "config": str(config_path),
                "required_keys_present": required,
                "optional_keys_present": present_optional,
                "secret_values_printed": False,
            },
            indent=2,
        )
    )
    return 0


def command_build_commands(args: argparse.Namespace) -> int:
    run_dir = ensure_run_dir(Path(args.run_dir))
    request = read_json(run_dir / "request.json")
    finrobot_root = Path(args.finrobot_root).expanduser().resolve()
    src_dir = finrobot_root / "finrobot_equity" / "core" / "src"
    config_file = finrobot_root / "finrobot_equity" / "core" / "config" / "config.ini"
    if not src_dir.exists():
        raise SystemExit(f"Missing FinRobot equity source directory: {src_dir}")

    ticker = normalize_ticker(request["company_ticker"])
    company_name = request["company_name"]
    peers = [normalize_ticker(peer) for peer in request.get("peer_tickers", [])]
    assumptions = request.get("forecast_assumptions", {})
    analysis_dir = run_dir / "analysis"
    report_dir = run_dir / "report"

    analysis_cmd = [
        "python3",
        str(src_dir / "generate_financial_analysis.py"),
        "--company-ticker",
        ticker,
        "--company-name",
        company_name,
        "--years-limit",
        str(request.get("years_limit", 5)),
        "--revenue-growth-2025",
        str(assumptions.get("revenue_growth_2025", 0.05)),
        "--revenue-growth-2026",
        str(assumptions.get("revenue_growth_2026", 0.06)),
        "--revenue-growth-2027",
        str(assumptions.get("revenue_growth_2027", 0.04)),
        "--margin-improvement",
        str(assumptions.get("margin_improvement", 0.01)),
        "--output-dir",
        str(analysis_dir),
        "--config-file",
        str(config_file),
    ]
    if peers:
        analysis_cmd.extend(["--peer-tickers", *peers])
    if request.get("generate_text_sections", True):
        analysis_cmd.append("--generate-text-sections")
    analysis_cmd.extend(["--enable-sensitivity-analysis", "--enable-catalyst-analysis", "--enable-enhanced-news"])

    report_cmd = [
        "python3",
        str(src_dir / "create_equity_report.py"),
        "--company-ticker",
        ticker,
        "--company-name",
        company_name,
        "--analysis-csv",
        str(analysis_dir / "financial_metrics_and_forecasts.csv"),
        "--ratios-csv",
        str(analysis_dir / "ratios_raw_data.csv"),
        "--tagline-file",
        str(analysis_dir / "tagline.txt"),
        "--company-overview-file",
        str(analysis_dir / "company_overview.txt"),
        "--investment-overview-file",
        str(analysis_dir / "investment_overview.txt"),
        "--valuation-overview-file",
        str(analysis_dir / "valuation_overview.txt"),
        "--risks-file",
        str(analysis_dir / "risks.txt"),
        "--competitor-analysis-file",
        str(analysis_dir / "competitor_analysis.txt"),
        "--major-takeaways-file",
        str(analysis_dir / "major_takeaways.txt"),
        "--output-dir",
        str(report_dir),
        "--config-file",
        str(config_file),
        "--enable-text-regeneration",
        "--enable-enhanced-charts",
        "--enable-valuation-analysis",
    ]
    if peers:
        report_cmd.extend(
            [
                "--peer-ebitda-csv",
                str(analysis_dir / "peer_ebitda_comparison.csv"),
                "--peer-ev-ebitda-csv",
                str(analysis_dir / "peer_ev_ebitda_comparison.csv"),
            ]
        )

    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        f"cd {shlex.quote(str(finrobot_root))}",
        f"test -f {shlex.quote(str(config_file))}",
        "",
        "# Step 1: financial analysis and AI text sections",
        shell_join(analysis_cmd),
        "",
        "# Step 2: HTML report generation",
        shell_join(report_cmd),
    ]
    if request.get("generate_pdf", True):
        pdf_cmd = [
            "python3",
            str(src_dir / "generate_pdf_report.py"),
            "--company-ticker",
            ticker,
            "--company-name",
            company_name,
            "--analysis-dir",
            str(analysis_dir),
            "--output-dir",
            str(report_dir),
            "--config-file",
            str(config_file),
        ]
        lines.extend(["", "# Step 3: PDF report generation", shell_join(pdf_cmd)])

    script_path = run_dir / "run_finrobot.sh"
    script_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.chmod(script_path, 0o755)

    append_jsonl(
        run_dir / "provenance.jsonl",
        {
            "event": "commands_built",
            "created_at": utc_now_iso(),
            "finrobot_root": str(finrobot_root),
            "script": str(script_path),
            "secret_values_printed": False,
        },
    )
    print(str(script_path))
    return 0


def add_finding(findings: list[dict[str, str]], severity: str, title: str, detail: str, path: Path | None = None) -> None:
    findings.append(
        {
            "severity": severity,
            "title": title,
            "detail": detail,
            "path": str(path) if path else "",
        }
    )


def command_harden_check(args: argparse.Namespace) -> int:
    root = Path(args.finrobot_root).expanduser().resolve()
    if not root.exists():
        raise SystemExit(f"FinRobot root does not exist: {root}")

    findings: list[dict[str, str]] = []

    coding_py = root / "finrobot" / "functional" / "coding.py"
    if coding_py.exists():
        text = coding_py.read_text(encoding="utf-8", errors="replace")
        if "default_path + filename" in text or "default_path + directory" in text:
            add_finding(
                findings,
                "high",
                "LLM file tools may allow workspace escape",
                "Coding tools concatenate LLM-controlled paths without an obvious commonpath boundary check.",
                coding_py,
            )
        if "commonpath" not in text and "resolve()" not in text:
            add_finding(
                findings,
                "medium",
                "No obvious path-boundary guard",
                "Expected a normalized path check before list/read/write operations.",
                coding_py,
            )
    else:
        add_finding(findings, "medium", "Missing coding.py", "Could not inspect AutoGen coding tools.", coding_py)

    logger_py = root / "finrobot_equity" / "web_app" / "middleware" / "request_logger.py"
    if logger_py.exists():
        text = logger_py.read_text(encoding="utf-8", errors="replace")
        if "await request.body()" in text and "request_body" in text:
            add_finding(
                findings,
                "high",
                "Request body logging can capture secrets",
                "Request body persistence should be disabled or redacted for endpoints that may receive API keys.",
                logger_py,
            )

    crud_py = root / "finrobot_equity" / "web_app" / "database" / "crud.py"
    if crud_py.exists():
        text = crud_py.read_text(encoding="utf-8", errors="replace")
        if "hashlib.sha256" in text:
            add_finding(
                findings,
                "high",
                "Unsalted SHA-256 password hashing",
                "Use bcrypt or Argon2 for local web app passwords.",
                crud_py,
            )

    setup_py = root / "setup.py"
    license_file = root / "LICENSE"
    if setup_py.exists() and license_file.exists():
        setup_text = setup_py.read_text(encoding="utf-8", errors="replace")
        license_text = license_file.read_text(encoding="utf-8", errors="replace")
        if "MIT" in setup_text and "Apache License" in license_text:
            add_finding(
                findings,
                "medium",
                "License metadata mismatch",
                "Repository LICENSE appears Apache-2.0 while setup.py/PyPI metadata may say MIT.",
                setup_py,
            )

    text_gen = root / "finrobot_equity" / "core" / "src" / "modules" / "text_generator_agents.py"
    if text_gen.exists() and "_get_fallback_text" in text_gen.read_text(encoding="utf-8", errors="replace"):
        add_finding(
            findings,
            "medium",
            "Generic fallback report prose",
            "Fallback text can make failed data/model paths look complete. Prefer explicit missing-data states.",
            text_gen,
        )

    tracked_key_files = [root / "OAI_CONFIG_LIST", root / "config_api_keys"]
    for key_file in tracked_key_files:
        if key_file.exists():
            add_finding(
                findings,
                "low",
                "Tracked-looking credential config file",
                "Inspect manually to confirm it contains placeholders only and is not committed with secrets.",
                key_file,
            )

    result = {
        "status": "ok" if not any(f["severity"] == "high" for f in findings) else "needs_hardening",
        "finrobot_root": str(root),
        "findings": findings,
    }
    output = json.dumps(result, indent=2)
    if args.output:
        Path(args.output).expanduser().resolve().write_text(output + "\n", encoding="utf-8")
    print(output)
    return 1 if any(f["severity"] == "high" for f in findings) else 0


def command_audit_output(args: argparse.Namespace) -> int:
    run_dir = ensure_run_dir(Path(args.run_dir))
    request = read_json(run_dir / "request.json")
    analysis_dir = run_dir / "analysis"
    report_dir = run_dir / "report"
    expected_analysis = [
        "financial_metrics_and_forecasts.csv",
        "ratios_raw_data.csv",
        "tagline.txt",
        "company_overview.txt",
        "investment_overview.txt",
        "valuation_overview.txt",
        "risks.txt",
        "major_takeaways.txt",
    ]
    if request.get("peer_tickers"):
        expected_analysis.extend(["peer_ebitda_comparison.csv", "peer_ev_ebitda_comparison.csv"])

    present = [name for name in expected_analysis if (analysis_dir / name).exists()]
    missing = [name for name in expected_analysis if name not in present]
    reports = sorted([p.name for p in report_dir.glob("*.html")] + [p.name for p in report_dir.glob("*.pdf")])
    provenance_exists = (run_dir / "provenance.jsonl").exists()

    status = "complete" if not missing and reports and provenance_exists else "partial"
    audit = {
        "status": status,
        "run_dir": str(run_dir),
        "present_analysis_files": present,
        "missing_analysis_files": missing,
        "report_files": reports,
        "provenance_exists": provenance_exists,
        "human_review_required": True,
    }
    write_json(run_dir / "audit.json", audit)

    missing_lines = [f"- {name}" for name in missing] if missing else ["- None"]
    report_lines = [f"- {name}" for name in reports] if reports else ["- None"]
    md_lines = [
        f"# FinRobot Output Audit: {request.get('company_ticker', '')}",
        "",
        f"Status: {status}",
        "",
        "## Present Analysis Files",
        *[f"- {name}" for name in present],
        "",
        "## Missing Analysis Files",
        *missing_lines,
        "",
        "## Report Files",
        *report_lines,
        "",
        "## Review",
        "- Human review required before using any valuation, rating, or thesis language.",
    ]
    (run_dir / "audit.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    append_jsonl(run_dir / "provenance.jsonl", {"event": "output_audited", "created_at": utc_now_iso(), "status": status})
    print(json.dumps(audit, indent=2))
    return 0 if status == "complete" else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="FinRobot plugin helper CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    init_run = sub.add_parser("init-run", help="Create a local report run folder")
    init_run.add_argument("--ticker", required=True)
    init_run.add_argument("--company-name", required=True)
    init_run.add_argument("--peers", nargs="*", default=[])
    init_run.add_argument("--output-root", default="./outputs")
    init_run.add_argument("--years-limit", type=int, default=5)
    init_run.add_argument("--revenue-growth-2025", type=float, default=0.05)
    init_run.add_argument("--revenue-growth-2026", type=float, default=0.06)
    init_run.add_argument("--revenue-growth-2027", type=float, default=0.04)
    init_run.add_argument("--margin-improvement", type=float, default=0.01)
    init_run.add_argument("--no-text", action="store_true")
    init_run.add_argument("--no-pdf", action="store_true")
    init_run.set_defaults(func=command_init_run)

    validate = sub.add_parser("validate-config", help="Validate config.ini without printing secrets")
    validate.add_argument("--config", required=True)
    validate.add_argument("--require-openai", action="store_true")
    validate.set_defaults(func=command_validate_config)

    build = sub.add_parser("build-commands", help="Build run_finrobot.sh for an upstream FinRobot clone")
    build.add_argument("--run-dir", required=True)
    build.add_argument("--finrobot-root", required=True)
    build.set_defaults(func=command_build_commands)

    harden = sub.add_parser("harden-check", help="Scan an upstream FinRobot clone for known risks")
    harden.add_argument("--finrobot-root", required=True)
    harden.add_argument("--output")
    harden.set_defaults(func=command_harden_check)

    audit = sub.add_parser("audit-output", help="Audit expected report output files")
    audit.add_argument("--run-dir", required=True)
    audit.set_defaults(func=command_audit_output)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
