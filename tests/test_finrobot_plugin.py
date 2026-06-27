import configparser
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "finrobot_plugin.py"
spec = importlib.util.spec_from_file_location("finrobot_plugin", SCRIPT)
finrobot_plugin = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(finrobot_plugin)


def test_init_run_creates_request_and_provenance(tmp_path):
    code = finrobot_plugin.main(
        [
            "init-run",
            "--ticker",
            "nvda",
            "--company-name",
            "NVIDIA Corporation",
            "--peers",
            "amd",
            "intc",
            "--output-root",
            str(tmp_path),
        ]
    )
    assert code == 0
    runs = list(tmp_path.iterdir())
    assert len(runs) == 1
    run_dir = runs[0]
    request = json.loads((run_dir / "request.json").read_text())
    assert request["company_ticker"] == "NVDA"
    assert request["peer_tickers"] == ["AMD", "INTC"]
    assert (run_dir / "provenance.jsonl").exists()
    assert (run_dir / "config.ini.example").exists()


def test_validate_config_rejects_placeholders(tmp_path):
    config = tmp_path / "config.ini"
    config.write_text("[API_KEYS]\nfmp_api_key = YOUR_FMP_API_KEY\n", encoding="utf-8")
    code = finrobot_plugin.main(["validate-config", "--config", str(config)])
    assert code == 1


def test_validate_config_accepts_present_keys_without_printing_values(tmp_path, capsys):
    config = tmp_path / "config.ini"
    parser = configparser.ConfigParser()
    parser["API_KEYS"] = {"fmp_api_key": "abc123", "openai_api_key": "xyz789"}
    with config.open("w", encoding="utf-8") as handle:
        parser.write(handle)
    code = finrobot_plugin.main(["validate-config", "--config", str(config), "--require-openai"])
    captured = capsys.readouterr()
    assert code == 0
    assert "abc123" not in captured.out
    assert "xyz789" not in captured.out


def test_harden_check_flags_known_risks(tmp_path):
    root = tmp_path / "FinRobot"
    (root / "finrobot" / "functional").mkdir(parents=True)
    (root / "finrobot_equity" / "web_app" / "middleware").mkdir(parents=True)
    (root / "finrobot_equity" / "web_app" / "database").mkdir(parents=True)
    (root / "finrobot" / "functional" / "coding.py").write_text("open(default_path + filename)\n")
    (root / "finrobot_equity" / "web_app" / "middleware" / "request_logger.py").write_text(
        "body = await request.body()\nrequest_body = body.decode()\n"
    )
    (root / "finrobot_equity" / "web_app" / "database" / "crud.py").write_text("hashlib.sha256(password)\n")
    code = finrobot_plugin.main(["harden-check", "--finrobot-root", str(root)])
    assert code == 1


def test_build_commands_keeps_script_inside_run_dir(tmp_path):
    run_root = tmp_path / "runs"
    finrobot_plugin.main(
        [
            "init-run",
            "--ticker",
            "AAPL",
            "--company-name",
            "Apple Inc.",
            "--output-root",
            str(run_root),
        ]
    )
    run_dir = next(run_root.iterdir())
    finrobot_root = tmp_path / "FinRobot"
    (finrobot_root / "finrobot_equity" / "core" / "src").mkdir(parents=True)
    (finrobot_root / "finrobot_equity" / "core" / "config").mkdir(parents=True)
    code = finrobot_plugin.main(
        ["build-commands", "--run-dir", str(run_dir), "--finrobot-root", str(finrobot_root)]
    )
    assert code == 0
    script = run_dir / "run_finrobot.sh"
    assert script.exists()
    assert str(run_dir / "analysis") in script.read_text()
