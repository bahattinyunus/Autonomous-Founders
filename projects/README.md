# Uygulamalı Post-AI Projeleri (Applied Projects)

Bu dizin, "Autonomous-Founders" vizyonu doğrultusunda geliştirilen, siber-fiziksel dünyada karşılığı olan otonom sistem projelerini içerir.

## 1. Edge-Sentinel
**Kategori:** Edge-AI / Görüntü İşleme / Endüstri 4.0
- **Problem:** Fabrikalarda manuel denetimin yavaşlığı ve bulut tabanlı sistemlerin gecikme/gizlilik sorunları.
- **Çözüm:** Yerel GPU (Jetson) üzerinde koşan, milisaniyelik ISG denetim ağı.
- **Dizin:** `projects/edge-sentinel/`

## 2. Siber-Akıncı
**Kategori:** Siber Güvenlik / LLM Agents / CTI
- **Problem:** SOC analistlerinin false-positive alarmlar içinde boğulması.
- **Çözüm:** Yerel ağda çalışan, logları bir uzman gibi yorumlayan otonom savunma ajanı.
- **Dizin:** `projects/siber-akinci/`

## 3. Q-Optimize
**Kategori:** Hybrid-AI / Enerji Teknolojileri / RL
- **Problem:** Büyük tesislerdeki statik ve verimsiz enerji tüketimi.
- **Çözüm:** Reinforcement Learning ile hangi sunucunun ne zaman uyku moduna geçeceğini hesaplayan enerji tahsis motoru.
- **Dizin:** `projects/q-optimize/`

---
*Her proje kendi dizininde dokümantasyonu ve bağımlılıksız çalışan bir referans implementasyonu barındırır. Testler: kök dizinde `pytest -q`.*
