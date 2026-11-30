import json

import pytest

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


def test_detection_geometry_and_track_id(sentinel):
    det = sentinel.Detection("person", 0.9, PERSON)
    assert det.track_id is None
    assert det.width == 80
    assert det.height == 200
    assert det.aspect_ratio == pytest.approx(0.4)

    tracked = sentinel.Detection("person", 0.95, (10, 20, 210, 100), track_id=3)
    assert tracked.track_id == 3
    assert tracked.width == 200
    assert tracked.height == 80
    assert tracked.aspect_ratio == pytest.approx(2.5)

    flat = sentinel.Detection("person", 0.9, (10, 20, 110, 20))
    assert flat.height == 0.0
    assert flat.aspect_ratio > 1000


def test_fall_detection_and_configuration(sentinel):
    D = sentinel.Detection
    fallen_bbox = (100, 220, 300, 300)
    analyzer = sentinel.SafetyAnalyzer(require_helmet=False, require_vest=False)

    (violation,) = analyzer.analyze([D("person", 0.9, fallen_bbox)])
    assert violation.kind == "fall_detected"
    assert violation.message == "Düşme şüphesi tespit edildi"
    assert violation.bbox == fallen_bbox

    assert analyzer.analyze([D("person", 0.9, PERSON)]) == []

    no_fall_analyzer = sentinel.SafetyAnalyzer(
        require_helmet=False, require_vest=False, detect_fall=False
    )
    assert no_fall_analyzer.analyze([D("person", 0.9, fallen_bbox)]) == []

    strict_analyzer = sentinel.SafetyAnalyzer(
        require_helmet=False, require_vest=False, fall_aspect_ratio=3.0
    )
    assert strict_analyzer.analyze([D("person", 0.9, fallen_bbox)]) == []
    assert kinds(strict_analyzer.analyze([D("person", 0.9, (100, 260, 300, 300))])) == ["fall_detected"]


def test_immobility_tracker_detects_stationary_worker(sentinel):
    D = sentinel.Detection
    with pytest.raises(ValueError):
        sentinel.ImmobilityTracker(max_idle_frames=0)

    tracker = sentinel.ImmobilityTracker(max_idle_frames=3, max_drift_px=8.0)
    assert tracker.update([D("person", 0.9, PERSON, track_id=4)]) == []
    assert tracker.update([D("person", 0.9, (102, 101, 182, 301), track_id=4)]) == []
    assert tracker.update([D("person", 0.9, (100, 99, 180, 299), track_id=4)]) == []

    (violation,) = tracker.update([D("person", 0.9, (103, 102, 183, 302), track_id=4)])
    assert violation.kind == "immobility"
    assert violation.message == "Hareketsizlik tespit edildi (işçi #4)"
    assert violation.bbox == (103, 102, 183, 302)

    moved_bbox = (160, 102, 240, 302)
    assert tracker.update([D("person", 0.9, moved_bbox, track_id=4)]) == []


def test_immobility_tracker_ignores_untracked_and_resets_missing(sentinel):
    D = sentinel.Detection
    tracker = sentinel.ImmobilityTracker(max_idle_frames=2, max_drift_px=8.0)

    for _ in range(5):
        assert tracker.update([D("person", 0.9, PERSON)]) == []
        assert tracker.update([D("helmet", 0.9, HELMET, track_id=1)]) == []

    assert tracker.update([D("person", 0.9, PERSON, track_id=9)]) == []
    assert tracker.update([D("person", 0.9, PERSON, track_id=9)]) == []
    assert tracker.update([]) == []
    assert tracker.update([D("person", 0.9, PERSON, track_id=9)]) == []


def test_simulated_detector_track_ids_and_hazards(sentinel):
    det = sentinel.SimulatedDetector(workers=4, compliance=1.0, seed=11)
    for _ in range(5):
        persons = [d for d in det.detect() if d.label == "person"]
        assert [p.track_id for p in persons] == [1, 2, 3, 4]

    raised = []
    app = sentinel.EdgeSentinel(
        sentinel.SimulatedDetector(workers=4, compliance=1.0, seed=3, simulate_hazards=True),
        sentinel.SafetyAnalyzer(),
        sentinel.AlarmManager(cooldown=0),
        on_alarm=raised.append,
        immobility=sentinel.ImmobilityTracker(max_idle_frames=10),
    )
    app.run(range(150))
    observed_kinds = {v.kind for v in raised}
    assert "fall_detected" in observed_kinds
    assert "immobility" in observed_kinds


def test_events_jsonl_export(sentinel, tmp_path):
    D = sentinel.Detection
    fallen = (100, 220, 300, 300)

    class ScriptedDetector:
        def __init__(self):
            self.step = 0

        def detect(self, frame=None):
            self.step += 1
            if self.step == 1:
                return [D("person", 0.95, fallen, track_id=2)]
            return [D("person", 0.95, PERSON, track_id=2)]

    out_path = tmp_path / "audit" / "events.jsonl"
    app = sentinel.EdgeSentinel(
        ScriptedDetector(),
        sentinel.SafetyAnalyzer(require_helmet=False, require_vest=False),
        sentinel.AlarmManager(cooldown=0),
        immobility=sentinel.ImmobilityTracker(max_idle_frames=2, max_drift_px=8.0),
        events_jsonl=out_path,
    )
    app.run(range(4))

    lines = out_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    records = [json.loads(line) for line in lines]
    expected_keys = {"timestamp", "frame", "kind", "zone", "bbox", "message"}
    for rec in records:
        assert set(rec.keys()) == expected_keys
        assert isinstance(rec["timestamp"], str) and rec["timestamp"].endswith("Z")

    assert records[0]["frame"] == 1
    assert records[0]["kind"] == "fall_detected"
    assert records[0]["zone"] is None
    assert records[0]["bbox"] == list(fallen)
    assert records[0]["message"] == "Düşme şüphesi tespit edildi"

    assert records[1]["frame"] == 4
    assert records[1]["kind"] == "immobility"
    assert records[1]["bbox"] == list(PERSON)
    assert records[1]["message"] == "Hareketsizlik tespit edildi (işçi #2)"


def test_cli_main_flags_and_events_jsonl(sentinel, tmp_path):
    out_path = tmp_path / "cli_events.jsonl"
    sentinel.main(
        [
            "--frames",
            "25",
            "--interval",
            "0",
            "--cooldown",
            "0",
            "--seed",
            "7",
            "--no-fall-check",
            "--idle-frames",
            "5",
            "--simulate-hazards",
            "--events-jsonl",
            str(out_path),
        ]
    )
    assert out_path.exists()
    records = [json.loads(line) for line in out_path.read_text(encoding="utf-8").splitlines() if line]
    assert records
    assert all(rec["kind"] != "fall_detected" for rec in records)
    assert all(
        {"timestamp", "frame", "kind", "zone", "bbox", "message"} <= set(rec.keys()) for rec in records
    )


def test_cli_report_json(sentinel, tmp_path):
    report_path = tmp_path / "shift_report.json"
    sentinel.main(["--frames", "30", "--interval", "0", "--seed", "1", "--report-json", str(report_path)])
    assert report_path.exists()
    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert data["frames"] == 30
    assert "avg_latency_ms" in data
    assert "violations_by_kind" in data
