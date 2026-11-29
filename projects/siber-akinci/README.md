<img src="../../assets/siber-akinci.png" alt="Siber-Akıncı" width="100%">

# Siber-Akıncı: Otonom Tehdit İstihbarat Ajanı

## Proje Vizyonu
Şirket ağlarındaki devasa log gürültüsünü yerelde süzerek gerçek siber tehditleri tespit etmek; veriyi kurum dışına çıkarmadan (air-gapped) çalışmak.

## Mimari
- **Veri Akışı:** Loglar -> `parse_line` -> `ThreatAnalyzer` (kurallar) -> Bulgular -> (opsiyonel) yerel LLM özeti.
- **Tespit katmanı** deterministiktir ve yalnızca standart kütüphaneyi kullanır; LLM karar vermez, sadece bulguları özetler.
- **LLM:** Yerel [Ollama](https://ollama.com) sunucusu (`OLLAMA_HOST`, `OLLAMA_MODEL`). Erişilemezse ajan kural tabanlı çıktıyla devam eder.

## Tespit Edilenler
| Bulgu | Seviye | MITRE | Kural |
| :--- | :--- | :--- | :--- |
| `bruteforce_success` | critical | T1110 | Eşik üstü başarısız denemeden sonra aynı IP'den başarılı SSH girişi |
| `bruteforce` | high | T1110 | `--window` sn içinde `--threshold` başarısız SSH girişi |
| `sql_injection` | high | T1190 | URL'de (decode edilmiş) SQLi imzaları |
| `path_traversal` | high | T1083 | `../`, `/etc/passwd` vb. |
| `xss` | high | T1059.007 | `<script`, `onerror=` vb. |
| `web_recon` | medium | T1595 | Tek IP'den 10+ adet 404 yanıtı |

Desteklenen formatlar: OpenSSH syslog satırları ve Common/Combined Log Format web erişim logları.

## Kullanım
```bash
python agent.py                                   # samples/sample_logs.txt
python agent.py /var/log/auth.log --threshold 5 --window 60
python agent.py access.log --json --fail-on high  # CI/cron için: bulgu varsa çıkış kodu 1
python agent.py access.log --llm                  # bulguları yerel LLM'e özetlet
```

## Yol Haritası
- [ ] Canlı log takibi (`tail -f`) ve SIEM entegrasyonu
- [ ] Otomatik firewall/fail2ban kuralı üretimi
- [ ] Vektör veritabanı ile geçmiş olay hafızası
