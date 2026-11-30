"""Saha PoC hazırlık ve risk denetçisi testleri."""
from __future__ import annotations

import json

import pytest
from conftest import _load


@pytest.fixture(scope="module")
def audit():
    return _load("poc_readiness_audit", "scripts/poc_readiness_audit.py")


def test_full_readiness_passes(audit):
    all_keys = {g.key for g in audit.AUDIT_GATES}
    res = audit.evaluate_readiness(all_keys)
    assert res["score_pct"] == 100.0
    assert res["verdict"] == "SAHAYA ÇIK (HAZIR)"
    assert res["blockers"] == []


def test_missing_blocker_triggers_stop_and_strict_exit(audit, capsys):
    res = audit.evaluate_readiness({"one_day_setup", "thermal_power"})
    assert res["verdict"] == "DUR — BLOKAJLARI ÇÖZ"
    assert len(res["blockers"]) == 5

    rc = audit.main(["--pass", "one_day_setup", "--strict", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["score_pct"] == 10.0


def test_unknown_gate_returns_error(audit):
    assert audit.main(["--pass", "nonexistent_gate"]) == 2
