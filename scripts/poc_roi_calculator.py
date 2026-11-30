"""B2B PoC ROI hesaplayıcı: saha öncesi/sonrası ölçümlerini finansal karara dönüştürür.

Müfredatın Bölüm 3.1 ve 3.3'teki "Öncesi ve Sonrası PoC Raporu ve Yatırım Geri Dönüşü (ROI)"
doktrinini bağımlılıksız olarak somutlaştırır (bkz. poc_scenarios.json).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

DAYS_PER_MONTH = 30.0
MONTHS_PER_YEAR = 12
PILOT_PAYBACK_LIMIT_DAYS = 180.0
RESCOPE_PAYBACK_LIMIT_DAYS = 365.0

VERDICT_PILOT = "Pilot sözleşmeye geç"
VERDICT_RESCOPE = "Kapsamı daralt / yeniden ölç"
VERDICT_PIVOT = "PoC başarısız — pivot et"


@dataclass(frozen=True)
class MetricComparison:
    """PoC öncesi ve sonrası ölçülen tekil operasyonel performans kalemi."""

    label: str
    unit: str
    before_monthly: float
    after_monthly: float
    unit_cost: float

    def __post_init__(self) -> None:
        if not self.label.strip():
            raise ValueError("Metrik etiketi boş olamaz")
        if not self.unit.strip():
            raise ValueError(f"{self.label}: birim boş olamaz")
        if not all(math.isfinite(v) for v in (self.before_monthly, self.after_monthly, self.unit_cost)):
            raise ValueError(f"{self.label}: ölçüm ve maliyet değerleri sonlu sayı olmalı")
        if self.before_monthly < 0 or self.after_monthly < 0:
            raise ValueError(f"{self.label}: aylık ölçüm değerleri negatif olamaz")
        if self.unit_cost < 0:
            raise ValueError(f"{self.label}: birim maliyet negatif olamaz")

    @property
    def improvement_pct(self) -> float:
        """Aylık iyileşme yüzdesi; kötüleşme durumunda negatif değer döner."""
        if self.before_monthly == 0:
            return 0.0 if self.after_monthly == 0 else -100.0
        return round(100.0 * (self.before_monthly - self.after_monthly) / self.before_monthly, 2)

    @property
    def monthly_savings(self) -> float:
        """Bu metrikten doğan aylık brüt parasal kazanç."""
        return round((self.before_monthly - self.after_monthly) * self.unit_cost, 2)


@dataclass(frozen=True)
class PocScenario:
    """Tek bir B2B müşteri sahasındaki PoC finansal ve operasyonel modeli."""

    name: str
    client_sector: str
    poc_days: int
    hardware_capex: float
    setup_cost: float
    monthly_service_fee: float
    discount_rate_annual: float
    metrics: list[MetricComparison]
    note: str = ""

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Senaryo adı boş olamaz")
        if not self.client_sector.strip():
            raise ValueError(f"{self.name}: müşteri sektörü boş olamaz")
        if self.poc_days <= 0:
            raise ValueError(f"{self.name}: poc_days pozitif tam sayı olmalı")
        if not all(
            math.isfinite(v)
            for v in (self.hardware_capex, self.setup_cost, self.monthly_service_fee, self.discount_rate_annual)
        ):
            raise ValueError(f"{self.name}: finansal değerler sonlu sayı olmalı")
        if self.hardware_capex < 0 or self.setup_cost < 0 or self.monthly_service_fee < 0:
            raise ValueError(f"{self.name}: maliyet kalemleri negatif olamaz")
        if self.discount_rate_annual < 0:
            raise ValueError(f"{self.name}: yıllık iskonto oranı negatif olamaz")
        if not self.metrics:
            raise ValueError(f"{self.name}: en az bir metrik tanımlanmalı")

    @property
    def initial_investment(self) -> float:
        """Toplam başlangıç yatırımı (donanım CapEx + kurulum/entegrasyon)."""
        return round(self.hardware_capex + self.setup_cost, 2)

    @property
    def gross_monthly_savings(self) -> float:
        """Tüm metriklerden elde edilen toplam aylık brüt tasarruf."""
        return round(sum(m.monthly_savings for m in self.metrics), 2)

    @property
    def net_monthly_savings(self) -> float:
        """Aylık hizmet bedeli düşüldükten sonra kalan aylık net nakit katkısı."""
        return round(self.gross_monthly_savings - self.monthly_service_fee, 2)

    @property
    def payback_days(self) -> float | None:
        """Başlangıç yatırımının geri ödeme süresi (gün); net kazanç <= 0 ise None."""
        if self.net_monthly_savings <= 0:
            return None
        if self.initial_investment == 0:
            return 0.0
        return round((self.initial_investment / self.net_monthly_savings) * DAYS_PER_MONTH, 1)

    @property
    def npv_12m(self) -> float:
        """Aylık net nakit akışlarının 12 aylık Net Bugünkü Değeri (NPV)."""
        monthly_rate = self.discount_rate_annual / MONTHS_PER_YEAR
        present_value = sum(
            self.net_monthly_savings / ((1.0 + monthly_rate) ** month)
            for month in range(1, MONTHS_PER_YEAR + 1)
        )
        return round(present_value - self.initial_investment, 2)

    @property
    def annual_roi_pct(self) -> float:
        """12 aylık net getirinin başlangıç yatırımına oranı (%)."""
        annual_net_gain = MONTHS_PER_YEAR * self.net_monthly_savings - self.initial_investment
        if self.initial_investment > 0:
            return round(100.0 * annual_net_gain / self.initial_investment, 1)
        annual_fee = MONTHS_PER_YEAR * self.monthly_service_fee
        if annual_fee > 0:
            return round(100.0 * annual_net_gain / annual_fee, 1)
        return 0.0

    @property
    def verdict(self) -> str:
        """Saha verilerine dayalı ticari karar önerisi."""
        if self.net_monthly_savings <= 0:
            return VERDICT_PIVOT
        payback = self.payback_days
        if payback is not None and payback <= PILOT_PAYBACK_LIMIT_DAYS and self.npv_12m > 0:
            return VERDICT_PILOT
        if payback is not None and payback <= RESCOPE_PAYBACK_LIMIT_DAYS:
            return VERDICT_RESCOPE
        return VERDICT_PIVOT


def _fmt_money(amount: float) -> str:
    return f"{amount:,.2f}"


def _fmt_number(value: float) -> str:
    if value.is_integer():
        return f"{int(value):,}"
    return f"{value:,.2f}"


def load_scenarios(path: str | Path) -> list[PocScenario]:
    """JSON dosyasından PoC senaryolarını okur ve doğrular."""
    raw_items = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw_items, list):
        raise ValueError("Senaryo dosyası bir JSON dizisi içermeli")
    scenarios: list[PocScenario] = []
    for item in raw_items:
        metrics = [
            MetricComparison(
                label=m["label"],
                unit=m["unit"],
                before_monthly=float(m["before_monthly"]),
                after_monthly=float(m["after_monthly"]),
                unit_cost=float(m["unit_cost"]),
            )
            for m in item.get("metrics", [])
        ]
        scenarios.append(
            PocScenario(
                name=item["name"],
                client_sector=item["client_sector"],
                poc_days=int(item["poc_days"]),
                hardware_capex=float(item["hardware_capex"]),
                setup_cost=float(item["setup_cost"]),
                monthly_service_fee=float(item["monthly_service_fee"]),
                discount_rate_annual=float(item["discount_rate_annual"]),
                metrics=metrics,
                note=item.get("note", ""),
            )
        )
    return scenarios


def select_scenarios(scenarios: Sequence[PocScenario], query: str | None = None) -> list[PocScenario]:
    """Tam ad veya büyük/küçük harf duyarsız alt dizge ile senaryo filtreler."""
    if query is None:
        return list(scenarios)
    needle = query.strip().lower()
    if not needle:
        raise ValueError("Senaryo filtresi boş olamaz")
    exact = [s for s in scenarios if s.name.lower() == needle]
    if exact:
        return exact
    partial = [s for s in scenarios if needle in s.name.lower()]
    if partial:
        return partial
    raise ValueError(f"Eşleşen senaryo bulunamadı: {query}")


def scenario_to_dict(scenario: PocScenario) -> dict[str, object]:
    """Senaryoyu hesaplanmış finansal göstergelerle birlikte sözlüğe dönüştürür."""
    return {
        "name": scenario.name,
        "client_sector": scenario.client_sector,
        "poc_days": scenario.poc_days,
        "hardware_capex": scenario.hardware_capex,
        "setup_cost": scenario.setup_cost,
        "initial_investment": scenario.initial_investment,
        "monthly_service_fee": scenario.monthly_service_fee,
        "discount_rate_annual": scenario.discount_rate_annual,
        "gross_monthly_savings": scenario.gross_monthly_savings,
        "net_monthly_savings": scenario.net_monthly_savings,
        "payback_days": scenario.payback_days,
        "npv_12m": scenario.npv_12m,
        "annual_roi_pct": scenario.annual_roi_pct,
        "verdict": scenario.verdict,
        "note": scenario.note,
        "metrics": [
            {
                "label": m.label,
                "unit": m.unit,
                "before_monthly": m.before_monthly,
                "after_monthly": m.after_monthly,
                "unit_cost": m.unit_cost,
                "improvement_pct": m.improvement_pct,
                "monthly_savings": m.monthly_savings,
            }
            for m in scenario.metrics
        ],
    }


def format_table(scenarios: Sequence[PocScenario]) -> str:
    """Senaryoları hizalı terminal tablosu olarak biçimlendirir."""
    header = (
        f"{'#':>2}  {'Senaryo':42} {'Sektör':24} {'Yatırım':>12} "
        f"{'Net/Ay':>12} {'Geri Ödeme':>11} {'12A NPV':>13} {'ROI':>8}  Karar"
    )
    lines = [header, "-" * len(header)]
    for idx, s in enumerate(scenarios, 1):
        payback_str = f"{s.payback_days:.1f} gün" if s.payback_days is not None else "Yok"
        roi_str = f"%{s.annual_roi_pct:.1f}"
        lines.append(
            f"{idx:>2}  {s.name[:42]:42} {s.client_sector[:24]:24} "
            f"{s.initial_investment:>12,.0f} {s.net_monthly_savings:>12,.0f} "
            f"{payback_str:>11} {s.npv_12m:>13,.0f} {roi_str:>8}  {s.verdict}"
        )
    return "\n".join(lines)


def _decision_commentary(scenario: PocScenario) -> str:
    if scenario.verdict == VERDICT_PILOT:
        return (
            f"Saha verileri aylık {_fmt_money(scenario.net_monthly_savings)} TL net nakit katkısı ve "
            f"{scenario.payback_days:.1f} günde yatırım geri dönüşü kanıtlamaktadır. "
            "12 aylık ticari pilot ve SLA sözleşmesine geçilmesi önerilir."
        )
    if scenario.verdict == VERDICT_RESCOPE:
        return (
            "Sistem operasyonel olarak aylık net pozitif değer üretmekte ancak başlangıç yatırımı "
            "geri ödeme süresini uzatmaktadır. Donanım ve entegrasyon kapsamı en yüksek kayıp üreten "
            "hatta daraltılarak yeniden ölçüm yapılması önerilir."
        )
    return (
        "Mevcut saha ölçümlerinde elde edilen tasarruf, yatırım ve aylık hizmet maliyetini ticari "
        "olarak doğrulamamaktadır. Yaygınlaştırma durdurulmalı; problem seçimi veya çözüm mimarisi "
        "pivot edilmelidir."
    )


def _render_single_markdown(scenario: PocScenario) -> str:
    payback_text = (
        f"{scenario.payback_days:.1f} gün"
        if scenario.payback_days is not None
        else "Geri ödeme oluşmuyor (aylık net katkı negatif veya sıfır)"
    )
    discount_pct = round(scenario.discount_rate_annual * 100, 1)
    lines = [
        f"## {scenario.name}",
        "",
        f"- **Müşteri Sektörü:** {scenario.client_sector}",
        f"- **Canlı Saha PoC Süresi:** {scenario.poc_days} gün",
        f"- **Karar Önerisi:** **{scenario.verdict}**",
    ]
    if scenario.note:
        lines.append(f"- **Saha Notu:** {scenario.note}")
    lines.extend(
        [
            "",
            "### 1. Saha Ölçümleri: Öncesi ve Sonrası Karşılaştırması",
            "",
            "| Performans Kalemi | Birim | PoC Öncesi (Ay) | PoC Sonrası (Ay) | İyileşme | "
            "Birim Maliyet (TL) | Aylık Kazanç (TL) |",
            "| :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for m in scenario.metrics:
        lines.append(
            f"| {m.label} | {m.unit} | {_fmt_number(m.before_monthly)} | "
            f"{_fmt_number(m.after_monthly)} | %{m.improvement_pct:.2f} | "
            f"{_fmt_money(m.unit_cost)} | {_fmt_money(m.monthly_savings)} |"
        )
    lines.extend(
        [
            "",
            "### 2. Finansal Yatırım ve Geri Dönüş (ROI) Özeti",
            "",
            "| Finansal Gösterge | Değer |",
            "| :--- | ---: |",
            f"| Donanım Yatırımı (CapEx) | {_fmt_money(scenario.hardware_capex)} TL |",
            f"| Kurulum ve Entegrasyon Bedeli | {_fmt_money(scenario.setup_cost)} TL |",
            f"| **Toplam Başlangıç Yatırımı** | **{_fmt_money(scenario.initial_investment)} TL** |",
            f"| Aylık Brüt Operasyonel Tasarruf | {_fmt_money(scenario.gross_monthly_savings)} TL |",
            f"| Aylık Hizmet ve Bakım Bedeli (OpEx) | {_fmt_money(scenario.monthly_service_fee)} TL |",
            f"| **Aylık Net Kazanç** | **{_fmt_money(scenario.net_monthly_savings)} TL** |",
            f"| **Geri Ödeme Süresi** | **{payback_text}** |",
            f"| **12 Aylık Net Bugünkü Değer (NPV, %{discount_pct} iskonto)** | "
            f"**{_fmt_money(scenario.npv_12m)} TL** |",
            f"| **Yıllık Yatırım Getirisi (ROI)** | **%{scenario.annual_roi_pct:.1f}** |",
            "",
            "### 3. Yönetici Değerlendirmesi ve Önerilen Aksiyon",
            "",
            _decision_commentary(scenario),
        ]
    )
    return "\n".join(lines)


def format_markdown(scenarios: Sequence[PocScenario]) -> str:
    """Genel müdür / CFO sunumuna hazır Türkçe Markdown değerlendirme raporu üretir."""
    sections = [_render_single_markdown(s) for s in scenarios]
    body = "\n\n---\n\n".join(sections)
    return f"# Öncesi / Sonrası PoC Değerlendirme Raporu\n\n{body}"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="B2B PoC öncesi/sonrası ROI hesaplayıcı")
    parser.add_argument(
        "file",
        nargs="?",
        default=str(Path(__file__).parent / "poc_scenarios.json"),
        help="PoC senaryolarını içeren JSON dosyası",
    )
    parser.add_argument("--scenario", help="Adına göre tek bir senaryo seç")
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument(
        "--markdown",
        action="store_true",
        help="Genel müdür / CFO sunumuna hazır Türkçe Markdown raporu yaz",
    )
    output_group.add_argument("--json", action="store_true", help="Sonucu JSON olarak yaz")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    try:
        scenarios = select_scenarios(load_scenarios(args.file), args.scenario)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (FileNotFoundError, OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps([scenario_to_dict(s) for s in scenarios], ensure_ascii=False, indent=2))
        return 0
    if args.markdown:
        print(format_markdown(scenarios))
        return 0
    print(format_table(scenarios))
    return 0


if __name__ == "__main__":
    sys.exit(main())
