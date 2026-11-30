"""B2B Deep-Tech Fiyatlandırma ve Teklif Modelleyici.

Kurucunun tek bir saha probleminden 3 farklı ticari teklif paketi üretmesini sağlar:
1. Hibrit CapEx + OpEx (Donanım/Kurulum + Aylık Bakım/Lisans)
2. Hizmet Olarak Donanım (HaaS — Sıfır CapEx, yüksek aylık abonelik)
3. Sonuç / Tasarruf Paylaşımı (Outcome-Based — Düşük sabit + % tasarruf payı)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class PricingInput:
    """Fiyatlandırma hesaplaması için temel birim ekonomi girdileri."""

    hardware_cost: float
    setup_cost: float
    monthly_support_cost: float
    client_monthly_savings: float
    contract_months: int = 12
    target_margin_pct: float = 65.0
    shared_savings_pct: float = 25.0

    def __post_init__(self) -> None:
        nums = (
            self.hardware_cost,
            self.setup_cost,
            self.monthly_support_cost,
            self.client_monthly_savings,
            self.target_margin_pct,
            self.shared_savings_pct,
        )
        if not all(math.isfinite(v) for v in nums):
            raise ValueError("Tüm finansal girdiler sonlu sayı olmalı")
        if self.hardware_cost < 0 or self.setup_cost < 0 or self.monthly_support_cost < 0:
            raise ValueError("Maliyet kalemleri negatif olamaz")
        if self.client_monthly_savings <= 0:
            raise ValueError("Müşterinin aylık tahmini tasarrufu pozitif olmalı")
        if self.contract_months < 1:
            raise ValueError("Sözleşme süresi en az 1 ay olmalı")
        if not (0.0 <= self.target_margin_pct < 95.0):
            raise ValueError("Hedef brüt marj %0 ile %95 arasında olmalı")
        if not (0.0 < self.shared_savings_pct <= 80.0):
            raise ValueError("Tasarruf paylaşım oranı %0 ile %80 arasında olmalı")


@dataclass(frozen=True)
class PricingPackage:
    """Müşteriye sunulabilir tekil ticari teklif modeli."""

    key: str
    title: str
    upfront_fee: float
    monthly_fee: float
    contract_revenue: float
    founder_cost: float
    gross_profit: float
    gross_margin_pct: float
    client_net_benefit: float
    client_roi_ratio: float
    client_payback_months: float | None

    def to_dict(self) -> dict[str, object]:
        return {
            "key": self.key,
            "title": self.title,
            "upfront_fee": self.upfront_fee,
            "monthly_fee": self.monthly_fee,
            "contract_revenue": self.contract_revenue,
            "founder_cost": self.founder_cost,
            "gross_profit": self.gross_profit,
            "gross_margin_pct": self.gross_margin_pct,
            "client_net_benefit": self.client_net_benefit,
            "client_roi_ratio": self.client_roi_ratio,
            "client_payback_months": self.client_payback_months,
        }


def _build_package(
    key: str,
    title: str,
    upfront_fee: float,
    monthly_fee: float,
    inp: PricingInput,
) -> PricingPackage:
    m = inp.contract_months
    founder_cost = round(inp.hardware_cost + inp.setup_cost + inp.monthly_support_cost * m, 2)
    contract_revenue = round(upfront_fee + monthly_fee * m, 2)
    gross_profit = round(contract_revenue - founder_cost, 2)
    gross_margin_pct = round(100.0 * gross_profit / contract_revenue, 1) if contract_revenue > 0 else 0.0

    total_client_savings = inp.client_monthly_savings * m
    client_net_benefit = round(total_client_savings - contract_revenue, 2)
    client_roi_ratio = round(total_client_savings / contract_revenue, 2) if contract_revenue > 0 else 0.0

    monthly_net_gain = inp.client_monthly_savings - monthly_fee
    if upfront_fee == 0:
        payback: float | None = 0.0 if monthly_net_gain > 0 else None
    elif monthly_net_gain > 0:
        payback = round(upfront_fee / monthly_net_gain, 1)
    else:
        payback = None

    return PricingPackage(
        key=key,
        title=title,
        upfront_fee=round(upfront_fee, 2),
        monthly_fee=round(monthly_fee, 2),
        contract_revenue=contract_revenue,
        founder_cost=founder_cost,
        gross_profit=gross_profit,
        gross_margin_pct=gross_margin_pct,
        client_net_benefit=client_net_benefit,
        client_roi_ratio=client_roi_ratio,
        client_payback_months=payback,
    )


def build_pricing_packages(inp: PricingInput) -> list[PricingPackage]:
    """Tek bir birim ekonomi girdisinden 3 farklı B2B teklif paketi üretir."""
    margin_factor = 1.0 / (1.0 - inp.target_margin_pct / 100.0)

    # 1. Hibrit CapEx + OpEx: Donanım + Kurulum maliyetine %20 marj, aylık destek marjlı abonelik
    hybrid_upfront = (inp.hardware_cost + inp.setup_cost) * 1.2
    hybrid_monthly = max(inp.monthly_support_cost * margin_factor, inp.client_monthly_savings * 0.18)

    # 2. HaaS (Sıfır CapEx): Başlangıç ücreti yok, tüm yatırım + marj aylık fiyata yayılır
    amortized_capex = (inp.hardware_cost + inp.setup_cost) * 1.25 / inp.contract_months
    haas_monthly = amortized_capex + inp.monthly_support_cost * margin_factor

    # 3. Tasarruf Paylaşımı (Outcome-Based): Sadece kurulum peşin, aylık % tasarruf payı
    outcome_upfront = inp.setup_cost
    outcome_monthly = max(
        inp.monthly_support_cost * 1.3,
        inp.client_monthly_savings * (inp.shared_savings_pct / 100.0),
    )

    return [
        _build_package("hybrid", "1. Hibrit (CapEx + Aylık SaaS)", hybrid_upfront, hybrid_monthly, inp),
        _build_package("haas", "2. HaaS (Sıfır CapEx Abonelik)", 0.0, haas_monthly, inp),
        _build_package(
            "outcome",
            f"3. Tasarruf Paylaşımı (%{inp.shared_savings_pct:g} Pay)",
            outcome_upfront,
            outcome_monthly,
            inp,
        ),
    ]


def format_table(packages: Sequence[PricingPackage], months: int) -> str:
    header = (
        f"{'Paket':36} {'Peşin (TL)':>12} {'Aylık (TL)':>12} "
        f"{f'{months}A Ciro':>13} {'Brüt Marj':>10} {'Müşteri ROI':>12} {'Geri Ödeme':>11}"
    )
    lines = [header, "-" * len(header)]
    for p in packages:
        pb = f"{p.client_payback_months:.1f} ay" if p.client_payback_months is not None else "Yok"
        lines.append(
            f"{p.title[:36]:36} {p.upfront_fee:>12,.0f} {p.monthly_fee:>12,.0f} "
            f"{p.contract_revenue:>13,.0f} %{p.gross_margin_pct:>8.1f} "
            f"{p.client_roi_ratio:>11.2f}x {pb:>11}"
        )
    return "\n".join(lines)


def format_markdown(packages: Sequence[PricingPackage], inp: PricingInput) -> str:
    lines = [
        "# B2B Ticari Teklif ve Fiyatlandırma Matrisi",
        "",
        f"- **Sözleşme Süresi:** {inp.contract_months} ay",
        f"- **Müşteri Aylık Tasarruf Tahmini:** {inp.client_monthly_savings:,.2f} TL",
        f"- **Kurucu Maliyeti (Donanım + Kurulum + Destek):** "
        f"{inp.hardware_cost:,.0f} + {inp.setup_cost:,.0f} + {inp.monthly_support_cost:,.0f}/ay TL",
        "",
        "| Paket | Peşin (TL) | Aylık (TL) | Toplam Ciro (TL) | Brüt Kâr (TL) | Brüt Marj | Müşteri Net Kazanç | ROI |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for p in packages:
        lines.append(
            f"| {p.title} | {p.upfront_fee:,.0f} | {p.monthly_fee:,.0f} | "
            f"{p.contract_revenue:,.0f} | {p.gross_profit:,.0f} | %{p.gross_margin_pct:.1f} | "
            f"{p.client_net_benefit:,.0f} | {p.client_roi_ratio:.2f}x |"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="B2B Deep-Tech fiyatlandırma ve teklif modelleyici")
    parser.add_argument("--hardware", type=float, default=90000.0, help="Uç donanım maliyeti (TL)")
    parser.add_argument("--setup", type=float, default=35000.0, help="Saha kurulum ve entegrasyon maliyeti (TL)")
    parser.add_argument("--support", type=float, default=6000.0, help="Aylık kurucu destek/bakım maliyeti (TL)")
    parser.add_argument(
        "--client-savings",
        type=float,
        default=120000.0,
        help="Müşterinin aylık ölçülebilir brüt tasarrufu (TL)",
    )
    parser.add_argument("--months", type=int, default=12, help="Sözleşme süresi (ay)")
    parser.add_argument("--margin", type=float, default=65.0, help="Hedef brüt marj (%%)")
    parser.add_argument("--share", type=float, default=25.0, help="Sonuç paylaşım oranı (%%)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--json", action="store_true", help="Çıktıyı JSON olarak yaz")
    group.add_argument("--markdown", action="store_true", help="Çıktıyı Markdown tablosu olarak yaz")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    try:
        inp = PricingInput(
            hardware_cost=args.hardware,
            setup_cost=args.setup,
            monthly_support_cost=args.support,
            client_monthly_savings=args.client_savings,
            contract_months=args.months,
            target_margin_pct=args.margin,
            shared_savings_pct=args.share,
        )
    except ValueError as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 2

    packages = build_pricing_packages(inp)
    if args.json:
        print(json.dumps([p.to_dict() for p in packages], ensure_ascii=False, indent=2))
        return 0
    if args.markdown:
        print(format_markdown(packages, inp))
        return 0
    print(format_table(packages, inp.contract_months))
    return 0


if __name__ == "__main__":
    sys.exit(main())
