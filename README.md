# 🚀 Autonomous-Founders: Bilişim ve Deep-Tech Girişimciliği Müfredatı

[![CI](https://github.com/bahattinyunus/Autonomous-Founders/actions/workflows/ci.yml/badge.svg)](https://github.com/bahattinyunus/Autonomous-Founders/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

> "Girişimcilik, kalabalıkların gittiği yöne doğru koşmak değil; sistemin çöktüğü yeri bulup oraya yeni bir mimari inşa etmektir. Bir yazılımcı kod yazar, bir otonom kurucu ise ekosistem tasarlar."

Bu repo, teknoloji dünyasındaki "ChatGPT'ye arayüz giydirip zengin olma" sanrısından kurtulmak isteyen, donanıma, yapay zekaya ve gerçek B2B (Business-to-Business) operasyonlarına odaklanan "Alaylı" ve "Deep-Tech" girişimcileri için hazırlanmış 0'dan 1'e **Eğitim ve İcra (Execution) Müfredatıdır**.

---

## 🧭 Bölüm 1: Epistemik Zihniyet ve Fırsat Taraması (Ideation)

Teknoloji girişimlerinin %90'ı, ortada gerçek bir sorun yokken, yeni çıkan bir teknolojiye (framework veya AI modeli) "problem uydurmaya" çalıştığı için batar (**Ölüm Vadisi**).

### 1.1. B2C İllüzyonu ve B2B Gerçekliği
- **B2C (Son Kullanıcı):** Müşteri sadakatsizdir, pazarlama (CAC) maliyetleri devasadır. Milyonlarca uygulamanın olduğu bir mezarlıktır.
- **B2B (Kurumsal ve Sanayi):** Gerçek para ve sürdürülebilirlik buradadır. Şirketlerin enerji yaktığı, güvenlik açığı verdiği, Excel tablolarında boğulduğu, insan hatasının yüksek olduğu "sıkıcı" ve "kirli" süreçler altın madenidir.

### 1.2. Problemi Epistemik Olarak Algılamak
Müşteriye "Yapay zeka ister misiniz?" diye sorulmaz. Olay yerindeki (sahadaki) acı tespit edilir.
- **Yanlış Soru:** "Kameralara YOLOv10 entegre edip satabilir miyim?"
- **Doğru Soru:** "Bu fabrikada geçen ay baret takılmadığı için kaç iş kazası oldu ve duruş maliyeti (downtime) ne kadardı?"

📎 Ayrıntı: [Fırsat Tarama Rehberi](guides/opportunity-scanning.md) · Araç: [`scripts/opportunity_scanner.py`](scripts/opportunity_scanner.py)

---

## 🛠 Bölüm 2: Ürün İnşası ve Mimari (Build & Architecture)

Mükemmel ürün diye bir şey yoktur, "zamanında çıkmış ürün" vardır. Akademik hantallıktan uzaklaş, alaylı pragmatizmini kullan.

### 2.1. Yalın Yeni Girişim (Lean Startup) ve MVP
- **MVP (Minimum Viable Product):** Ürünün en seksi hali değil, müşterinin kanayan yarasını durduran en çirkin ama çalışan ilk versiyonudur.
- **Erken Optimizasyon Kibri:** Ortada faturasını ödeyen tek bir müşteri yokken, mikroservisler (Kubernetes) kurmak, sistemin kaldırabileceğinden fazla yükü simüle etmek enerjiyi israf etmektir.

### 2.2. Edge-Native ve Otonom Sistemler Doktrini
Her veriyi buluta (AWS, GCP) göndermek; gecikme (latency), güvenlik (KVKK/GDPR) ve maliyet felaketidir.
- **İradeyi Merkezden Uca Taşı:** Karar mekanizmasını (LLM veya Vision modeli) verinin doğduğu cihaza (Edge - Jetson Nano, Raspberry Pi) indir. İnternet kopsa bile (Air-gapped) sistem çalışmaya devam etsin.

📎 Ayrıntı: [Epistemik Teknoloji Felsefesi Manifestosu](manifesto/manifesto.md)

---

## 💼 Bölüm 3: Go-To-Market ve Satış (Traction)

Dünyanın en iyi otonom mimarisini kursan da, onu bir sanayi müşterisine veya holdinge satamıyorsan o sadece pahalı bir hobi projesidir.

### 3.1. Kavram Kanıtı (PoC - Proof of Concept)
- Sistemin tamamını kurma. Kendi donanımını (Edge cihazını) alıp fabrikaya/ofise git.
- Sistemi 1-2 haftalığına entegre et, "Öncesi ve Sonrası" verilerini (örneğin enerji tasarrufu veya tespit edilen güvenlik ihlali) raporla. Görmeyen göz (B2B müşterisi) inovasyona inanmaz.

### 3.2. Pilot Uygulama ve Nakit Akışı (Bootstrapping)
- Ücretsiz PoC'den sonra ufak bütçeli bir pilot projeye geç.
- VC (Girişim Sermayesi) kapılarında sunum dosyalarıyla sürünme; senin ilk ve en iyi yatırımcın, faturanı kesen ilk müşterindir. Nakit akışı (Cash-flow) operasyonel bağımsızlığın tek anahtarıdır.

📎 Ayrıntı: [12 Haftalık Girişimcilik Müfredatı](guides/entrepreneurship-curriculum.md)

---

## 🚀 Bölüm 4: Uygulamalı Deep-Tech Bilişim Fikirleri (Playbook)

Aşağıdaki projeler, basit "API Wrapper" konseptlerinden sıyrılmış, C/C++, Python, GPU optimizasyonları ve donanım entegrasyonu gerektiren gerçek girişim fırsatlarıdır.

1. **[Edge-Sentinel](projects/edge-sentinel) (Otonom İş Güvenliği):** Kameralardan gelen görüntüyü buluta atmadan, uç cihazlarda (Jetson) yerel olarak işleyip baret takmama veya tehlikeli bölge ihlalini milisaniyeler içinde tespit eden kapalı devre sistem.
2. **[Siber-Akıncı](projects/siber-akinci) (Otonom SOC Ajanı):** Şirketlerin siber güvenlik loglarını (SIEM) yerel ağda (Local LLM) inceleyerek, "yanlış alarmları" (false-positive) eleyen ve sadece gerçek tehditleri güvenlik ekiplerine raporlayan otonom siber savunma ajanı.
3. **[Q-Optimize](projects/q-optimize) (Enerji Tahsis Motoru):** Büyük veri merkezleri veya üretim hatlarında IoT sensörlerinden anlık veri alıp, Pekiştirmeli Öğrenme (Reinforcement Learning) ile hangi sunucunun uyku moduna geçeceğini otonom hesaplayan enerji optimizasyon yazılımı.

### Projeleri Çalıştırma

Her proje, ek paket kurmadan (yalnızca Python 3.10+ standart kütüphanesiyle) çalışan bir referans implementasyon içerir:

```bash
git clone https://github.com/bahattinyunus/Autonomous-Founders.git
cd Autonomous-Founders

python scripts/opportunity_scanner.py             # B2B fırsatlarını puanla ve sırala
python projects/edge-sentinel/main.py --seed 1    # baret/yelek + yasak bölge denetimi (simülasyon)
python projects/siber-akinci/agent.py             # örnek loglarda tehdit tespiti
python projects/q-optimize/optimizer.py           # sunucu uyku planı: öncesi/sonrası raporu
```

| Proje | Şu an çalışan | Henüz yok |
| :--- | :--- | :--- |
| Edge-Sentinel | KKD ve yasak bölge analizi, alarm bastırma; simüle tespit akışı | Eğitilmiş KKD modeli, Jetson/TensorRT ölçümü (kamera + YOLO modu yazıldı, sahada denenmedi) |
| Siber-Akıncı | SSH/web loglarında brute-force, SQLi, path traversal, XSS, keşif taraması; yerel Ollama ile özet | SIEM entegrasyonu, canlı log takibi |
| Q-Optimize | Simüle veri merkezinde Q-learning ile sunucu uyku planlaması | Gerçek IoT verisi, PPO/DQN |

Testler ve lint:

```bash
pip install -r requirements-dev.txt
pytest -q && ruff check .
```

Müfredatın hedeflediği tam yığın (torch, ultralytics, transformers, stable-baselines3...) için: `pip install -r requirements.txt`

---

## 📚 Bölüm 5: Otonom Kurucu Kütüphanesi (Okuma Rotası)

Bu yolculukta kod yazmaktan daha önemli olan şey, epistemik bir zihniyet inşa etmektir. Bir sistem mimarının başucu rehberleri:

### Faz 1: Zihinsel Altyapı ve İrade
- **Etkili İnsanların 7 Alışkanlığı** (Stephen R. Covey): Tepkisel bir yazılımcıdan, proaktif ve otonom bir mimara dönüşümün psikolojik temeli.
- **Sıfırdan Bire / Zero to One** (Peter Thiel): Yatayda kopyalamak (rekabet) yerine, dikeyde (0'dan 1'e) yeni bir değer ve teknolojik tekel yaratma stratejisi.

### Faz 2: Operasyon ve Hayatta Kalma
- **Yalın Yeni Girişim / The Lean Startup** (Eric Ries): Fikirlerin "kur-ölç-öğren" döngüsüyle sahada nasıl test edileceğinin rehberi.
- **The Hard Thing About Hard Things** (Ben Horowitz): Start-up kurmanın romantizmini yıkan, işler çığrından çıktığında ve "ölüm vadisi"nde hayatta kalma kılavuzu.

### Faz 3: Satış ve Pazar Uyumsuzluğunu Aşma
- **Crossing the Chasm** (Geoffrey A. Moore): Yüksek teknoloji ürünlerinin (deep-tech), yeniliğe kapalı ana akım B2B (sanayi/kurumsal) pazarına nasıl satılacağının formülü.

---

## 🤝 Katkıda Bulunma

Bu repo, girişimcilik ruhuna sahip geliştiriciler, donanım mühendisleri ve sistem mimarları için açık uçlu bir vizyon belgesidir. Yeni otonom sistem mimarileri, B2B pazarlama taktikleri veya Deep-Tech fırsatları eklemek isterseniz Pull Request (PR) atmaktan çekinmeyin.

**Maintainer:** B. Yunus ÇETİN

*AI Researcher & Developer | Epistemic Technology Philosophy*
