import json

PERSON = (100, 100, 180, 300)
HELMET = (115, 100, 165, 135)
VEST = (105, 150, 175, 230)


def kinds(violations):
    return sorted(v.kind for v in violations)


def test_zone_contains(sentinel):
    zone = sentinel.Zone("z", ((0, 0), (10, 0), (10, 10), (0, 10)))
    assert zone.contains((5, 5))
    assert not zone.contains((15, 5))
    assert not zone.contains((5, -1))


def test_compliant_worker_has_no_violation(sentinel):
    D = sentinel.Detection
    dets = [D("person", 0.9, PERSON), D("helmet", 0.8, HELMET), D("vest", 0.8, VEST)]
    assert sentinel.SafetyAnalyzer().analyze(dets) == []


def test_missing_ppe_is_reported(sentinel):
    D = sentinel.Detection
    analyzer = sentinel.SafetyAnalyzer()
    assert kinds(analyzer.analyze([D("person", 0.9, PERSON)])) == ["no_helmet", "no_vest"]
    assert kinds(analyzer.analyze([D("person", 0.9, PERSON), D("vest", 0.8, VEST)])) == ["no_helmet"]


def test_ppe_of_another_worker_does_not_count(sentinel):
    D = sentinel.Detection
    far_helmet = (500, 100, 550, 135)
    dets = [D("person", 0.9, PERSON), D("helmet", 0.8, far_helmet), D("vest", 0.8, VEST)]
    assert kinds(sentinel.SafetyAnalyzer().analyze(dets)) == ["no_helmet"]


def test_low_confidence_detections_are_ignored(sentinel):
    D = sentinel.Detection
    dets = [D("person", 0.9, PERSON), D("helmet", 0.1, HELMET), D("vest", 0.8, VEST)]
    assert kinds(sentinel.SafetyAnalyzer().analyze(dets)) == ["no_helmet"]
    assert sentinel.SafetyAnalyzer().analyze([D("person", 0.2, PERSON)]) == []


def test_forbidden_zone_uses_foot_point(sentinel):
    D = sentinel.Detection
    zone = sentinel.Zone("Pres", ((90, 250), (200, 250), (200, 400), (90, 400)))
    analyzer = sentinel.SafetyAnalyzer([zone], require_helmet=False, require_vest=False)
    (violation,) = analyzer.analyze([D("person", 0.9, PERSON)])
    assert (violation.kind, violation.zone) == ("forbidden_zone", "Pres")
    assert analyzer.analyze([D("person", 0.9, (300, 0, 380, 200))]) == []


def test_alarm_cooldown(sentinel):
    now = [0.0]
    alarms = sentinel.AlarmManager(cooldown=5, clock=lambda: now[0])
    v = sentinel.Violation("no_helmet", "m", PERSON)
    assert alarms.filter([v]) == [v]
    now[0] = 3
    assert alarms.filter([v]) == []
    assert len(alarms.filter([sentinel.Violation("no_vest", "m", PERSON)])) == 1
    now[0] = 5
    assert alarms.filter([v]) == [v]


def test_label_aliases(sentinel):
    assert sentinel.normalize_label(" Hardhat ") == "helmet"
    assert sentinel.normalize_label("Safety Vest") == "vest"
    assert sentinel.normalize_label("person") == "person"


def test_load_zones(sentinel, tmp_path):
    path = tmp_path / "zones.json"
    path.write_text(json.dumps([{"name": "A", "polygon": [[0, 0], [4, 0], [4, 4]]}]), encoding="utf-8")
    (zone,) = sentinel.load_zones(path)
    assert zone.name == "A" and len(zone.polygon) == 3


def test_simulated_pipeline_is_deterministic(sentinel):
    def run(seed):
        raised = []
        app = sentinel.EdgeSentinel(
            sentinel.SimulatedDetector(workers=5, compliance=0.3, seed=seed),
            sentinel.SafetyAnalyzer(sentinel.DEMO_ZONES),
            sentinel.AlarmManager(cooldown=0),
            on_alarm=raised.append,
        )
        app.run(range(20))
        assert app.frames == 20 and app.alarm_count == len(raised)
        return [(v.kind, v.bbox) for v in raised]

    first = run(7)
    assert first and first == run(7)
