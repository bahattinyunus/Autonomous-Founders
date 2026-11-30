"""Siber-Akıncı: yerel ağda çalışan log analizi ve tehdit tespit ajanı.

Tespit katmanı deterministik kurallardan oluşur ve yalnızca standart kütüphaneyi
kullanır. İsteğe bağlı olarak bulgular yerel bir LLM'e (Ollama) özetletilebilir.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import unquote_plus

_MONTH_MAP = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}

SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}
CEF_SEVERITY = {"low": 3, "medium": 5, "high": 8, "critical": 10}
FIREWALL_BACKENDS = ("iptables", "ufw", "nftables", "fail2ban")

SYSLOG_TS = re.compile(r"^(?P<ts>[A-Z][a-z]{2}\s+\d{1,2} \d{2}:\d{2}:\d{2})")
SSH_FAIL = re.compile(r"Failed password for (?:invalid user )?(?P<user>\S+) from (?P<ip>\S+)")
SSH_OK = re.compile(r"Accepted (?:password|publickey) for (?P<user>\S+) from (?P<ip>\S+)")
ACCESS = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] "(?P<method>[A-Z]+) (?P<path>\S+)[^"]*" (?P<status>\d{3})')

WEB_SIGNATURES = [
    ("sql_injection", "T1190", "SQL injection denemesi",
     re.compile(r"union\s+(all\s+)?select|\bor\s+1\s*=\s*1|sleep\(\d|information_schema|'\s*--")),
    ("path_traversal", "T1083", "Dizin gezinme (path traversal) denemesi",
     re.compile(r"\.\./|\.\.\\|/etc/passwd|/proc/self")),
    ("xss", "T1059.007", "XSS denemesi", re.compile(r"<script|onerror\s*=|javascript:")),
    ("command_injection", "T1059.004", "Komut enjeksiyonu (command injection) denemesi",
     re.compile(
         r"(?:;|\|\||&&|\|)\s*(?:/(?:usr/)?s?bin/)?(?:cat|ls|id|whoami|uname|bash|sh|curl|wget|nc)\b"
         r"|\$\([^)]+\)"
         r"|`\s*(?:/(?:usr/)?s?bin/)?(?:cat|ls|id|whoami|uname|bash|sh|curl|wget|nc)\b[^`]*`"
     )),
    ("ssrf", "T1190", "SSRF (iç ağ / metadata erişimi) denemesi",
     re.compile(
         r"\?[^#]*(?:169\.254\.169\.254|metadata\.google\.internal"
         r"|(?:https?|file|gopher)://(?:127\.0\.0\.1|localhost|0\.0\.0\.0|\[::1\]))"
     )),
]


@dataclass(frozen=True)
class Event:
    kind: str
    source_ip: str
    timestamp: datetime | None = None
    user: str | None = None
    path: str | None = None
    status: int | None = None


@dataclass(frozen=True)
class Finding:
    severity: str
    kind: str
    source_ip: str
    mitre: str
    summary: str
    recommendation: str
    evidence_count: int = 1


def _parse_syslog_ts(line: str, year: int) -> datetime | None:
    m = SYSLOG_TS.match(line)
    if not m:
        return None
    try:
        parts = m["ts"].split()
        month_num = _MONTH_MAP.get(parts[0])
        if month_num is None:
            return None
        day = int(parts[1])
        h, mi, s = (int(x) for x in parts[2].split(":"))
        try:
            return datetime(year, month_num, day, h, mi, s)
        except ValueError:
            if month_num == 2 and day == 29:
                return datetime(year, month_num, 28, h, mi, s)
            return None
    except (IndexError, ValueError):
        return None


def parse_line(line: str, year: int | None = None) -> Event | None:
    line = line.strip()
    if m := ACCESS.match(line):
        try:
            ts = datetime.strptime(m["ts"], "%d/%b/%Y:%H:%M:%S %z").replace(tzinfo=None)
        except ValueError:
            ts = None
        return Event("http", m["ip"], ts, path=m["path"], status=int(m["status"]))
    year = year or datetime.now().year
    if m := SSH_FAIL.search(line):
        return Event("auth_fail", m["ip"], _parse_syslog_ts(line, year), user=m["user"])
    if m := SSH_OK.search(line):
        return Event("auth_ok", m["ip"], _parse_syslog_ts(line, year), user=m["user"])
    return None


class ThreatAnalyzer:
    def __init__(self, bruteforce_threshold: int = 5, window_seconds: int = 60, scan_threshold: int = 10):
        self.bruteforce_threshold = bruteforce_threshold
        self.window = timedelta(seconds=window_seconds)
        self.scan_threshold = scan_threshold

    def _max_in_window(self, stamps: list[datetime | None]) -> int:
        valid = [s for s in stamps if s is not None]
        if not valid:
            return len(stamps)
        ordered = sorted(valid)
        best = start = 0
        for end, ts in enumerate(ordered):
            while ts - ordered[start] > self.window:
                start += 1
            best = max(best, end - start + 1)
        return best

    def analyze(self, events: Iterable[Event]) -> list[Finding]:
        failures: dict[str, list[datetime | None]] = defaultdict(list)
        compromised: dict[str, str] = {}
        not_found: dict[str, int] = defaultdict(int)
        web_hits: dict[tuple[str, str], int] = defaultdict(int)
        auth_ok_ts: dict[str, datetime | None] = {}

        for e in events:
            if e.kind == "auth_fail":
                failures[e.source_ip].append(e.timestamp)
            elif e.kind == "auth_ok":
                ip = e.source_ip
                pre_ok = [t for t in failures.get(ip, [])
                          if t is None or auth_ok_ts.get(ip) is None or t <= (e.timestamp or t)]
                if self._max_in_window(pre_ok) >= self.bruteforce_threshold:
                    compromised.setdefault(ip, e.user or "?")
                auth_ok_ts[ip] = e.timestamp
            elif e.kind == "http":
                if e.status == 404:
                    not_found[e.source_ip] += 1
                decoded = unquote_plus(e.path or "").lower()
                for kind, _, _, pattern in WEB_SIGNATURES:
                    if pattern.search(decoded):
                        web_hits[(e.source_ip, kind)] += 1

        findings = []
        for ip, stamps in failures.items():
            if ip in compromised:
                findings.append(Finding(
                    "critical", "bruteforce_success", ip, "T1110",
                    f"{len(stamps)} başarısız denemenin ardından '{compromised[ip]}' hesabına başarılı giriş",
                    "Hesabı kilitle, oturumları sonlandır, parolayı sıfırla ve IP'yi engelle.", len(stamps)))
            elif self._max_in_window(stamps) >= self.bruteforce_threshold:
                findings.append(Finding(
                    "high", "bruteforce", ip, "T1110",
                    f"{int(self.window.total_seconds())} sn içinde yoğun başarısız SSH girişi "
                    f"(toplam {len(stamps)})",
                    "IP'yi engelle (fail2ban/firewall) ve hedef hesaplarda MFA'yı zorunlu kıl.", len(stamps)))
        signatures = {kind: (mitre, title) for kind, mitre, title, _ in WEB_SIGNATURES}
        for (ip, kind), count in web_hits.items():
            mitre, title = signatures[kind]
            findings.append(Finding(
                "high", kind, ip, mitre, f"{title} ({count} istek)",
                "IP'yi WAF'ta engelle ve hedef uç noktanın girdi doğrulamasını denetle.", count))
        for ip, count in not_found.items():
            if count >= self.scan_threshold:
                findings.append(Finding(
                    "medium", "web_recon", ip, "T1595", f"Web keşif taraması: {count} adet 404 yanıtı",
                    "IP için hız sınırlama uygula ve erişim loglarını izlemeye al.", count))
        return sorted(findings, key=lambda f: (-SEVERITY_ORDER[f.severity], f.source_ip, f.kind))


class OllamaClient:
    """Yerel Ollama sunucusu üzerinden bulguları özetler; erişilemezse None döner."""

    def __init__(self, host: str | None = None, model: str | None = None, timeout: float = 60.0):
        self.host = (host or os.environ.get("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        self.model = model or os.environ.get("OLLAMA_MODEL", "llama3")
        self.timeout = timeout

    def summarize(self, findings: Sequence[Finding]) -> str | None:
        prompt = ("Sen bir SOC analistisin. Aşağıdaki bulguları önceliklendir ve kısa bir "
                  "müdahale planı yaz (Türkçe):\n" + json.dumps([asdict(f) for f in findings], ensure_ascii=False))
        body = json.dumps({"model": self.model, "prompt": prompt, "stream": False}).encode()
        req = urllib.request.Request(f"{self.host}/api/generate", data=body,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read()).get("response")
        except (urllib.error.URLError, OSError, ValueError):
            return None


def read_events(path: str | Path) -> tuple[list[Event], int]:
    """Dosyadaki ayrıştırılabilen olayları ve toplam satır sayısını döndürür."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    return [e for e in map(parse_line, lines) if e], len(lines)


def analyze_file(path: str | Path, analyzer: ThreatAnalyzer | None = None) -> list[Finding]:
    return (analyzer or ThreatAnalyzer()).analyze(read_events(path)[0])


def follow_lines(lines: Iterable[str], analyzer: ThreatAnalyzer | None = None) -> Iterator[Finding]:
    """Log satırlarını akış halinde inceler; ilk kez görülen veya kanıtı artan bulguları üretir."""
    active_analyzer = analyzer or ThreatAnalyzer()
    events: list[Event] = []
    seen_counts: dict[tuple[str, str], int] = {}
    for line in lines:
        event = parse_line(line)
        if event is None:
            continue
        events.append(event)
        for finding in active_analyzer.analyze(events):
            key = (finding.source_ip, finding.kind)
            if finding.evidence_count > seen_counts.get(key, 0):
                seen_counts[key] = finding.evidence_count
                yield finding


def generate_firewall_rules(
    findings: Sequence[Finding],
    backend: str = "iptables",
    min_severity: str = "high",
) -> list[str]:
    """Eşik ve üzeri önemdeki bulgular için tekilleştirilmiş güvenlik duvarı kuralları üretir."""
    if backend not in FIREWALL_BACKENDS:
        raise ValueError(f"Desteklenmeyen firewall backend: {backend}")
    if min_severity not in SEVERITY_ORDER:
        raise ValueError(f"Geçersiz önem derecesi: {min_severity}")

    threshold = SEVERITY_ORDER[min_severity]
    ips = list(dict.fromkeys(f.source_ip for f in findings if SEVERITY_ORDER[f.severity] >= threshold))

    rules: list[str] = []
    for ip in ips:
        try:
            ipaddress.ip_address(ip)
        except ValueError:
            continue
        if backend == "iptables":
            rules.append(f"iptables -A INPUT -s {ip} -j DROP")
        elif backend == "ufw":
            rules.append(f"ufw deny from {ip} to any")
        elif backend == "nftables":
            family = "ip6" if ":" in ip else "ip"
            rules.append(f"nft add rule inet filter input {family} saddr {ip} drop")
        elif backend == "fail2ban":
            rules.append(f"fail2ban-client set sshd banip {ip}")
    return rules


def _cef_header(value: str) -> str:
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _cef_ext(value: str) -> str:
    return value.replace("\\", "\\\\").replace("=", "\\=").replace("\r", " ").replace("\n", " ")


def format_cef(finding: Finding) -> str:
    """Bulguyu standart ArcSight CEF (Common Event Format) satırına dönüştürür."""
    sev = CEF_SEVERITY.get(finding.severity, 5)
    ext = (
        f"src={_cef_ext(finding.source_ip)} "
        f"cnt={finding.evidence_count} "
        f"cs1={_cef_ext(finding.mitre)} cs1Label=MITREAttackID "
        f"cs2={_cef_ext(finding.recommendation)} cs2Label=Recommendation"
    )
    return (
        f"CEF:0|AutonomousFounders|SiberAkinci|1.0|"
        f"{_cef_header(finding.kind)}|{_cef_header(finding.summary)}|{sev}|{ext}"
    )


def format_markdown_report(findings: Sequence[Finding], line_count: int, event_count: int) -> str:
    """SOC yönetimi için MITRE ATT&CK özetli Türkçe Markdown olay raporu üretir."""
    lines = [
        "# Siber-Akıncı SOC Olay Özeti",
        "",
        f"- **İncelenen Log Satırı:** {line_count}",
        f"- **Ayrıştırılan Olay:** {event_count}",
        f"- **Tespit Edilen Gerçek Tehdit:** {len(findings)}",
        "",
    ]
    if not findings:
        lines.append("Tehdit tespit edilmedi.")
        return "\n".join(lines)
    lines.extend(
        [
            "| Seviye | Kaynak IP | MITRE ATT&CK | Kanıt | Özet | Önerilen Müdahale |",
            "| :--- | :--- | :--- | ---: | :--- | :--- |",
        ]
    )
    for f in findings:
        lines.append(
            f"| **{f.severity.upper()}** | `{f.source_ip}` | `{f.mitre}` | "
            f"{f.evidence_count} | {f.summary} | {f.recommendation} |"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    default_log = Path(__file__).parent / "samples" / "sample_logs.txt"
    parser = argparse.ArgumentParser(description="Siber-Akıncı log analizi")
    parser.add_argument("logfile", nargs="?", default=str(default_log),
                        help="SSH auth ve/veya web erişim logu (varsayılan: örnek log)")
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument("--json", action="store_true", help="Bulguları JSON olarak yaz")
    output_group.add_argument("--cef", action="store_true", help="Bulguları ArcSight CEF formatında yaz")
    output_group.add_argument("--report-md", action="store_true", help="SOC özetini Markdown raporu olarak yaz")
    parser.add_argument("--firewall", choices=list(FIREWALL_BACKENDS),
                        help="Belirtilen güvenlik duvarı için engelleme kuralları üret")
    parser.add_argument("--llm", action="store_true", help="Bulguları yerel Ollama modeline özetlet")
    parser.add_argument("--threshold", type=int, default=5, help="Brute-force eşiği (başarısız deneme)")
    parser.add_argument("--window", type=int, default=60, help="Brute-force penceresi (sn)")
    parser.add_argument("--fail-on", choices=list(SEVERITY_ORDER),
                        help="Bu seviye veya üzeri bulgu varsa 1 ile çık")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")
    if args.threshold < 1:
        print("Hata: --threshold en az 1 olmalı.", file=sys.stderr)
        return 2
    if args.window < 0:
        print("Hata: --window negatif olamaz.", file=sys.stderr)
        return 2
    try:
        events, line_count = read_events(args.logfile)
    except (FileNotFoundError, OSError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 2

    events, line_count = read_events(args.logfile)
    findings = ThreatAnalyzer(args.threshold, args.window).analyze(events)
    print(f"{line_count} log satırı incelendi, {len(events)} olay ayrıştırıldı, "
          f"{len(findings)} gerçek tehdit raporlandı.", file=sys.stderr)
    if args.json:
        print(json.dumps([asdict(f) for f in findings], ensure_ascii=False, indent=2))
    elif args.cef:
        for f in findings:
            print(format_cef(f))
    elif args.report_md:
        print(format_markdown_report(findings, line_count, len(events)))
    elif not args.firewall:
        if not findings:
            print("Tehdit tespit edilmedi.")
        else:
            for f in findings:
                print(f"[{f.severity.upper():8}] {f.source_ip:15} {f.mitre:10} {f.summary}")
                print(f"{'':11}-> {f.recommendation}")
    if args.firewall:
        for rule in generate_firewall_rules(findings, backend=args.firewall):
            print(rule)
    if args.llm and findings:
        summary = OllamaClient().summarize(findings)
        if summary:
            print("\n--- LLM Değerlendirmesi ---\n" + summary)
        else:
            print("\nYerel LLM'e ulaşılamadı; yalnızca kural tabanlı bulgular gösterildi.", file=sys.stderr)
    if args.fail_on and any(SEVERITY_ORDER[f.severity] >= SEVERITY_ORDER[args.fail_on] for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
