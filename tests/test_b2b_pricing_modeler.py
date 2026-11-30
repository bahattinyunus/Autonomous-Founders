"""B2B fiyatlandırma ve teklif modelleyici testleri."""
from __future__ import annotations

import json

import pytest
from conftest import _load


@pytest.fixture(scope="module")
def pricer():
    return _load("b2b_pricing_modeler", "scripts/b2b_pricing_modeler.py")


def test_build_three_packages_with_positive_margins(pricer):
    inp = pricer.PricingInput(
        hardware_cost=90000.0,
        setup_cost=35000.0,
        monthly_support_cost=6000.0,
        client_monthly_savings=120000.0,
        contract_months=12,
    )
    packages = pricer.build_pricing_packages(inp)
    assert [p.key for p in packages] == ["hybrid", "haas", "outcome"]
    for p in packages:
        assert p.gross_profit > 0
        assert p.gross_margin_pct > 0
        assert p.client_net_benefit > 0
        assert p.client_roi_ratio > 1.0
    haas = packages[1]
    assert haas.upfront_fee == 0.0
    assert haas.client_payback_months == 0.0


def test_pricing_input_validation(pricer):
    with pytest.raises(ValueError):
        pricer.PricingInput(
            hardware_cost=-1.0,
            setup_cost=0.0,
            monthly_support_cost=0.0,
            client_monthly_savings=1000.0,
        )
    with pytest.raises(ValueError):
        pricer.PricingInput(
            hardware_cost=1000.0,
            setup_cost=0.0,
            monthly_support_cost=0.0,
            client_monthly_savings=0.0,
        )


def test_cli_json_and_markdown(pricer, capsys):
    assert pricer.main(["--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 3

    assert pricer.main(["--markdown"]) == 0
    md = capsys.readouterr().out
    assert "# B2B Ticari Teklif ve Fiyatlandırma Matrisi" in md
