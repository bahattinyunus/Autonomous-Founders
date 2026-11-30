from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def sizer():
    path = ROOT / "scripts" / "edge_hardware_sizer.py"
    spec = importlib.util.spec_from_file_location("edge_hardware_sizer", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["edge_hardware_sizer"] = module
    spec.loader.exec_module(module)
    return module


def test_bundled_catalog_has_expected_devices(sizer):
    catalog = sizer.load_catalog()
    names = [d.name for d in catalog]
    assert len(catalog) == 8
    assert "Raspberry Pi 5 + Hailo-8L" in names
    assert "Raspberry Pi 5 + Hailo-8 (26 TOPS)" in names
    assert "NVIDIA Jetson Orin Nano 8GB" in names
    assert "NVIDIA Jetson Orin NX 16GB" in names
    assert "Advantech MIC-711 Orin NX 16GB IP65" in names
    assert "NVIDIA Jetson AGX Orin 64GB" in names
    assert "Endüstriyel Mini-PC RTX 4060 Ti 16GB" in names
    assert "Yerel SOC Sunucusu 2x RTX 4090 48GB" in names
    assert any(d.fanless for d in catalog)
    assert any(not d.fanless for d in catalog)


def test_memory_and_tops_estimation(sizer):
    idle = sizer.Workload(cameras=0, fps=0, llm_params_b=0.0)
    assert sizer.estimate_memory_gb(idle) == pytest.approx(1.5)
    assert sizer.estimate_tops(idle) == pytest.approx(0.0)

    vision_only = sizer.Workload(cameras=2, fps=15, llm_params_b=0.0)
    assert sizer.estimate_memory_gb(vision_only) == pytest.approx(1.5 + 0.5 + 2 * 0.35)
    assert sizer.estimate_tops(vision_only) == pytest.approx(2 * 15 * 0.30)

    hybrid = sizer.Workload(cameras=4, fps=15, llm_params_b=7.0, quantization="int4")
    expected_mem = round(1.5 + (0.5 + 4 * 0.35) + 7.0 * 0.55 * 1.25, 2)
    expected_tops = round(4 * 15 * 0.30 + 7.0 * 7.0 * 0.7, 2)
    assert sizer.estimate_memory_gb(hybrid) == pytest.approx(expected_mem)
    assert sizer.estimate_tops(hybrid) == pytest.approx(expected_tops)


def test_quantization_ordering_and_validation(sizer):
    w_fp16 = sizer.Workload(cameras=2, fps=15, llm_params_b=7.0, quantization="FP16")
    w_int8 = sizer.Workload(cameras=2, fps=15, llm_params_b=7.0, quantization="int8")
    w_int4 = sizer.Workload(cameras=2, fps=15, llm_params_b=7.0, quantization="int4")

    assert w_fp16.quantization == "fp16"
    assert sizer.estimate_memory_gb(w_fp16) > sizer.estimate_memory_gb(w_int8) > sizer.estimate_memory_gb(w_int4)
    assert sizer.estimate_tops(w_fp16) > sizer.estimate_tops(w_int8) > sizer.estimate_tops(w_int4)

    with pytest.raises(ValueError):
        sizer.Workload(llm_params_b=7.0, quantization="fp4")
    with pytest.raises(ValueError):
        sizer.Workload(cameras=-1)
    with pytest.raises(ValueError):
        sizer.Workload(cameras=2, fps=0)


def test_power_budget_and_fanless_filters(sizer):
    workload_base = sizer.Workload(cameras=4, fps=15, llm_params_b=7.0, quantization="int4")
    all_candidates = sizer.plan_hardware(workload_base)
    assert any(not c.device.fanless for c in all_candidates)

    fanless_only = sizer.plan_hardware(
        sizer.Workload(cameras=4, fps=15, llm_params_b=7.0, quantization="int4", require_fanless=True),
    )
    assert len(fanless_only) >= 1
    assert all(c.device.fanless for c in fanless_only)
    assert fanless_only[0].name == "NVIDIA Jetson Orin NX 16GB"

    low_power = sizer.plan_hardware(
        sizer.Workload(cameras=2, fps=15, llm_params_b=0.0, max_power_watts=20),
    )
    assert all(c.device.tdp_watts <= 20 for c in low_power)
    assert {c.name for c in low_power} == {
        "Raspberry Pi 5 + Hailo-8L",
        "Raspberry Pi 5 + Hailo-8 (26 TOPS)",
        "NVIDIA Jetson Orin Nano 8GB",
    }

    tight_budget = sizer.plan_hardware(
        sizer.Workload(cameras=2, fps=15, llm_params_b=0.0, max_budget_usd=200.0),
    )
    assert [c.name for c in tight_budget] == ["Raspberry Pi 5 + Hailo-8L"]


def test_tco_breakeven_and_margin_math(sizer):
    device = sizer.HardwareDevice(
        name="Test Edge Box",
        tops_int8=100.0,
        memory_gb=16.0,
        tdp_watts=100,
        price_usd=1000.0,
        fanless=True,
    )
    workload = sizer.Workload(
        cameras=0,
        fps=0,
        llm_params_b=8.0,
        quantization="int8",
        electricity_usd_kwh=0.20,
        cloud_monthly_usd=220.0,
    )
    res = sizer.evaluate_device(device, workload)
    assert res is not None
    # Bellek: 1.5 + 8 * 1.0 * 1.25 = 11.5 GB (%71.875 kullanım); TOPS: 56 (%56 kullanım)
    assert res.bottleneck == "memory"
    assert res.margin_score == pytest.approx(round(100.0 * (1.0 - 11.5 / 16.0), 1))

    monthly_elec = 0.1 * 730.0 * 0.20  # 14.6 USD/ay
    assert res.monthly_electricity_usd == pytest.approx(monthly_elec)
    assert res.edge_36m_tco_usd == pytest.approx(1000.0 + monthly_elec * 36)
    assert res.cloud_36m_tco_usd == pytest.approx(220.0 * 36)
    assert res.savings_36m_usd == pytest.approx(220.0 * 36 - (1000.0 + monthly_elec * 36))
    assert res.breakeven_months == pytest.approx(round(1000.0 / (220.0 - monthly_elec), 1))

    # Bulut faturası aylık elektrikten düşükse başabaş noktası oluşmamalı
    cheap_cloud = sizer.Workload(electricity_usd_kwh=0.20, cloud_monthly_usd=10.0)
    res_no_be = sizer.evaluate_device(device, cheap_cloud)
    assert res_no_be is not None
    assert res_no_be.breakeven_months is None
    assert res_no_be.savings_36m_usd < 0


def test_catalog_validation_rejects_non_positive_values(sizer, tmp_path):
    bad_catalog = tmp_path / "bad_catalog.json"
    bad_catalog.write_text(
        json.dumps([
            {
                "name": "Bozuk Cihaz",
                "tops_int8": 0,
                "memory_gb": 8,
                "tdp_watts": 15,
                "price_usd": 200,
                "fanless": True,
            }
        ]),
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        sizer.load_catalog(bad_catalog)


def test_cli_json_and_table_outputs(sizer, capsys):
    rc = sizer.main([
        "--cameras", "4",
        "--fps", "15",
        "--llm-b", "7",
        "--quant", "int4",
        "--fanless",
        "--cloud-monthly", "300",
        "--json",
    ])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["recommended"] == "NVIDIA Jetson Orin NX 16GB"
    assert payload["cloud_36m_tco_usd"] == 10800.0
    assert len(payload["candidates"]) >= 1
    first = payload["candidates"][0]
    assert first["fanless"] is True
    assert first["edge_36m_tco_usd"] < payload["cloud_36m_tco_usd"]
    assert first["breakeven_months"] > 0

    assert sizer.main(["--cameras", "2", "--fps", "15"]) == 0
    table_out = capsys.readouterr().out
    assert "Önerilen Cihaz:" in table_out

    assert sizer.main(["--cameras", "16", "--fps", "60", "--llm-b", "70", "--quant", "fp16"]) == 0
    empty_out = capsys.readouterr().out
    assert "bulunamadı" in empty_out
