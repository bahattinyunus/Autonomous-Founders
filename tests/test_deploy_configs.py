from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

try:
    import yaml  # type: ignore[import-not-found]
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
DEPLOY_DIR = ROOT / "deploy"

DOCKERFILES = (
    "Dockerfile.edge-sentinel",
    "Dockerfile.siber-akinci",
    "Dockerfile.q-optimize",
)
EXPECTED_SERVICES = ("edge-sentinel", "siber-akinci", "q-optimize")


def _join_dockerfile_lines(text: str) -> list[str]:
    logical_lines: list[str] = []
    buffer = ""
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.endswith("\\"):
            buffer += stripped[:-1].rstrip() + " "
        else:
            logical_lines.append((buffer + stripped).strip())
            buffer = ""
    if buffer:
        logical_lines.append(buffer.strip())
    return logical_lines


def _extract_copy_sources(dockerfile_text: str) -> list[str]:
    sources: list[str] = []
    for line in _join_dockerfile_lines(dockerfile_text):
        if not line.upper().startswith("COPY "):
            continue
        rest = line[5:].strip()
        while rest.startswith("--"):
            flag_and_tail = rest.split(None, 1)
            if len(flag_and_tail) < 2:
                rest = ""
                break
            flag, rest = flag_and_tail[0], flag_and_tail[1].strip()
            if flag.startswith("--from="):
                rest = ""
                break
        if not rest:
            continue
        parts = json.loads(rest) if rest.startswith("[") else rest.split()
        if len(parts) >= 2:
            sources.extend(parts[:-1])
    return sources


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    low = val.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if val.isdigit():
        return int(val)
    return val


def _fallback_yaml_load(text: str) -> dict[str, Any]:
    cleaned: list[tuple[int, str]] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            continue
        cleaned.append((len(line) - len(stripped), stripped))

    def parse_block(index: int, base_indent: int) -> tuple[Any, int]:
        if index < len(cleaned) and cleaned[index][1].startswith("- "):
            items: list[Any] = []
            while index < len(cleaned):
                indent, content = cleaned[index]
                if indent < base_indent or not content.startswith("- "):
                    break
                items.append(_parse_scalar(content[2:]))
                index += 1
            return items, index

        mapping: dict[str, Any] = {}
        while index < len(cleaned):
            indent, content = cleaned[index]
            if indent < base_indent or content.startswith("- "):
                break
            key, _, rest = content.partition(":")
            key = key.strip()
            rest = rest.strip()
            index += 1
            if rest:
                mapping[key] = _parse_scalar(rest)
            elif index < len(cleaned) and cleaned[index][0] > indent:
                mapping[key], index = parse_block(index, cleaned[index][0])
            else:
                mapping[key] = None
        return mapping, index

    parsed, _ = parse_block(0, 0)
    return parsed


def _load_compose() -> dict[str, Any]:
    compose_text = (DEPLOY_DIR / "docker-compose.airgap.yml").read_text(encoding="utf-8")
    if yaml is not None:
        data = yaml.safe_load(compose_text)
        assert isinstance(data, dict)
        return data
    return _fallback_yaml_load(compose_text)


def test_required_deploy_files_exist() -> None:
    expected_paths = [
        *(DEPLOY_DIR / name for name in DOCKERFILES),
        DEPLOY_DIR / "docker-compose.airgap.yml",
        DEPLOY_DIR / "systemd" / "autonomous-founder@.service",
        DEPLOY_DIR / "README.md",
    ]
    for path in expected_paths:
        assert path.is_file(), f"Eksik dagitim dosyasi: {path}"


@pytest.mark.parametrize("dockerfile_name", DOCKERFILES)
def test_dockerfile_hardening_and_copied_files(dockerfile_name: str) -> None:
    content = (DEPLOY_DIR / dockerfile_name).read_text(encoding="utf-8")
    lines = _join_dockerfile_lines(content)

    from_lines = [line for line in lines if line.upper().startswith("FROM ")]
    assert from_lines and "python:3.12-slim" in from_lines[0]

    assert "PYTHONDONTWRITEBYTECODE=1" in content
    assert "PYTHONUNBUFFERED=1" in content

    user_lines = [line.split(None, 1)[1].strip() for line in lines if line.upper().startswith("USER ")]
    assert user_lines, f"{dockerfile_name} icinde USER tanimi yok"
    active_user = user_lines[-1].split(":")[0]
    assert active_user not in {"root", "0"}, f"{dockerfile_name} root kullanicisi ile calisiyor"
    assert active_user == "founder"

    copied_sources = _extract_copy_sources(content)
    assert copied_sources, f"{dockerfile_name} hicbir proje dosyasi kopyalamiyor"
    for src in copied_sources:
        repo_file = ROOT / src
        assert repo_file.exists(), f"{dockerfile_name} icinde kopyalanan dosya repoda yok: {src}"

    has_entrypoint = any(line.upper().startswith(("ENTRYPOINT ", "CMD ")) for line in lines)
    assert has_entrypoint, f"{dockerfile_name} calistirma komutu icermiyor"


def test_fallback_yaml_parser_matches_compose_structure() -> None:
    compose_text = (DEPLOY_DIR / "docker-compose.airgap.yml").read_text(encoding="utf-8")
    fallback_data = _fallback_yaml_load(compose_text)
    assert set(fallback_data["services"]) == set(EXPECTED_SERVICES)
    assert fallback_data["networks"]["airgap_net"]["internal"] is True


def test_airgap_compose_network_and_service_security() -> None:
    compose = _load_compose()

    networks = compose.get("networks", {})
    assert "airgap_net" in networks
    assert networks["airgap_net"].get("internal") is True

    services = compose.get("services", {})
    assert set(services) == set(EXPECTED_SERVICES)

    for name in EXPECTED_SERVICES:
        svc = services[name]
        assert "ports" not in svc, f"{name} disariya port acmamali"
        assert svc.get("read_only") is True, f"{name} read_only: true olmali"

        tmpfs = svc.get("tmpfs", [])
        assert "/tmp" in tmpfs, f"{name} tmpfs icinde /tmp bulundurmali"

        sec_opts = svc.get("security_opt", [])
        assert "no-new-privileges:true" in sec_opts, f"{name} no-new-privileges:true icermeli"

        svc_networks = svc.get("networks", [])
        assert "airgap_net" in svc_networks, f"{name} airgap_net agina bagli olmali"

        limits = svc.get("deploy", {}).get("resources", {}).get("limits", {})
        assert limits.get("cpus"), f"{name} CPU siniri tanimlamali"
        assert limits.get("memory"), f"{name} bellek siniri tanimlamali"

        volumes = svc.get("volumes", [])
        assert volumes, f"{name} en az bir salt-okunur volume baglamali"
        for vol in volumes:
            parts = str(vol).split(":")
            assert len(parts) == 3 and parts[2] == "ro", f"{name} volume salt-okunur (:ro) olmali: {vol}"
            host_path = (DEPLOY_DIR / parts[0]).resolve()
            assert host_path.exists(), f"{name} volume kaynak yolu mevcut degil: {parts[0]}"


def test_systemd_template_unit_hardening() -> None:
    unit_text = (DEPLOY_DIR / "systemd" / "autonomous-founder@.service").read_text(encoding="utf-8")

    for section in ("[Unit]", "[Service]", "[Install]"):
        assert section in unit_text

    has_non_root_user = bool(
        re.search(r"^(User=founder|DynamicUser=yes)\s*$", unit_text, flags=re.MULTILINE)
    )
    assert has_non_root_user, "systemd birimi User=founder veya DynamicUser=yes icermeli"
    assert re.search(r"^NoNewPrivileges=yes\s*$", unit_text, flags=re.MULTILINE)
    assert re.search(r"^ProtectSystem=strict\s*$", unit_text, flags=re.MULTILINE)
    assert re.search(r"^Restart=(always|on-failure)\s*$", unit_text, flags=re.MULTILINE)
    assert re.search(r"^MemoryMax=\S+\s*$", unit_text, flags=re.MULTILINE)
    assert re.search(r"^CPUQuota=\S+\s*$", unit_text, flags=re.MULTILINE)


def test_deploy_readme_covers_airgap_workflow() -> None:
    readme = (DEPLOY_DIR / "README.md").read_text(encoding="utf-8")
    required_snippets = (
        "docker build",
        "docker save",
        ".tar",
        "docker load",
        "docker compose -f deploy/docker-compose.airgap.yml up",
        "Jetson",
        "NVIDIA",
        "systemd",
        "autonomous-founder@",
    )
    for snippet in required_snippets:
        assert snippet in readme, f"deploy/README.md icinde beklenen bolum eksik: {snippet}"
