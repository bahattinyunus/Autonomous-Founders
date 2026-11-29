"""Edge-Sentinel: uç cihazda çalışan iş güvenliği (KKD ve yasak bölge) denetimi.

Varsayılan mod simülasyondur ve yalnızca standart kütüphaneyi kullanır.
Gerçek kamera + YOLO modu için `opencv-python` ve `ultralytics` gerekir.
"""
from __future__ import annotations

import argparse
import json
import logging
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

    @property
    def center(self) -> Point:
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)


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

    @property
    def key(self) -> tuple[str, str | None]:
        return (self.kind, self.zone)


def load_zones(path: str | Path) -> list[Zone]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Zone(z["name"], tuple((float(x), float(y)) for x, y in z["polygon"])) for z in data]


class SafetyAnalyzer:
    """Tespitlerden KKD eksikliği ve yasak bölge ihlallerini çıkarır."""

    def __init__(self, zones: Sequence[Zone] = (), min_confidence: float = 0.4,
                 require_helmet: bool = True, require_vest: bool = True):
        self.zones = list(zones)
        self.min_confidence = min_confidence
        self.require_helmet = require_helmet
        self.require_vest = require_vest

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

        violations = []
        for p in persons:
            if self.require_helmet and not any(self._in_band(p.bbox, c, -0.1, 0.3) for c in helmets):
                violations.append(Violation("no_helmet", "Baret ihlali tespit edildi", p.bbox))
            if self.require_vest and not any(self._in_band(p.bbox, c, 0.2, 0.8) for c in vests):
                violations.append(Violation("no_vest", "Yelek ihlali tespit edildi", p.bbox))
            foot = ((p.bbox[0] + p.bbox[2]) / 2, p.bbox[3])
            for zone in self.zones:
                if zone.contains(foot):
                    violations.append(
                        Violation("forbidden_zone", f"Yasak bölge ihlali: {zone.name}", p.bbox, zone.name))
        return violations


class AlarmManager:
    """Aynı ihlal türü için alarmı cooldown süresi boyunca tekrar etmez."""

    def __init__(self, cooldown: float = 5.0, clock: Callable[[], float] = time.monotonic):
        self.cooldown = cooldown
        self.clock = clock
        self._last: dict[tuple[str, str | None], float] = {}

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

    def __init__(self, width: int = 1280, height: int = 720, workers: int = 3,
                 compliance: float = 0.8, seed: int | None = None):
        self.width, self.height = width, height
        self.rng = random.Random(seed)
        self.workers = [
            {
                "x": self.rng.uniform(100, width - 100),
                "y": self.rng.uniform(300, height - 20),
                "helmet": self.rng.random() < compliance,
                "vest": self.rng.random() < compliance,
            }
            for _ in range(workers)
        ]

    def detect(self, frame: Any = None) -> list[Detection]:
        dets = []
        for w in self.workers:
            w["x"] = min(self.width - 40, max(40, w["x"] + self.rng.uniform(-40, 40)))
            w["y"] = min(self.height - 1, max(220, w["y"] + self.rng.uniform(-20, 20)))
            x1, x2, y2 = w["x"] - 40, w["x"] + 40, w["y"]
            y1 = y2 - 200
            dets.append(Detection("person", self.rng.uniform(0.7, 0.99), (x1, y1, x2, y2)))
            if w["helmet"]:
                dets.append(Detection("helmet", self.rng.uniform(0.6, 0.95), (x1 + 15, y1, x2 - 15, y1 + 35)))
            if w["vest"]:
                dets.append(Detection("vest", self.rng.uniform(0.6, 0.95), (x1 + 5, y1 + 50, x2 - 5, y1 + 130)))
        return dets


class YoloDetector:
    """Ultralytics YOLO sarmalayıcısı. `person`, `helmet`, `vest` sınıflarını bilen bir KKD modeli bekler."""

    def __init__(self, model_path: str):
        from ultralytics import YOLO

        self.model = YOLO(model_path)

    def detect(self, frame: Any) -> list[Detection]:
        result = self.model(frame, verbose=False)[0]
        return [
            Detection(normalize_label(result.names[int(box.cls)]), float(box.conf),
                      tuple(float(v) for v in box.xyxy[0]))
            for box in result.boxes
        ]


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
    def __init__(self, detector: Detector, analyzer: SafetyAnalyzer, alarms: AlarmManager | None = None,
                 on_alarm: Callable[[Violation], None] = log_alarm):
        self.detector = detector
        self.analyzer = analyzer
        self.alarms = alarms or AlarmManager()
        self.on_alarm = on_alarm
        self.frames = 0
        self.alarm_count = 0
        self.total_latency = 0.0

    def process_frame(self, frame: Any = None) -> list[Violation]:
        start = time.perf_counter()
        raised = self.alarms.filter(self.analyzer.analyze(self.detector.detect(frame)))
        self.total_latency += time.perf_counter() - start
        self.frames += 1
        self.alarm_count += len(raised)
        for v in raised:
            self.on_alarm(v)
        return raised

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
        log.info("Özet: %d kare, %d alarm, ortalama gecikme %.2f ms",
                 self.frames, self.alarm_count, self.avg_latency_ms)


DEMO_ZONES = [Zone("Pres Hattı", ((800, 400), (1280, 400), (1280, 720), (800, 720)))]


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Edge-Sentinel iş güvenliği denetimi")
    parser.add_argument("--source", help="Kamera indeksi veya video yolu (verilmezse simülasyon)")
    parser.add_argument("--model", default=os.environ.get("AI_MODEL_PATH"),
                        help="KKD sınıflarını içeren YOLO ağırlık dosyası (veya AI_MODEL_PATH)")
    parser.add_argument("--zones", help="Yasak bölge tanımları (JSON)")
    parser.add_argument("--frames", type=int, default=100, help="Simülasyonda işlenecek kare sayısı")
    parser.add_argument("--interval", type=float, default=0.05, help="Simülasyonda kareler arası bekleme (sn)")
    parser.add_argument("--cooldown", type=float, default=5.0, help="Aynı alarmın tekrar süresi (sn)")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args(argv)

    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO").upper(),
                        format="[%(asctime)s] %(levelname)s %(message)s")
    zones = load_zones(args.zones) if args.zones else DEMO_ZONES
    analyzer = SafetyAnalyzer(zones)
    alarms = AlarmManager(args.cooldown)

    if args.source is None:
        log.info("Simülasyon modu (kamera/model yok)")
        EdgeSentinel(SimulatedDetector(seed=args.seed), analyzer, alarms).run(range(args.frames), args.interval)
        return
    if not args.model:
        parser.error("--source ile birlikte --model veya AI_MODEL_PATH gerekli")
    log.info("Model yükleniyor: %s", args.model)
    EdgeSentinel(YoloDetector(args.model), analyzer, alarms).run(camera_frames(args.source))


if __name__ == "__main__":
    main()
