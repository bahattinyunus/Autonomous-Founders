"""Siber-Akıncı: yerel ağda çalışan log analizi ve tehdit tespit ajanı.

Tespit katmanı deterministik kurallardan oluşur ve yalnızca standart kütüphaneyi
kullanır. İsteğe bağlı olarak bulgular yerel bir LLM'e (Ollama) özetletilebilir.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import unquote_plus

SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}

SYSLOG_TS = re.compile(r"^(?P<ts>[A-Z][a-z]{2}\s+\d{1,2} \d{2}:\d{2}:\d{2})")
SSH_FAIL = re.compile(r"Failed password for (?:invalid user )?(?P<user>\S+) from (?P<ip>\S+)")
SSH_OK = re.compile(r"Accepted (?:password|publickey) for (?P<user>\S+) from (?P<ip>\S+)")
ACCESS = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] "(?P<method>[A-Z]+) (?P<path>\S+)[^"]*" (?P<status>\d{3})')

WEB_SIGNATURES = [
    ("sql_injection", "T1190", "SQL injection denemesi",
     re.compile(r"union\s+(all\s+)?select|\bor\s+1\s*=\s*1|sleep\(\d|information_schema|'\s*--")),
    ("path_traversal", "T1083", "Dizin gezinme (path traversal) denemesi",
     re.compile(r"\.\./|\.\.\|/etc/passwd|/proc/self")),
    ("xss", "T1059.007", "XSS denemesi", re.compile(r"<script|onerror\s*=|javascript:")),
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
        return datetime.strptime(f"{year} {m['ts']}", "%Y %b %d %H:%M:%S")
    except ValueError:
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
        if any(s is None for s in stamps):
            return len(stamps)
        ordered = sorted(stamps)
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

        for e in events:
            if e.kind == "auth_fail":
                failures[e.source_ip].append(e.timestamp)
            elif e.kind == "auth_ok":
                if len(failures[e.source_ip]) >= self.bruteforce_threshold:
                    compromised.setdefault(e.source_ip, e.user or "?")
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


def main(argv: Sequence[str] | None = None) -> int:
    default_log = Path(__file__).parent / "samples" / "sample_logs.txt"
    parser = argparse.ArgumentParser(description="Siber-Akıncı log analizi")
    parser.add_argument("logfile", nargs="?", default=str(default_log),
                        help="SSH auth ve/veya web erişim logu (varsayılan: örnek log)")
    parser.add_argument("--json", action="store_true", help="Bulguları JSON olarak yaz")
    parser.add_argument("--llm", action="store_true", help="Bulguları yerel Ollama modeline özetlet")
    parser.add_argument("--threshold", type=int, default=5, help="Brute-force eşiği (başarısız deneme)")
    parser.add_argument("--window", type=int, default=60, help="Brute-force penceresi (sn)")
    parser.add_argument("--fail-on", choices=list(SEVERITY_ORDER),
                        help="Bu seviye veya üzeri bulgu varsa 1 ile çık")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    events, line_count = read_events(args.logfile)
    findings = ThreatAnalyzer(args.threshold, args.window).analyze(events)
    print(f"{line_count} log satırı incelendi, {len(events)} olay ayrıştırıldı, "
          f"{len(findings)} gerçek tehdit raporlandı.", file=sys.stderr)
    if args.json:
        print(json.dumps([asdict(f) for f in findings], ensure_ascii=False, indent=2))
    elif not findings:
        print("Tehdit tespit edilmedi.")
    else:
        for f in findings:
            print(f"[{f.severity.upper():8}] {f.source_ip:15} {f.mitre:10} {f.summary}")
            print(f"{'':11}-> {f.recommendation}")
    if args.llm and findings:
        summary = OllamaClient().summarize(findings)
        print("\n--- LLM Değerlendirmesi ---\n" + summary if summary
              else "\nYerel LLM'e ulaşılamadı; yalnızca kural tabanlı bulgular gösterildi.", file=sys.stderr)
    if args.fail_on and any(SEVERITY_ORDER[f.severity] >= SEVERITY_ORDER[args.fail_on] for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
