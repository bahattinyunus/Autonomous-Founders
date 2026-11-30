"""B2B fırsat tarayıcı: saha gözlemlerini ağırlıklı kriterlerle puanlar ve sıralar.

Girdi, her kriterin 1-5 arasında puanlandığı bir JSON dosyasıdır (bkz. opportunities.json).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

# Ağırlıklar guides/opportunity-scanning.md içindeki kriterleri yansıtır.
# Negatif ağırlık: puan yükseldikçe fırsat zayıflar.
WEIGHTS = {
    "pain": 0.30,
    "budget": 0.25,
    "edge_fit": 0.20,
    "access": 0.15,
    "competition": -0.10,
}
LABELS = {
    "pain": "Acı",
    "budget": "Bütçe",
    "edge_fit": "Edge",
    "access": "Erişim",
    "competition": "Rekabet",
}
ACTION_HINTS = {
    "pain": "Saha görüşmelerinde ölçülebilir duruş veya kayıp maliyetini doğrula",
    "budget": "ROI süresini kısaltacak dar kapsamlı ücretli PoC paketi kurgula",
    "edge_fit": "Mevcut bulut veya otomasyon altyapısının neden yetmediğini sahada test et",
    "access": "Sektör entegratörü veya saha referansı üzerinden karar vericiye ulaş",
    "competition": "Yerel regülasyon, çevrimdışı çalışma veya niş dikey odakla farklılaş",
}


def _normalized_score(key: str, raw: int) -> float:
    return (raw - 1) / 4 if WEIGHTS[key] > 0 else (5 - raw) / 4


@dataclass(frozen=True)
class Opportunity:
    name: str
    sector: str
    scores: dict[str, int]
    note: str = ""

    @property
    def score(self) -> float:
        """0-100 arası normalize edilmiş fırsat skoru."""
        total = sum(abs(w) * _normalized_score(k, self.scores[k]) for k, w in WEIGHTS.items())
        return round(100 * total / sum(abs(w) for w in WEIGHTS.values()), 1)

    @property
    def verdict(self) -> str:
        if self.score >= 70:
            return "PoC'ye değer"
        if self.score >= 50:
            return "Sahada doğrula"
        return "Ele"

    @property
    def weakest_criterion(self) -> str:
        """Skoru en çok aşağı çeken kriter anahtarını döndürür."""
        return max(
            WEIGHTS,
            key=lambda k: abs(WEIGHTS[k]) * (1.0 - _normalized_score(k, self.scores[k])),
        )

    @property
    def action_hint(self) -> str:
        """Zayıf kritere göre saha aksiyon tavsiyesi döndürür."""
        return ACTION_HINTS[self.weakest_criterion]


def load_opportunities(path: str | Path) -> list[Opportunity]:
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    result = []
    for item in items:
        scores = item["scores"]
        for key in WEIGHTS:
            val = scores.get(key, 0)
            if isinstance(val, bool) or not isinstance(val, int) or not (1 <= val <= 5):
                raise ValueError(f"{item['name']}: '{key}' puanı 1-5 arasında tam sayı olmalı")
        result.append(
            Opportunity(
                item["name"],
                item["sector"],
                {k: scores[k] for k in WEIGHTS},
                item.get("note", ""),
            )
        )
    return result


def rank(opportunities: Sequence[Opportunity], sector: str | None = None) -> list[Opportunity]:
    if sector:
        opportunities = [o for o in opportunities if o.sector.lower() == sector.lower()]
    return sorted(opportunities, key=lambda o: (-o.score, o.name))


def format_markdown(opportunities: Sequence[Opportunity]) -> str:
    lines = [
        "| # | Fırsat | Sektör | Skor | Karar | Zayıf Kriter | Önerilen Aksiyon |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for i, o in enumerate(opportunities, 1):
        weakest_label = LABELS[o.weakest_criterion]
        lines.append(
            f"| {i} | {o.name} | {o.sector} | {o.score} | {o.verdict} | {weakest_label} | {o.action_hint} |"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="B2B fırsat tarayıcı")
    parser.add_argument("file", nargs="?", default=str(Path(__file__).parent / "opportunities.json"))
    parser.add_argument("--sector", help="Yalnızca bu sektörü listele")
    parser.add_argument("--min-score", type=float, default=None, help="Minimum skor filtresi")
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument("--json", action="store_true", help="Sonucu JSON olarak yaz")
    output_group.add_argument("--markdown", action="store_true", help="Sonucu Markdown tablosu olarak yaz")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    try:
        ranked = rank(load_opportunities(args.file), args.sector)
    except (FileNotFoundError, OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 2
    if args.min_score is not None:
        ranked = [o for o in ranked if o.score >= args.min_score]
    if args.json:
        payload = [
            {
                "name": o.name,
                "sector": o.sector,
                "score": o.score,
                "verdict": o.verdict,
                "weakest": o.weakest_criterion,
                "action_hint": o.action_hint,
                "note": o.note,
                **o.scores,
            }
            for o in ranked
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    if args.markdown:
        print(format_markdown(ranked))
        return 0
    header = "  ".join(f"{LABELS[k]:>7}" for k in WEIGHTS)
    print(f"{'#':>2}  {'Fırsat':44} {'Sektör':14} {header}  {'Skor':>5}  Karar")
    for i, o in enumerate(ranked, 1):
        cells = "  ".join(f"{o.scores[k]:>7}" for k in WEIGHTS)
        print(f"{i:>2}  {o.name[:44]:44} {o.sector[:14]:14} {cells}  {o.score:>5}  {o.verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
