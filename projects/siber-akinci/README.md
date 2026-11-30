<img src="../../assets/siber-akinci.png" alt="Siber-Akıncı" width="100%">

# Siber-Akıncı: Otonom Tehdit İstihbarat Ajanı

## Proje Vizyonu
Şirket ağlarındaki devasa log gürültüsünü yerelde süzerek gerçek siber tehditleri tespit etmek; veriyi kurum dışına çıkarmadan (air-gapped) çalışmak.

## Mimari
- **Veri Akışı:** Loglar / canlı akış (`follow_lines`) -> `parse_line` -> `ThreatAnalyzer` (kurallar) -> Bulgular -> SIEM (`format_cef`) / Güvenlik Duvarı (`generate_firewall_rules`) / (opsiyonel) yerel LLM özeti.
- **Tespit katmanı** deterministiktir ve yalnızca standart kütüphaneyi kullanır; LLM karar vermez, sadece bulguları özetler.
- **Otomatik Müdahale & SIEM:** Yüksek ve kritik bulgular için tekilleştirilmiş `iptables`, `ufw`, `nftables` ve `fail2ban` engelleme komutları ile ArcSight CEF (`CEF:0|AutonomousFounders|SiberAkinci|1.0|...`) çıktılarını üretir.
- **LLM:** Yerel [Ollama](https://ollama.com) sunucusu (`OLLAMA_HOST`, `OLLAMA_MODEL`). Erişilemezse ajan kural tabanlı çıktıyla devam eder.

## Tespit Edilenler
| Bulgu | Seviye | MITRE | Kural |
| :--- | :--- | :--- | :--- |
| `bruteforce_success` | critical | T1110 | Eşik üstü başarısız denemeden sonra aynı IP'den başarılı SSH girişi |
| `bruteforce` | high | T1110 | `--window` sn içinde `--threshold` başarısız SSH girişi |
| `sql_injection` | high | T1190 | URL'de (decode edilmiş) SQLi imzaları |
| `path_traversal` | high | T1083 | `../`, `/etc/passwd` vb. |
| `xss` | high | T1059.007 | `<script`, `onerror=` vb. |
| `command_injection` | high | T1059.004 | Kabuk operatörleri (`;`, `&&`, `\|\|`, `\|`), `$(...)` veya backtick ile komut çalıştırma denemesi |
| `ssrf` | high | T1190 | URL sorgusunda bulut metadata (`169.254.169.254`) veya iç ağ (`127.0.0.1`, `localhost`, `0.0.0.0`) erişimi |
| `web_recon` | medium | T1595 | Tek IP'den 10+ adet 404 yanıtı |

Desteklenen formatlar: OpenSSH syslog satırları ve Common/Combined Log Format web erişim logları.

## Kullanım
```bash
cd projects/siber-akinci

python agent.py                                               # samples/sample_logs.txt
python agent.py /var/log/auth.log --threshold 5 --window 60
python agent.py samples/sample_logs.txt --json --fail-on high # CI/cron için: bulgu varsa çıkış kodu 1
python agent.py samples/sample_logs.txt --cef                 # SIEM entegrasyonu için ArcSight CEF çıktısı
python agent.py samples/sample_logs.txt --firewall iptables   # iptables / ufw / nftables / fail2ban kuralları üret
python agent.py samples/sample_logs.txt --llm                 # bulguları yerel LLM'e özetlet
```

Canlı log akışı (`follow_lines`) kullanımı:
```python
from agent import follow_lines

for finding in follow_lines(log_stream):
    print(finding.source_ip, finding.kind, finding.evidence_count)
```

## Yol Haritası
- [x] Canlı log takibi (`follow_lines`) ve SIEM (ArcSight CEF) entegrasyonu
- [x] Otomatik firewall/fail2ban kuralı üretimi (`iptables`, `ufw`, `nftables`, `fail2ban`)
- [ ] Vektör veritabanı ile geçmiş olay hafızası
