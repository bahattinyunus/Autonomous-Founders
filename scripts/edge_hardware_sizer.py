"""Uç donanım kapasite ve Bulut-Uç TCO (Toplam Sahip Olma Maliyeti) planlayıcı.

Müfredat Bölüm 2.2 ("Edge-Native ve Otonom Sistemler Doktrini") kapsamında saha
kurucularının kamera akışı ve yerel LLM iş yükleri için bellek/TOPS gereksinimini
hesaplar, uygun uç cihazları filtreler ve 36 aylık bulut-uç başabaş analizini üretir.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_CATALOG = Path(__file__).resolve().parent / "hardware_catalog.json"

OS_MEMORY_GB = 1.5
VISION_BASE_MEMORY_GB = 0.5
MEMORY_PER_CAMERA_GB = 0.35
KV_CACHE_RATIO = 0.25

QUANT_BYTES_PER_PARAM: dict[str, float] = {
    "fp16": 2.0,
    "int8": 1.0,
    "int4": 0.55,
}
QUANT_TOPS_MULTIPLIER: dict[str, float] = {
    "fp16": 2.0,
    "int8": 1.0,
    "int4": 0.7,
}

TOPS_PER_CAMERA_FPS = 0.30
TOPS_PER_BILLION_PARAMS = 7.0
HOURS_PER_MONTH = 730.0
TCO_MONTHS = 36
SAFE_MARGIN_SCORE = 15.0


@dataclass(frozen=True)
class Workload:
    """Saha iş yükü ve fiziksel/finansal kısıt tanımı."""

    cameras: int = 0
    fps: int = 15
    llm_params_b: float = 0.0
    quantization: str = "int4"
    max_power_watts: int | None = None
    max_budget_usd: float | None = None
    require_fanless: bool = False
    electricity_usd_kwh: float = 0.14
    cloud_monthly_usd: float = 250.0

    def __post_init__(self) -> None:
        normalized_quant = self.quantization.lower()
        object.__setattr__(self, "quantization", normalized_quant)
        if normalized_quant not in QUANT_BYTES_PER_PARAM:
            valid = ", ".join(QUANT_BYTES_PER_PARAM)
            raise ValueError(f"Geçersiz nicemleme '{self.quantization}'; beklenen: {valid}")
        if self.cameras < 0:
            raise ValueError("Kamera sayısı negatif olamaz")
        if self.fps < 0 or (self.cameras > 0 and self.fps == 0):
            raise ValueError("Aktif kamera varken FPS pozitif olmalı")
        if self.llm_params_b < 0:
            raise ValueError("LLM parametre sayısı negatif olamaz")
        if self.max_power_watts is not None and self.max_power_watts <= 0:
            raise ValueError("Maksimum güç sınırı pozitif olmalı")
        if self.max_budget_usd is not None and self.max_budget_usd <= 0:
            raise ValueError("Maksimum bütçe sınırı pozitif olmalı")
        if self.electricity_usd_kwh < 0:
            raise ValueError("Elektrik birim fiyatı negatif olamaz")
        if self.cloud_monthly_usd < 0:
            raise ValueError("Aylık bulut maliyeti negatif olamaz")


@dataclass(frozen=True)
class HardwareDevice:
    """Katalogdaki tekil uç donanım profili."""

    name: str
    tops_int8: float
    memory_gb: float
    tdp_watts: int
    price_usd: float
    fanless: bool
    notes: str = ""

    def __post_init__(self) -> None:
        if self.tops_int8 <= 0 or self.memory_gb <= 0 or self.tdp_watts <= 0 or self.price_usd <= 0:
            raise ValueError(f"{self.name}: kapasite, güç ve fiyat değerleri pozitif olmalı")


@dataclass(frozen=True)
class DeviceEvaluation:
    """Bir uç cihazın iş yüküne uygunluk ve 36 aylık TCO analizi."""

    device: HardwareDevice
    required_memory_gb: float
    required_tops: float
    bottleneck: str
    margin_score: float
    monthly_electricity_usd: float
    edge_36m_tco_usd: float
    cloud_36m_tco_usd: float
    savings_36m_usd: float
    breakeven_months: float | None

    @property
    def name(self) -> str:
        return self.device.name

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.device.name,
            "tops_int8": self.device.tops_int8,
            "memory_gb": self.device.memory_gb,
            "tdp_watts": self.device.tdp_watts,
            "price_usd": self.device.price_usd,
            "fanless": self.device.fanless,
            "bottleneck": self.bottleneck,
            "margin_score": self.margin_score,
            "monthly_electricity_usd": self.monthly_electricity_usd,
            "edge_36m_tco_usd": self.edge_36m_tco_usd,
            "cloud_36m_tco_usd": self.cloud_36m_tco_usd,
            "savings_36m_usd": self.savings_36m_usd,
            "breakeven_months": self.breakeven_months,
            "notes": self.device.notes,
        }


def load_catalog(path: str | Path = DEFAULT_CATALOG) -> list[HardwareDevice]:
    """Donanım kataloğu JSON dosyasını doğrular ve yükler."""
    raw_items = json.loads(Path(path).read_text(encoding="utf-8"))
    devices: list[HardwareDevice] = []
    for item in raw_items:
        device = HardwareDevice(
            name=str(item["name"]),
            tops_int8=float(item["tops_int8"]),
            memory_gb=float(item["memory_gb"]),
            tdp_watts=int(item["tdp_watts"]),
            price_usd=float(item["price_usd"]),
            fanless=bool(item["fanless"]),
            notes=str(item.get("notes", "")),
        )
        if device.tops_int8 <= 0 or device.memory_gb <= 0 or device.tdp_watts <= 0 or device.price_usd <= 0:
            raise ValueError(f"{device.name}: kapasite, güç ve fiyat değerleri pozitif olmalı")
        devices.append(device)
    return devices


def estimate_memory_gb(workload: Workload) -> float:
    """İşletim sistemi + görüntü işleme akışları + LLM ağırlık ve KV önbellek belleği (GB)."""
    vision_gb = (VISION_BASE_MEMORY_GB + workload.cameras * MEMORY_PER_CAMERA_GB) if workload.cameras > 0 else 0.0
    llm_weights_gb = workload.llm_params_b * QUANT_BYTES_PER_PARAM[workload.quantization]
    kv_cache_gb = llm_weights_gb * KV_CACHE_RATIO
    return round(OS_MEMORY_GB + vision_gb + llm_weights_gb + kv_cache_gb, 2)


def estimate_tops(workload: Workload) -> float:
    """Kamera kare hızı + nicemlenmiş LLM çıkarım yükü için gerekli INT8 eşdeğeri TOPS."""
    vision_tops = workload.cameras * workload.fps * TOPS_PER_CAMERA_FPS
    llm_tops = workload.llm_params_b * TOPS_PER_BILLION_PARAMS * QUANT_TOPS_MULTIPLIER[workload.quantization]
    return round(vision_tops + llm_tops, 2)


def evaluate_device(device: HardwareDevice, workload: Workload) -> DeviceEvaluation | None:
    """Cihaz kısıtlarını kontrol eder; uygunsa darboğaz marjı ve 36 aylık TCO hesaplar."""
    req_mem = estimate_memory_gb(workload)
    req_tops = estimate_tops(workload)

    if device.memory_gb < req_mem or device.tops_int8 < req_tops:
        return None
    if workload.max_power_watts is not None and device.tdp_watts > workload.max_power_watts:
        return None
    if workload.max_budget_usd is not None and device.price_usd > workload.max_budget_usd:
        return None
    if workload.require_fanless and not device.fanless:
        return None

    mem_util = req_mem / device.memory_gb
    tops_util = req_tops / device.tops_int8
    bottleneck = "memory" if mem_util >= tops_util else "compute"
    margin_score = round(100.0 * (1.0 - max(mem_util, tops_util)), 1)

    monthly_elec_raw = (device.tdp_watts / 1000.0) * HOURS_PER_MONTH * workload.electricity_usd_kwh
    edge_tco = round(device.price_usd + monthly_elec_raw * TCO_MONTHS, 2)
    cloud_tco = round(workload.cloud_monthly_usd * TCO_MONTHS, 2)
    savings = round(cloud_tco - edge_tco, 2)

    net_monthly_saving = workload.cloud_monthly_usd - monthly_elec_raw
    breakeven = round(device.price_usd / net_monthly_saving, 1) if net_monthly_saving > 0 else None

    return DeviceEvaluation(
        device=device,
        required_memory_gb=req_mem,
        required_tops=req_tops,
        bottleneck=bottleneck,
        margin_score=margin_score,
        monthly_electricity_usd=round(monthly_elec_raw, 2),
        edge_36m_tco_usd=edge_tco,
        cloud_36m_tco_usd=cloud_tco,
        savings_36m_usd=savings,
        breakeven_months=breakeven,
    )


def plan_hardware(
    workload: Workload,
    catalog: Sequence[HardwareDevice] | None = None,
) -> list[DeviceEvaluation]:
    """Uygun cihazları güvenli darboğaz marjı ve en düşük 36 aylık TCO sırasıyla döndürür."""
    devices = list(catalog) if catalog is not None else load_catalog()
    evaluated = [res for dev in devices if (res := evaluate_device(dev, workload)) is not None]
    return sorted(
        evaluated,
        key=lambda e: (e.margin_score < SAFE_MARGIN_SCORE, e.edge_36m_tco_usd, -e.margin_score, e.name),
    )


def build_report(
    workload: Workload,
    catalog: Sequence[HardwareDevice] | None = None,
) -> dict[str, object]:
    """CLI ve programatik kullanım için yapılandırılmış kapasite ve TCO raporu üretir."""
    candidates = plan_hardware(workload, catalog)
    return {
        "workload": asdict(workload),
        "requirements": {
            "memory_gb": estimate_memory_gb(workload),
            "tops_int8": estimate_tops(workload),
        },
        "cloud_36m_tco_usd": round(workload.cloud_monthly_usd * TCO_MONTHS, 2),
        "recommended": candidates[0].name if candidates else None,
        "candidates": [c.to_dict() for c in candidates],
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Uç donanım kapasite ve 36 aylık Bulut-Uç TCO planlayıcı",
    )
    parser.add_argument("--catalog", default=str(DEFAULT_CATALOG), help="Donanım kataloğu JSON yolu")
    parser.add_argument("--cameras", type=int, default=2, help="Eşzamanlı kamera akışı sayısı")
    parser.add_argument("--fps", type=int, default=15, help="Kamera başına kare hızı (FPS)")
    parser.add_argument("--llm-b", type=float, default=0.0, help="Yerel LLM boyutu (milyar parametre)")
    parser.add_argument("--quant", choices=tuple(QUANT_BYTES_PER_PARAM), default="int4", help="Nicemleme")
    parser.add_argument("--max-watts", type=int, default=None, help="Maksimum TDP güç sınırı (W)")
    parser.add_argument("--max-budget", type=float, default=None, help="Maksimum donanım bütçesi (USD)")
    parser.add_argument("--fanless", action="store_true", help="Yalnızca fansız (pasif soğutmalı) cihazlar")
    parser.add_argument("--kwh-price", type=float, default=0.14, help="Elektrik birim maliyeti (USD/kWh)")
    parser.add_argument("--cloud-monthly", type=float, default=250.0, help="Alternatif aylık bulut faturası (USD)")
    parser.add_argument("--json", action="store_true", help="Çıktıyı JSON olarak yazdır")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    try:
        workload = Workload(
            cameras=args.cameras,
            fps=args.fps,
            llm_params_b=args.llm_b,
            quantization=args.quant,
            max_power_watts=args.max_watts,
            max_budget_usd=args.max_budget,
            require_fanless=args.fanless,
            electricity_usd_kwh=args.kwh_price,
            cloud_monthly_usd=args.cloud_monthly,
        )
        catalog = load_catalog(args.catalog)
    except (ValueError, FileNotFoundError, OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(build_report(workload, catalog), ensure_ascii=False, indent=2))
        return 0

    req_mem = estimate_memory_gb(workload)
    req_tops = estimate_tops(workload)
    cloud_36m = round(workload.cloud_monthly_usd * TCO_MONTHS, 2)
    print(
        f"İş Yükü: {workload.cameras} kamera @ {workload.fps} FPS | "
        f"LLM: {workload.llm_params_b:g}B ({workload.quantization}) | "
        f"Gereksinim: {req_mem:.2f} GB RAM, {req_tops:.1f} TOPS"
    )
    print(f"36 Aylık Bulut Maliyeti: ${cloud_36m:,.2f} (${workload.cloud_monthly_usd:,.2f}/ay)\n")

    candidates = plan_hardware(workload, catalog)
    if not candidates:
        print("Kısıtları karşılayan tekil uç cihaz bulunamadı. İş yükünü düğümlere bölün veya nicemlemeyi düşürün.")
        return 0

    header = (
        f"{'#':>2}  {'Cihaz':38} {'RAM':>6} {'TOPS':>6} {'TDP':>5} "
        f"{'Donanım':>9} {'36Ay Uç':>10} {'Tasarruf':>10} {'Başabaş':>9} {'Marj':>6}"
    )
    print(header)
    for idx, item in enumerate(candidates, 1):
        dev = item.device
        be_str = f"{item.breakeven_months:.1f} ay" if item.breakeven_months is not None else "Yok"
        print(
            f"{idx:>2}  {dev.name[:38]:38} {dev.memory_gb:>4g}GB {dev.tops_int8:>6.0f} "
            f"{dev.tdp_watts:>4}W ${dev.price_usd:>8,.0f} ${item.edge_36m_tco_usd:>9,.2f} "
            f"${item.savings_36m_usd:>9,.2f} {be_str:>9} %{item.margin_score:>4.1f}"
        )
    print(f"\nÖnerilen Cihaz: {candidates[0].name} (Darboğaz: {candidates[0].bottleneck})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
