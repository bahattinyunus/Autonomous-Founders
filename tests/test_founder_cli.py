from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CLI_PATH = ROOT / "scripts" / "founder_cli.py"


@pytest.fixture(scope="module")
def founder_cli():
    spec = importlib.util.spec_from_file_location("founder_cli", CLI_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["founder_cli"] = module
    spec.loader.exec_module(module)
    return module


def test_doctor_json_and_table(founder_cli, capsys):
    assert founder_cli.main(["doctor", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["python"]["supported"] is True
    assert report["summary"]["required_ok"] is True

    names = {item["name"] for item in report["checks"]}
    assert {"python", "cv2", "ultralytics", "yaml", "ollama"}.issubset(names)

    assert founder_cli.main(["doctor"]) == 0
    table_out = capsys.readouterr().out
    assert "python" in table_out
    assert "ollama" in table_out


def test_scan_json(founder_cli, capsys):
    assert founder_cli.main(["scan", "--json"]) == 0
    ranked = json.loads(capsys.readouterr().out)
    assert len(ranked) >= 5
    assert "weakest" in ranked[0]


def test_akinci_json(founder_cli, capsys):
    assert founder_cli.main(["akinci", "--json"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output


def test_qopt_episodes(founder_cli, capsys):
    assert founder_cli.main(["qopt", "--episodes", "50"]) == 0
    out = capsys.readouterr().out.strip()
    assert out


def test_sentinel_simulation(founder_cli, caplog):
    with caplog.at_level("INFO"):
        assert founder_cli.main(["sentinel", "--frames", "5", "--interval", "0"]) == 0
    assert caplog.records


def test_roi_and_sizer_subcommands(founder_cli, capsys):
    assert founder_cli.main(["roi", "--json"]) == 0
    roi_data = json.loads(capsys.readouterr().out)
    assert len(roi_data) >= 3

    assert founder_cli.main(["sizer", "--cameras", "2", "--fps", "15", "--json"]) == 0
    sizer_data = json.loads(capsys.readouterr().out)
    assert sizer_data["recommended"]


def test_price_and_audit_subcommands(founder_cli, capsys):
    assert founder_cli.main(["price", "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 3

    assert founder_cli.main(["audit", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["score_pct"] == 100.0

