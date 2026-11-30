"""Edge-Sentinel: uç cihazda çalışan iş güvenliği (KKD ve yasak bölge) denetimi.

Varsayılan mod simülasyondur ve yalnızca standart kütüphaneyi kullanır.
Gerçek kamera + YOLO modu için `opencv-python` ve `ultralytics` gerekir.
"""
from __future__ import annotations

import argparse
import json
import logging
import math
import os
import random
import time
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

log = logging.getLogger("edge-sentinel")

BBox = tuple[float, float, float, float]
Point = tuple[float, float]

LABEL_ALIASES = {
    "hardhat": "helmet",
    "hard-hat": "helmet",
    "hard hat": "helmet",
    "baret": "helmet",
    "safety vest": "vest",
    "safety-vest": "vest",
    "yelek": "vest",
    "worker": "person",
}


def normalize_label(label: str) -> str:
    label = label.strip().lower()
    return LABEL_ALIASES.get(label, label)


@dataclass(frozen=True)
class Detection:
    label: str
    confidence: float
    bbox: BBox
    track_id: int | None = None

    @property
    def center(self) -> Point:
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)

    @property
    def width(self) -> float:
        return max(0.0, self.bbox[2] - self.bbox[0])

    @property
    def height(self) -> float:
        return max(0.0, self.bbox[3] - self.bbox[1])

    @property
    def aspect_ratio(self) -> float:
        return self.width / max(self.height, 1e-6)


@dataclass(frozen=True)
class Zone:
    name: str
    polygon: tuple[Point, ...]

    def contains(self, point: Point) -> bool:
        x, y = point
        inside = False
        n = len(self.polygon)
        for i in range(n):
            x1, y1 = self.polygon[i]
            x2, y2 = self.polygon[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
        return inside


@dataclass(frozen=True)
class Violation:
    kind: str
    message: str
    bbox: BBox
    zone: str | None = None
    track_id: int | None = None

    @property
    def key(self) -> tuple[str, str | None, int | None]:
        return (self.kind, self.zone, self.track_id)


def load_zones(path: str | Path) -> list[Zone]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Zone(z["name"], tuple((float(x), float(y)) for x, y in z["polygon"])) for z in data]


class SafetyAnalyzer:
    """Tespitlerden KKD eksikliği, düşme şüphesi ve yasak bölge ihlallerini çıkarır."""

    def __init__(
        self,
        zones: Sequence[Zone] = (),
        min_confidence: float = 0.4,
        require_helmet: bool = True,
        require_vest: bool = True,
        detect_fall: bool = True,
        fall_aspect_ratio: float = 1.25,
    ):
        self.zones = list(zones)
        self.min_confidence = min_confidence
        self.require_helmet = require_helmet
        self.require_vest = require_vest
        self.detect_fall = detect_fall
        self.fall_aspect_ratio = fall_aspect_ratio

    @staticmethod
    def _in_band(person: BBox, point: Point, top: float, bottom: float) -> bool:
        x1, y1, x2, y2 = person
        h = y2 - y1
        return x1 <= point[0] <= x2 and y1 + top * h <= point[1] <= y1 + bottom * h

    def analyze(self, detections: Iterable[Detection]) -> list[Violation]:
        dets = [d for d in detections if d.confidence >= self.min_confidence]
        persons = [d for d in dets if d.label == "person"]
        helmets = [d.center for d in dets if d.label == "helmet"]
        vests = [d.center for d in dets if d.label == "vest"]

        violations: list[Violation] = []
        for p in persons:
            if self.require_helmet and not any(self._in_band(p.bbox, c, -0.1, 0.3) for c in helmets):
                violations.append(
                    Violation("no_helmet", "Baret ihlali tespit edildi", p.bbox, track_id=p.track_id)
                )
            if self.require_vest and not any(self._in_band(p.bbox, c, 0.2, 0.8) for c in vests):
                violations.append(
                    Violation("no_vest", "Yelek ihlali tespit edildi", p.bbox, track_id=p.track_id)
                )
            if self.detect_fall and p.width / max(p.height, 1e-6) >= self.fall_aspect_ratio:
                violations.append(
                    Violation("fall_detected", "Düşme şüphesi tespit edildi", p.bbox, track_id=p.track_id)
                )
            foot = ((p.bbox[0] + p.bbox[2]) / 2, p.bbox[3])
            for zone in self.zones:
                if zone.contains(foot):
                    violations.append(
                        Violation(
                            "forbidden_zone",
                            f"Yasak bölge ihlali: {zone.name}",
                            p.bbox,
                            zone.name,
                            track_id=p.track_id,
                        )
                    )
        return violations


class ImmobilityTracker:
    """`track_id` değeri olan işçilerin ardışık karelerde hareketsizliğini izler."""

    def __init__(
        self,
        max_idle_frames: int = 15,
        max_drift_px: float = 8.0,
        min_confidence: float = 0.4,
    ):
        if max_idle_frames < 1:
            raise ValueError("max_idle_frames en az 1 olmalıdır")
        self.max_idle_frames = max_idle_frames
        self.max_drift_px = max_drift_px
        self.min_confidence = min_confidence
        self._state: dict[int, tuple[Point, int]] = {}

    def update(self, detections: Iterable[Detection]) -> list[Violation]:
        next_state: dict[int, tuple[Point, int]] = {}
        violations: list[Violation] = []
        for det in detections:
            if det.label != "person" or det.track_id is None or det.confidence < self.min_confidence:
                continue
            tid = det.track_id
            center = det.center
            prev = self._state.get(tid)
            if prev is None:
                idle_frames = 0
            else:
                prev_center, prev_idle = prev
                drift = math.hypot(center[0] - prev_center[0], center[1] - prev_center[1])
                idle_frames = prev_idle + 1 if drift <= self.max_drift_px else 0
            next_state[tid] = (center, idle_frames)
            if idle_frames >= self.max_idle_frames:
                violations.append(
                    Violation(
                        "immobility",
                        f"Hareketsizlik tespit edildi (işçi #{tid})",
                        det.bbox,
                        track_id=tid,
                    )
                )
        self._state = next_state
        return violations


class AlarmManager:
    """Aynı ihlal türü için alarmı cooldown süresi boyunca tekrar etmez."""

    def __init__(self, cooldown: float = 5.0, clock: Callable[[], float] = time.monotonic):
        self.cooldown = cooldown
        self.clock = clock
        self._last: dict[tuple[str, str | None, int | None], float] = {}

    def filter(self, violations: Iterable[Violation]) -> list[Violation]:
        now = self.clock()
        raised = []
        for v in violations:
            last = self._last.get(v.key)
            if last is None or now - last >= self.cooldown:
                self._last[v.key] = now
                raised.append(v)
        return raised


class Detector(Protocol):
    def detect(self, frame: Any) -> list[Detection]: ...


class SimulatedDetector:
    """Sahada dolaşan işçileri taklit eden, tohumlanabilir sahte dedektör."""

    def __init__(
        self,
        width: int = 1280,
        height: int = 720,
        workers: int = 3,
        compliance: float = 0.8,
        seed: int | None = None,
        simulate_hazards: bool = False,
    ):
        self.width, self.height = width, height
        self.simulate_hazards = simulate_hazards
        self.rng = random.Random(seed)
        self.workers = [
            {
                "track_id": idx + 1,
                "x": self.rng.uniform(100, width - 100),
                "y": self.rng.uniform(300, height - 20),
                "helmet": self.rng.random() < compliance,
                "vest": self.rng.random() < compliance,
                "idle_left": 0,
                "fallen_left": 0,
            }
            for idx in range(workers)
        ]

    def detect(self, frame: Any = None) -> list[Detection]:
        dets: list[Detection] = []
        for w in self.workers:
            if self.simulate_hazards and w["fallen_left"] == 0 and w["idle_left"] == 0:
                roll = self.rng.random()
                if roll < 0.06:
                    w["fallen_left"] = self.rng.randint(3, 6)
                elif roll < 0.14:
                    w["idle_left"] = self.rng.randint(16, 22)

            if self.simulate_hazards and w["fallen_left"] > 0:
                w["fallen_left"] -= 1
                x1, x2 = w["x"] - 100, w["x"] + 100
                y1, y2 = w["y"] - 80, w["y"]
                dets.append(
                    Detection(
                        "person", self.rng.uniform(0.7, 0.99), (x1, y1, x2, y2), track_id=w["track_id"]
                    )
                )
                if w["helmet"]:
                    dets.append(
                        Detection("helmet", self.rng.uniform(0.6, 0.95), (x1 + 15, y1, x1 + 55, y1 + 20))
                    )
                if w["vest"]:
                    dets.append(
                        Detection("vest", self.rng.uniform(0.6, 0.95), (x1 + 60, y1 + 20, x1 + 140, y1 + 60))
                    )
                continue

            if self.simulate_hazards and w["idle_left"] > 0:
                w["idle_left"] -= 1
                dx, dy = self.rng.uniform(-1.5, 1.5), self.rng.uniform(-1.5, 1.5)
            else:
                dx, dy = self.rng.uniform(-40, 40), self.rng.uniform(-20, 20)

            w["x"] = min(self.width - 40, max(40, w["x"] + dx))
            w["y"] = min(self.height - 1, max(220, w["y"] + dy))
            x1, x2, y2 = w["x"] - 40, w["x"] + 40, w["y"]
            y1 = y2 - 200
            dets.append(
                Detection("person", self.rng.uniform(0.7, 0.99), (x1, y1, x2, y2), track_id=w["track_id"])
            )
            if w["helmet"]:
                dets.append(Detection("helmet", self.rng.uniform(0.6, 0.95), (x1 + 15, y1, x2 - 15, y1 + 35)))
            if w["vest"]:
                dets.append(
                    Detection("vest", self.rng.uniform(0.6, 0.95), (x1 + 5, y1 + 50, x2 - 5, y1 + 130))
                )
        return dets


class YoloDetector:
    """Ultralytics YOLO sarmalayıcısı. `person`, `helmet`, `vest` sınıflarını bilen bir KKD modeli bekler."""

    def __init__(self, model_path: str):
        from ultralytics import YOLO

        self.model = YOLO(model_path)

    def detect(self, frame: Any) -> list[Detection]:
        if hasattr(self.model, "track"):
            result = self.model.track(frame, persist=True, verbose=False)[0]
        else:
            result = self.model(frame, verbose=False)[0]
        detections: list[Detection] = []
        for box in result.boxes:
            cls_val = box.cls[0] if hasattr(box.cls, "__getitem__") else box.cls
            conf_val = box.conf[0] if hasattr(box.conf, "__getitem__") else box.conf
            box_id = getattr(box, "id", None)
            track_id = int(box_id[0]) if box_id is not None else None
            detections.append(
                Detection(
                    normalize_label(result.names[int(cls_val)]),
                    float(conf_val),
                    tuple(float(v) for v in box.xyxy[0]),
                    track_id=track_id,
                )
            )
        return detections


def camera_frames(source: str) -> Iterator[Any]:
    import cv2

    cap = cv2.VideoCapture(int(source) if source.isdigit() else source)
    if not cap.isOpened():
        raise RuntimeError(f"Kamera/video kaynağı açılamadı: {source}")
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                return
            yield frame
    finally:
        cap.release()


def log_alarm(violation: Violation) -> None:
    log.warning("ALARM: %s", violation.message)


class EdgeSentinel:
    def __init__(
        self,
        detector: Detector,
        analyzer: SafetyAnalyzer,
        alarms: AlarmManager | None = None,
        on_alarm: Callable[[Violation], None] = log_alarm,
        immobility: ImmobilityTracker | None = None,
        events_jsonl: str | Path | None = None,
    ):
        self.detector = detector
        self.analyzer = analyzer
        self.alarms = alarms or AlarmManager()
        self.on_alarm = on_alarm
        self.immobility = immobility
        self.events_jsonl = Path(events_jsonl) if events_jsonl is not None else None
        self.frames = 0
        self.alarm_count = 0
        self.total_latency = 0.0
        self.max_latency_ms = 0.0
        self.violations_by_kind: dict[str, int] = {}
        self.violations_by_zone: dict[str, int] = {}

    def _write_events(self, raised: Sequence[Violation]) -> None:
        if self.events_jsonl is None or not raised:
            return
        self.events_jsonl.parent.mkdir(parents=True, exist_ok=True)
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with self.events_jsonl.open("a", encoding="utf-8") as fh:
            for v in raised:
                record = {
                    "timestamp": ts,
                    "frame": self.frames,
                    "kind": v.kind,
                    "zone": v.zone,
                    "bbox": list(v.bbox),
                    "message": v.message,
                }
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    def process_frame(self, frame: Any = None) -> list[Violation]:
        start = time.perf_counter()
        detections = self.detector.detect(frame)
        violations = self.analyzer.analyze(detections)
        if self.immobility is not None:
            violations.extend(self.immobility.update(detections))
        raised = self.alarms.filter(violations)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        self.total_latency += elapsed_ms / 1000.0
        self.max_latency_ms = max(self.max_latency_ms, elapsed_ms)
        self.frames += 1
        self.alarm_count += len(raised)
        for v in raised:
            self.violations_by_kind[v.kind] = self.violations_by_kind.get(v.kind, 0) + 1
            if v.zone:
                self.violations_by_zone[v.zone] = self.violations_by_zone.get(v.zone, 0) + 1
            self.on_alarm(v)
        self._write_events(raised)
        return raised

    def summary(self) -> dict[str, object]:
        """Vardiya / oturum sonu İSG denetim özetini döndürür."""
        return {
            "frames": self.frames,
            "alarm_count": self.alarm_count,
            "avg_latency_ms": round(self.avg_latency_ms, 3),
            "max_latency_ms": round(self.max_latency_ms, 3),
            "violations_by_kind": dict(self.violations_by_kind),
            "violations_by_zone": dict(self.violations_by_zone),
        }

    @property
    def avg_latency_ms(self) -> float:
        return 1000 * self.total_latency / self.frames if self.frames else 0.0

    def run(self, frames: Iterable[Any], interval: float = 0.0) -> None:
        log.info("Kare akışı dinleniyor (Edge-AI modu)...")
        try:
            for frame in frames:
                self.process_frame(frame)
                if interval:
                    time.sleep(interval)
        except KeyboardInterrupt:
            log.info("Sistem kapatılıyor.")
        log.info(
            "Özet: %d kare, %d alarm, ortalama gecikme %.2f ms",
            self.frames,
            self.alarm_count,
            self.avg_latency_ms,
        )


DEMO_ZONES = [Zone("Pres Hattı", ((800, 400), (1280, 400), (1280, 720), (800, 720)))]


def main(argv: Sequence[str] | None = None) -> None:
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    parser = argparse.ArgumentParser(description="Edge-Sentinel iş güvenliği denetimi")
    parser.add_argument("--source", help="Kamera indeksi veya video yolu (verilmezse simülasyon)")
    parser.add_argument(
        "--model",
        default=os.environ.get("AI_MODEL_PATH"),
        help="KKD sınıflarını içeren YOLO ağırlık dosyası (veya AI_MODEL_PATH)",
    )
    parser.add_argument("--zones", help="Yasak bölge tanımları (JSON)")
    parser.add_argument("--frames", type=int, default=100, help="Simülasyonda işlenecek kare sayısı")
    parser.add_argument("--interval", type=float, default=0.05, help="Simülasyonda kareler arası bekleme (sn)")
    parser.add_argument("--cooldown", type=float, default=5.0, help="Aynı alarmın tekrar süresi (sn)")
    parser.add_argument("--events-jsonl", help="Yükseltilen alarmların yazılacağı JSONL dosya yolu")
    parser.add_argument("--report-json", help="Vardiya sonu özet raporunu JSON olarak kaydet")
    parser.add_argument("--no-fall-check", action="store_true", help="Düşme algılamayı devre dışı bırak")
    parser.add_argument(
        "--idle-frames",
        type=int,
        default=15,
        help="Hareketsizlik alarmı için ardışık kare eşiği (0: devre dışı)",
    )
    parser.add_argument(
        "--simulate-hazards",
        action="store_true",
        help="Simülasyonda düşme ve hareketsizlik senaryoları üret",
    )
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args(argv)
    if args.frames < 0:
        parser.error("--frames negatif olamaz")
    if args.interval < 0:
        parser.error("--interval negatif olamaz")
    if args.cooldown < 0:
        parser.error("--cooldown negatif olamaz")
    if args.idle_frames < 0:
        parser.error("--idle-frames negatif olamaz")

    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        format="[%(asctime)s] %(levelname)s %(message)s",
    )
    try:
        zones = load_zones(args.zones) if args.zones else DEMO_ZONES
    except (FileNotFoundError, OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"Hata: yasak bölge dosyası okunamadı: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    analyzer = SafetyAnalyzer(zones, detect_fall=not args.no_fall_check)
    alarms = AlarmManager(args.cooldown)
    immobility = ImmobilityTracker(max_idle_frames=args.idle_frames) if args.idle_frames > 0 else None

    if args.source is None:
        log.info("Simülasyon modu (kamera/model yok)")
        detector = SimulatedDetector(seed=args.seed, simulate_hazards=args.simulate_hazards)
        sentinel = EdgeSentinel(
            detector, analyzer, alarms, immobility=immobility, events_jsonl=args.events_jsonl
        )
        sentinel.run(range(args.frames), args.interval)
        if args.report_json:
            out = Path(args.report_json)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(sentinel.summary(), ensure_ascii=False, indent=2), encoding="utf-8")
        return
    if not args.model:
        parser.error("--source ile birlikte --model veya AI_MODEL_PATH gerekli")
    log.info("Model yükleniyor: %s", args.model)
    sentinel = EdgeSentinel(
        YoloDetector(args.model), analyzer, alarms, immobility=immobility, events_jsonl=args.events_jsonl
    )
    try:
        sentinel.run(camera_frames(args.source))
    except RuntimeError as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    if args.report_json:
        out = Path(args.report_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(sentinel.summary(), ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
