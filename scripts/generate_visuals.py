"""README görsellerini Gemini görsel modeliyle (Nano Banana) üretir.

Kullanım:
    set GEMINI_API_KEY=...            (PowerShell: $env:GEMINI_API_KEY="...")
    python scripts/generate_visuals.py              # hepsi
    python scripts/generate_visuals.py banner       # yalnızca biri

Görseller assets/<ad>.png olarak kaydedilir. Yalnızca standart kütüphaneyi kullanır.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
ASSETS = Path(__file__).resolve().parent.parent / "assets"

STYLE = (
    "Cinematic, photorealistic, moody industrial lighting, deep navy and violet tones with cyan and magenta "
    "accents, shallow depth of field, high detail. No text, no letters, no logos, no watermark."
)

PROMPTS = {
    "banner": (
        "Ultra-wide 3:1 hero banner. A lone engineer seen from behind stands in a dark factory hall at night, "
        "holding a rugged laptop. Around them, small edge-computing boards with glowing status LEDs are mounted "
        "on machines, connected by faint cyan light traces that flow across the floor like a circuit board. "
        "Leave calm, darker negative space in the center for a title overlay. "
    ),
    "edge-sentinel": (
        "Wide 16:9 scene. A factory floor with workers wearing yellow hard hats and hi-vis vests; a compact "
        "NVIDIA Jetson-style edge device with a small camera is mounted on a steel column, its LED glowing amber. "
        "Subtle translucent bounding boxes float around the workers' helmets, and a red-tinted hazard zone is "
        "marked on the floor near a hydraulic press. "
    ),
    "siber-akinci": (
        "Wide 16:9 scene. A dim, air-gapped server room; a single local GPU server rack glows emerald green. "
        "In front of it, an abstract holographic shield made of flowing log lines filters a storm of red "
        "particles, letting only a few bright points through. A security analyst's silhouette watches calmly. "
    ),
    "q-optimize": (
        "Wide 16:9 scene. A data center aisle at night where some server racks are softly lit violet and others "
        "are dimmed into sleep mode, forming a wave pattern down the aisle. An abstract glowing energy curve "
        "hovers above the racks, rising and falling like a 24-hour load profile. "
    ),
}


def generate(name: str, api_key: str) -> Path:
    body = {
        "contents": [{"parts": [{"text": PROMPTS[name] + STYLE}]}],
        "generationConfig": {"responseModalities": ["IMAGE"]},
    }
    req = urllib.request.Request(
        ENDPOINT.format(model=MODEL),
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read())
    for part in data.get("candidates", [{}])[0].get("content", {}).get("parts", []):
        inline = part.get("inlineData") or part.get("inline_data")
        if inline:
            mime = inline.get("mimeType") or inline.get("mime_type", "image/png")
            out = ASSETS / f"{name}.{'jpg' if 'jpeg' in mime else 'png'}"
            out.write_bytes(base64.b64decode(inline["data"]))
            return out
    raise RuntimeError(f"{name}: yanıtta görsel yok: {json.dumps(data)[:300]}")


def _load_dotenv() -> None:
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


def main(argv: list[str] | None = None) -> int:
    _load_dotenv()
    parser = argparse.ArgumentParser(description="README görsellerini Gemini ile üret")
    parser.add_argument("names", nargs="*", metavar="ad", help=f"Üretilecek görseller: {', '.join(PROMPTS)}")
    args = parser.parse_args(argv)
    if unknown := set(args.names) - set(PROMPTS):
        parser.error(f"bilinmeyen görsel: {', '.join(sorted(unknown))}")
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY tanımlı değil (https://aistudio.google.com/apikey).", file=sys.stderr)
        return 2
    ASSETS.mkdir(exist_ok=True)
    for name in args.names or PROMPTS:
        try:
            print(f"{name}: {generate(name, api_key)}")
        except urllib.error.HTTPError as e:
            print(f"{name}: HTTP {e.code} {e.read().decode(errors='replace')[:300]}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
