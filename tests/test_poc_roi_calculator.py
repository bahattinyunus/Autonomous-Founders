from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def calc():
    module_name = "poc_roi_calculator"
    spec = importlib.util.spec_from_file_location(module_name, ROOT / "scripts" / "poc_roi_calculator.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _make_scenario(
    calc,
    *,
    name: str = "Test PoC",
    client_sector: str = "Üretim",
    poc_days: int = 14,
    hardware_capex: float = 60000.0,
    setup_cost: float = 30000.0,
    monthly_service_fee: float = 10000.0,
    discount_rate_annual: float = 0.24,
    metrics: list | None = None,
):
    if metrics is None:
        metrics = [
            calc.MetricComparison(
                label="Plansız duruş",
                unit="saat",
                before_monthly=20.0,
                after_monthly=5.0,
                unit_cost=2000.0,
            )
        ]
    return calc.PocScenario(
        name=name,
        client_sector=client_sector,
        poc_days=poc_days,
        hardware_capex=hardware_capex,
        setup_cost=setup_cost,
        monthly_service_fee=monthly_service_fee,
        discount_rate_annual=discount_rate_annual,
        metrics=metrics,
    )


def test_metric_savings_and_improvement(calc):
    metric = calc.MetricComparison("Duruş", "saat", before_monthly=20.0, after_monthly=5.0, unit_cost=2000.0)
    assert metric.improvement_pct == 75.0
    assert metric.monthly_savings == 30000.0

    regressed = calc.MetricComparison("Duruş", "saat", before_monthly=10.0, after_monthly=12.5, unit_cost=1000.0)
    assert regressed.improvement_pct == -25.0
    assert regressed.monthly_savings == -2500.0

    zero_base = calc.MetricComparison("Kaza", "vaka", before_monthly=0.0, after_monthly=0.0, unit_cost=5000.0)
    assert zero_base.improvement_pct == 0.0
    assert zero_base.monthly_savings == 0.0


def test_payback_roi_and_pilot_verdict(calc):
    scenario = _make_scenario(
        calc,
        hardware_capex=60000.0,
        setup_cost=30000.0,
        monthly_service_fee=10000.0,
        discount_rate_annual=0.0,
    )
    assert scenario.initial_investment == 90000.0
    assert scenario.gross_monthly_savings == 30000.0
    assert scenario.net_monthly_savings == 20000.0
    assert scenario.payback_days == 135.0
    assert scenario.npv_12m == 150000.0
    assert scenario.annual_roi_pct == pytest.approx(166.7)
    assert scenario.verdict == "Pilot sözleşmeye geç"


def test_rescope_verdict_when_payback_between_6_and_12_months(calc):
    scenario = _make_scenario(
        calc,
        hardware_capex=120000.0,
        setup_cost=60000.0,
        monthly_service_fee=10000.0,
        discount_rate_annual=0.12,
    )
    # initial=180,000, net=20,000/ay -> payback = 270 gün (180 < 270 <= 365)
    assert scenario.payback_days == 270.0
    assert scenario.verdict == "Kapsamı daralt / yeniden ölç"


def test_negative_and_zero_net_savings_pivot(calc):
    losing = _make_scenario(
        calc,
        hardware_capex=50000.0,
        setup_cost=20000.0,
        monthly_service_fee=35000.0,
        discount_rate_annual=0.24,
    )
    assert losing.net_monthly_savings == -5000.0
    assert losing.payback_days is None
    assert losing.npv_12m < -70000.0
    assert losing.annual_roi_pct < 0
    assert losing.verdict == "PoC başarısız — pivot et"

    breakeven = _make_scenario(calc, monthly_service_fee=30000.0)
    assert breakeven.net_monthly_savings == 0.0
    assert breakeven.payback_days is None
    assert breakeven.verdict == "PoC başarısız — pivot et"


def test_npv_sensitivity_to_discount_rate(calc):
    zero_rate = _make_scenario(calc, discount_rate_annual=0.0)
    low_rate = _make_scenario(calc, discount_rate_annual=0.12)
    high_rate = _make_scenario(calc, discount_rate_annual=0.48)
    assert zero_rate.npv_12m > low_rate.npv_12m > high_rate.npv_12m

    # Manuel kontrol: r_ay = 0.24 / 12 = 0.02, CF = 20000, I0 = 90000
    mid_rate = _make_scenario(calc, discount_rate_annual=0.24)
    expected_pv = sum(20000.0 / (1.02**m) for m in range(1, 13)) - 90000.0
    assert mid_rate.npv_12m == round(expected_pv, 2)


def test_validation_errors(calc, tmp_path):
    with pytest.raises(ValueError):
        calc.MetricComparison("Duruş", "saat", before_monthly=-1.0, after_monthly=2.0, unit_cost=100.0)
    with pytest.raises(ValueError):
        _make_scenario(calc, poc_days=0)
    with pytest.raises(ValueError):
        _make_scenario(calc, hardware_capex=-500.0)
    with pytest.raises(ValueError):
        _make_scenario(calc, metrics=[])

    bad_json = tmp_path / "bad.json"
    bad_json.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
    with pytest.raises(ValueError):
        calc.load_scenarios(bad_json)


def test_bundled_scenarios_and_cli_outputs(calc, capsys):
    scenarios = calc.load_scenarios(ROOT / "scripts" / "poc_scenarios.json")
    assert len(scenarios) == 3
    names = [s.name for s in scenarios]
    assert any("Edge-Sentinel" in n for n in names)
    assert any("Siber-Akıncı" in n for n in names)
    assert any("Q-Optimize" in n for n in names)

    # Varsayılan tablo çıktısı
    assert calc.main([]) == 0
    table_out = capsys.readouterr().out
    assert "Edge-Sentinel" in table_out
    assert "Karar" in table_out

    # JSON çıktısı ve --scenario filtresi
    assert calc.main(["--scenario", "siber-akıncı", "--json"]) == 0
    json_items = json.loads(capsys.readouterr().out)
    assert len(json_items) == 1
    assert "Siber-Akıncı" in json_items[0]["name"]
    assert json_items[0]["payback_days"] is not None
    assert len(json_items[0]["metrics"]) == 2

    # CFO/GM Markdown raporu çıktısı
    assert calc.main(["--scenario", "Q-Optimize", "--markdown"]) == 0
    md_out = capsys.readouterr().out
    assert "# Öncesi / Sonrası PoC Değerlendirme Raporu" in md_out
    assert "Q-Optimize" in md_out
    assert "Saha Ölçümleri: Öncesi ve Sonrası Karşılaştırması" in md_out
    assert "Finansal Yatırım ve Geri Dönüş (ROI) Özeti" in md_out

    # Olmayan senaryo hatası
    assert calc.main(["--scenario", "olmayan-proje"]) == 1
    err_out = capsys.readouterr().err
    assert "bulunamadı" in err_out


def test_custom_scenario_file_markdown_with_no_payback(calc, tmp_path, capsys):
    custom_file = tmp_path / "custom_poc.json"
    custom_file.write_text(
        json.dumps(
            [
                {
                    "name": "Başarısız Saha Denemesi",
                    "client_sector": "Lojistik",
                    "poc_days": 7,
                    "hardware_capex": 80000.0,
                    "setup_cost": 20000.0,
                    "monthly_service_fee": 25000.0,
                    "discount_rate_annual": 0.30,
                    "metrics": [
                        {
                            "label": "Hasarlı palet",
                            "unit": "adet",
                            "before_monthly": 10.0,
                            "after_monthly": 8.0,
                            "unit_cost": 4000.0,
                        }
                    ],
                }
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    assert calc.main([str(custom_file), "--markdown"]) == 0
    md_out = capsys.readouterr().out
    assert "PoC başarısız — pivot et" in md_out
    assert "Geri ödeme oluşmuyor" in md_out
