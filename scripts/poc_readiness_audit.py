"""Saha PoC Hazırlık ve Risk Denetçisi (PoC Readiness Audit).

Müşteri tesisine donanımla inmeden önce 7 temel mühendislik ve ticari kapıyı denetler:
1. Ölçülebilir 'öncesi' baz çizgisi (baseline)
2. Tekil başarı metriği mutabakatı
3. İnternetsiz (air-gapped) çalışma garantisi
4. KVKK / ham veri tesis içi kalma sınırı
5. Tek günde kurulum ve geri alma (rollback) planı
6. Termal / güç / UPS bütçesi
7. Karar verici & saha sorumlusu imzalı kapsamı
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class AuditGate:
    key: str
    title: str
    weight: int
    blocker_if_missing: bool
    remediation: str


AUDIT_GATES: tuple[AuditGate, ...] = (
    AuditGate(
        "baseline",
        "Öncesi (Baseline) Verisi Ölçüldü",
        20,
        True,
        "Sahaya çıkmadan önce müşterinin mevcut duruş/kWh/alarm sayısını yazılı kaydet.",
    ),
    AuditGate(
        "single_metric",
        "Tekil Başarı Metriği Yazılı Onaylandı",
        15,
        True,
        "PoC mutabakat tutanağına net bir hedef sayı (ör. %15 kWh düşüşü) ekle.",
    ),
    AuditGate(
        "airgap",
        "İnternet Kesintisinde Çalışma (Air-Gap)",
        15,
        True,
        "Dış ağ kablosunu çekerek yerel çıkarım ve tamponlamayı test et.",
    ),
    AuditGate(
        "kvkk_local",
        "Ham Veri Tesis İçinde Kalıyor (KVKK)",
        15,
        True,
        "Ham kamera/log verisinin dışarı çıkmadığını IT/OT ekibine dokümante et.",
    ),
    AuditGate(
        "one_day_setup",
        "1 Günde Kurulum ve Geri Alma (Rollback)",
        10,
        False,
        "Tak-çalıştır PoE/systemd kurulum betiğini ve tek komutluk kaldırma planını hazırla.",
    ),
    AuditGate(
        "thermal_power",
        "Termal, Güç ve UPS Bütçesi Doğrulandı",
        10,
        False,
        "Saha pano sıcaklığı (<=55°C), PoE bütçesi ve elektrik kesintisi için UPS kontrolünü yap.",
    ),
    AuditGate(
        "sponsor",
        "Saha Sorumlusu ve Bütçe Sahibi Net",
        15,
        True,
        "PoC sonunda pilot sözleşmesini imzalayacak bütçe sahibini toplantıya dahil et.",
    ),
)


def evaluate_readiness(passed_gates: set[str]) -> dict[str, object]:
    unknown = passed_gates - {g.key for g in AUDIT_GATES}
    if unknown:
        raise ValueError(f"Tanımsız denetim kapısı: {', '.join(sorted(unknown))}")

    total_weight = sum(g.weight for g in AUDIT_GATES)
    score = sum(g.weight for g in AUDIT_GATES if g.key in passed_gates)
    pct = round(100.0 * score / total_weight, 1)

    blockers = [g for g in AUDIT_GATES if g.key not in passed_gates and g.blocker_if_missing]
    warnings = [g for g in AUDIT_GATES if g.key not in passed_gates and not g.blocker_if_missing]

    if not blockers and pct >= 85.0:
        verdict = "SAHAYA ÇIK (HAZIR)"
    elif not blockers:
        verdict = "KOŞULLU HAZIR (UYARILARI KAPAT)"
    else:
        verdict = "DUR — BLOKAJLARI ÇÖZ"

    return {
        "score_pct": pct,
        "verdict": verdict,
        "passed": [g.key for g in AUDIT_GATES if g.key in passed_gates],
        "blockers": [{"key": g.key, "title": g.title, "remediation": g.remediation} for g in blockers],
        "warnings": [{"key": g.key, "title": g.title, "remediation": g.remediation} for g in warnings],
    }


def format_markdown(result: dict[str, object]) -> str:
    passed = set(result["passed"])  # type: ignore[arg-type]
    lines = [
        "# Saha PoC Hazırlık Denetim Raporu",
        "",
        f"- **Hazırlık Skoru:** %{result['score_pct']}",
        f"- **Karar:** **{result['verdict']}**",
        "",
        "## Kontrol Listesi",
        "",
    ]
    for g in AUDIT_GATES:
        mark = "x" if g.key in passed else " "
        tag = " *(Blokaj)*" if g.blocker_if_missing and g.key not in passed else ""
        lines.append(f"- [{mark}] **{g.title}** (`{g.key}`, %{g.weight}){tag}")
    blockers = result["blockers"]  # type: ignore[assignment]
    if blockers:
        lines.extend(["", "## Acil Aksiyonlar (Blokajlar)", ""])
        for b in blockers:  # type: ignore[attr-defined]
            lines.append(f"- **{b['title']}:** {b['remediation']}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    all_keys = [g.key for g in AUDIT_GATES]
    parser = argparse.ArgumentParser(description="Saha PoC hazırlık ve risk denetçisi")
    parser.add_argument(
        "--pass",
        dest="passed",
        nargs="*",
        default=all_keys,
        help=f"Geçilen kontrol anahtarları (varsayılan: tümü; seçenekler: {', '.join(all_keys)})",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--json", action="store_true", help="Raporu JSON olarak yaz")
    group.add_argument("--markdown", action="store_true", help="Raporu Markdown kontrol listesi olarak yaz")
    parser.add_argument("--strict", action="store_true", help="Blokaj varsa çıkış kodu 1 döndür")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    try:
        result = evaluate_readiness(set(args.passed))
    except ValueError as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.markdown:
        print(format_markdown(result))
    else:
        print(f"Hazırlık Skoru: %{result['score_pct']} | Karar: {result['verdict']}")
        for b in result["blockers"]:  # type: ignore[attr-defined]
            print(f"  [BLOKAJ] {b['title']} -> {b['remediation']}")
        for w in result["warnings"]:  # type: ignore[attr-defined]
            print(f"  [UYARI ] {w['title']} -> {w['remediation']}")

    if args.strict and result["blockers"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
