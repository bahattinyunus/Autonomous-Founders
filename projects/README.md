# Uygulamalı Deep-Tech Projeleri (Applied Projects)

Bu dizin, "Autonomous-Founders" vizyonu doğrultusunda geliştirilen, siber-fiziksel dünyada karşılığı olan otonom sistem projelerini içerir.

## 1. Edge-Sentinel
**Kategori:** Edge-AI / Görüntü İşleme / Endüstri 4.0
- **Problem:** Fabrikalarda manuel denetimin yavaşlığı ve bulut tabanlı sistemlerin gecikme/gizlilik sorunları.
- **Çözüm:** Yerel GPU (Jetson) üzerinde koşan; baret/yelek eksikliği, yasak bölge ihlali, düşme ve hareketsizlik algılayan milisaniyelik İSG denetim ağı.
- **Dizin:** `projects/edge-sentinel/`

## 2. Siber-Akıncı
**Kategori:** Siber Güvenlik / LLM Agents / CTI
- **Problem:** SOC analistlerinin false-positive alarmlar içinde boğulması.
- **Çözüm:** Yerel ağda çalışan; brute-force, SQLi, XSS, path traversal, command injection ve SSRF tespit edip otomatik güvenlik duvarı kuralı (`iptables`/`ufw`/`nftables`/`fail2ban`) ve SIEM CEF çıktısı üreten savunma ajanı.
- **Dizin:** `projects/siber-akinci/`

## 3. Q-Optimize
**Kategori:** Hybrid-AI / Enerji Teknolojileri / RL
- **Problem:** Büyük tesislerdeki statik ve verimsiz enerji tüketimi.
- **Çözüm:** Gerçek CSV/IoT telemetrisi ve PUE soğutma yükü altında Q-Learning ve Double Q-Learning ile hangi sunucunun ne zaman uyku moduna geçeceğini hesaplayan enerji tahsis motoru.
- **Dizin:** `projects/q-optimize/`

---
*Her proje kendi dizininde dokümantasyonu ve bağımlılıksız çalışan bir referans implementasyonu barındırır. Birleşik çalıştırıcı: `python scripts/founder_cli.py --help` · Testler: `pytest -q`.*
