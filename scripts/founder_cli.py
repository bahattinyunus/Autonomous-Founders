"""Autonomous-Founders birleşik komut satırı arayüzü (CLI).

Alt komutlar:
- doctor: Çalışma ortamını, temel dizinleri/verileri ve opsiyonel saha paketlerini denetler.
- scan: B2B fırsat tarayıcısını çalıştırır.
- roi: Saha PoC yatırım geri dönüşü (ROI) ve yönetici raporunu üretir.
- sizer: İş yüküne göre uç donanım kapasitesi ve Bulut-Uç 36 ay TCO hesabı yapar.
- sentinel: Edge-Sentinel modülünü çalıştırır.
- akinci: Siber-Akıncı modülünü çalıştırır.
- qopt: Q-Optimize modülünü çalıştırır.
"""
from __future__ import annotations

import argparse
import importlib.util
import inspect
import json
import socket
import sys
from collections.abc import Sequence
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

SUBCOMMAND_TARGETS: dict[str, tuple[str, Path, str]] = {
    "scan": (
        "founder_opportunity_scanner",
        REPO_ROOT / "scripts" / "opportunity_scanner.py",
        "B2B fırsat tarayıcıyı çalıştır",
    ),
    "roi": (
        "founder_poc_roi_calculator",
        REPO_ROOT / "scripts" / "poc_roi_calculator.py",
        "PoC öncesi/sonrası ROI ve geri ödeme süresi raporunu üret",
    ),
    "sizer": (
        "founder_edge_hardware_sizer",
        REPO_ROOT / "scripts" / "edge_hardware_sizer.py",
        "Kamera ve yerel LLM iş yükü için uç donanım ve TCO planla",
    ),
    "price": (
        "founder_b2b_pricing_modeler",
        REPO_ROOT / "scripts" / "b2b_pricing_modeler.py",
        "Hibrit, HaaS ve tasarruf paylaşımı B2B teklif paketleri üret",
    ),
    "audit": (
        "founder_poc_readiness_audit",
        REPO_ROOT / "scripts" / "poc_readiness_audit.py",
        "Saha PoC öncesi 7 kapılı hazırlık ve risk denetimi yap",
    ),
    "sentinel": (
        "founder_edge_sentinel",
        REPO_ROOT / "projects" / "edge-sentinel" / "main.py",
        "Edge-Sentinel iş güvenliği denetim aracını çalıştır",
    ),
    "akinci": (
        "founder_siber_akinci",
        REPO_ROOT / "projects" / "siber-akinci" / "agent.py",
        "Siber-Akıncı güvenlik ajanını çalıştır",
    ),
    "qopt": (
        "founder_q_optimize",
        REPO_ROOT / "projects" / "q-optimize" / "optimizer.py",
        "Q-Optimize çizelgeleme eniyileyicisini çalıştır",
    ),
}

REQUIRED_PATHS: tuple[tuple[str, Path], ...] = (
    ("dir:scripts", REPO_ROOT / "scripts"),
    ("dir:projects", REPO_ROOT / "projects"),
    ("dir:guides", REPO_ROOT / "guides"),
    ("dir:deploy", REPO_ROOT / "deploy"),
    ("data:opportunities.json", REPO_ROOT / "scripts" / "opportunities.json"),
    ("data:poc_scenarios.json", REPO_ROOT / "scripts" / "poc_scenarios.json"),
    ("data:hardware_catalog.json", REPO_ROOT / "scripts" / "hardware_catalog.json"),
    ("tool:b2b_pricing_modeler.py", REPO_ROOT / "scripts" / "b2b_pricing_modeler.py"),
    ("tool:poc_readiness_audit.py", REPO_ROOT / "scripts" / "poc_readiness_audit.py"),
    ("entry:edge-sentinel", REPO_ROOT / "projects" / "edge-sentinel" / "main.py"),
    ("entry:siber-akinci", REPO_ROOT / "projects" / "siber-akinci" / "agent.py"),
    ("entry:q-optimize", REPO_ROOT / "projects" / "q-optimize" / "optimizer.py"),
)

OPTIONAL_PACKAGES: tuple[tuple[str, str], ...] = (
    ("cv2", "OpenCV görüntü işleme (Edge-Sentinel kamera/video akışı)"),
    ("ultralytics", "YOLOv8 nesne tespiti (Edge-Sentinel saha modeli)"),
    ("yaml", "PyYAML yapılandırma okuyucu"),
)


def _check_port(host: str, port: int, timeout: float = 0.2) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def collect_doctor_report(
    ollama_host: str = "127.0.0.1",
    ollama_port: int = 11434,
) -> dict[str, object]:
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_ok = sys.version_info >= (3, 10)
    checks: list[dict[str, object]] = [
        {
            "name": "python",
            "category": "runtime",
            "required": True,
            "available": py_ok,
            "status": "ok" if py_ok else "warn",
            "detail": f"Python {py_ver} (>=3.10 gerekli)",
        }
    ]

    for label, path in REQUIRED_PATHS:
        exists = path.exists()
        rel = path.relative_to(REPO_ROOT).as_posix()
        checks.append(
            {
                "name": label,
                "category": "path",
                "required": True,
                "available": exists,
                "status": "ok" if exists else "missing",
                "detail": rel,
            }
        )

    for pkg, desc in OPTIONAL_PACKAGES:
        installed = importlib.util.find_spec(pkg) is not None
        checks.append(
            {
                "name": pkg,
                "category": "optional",
                "required": False,
                "available": installed,
                "status": "ok" if installed else "info",
                "detail": f"{desc} ({'kurulu' if installed else 'kurulu değil - opsiyonel'})",
            }
        )

    ollama_up = _check_port(ollama_host, ollama_port)
    checks.append(
        {
            "name": "ollama",
            "category": "optional",
            "required": False,
            "available": ollama_up,
            "status": "ok" if ollama_up else "info",
            "detail": (
                f"Yerel Ollama {ollama_host}:{ollama_port} "
                f"({'erişilebilir' if ollama_up else 'kapalı - opsiyonel'})"
            ),
        }
    )

    required_ok = all(bool(c["available"]) for c in checks if c["required"])
    optional_checks = [c for c in checks if not c["required"]]
    optional_available = sum(1 for c in optional_checks if c["available"])

    return {
        "python": {"version": py_ver, "supported": py_ok},
        "checks": checks,
        "summary": {
            "required_ok": required_ok,
            "optional_available": optional_available,
            "optional_total": len(optional_checks),
        },
    }


def _run_doctor(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(prog="founder_cli.py doctor", description="Sistem ve saha hazırlık kontrolü")
    parser.add_argument("--json", action="store_true", help="Raporu JSON olarak yaz")
    parser.add_argument("--ollama-host", default="127.0.0.1", help="Ollama sunucu adresi")
    parser.add_argument("--ollama-port", type=int, default=11434, help="Ollama sunucu portu")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        if exc.code is None:
            return 0
        return exc.code if isinstance(exc.code, int) else 1

    report = collect_doctor_report(args.ollama_host, args.ollama_port)
    summary = report["summary"]
    assert isinstance(summary, dict)
    exit_code = 0 if summary["required_ok"] else 1
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return exit_code

    checks = report["checks"]
    assert isinstance(checks, list)
    print(f"{'Kategori':10}  {'Kontrol':24}  {'Durum':7}  Detay")
    print(f"{'-' * 10}  {'-' * 24}  {'-' * 7}  {'-' * 44}")
    for item in checks:
        assert isinstance(item, dict)
        status_label = {"ok": "OK", "info": "BILGI", "missing": "EKSIK", "warn": "UYARI"}.get(
            str(item["status"]), str(item["status"])
        )
        print(f"{str(item['category']):10}  {str(item['name']):24}  {status_label:7}  {item['detail']}")
    return exit_code


def _run_target(module_name: str, script_path: Path, forwarded_args: Sequence[str]) -> int:
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Modül yüklenemedi: {script_path}")
    module = importlib.util.module_from_spec(spec)

    parent_dir = str(script_path.parent)
    added_sys_path = False
    old_argv = sys.argv[:]
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
        added_sys_path = True

    try:
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        target_main = getattr(module, "main", None)
        if not callable(target_main):
            raise RuntimeError(f"'main' fonksiyonu bulunamadı: {script_path}")

        sys.argv = [str(script_path), *forwarded_args]
        sig = inspect.signature(target_main)
        try:
            result = target_main(list(forwarded_args)) if len(sig.parameters) > 0 else target_main()
        except SystemExit as exc:
            if exc.code is None:
                return 0
            return exc.code if isinstance(exc.code, int) else 1
        return result if isinstance(result, int) else 0
    finally:
        sys.argv = old_argv
        if added_sys_path and parent_dir in sys.path:
            sys.path.remove(parent_dir)


def _build_top_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="founder_cli.py",
        description="Autonomous-Founders birleşik otonom kurucu komut satırı",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("doctor", help="Python, dizin/veri ve opsiyonel saha paketlerini kontrol et")
    for cmd, (_, _, help_text) in SUBCOMMAND_TARGETS.items():
        subparsers.add_parser(cmd, help=help_text)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    raw_args = list(sys.argv[1:] if argv is None else argv)
    if not raw_args or raw_args[0] in ("-h", "--help"):
        parser = _build_top_parser()
        try:
            parser.parse_args(raw_args)
        except SystemExit as exc:
            if exc.code is None:
                return 0
            return exc.code if isinstance(exc.code, int) else 1
        return 0

    cmd, rest = raw_args[0], raw_args[1:]
    if cmd == "doctor":
        return _run_doctor(rest)
    if cmd in SUBCOMMAND_TARGETS:
        module_name, script_path, _ = SUBCOMMAND_TARGETS[cmd]
        return _run_target(module_name, script_path, rest)

    parser = _build_top_parser()
    try:
        parser.parse_args(raw_args)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
