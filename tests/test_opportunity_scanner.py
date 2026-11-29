import json

import pytest


def opp(scanner, name="x", sector="Enerji", **scores):
    base = {"pain": 3, "budget": 3, "edge_fit": 3, "access": 3, "competition": 3}
    return scanner.Opportunity(name, sector, {**base, **scores})


def test_score_bounds(scanner):
    best = opp(scanner, pain=5, budget=5, edge_fit=5, access=5, competition=1)
    worst = opp(scanner, pain=1, budget=1, edge_fit=1, access=1, competition=5)
    assert best.score == 100.0 and best.verdict == "PoC'ye değer"
    assert worst.score == 0.0 and worst.verdict == "Ele"
    assert opp(scanner).score == 50.0


def test_competition_lowers_score(scanner):
    assert opp(scanner, competition=5).score < opp(scanner, competition=1).score


def test_rank_and_sector_filter(scanner):
    items = [opp(scanner, "low", pain=1), opp(scanner, "high", pain=5), opp(scanner, "other", "Lojistik")]
    assert [o.name for o in scanner.rank(items)] == ["high", "other", "low"]
    assert [o.name for o in scanner.rank(items, "lojistik")] == ["other"]


def test_load_validates_scores(scanner, tmp_path):
    path = tmp_path / "o.json"
    scores = {"pain": 9, "budget": 3, "edge_fit": 3, "access": 3, "competition": 3}
    path.write_text(json.dumps([{"name": "a", "sector": "s", "scores": scores}]), encoding="utf-8")
    with pytest.raises(ValueError):
        scanner.load_opportunities(path)


def test_bundled_data_and_cli(scanner, capsys):
    assert scanner.main(["--json"]) == 0
    ranked = json.loads(capsys.readouterr().out)
    assert len(ranked) >= 5
    assert ranked[-1]["sector"] == "B2C"
    assert [r["score"] for r in ranked] == sorted((r["score"] for r in ranked), reverse=True)
    assert all(r["weakest"] in scanner.WEIGHTS for r in ranked)
    assert scanner.main([]) == 0
    capsys.readouterr()


def test_weakest_criterion_and_action_hint(scanner):
    high_comp = opp(scanner, pain=5, budget=5, edge_fit=5, access=5, competition=5)
    assert high_comp.weakest_criterion == "competition"
    assert high_comp.action_hint

    low_comp_low_access = opp(scanner, pain=5, budget=5, edge_fit=5, access=1, competition=1)
    assert low_comp_low_access.weakest_criterion == "access"
    assert low_comp_low_access.action_hint != high_comp.action_hint

    weighted_tie = opp(scanner, pain=2, budget=5, edge_fit=5, access=2, competition=1)
    assert weighted_tie.weakest_criterion == "pain"


def test_min_score_filter_and_markdown_output(scanner, capsys):
    assert scanner.main(["--min-score", "70", "--json"]) == 0
    filtered = json.loads(capsys.readouterr().out)
    assert filtered
    assert all(item["score"] >= 70.0 for item in filtered)

    assert scanner.main(["--min-score", "70", "--markdown"]) == 0
    md_out = capsys.readouterr().out.strip()
    lines = md_out.splitlines()
    assert len(lines) == len(filtered) + 2
    assert lines[0].startswith("| # |")
    assert lines[1].startswith("| ---")
    for item in filtered:
        assert item["name"] in md_out
