from pathlib import Path

SAMPLE = Path(__file__).resolve().parent.parent / "projects/siber-akinci/samples/sample_logs.txt"


def fail(ip, second, user="root"):
    ts = f"13:{second // 60:02d}:{second % 60:02d}"
    return f"Nov 29 {ts} srv sshd[1]: Failed password for {user} from {ip} port 22 ssh2"


def analyze(akinci, lines, **kwargs):
    events = [e for e in map(akinci.parse_line, lines) if e]
    return akinci.ThreatAnalyzer(**kwargs).analyze(events)


def test_parse_ssh_lines(akinci):
    e = akinci.parse_line("Nov 29 13:55:01 srv sshd[1]: Failed password for invalid user admin from 1.2.3.4 port 22",
                          year=2026)
    assert (e.kind, e.source_ip, e.user) == ("auth_fail", "1.2.3.4", "admin")
    assert (e.timestamp.year, e.timestamp.hour, e.timestamp.second) == (2026, 13, 1)
    ok = akinci.parse_line("Nov 29 13:55:09 srv sshd[1]: Accepted publickey for deploy from 10.0.0.2 port 22 ssh2")
    assert (ok.kind, ok.user) == ("auth_ok", "deploy")


def test_parse_access_line(akinci):
    e = akinci.parse_line('5.6.7.8 - - [29/Nov/2026:14:15:01 +0300] "GET /a?b=1 HTTP/1.1" 404 10')
    assert (e.kind, e.source_ip, e.path, e.status) == ("http", "5.6.7.8", "/a?b=1", 404)
    assert e.timestamp.minute == 15


def test_unrelated_lines_are_skipped(akinci):
    assert akinci.parse_line("Nov 29 13:55:01 srv cron[1]: job started") is None
    assert akinci.parse_line("") is None


def test_bruteforce_detected_within_window(akinci):
    (finding,) = analyze(akinci, [fail("1.1.1.1", s) for s in range(0, 50, 10)])
    assert (finding.kind, finding.severity, finding.evidence_count) == ("bruteforce", "high", 5)


def test_slow_failures_are_not_bruteforce(akinci):
    assert analyze(akinci, [fail("1.1.1.1", s) for s in range(0, 1500, 300)]) == []


def test_few_failures_then_success_is_benign(akinci):
    lines = [fail("10.0.0.5", 0, "yunus"),
             "Nov 29 13:00:09 srv sshd[1]: Accepted password for yunus from 10.0.0.5 port 22 ssh2"]
    assert analyze(akinci, lines) == []


def test_success_after_bruteforce_is_critical(akinci):
    lines = [fail("1.1.1.1", s) for s in range(6)]
    lines.append("Nov 29 13:00:30 srv sshd[1]: Accepted password for root from 1.1.1.1 port 22 ssh2")
    (finding,) = analyze(akinci, lines)
    assert (finding.kind, finding.severity) == ("bruteforce_success", "critical")


def test_web_attack_signatures(akinci):
    def req(path):
        return f'9.9.9.9 - - [29/Nov/2026:14:15:01 +0300] "GET {path} HTTP/1.1" 200 10'

    found = {f.kind for f in analyze(akinci, [
        req("/p?id=1%27%20UNION%20SELECT%20a,b%20FROM%20users--"),
        req("/d?file=..%2F..%2Fetc%2Fpasswd"),
        req("/s?q=%3Cscript%3Ealert(1)%3C/script%3E"),
    ])}
    assert found == {"sql_injection", "path_traversal", "xss"}
    assert analyze(akinci, [req("/products?id=42&sort=price"), req("/union-select-guide.html")]) == []


def test_recon_scan_threshold(akinci):
    def lines(n):
        return [f'7.7.7.7 - - [29/Nov/2026:14:15:01 +0300] "GET /x{i} HTTP/1.1" 404 10' for i in range(n)]

    assert analyze(akinci, lines(9)) == []
    (finding,) = analyze(akinci, lines(10))
    assert (finding.kind, finding.severity) == ("web_recon", "medium")


def test_sample_log_end_to_end(akinci, capsys):
    findings = akinci.analyze_file(SAMPLE)
    assert findings[0].severity == "critical" and findings[0].source_ip == "203.0.113.45"
    by_ip = {(f.source_ip, f.kind) for f in findings}
    assert ("198.51.100.7", "bruteforce") in by_ip
    assert ("198.51.100.200", "web_recon") in by_ip
    assert not any(ip.startswith("10.") for ip, _ in by_ip)

    assert akinci.main([str(SAMPLE), "--json", "--fail-on", "critical"]) == 1
    assert '"bruteforce_success"' in capsys.readouterr().out
    assert akinci.main([str(SAMPLE)]) == 0


def test_llm_unreachable_returns_none(akinci):
    client = akinci.OllamaClient(host="http://127.0.0.1:9", timeout=1)
    assert client.summarize([]) is None
