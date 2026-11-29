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


@dataclass(frozen=True)
class Opportunity:
    name: str
    sector: str
    scores: dict[str, int]
    note: str = ""

    @property
    def score(self) -> float:
        """0-100 arası normalize edilmiş fırsat skoru."""
        total = sum(
            abs(w) * ((self.scores[k] - 1) / 4 if w > 0 else (5 - self.scores[k]) / 4)
            for k, w in WEIGHTS.items()
        )
        return round(100 * total / sum(abs(w) for w in WEIGHTS.values()), 1)

    @property
    def verdict(self) -> str:
        if self.score >= 70:
            return "PoC'ye değer"
        if self.score >= 50:
            return "Sahada doğrula"
        return "Ele"


def load_opportunities(path: str | Path) -> list[Opportunity]:
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    result = []
    for item in items:
        scores = item["scores"]
        for key in WEIGHTS:
            if not 1 <= scores.get(key, 0) <= 5:
                raise ValueError(f"{item['name']}: '{key}' puanı 1-5 arasında olmalı")
        result.append(Opportunity(item["name"], item["sector"], {k: scores[k] for k in WEIGHTS},
                                  item.get("note", "")))
    return result


def rank(opportunities: Sequence[Opportunity], sector: str | None = None) -> list[Opportunity]:
    if sector:
        opportunities = [o for o in opportunities if o.sector.lower() == sector.lower()]
    return sorted(opportunities, key=lambda o: (-o.score, o.name))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="B2B fırsat tarayıcı")
    parser.add_argument("file", nargs="?", default=str(Path(__file__).parent / "opportunities.json"))
    parser.add_argument("--sector", help="Yalnızca bu sektörü listele")
    parser.add_argument("--json", action="store_true", help="Sonucu JSON olarak yaz")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    ranked = rank(load_opportunities(args.file), args.sector)
    if args.json:
        print(json.dumps(
            [{"name": o.name, "sector": o.sector, "score": o.score, "verdict": o.verdict, **o.scores}
             for o in ranked], ensure_ascii=False, indent=2))
        return 0
    header = "  ".join(f"{LABELS[k]:>7}" for k in WEIGHTS)
    print(f"{'#':>2}  {'Fırsat':44} {'Sektör':14} {header}  {'Skor':>5}  Karar")
    for i, o in enumerate(ranked, 1):
        cells = "  ".join(f"{o.scores[k]:>7}" for k in WEIGHTS)
        print(f"{i:>2}  {o.name:44} {o.sector:14} {cells}  {o.score:>5}  {o.verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
