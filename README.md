<div align="center">

<img src="assets/banner.png" alt="Autonomous-Founders: Bilişim ve Deep-Tech Girişimciliği Müfredatı" width="100%">

**Kod yazan değil, ekosistem tasarlayan kurucular için 0'dan 1'e Eğitim ve İcra rehberi.**

[![CI](https://github.com/bahattinyunus/Autonomous-Founders/actions/workflows/ci.yml/badge.svg)](https://github.com/bahattinyunus/Autonomous-Founders/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Bağımlılık](https://img.shields.io/badge/Ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k-sadece%20stdlib-success.svg)](#projeleri-calistirma)
[![Odak](https://img.shields.io/badge/Odak-Deep--Tech%20%7C%20Edge--AI%20%7C%20B2B-red.svg)](#bolum-4)
[![PRs Welcome](https://img.shields.io/badge/PR-bekleniyor-brightgreen.svg)](#katki)
[![Stars](https://img.shields.io/github/stars/bahattinyunus/Autonomous-Founders?style=social)](https://github.com/bahattinyunus/Autonomous-Founders/stargazers)

[Zihniyet](#bolum-1) · [Mimari](#bolum-2) · [Satış](#bolum-3) · [Projeler](#bolum-4) · [Okuma Rotası](#bolum-5) · [Manifesto](manifesto/manifesto.md)

</div>

> "Girişimcilik, kalabalıkların gittiği yöne doğru koşmak değil; sistemin çöktüğü yeri bulup oraya yeni bir mimari inşa etmektir. Bir yazılımcı kod yazar, bir otonom kurucu ise ekosistem tasarlar."

Bu repo, teknoloji dünyasındaki "ChatGPT'ye arayüz giydirip zengin olma" sanrısından kurtulmak isteyen, donanıma, yapay zekaya ve gerçek B2B (Business-to-Business) operasyonlarına odaklanan "Alaylı" ve "Deep-Tech" girişimcileri için hazırlanmış 0'dan 1'e **Eğitim ve İcra (Execution) Müfredatıdır**.

<a id="hizli-baslangic"></a>
## ⚡ 60 Saniyede Başla

```bash
git clone https://github.com/bahattinyunus/Autonomous-Founders.git
cd Autonomous-Founders
python scripts/founder_cli.py doctor       # sistem ve saha hazırlık kontrolü
python scripts/founder_cli.py scan         # hangi B2B fırsatı PoC'ye değer?
python scripts/founder_cli.py audit        # 7 kapılı saha PoC hazırlık denetimi
python scripts/founder_cli.py roi          # PoC geri ödeme günü ve NPV raporu
python scripts/founder_cli.py price        # Hibrit, HaaS ve tasarruf paylaşımı teklifleri
python scripts/founder_cli.py sizer --cameras 4 --llm-b 7   # uç donanım ve 36 ay TCO
```

Kurulum yok, `pip install` yok: Python 3.10+ yeterli. Sonra [Bölüm 1](#bolum-1)'den okumaya başla.

## 🎯 Bu Repo Kimin İçin?

| ✅ Senin içinse | ❌ Senin için değilse |
| :--- | :--- |
| Kod yazabiliyor ama "neyi, kime satacağım?" sorusunda takılıyorsan | Hafta sonunda zengin edecek bir "prompt paketi" arıyorsan |
| Fabrikaya, şantiyeye, sistem odasına girmekten çekinmiyorsan | Müşteriyle hiç konuşmadan ürün çıkarmak istiyorsan |
| Donanım, ağ ve model optimizasyonuyla uğraşmayı seviyorsan | Tek planın başka birinin API'sine arayüz giydirmekse |
| Yatırımcı sunumundan önce ilk faturayı kesmek istiyorsan | Önce yatırım, sonra problem arıyorsan |

### API Wrapper mı, Otonom Kurucu mu?

| | API Wrapper girişimi | Otonom kurucu |
| :--- | :--- | :--- |
| **Başlangıç noktası** | Yeni çıkan model | Sahadaki ölçülebilir acı |
| **Değerin kaynağı** | Başkasının API'si | Kendi mimarin, verin ve saha bilgin |
| **Savunulabilirlik** | Sağlayıcının bir sonraki güncellemesine kadar | Entegrasyon, donanım ve müşteri ilişkisi |
| **Veri** | Üçüncü tarafa gider | Müşterinin tesisinde kalır |
| **İlk kanıt** | Demo videosu | Müşteri sahasında "öncesi / sonrası" tablosu |
| **Finansman** | Yatırım turu beklentisi | Müşteri faturası |


## 📑 İçindekiler

| # | Bölüm | Ne öğrenirsin? | Repodaki karşılığı |
| :-: | :--- | :--- | :--- |
| 1 | [Epistemik Zihniyet ve Fırsat Taraması](#bolum-1) | Gerçek problemi sahada bulmak | [`guides/opportunity-scanning.md`](guides/opportunity-scanning.md), [`scripts/opportunity_scanner.py`](scripts/opportunity_scanner.py) |
| 2 | [Ürün İnşası ve Mimari](#bolum-2) | MVP, Edge-Native tasarım ve donanım boyutlandırma | [`manifesto/manifesto.md`](manifesto/manifesto.md), [`guides/edge-field-engineering.md`](guides/edge-field-engineering.md), [`scripts/edge_hardware_sizer.py`](scripts/edge_hardware_sizer.py), [`deploy/`](deploy/README.md) |
| 3 | [Go-To-Market ve Satış](#bolum-3) | PoC, ROI hesabı, fiyatlandırma, itiraz yönetimi ve nakit akışı | [`guides/entrepreneurship-curriculum.md`](guides/entrepreneurship-curriculum.md), [`guides/b2b-sales-playbook.md`](guides/b2b-sales-playbook.md), [`guides/poc-case-studies.md`](guides/poc-case-studies.md), [`scripts/poc_roi_calculator.py`](scripts/poc_roi_calculator.py), [`scripts/b2b_pricing_modeler.py`](scripts/b2b_pricing_modeler.py) |
| 4 | [Uygulamalı Deep-Tech Projeleri](#bolum-4) | Çalışan üç referans proje + birleşik CLI | [`projects/`](projects/README.md), [`scripts/founder_cli.py`](scripts/founder_cli.py) |
| 5 | [Otonom Kurucu Kütüphanesi](#bolum-5) | Okuma rotası | — |

Ayrıca: [60 Saniyede Başla](#hizli-baslangic) · [Kurucu Maksimleri](#maksimler) · [Sözlük](#sozluk) · [Repo Yapısı](#repo-yapisi) · [Yol Haritası](#yol-haritasi) · [SSS](#sss) · [Katkı](#katki)

## 🗺 0'dan 1'e Yolculuk

```mermaid
flowchart LR
    A["🔍 Sahada acıyı bul<br/>(Bölüm 1)"] --> B["📊 Fırsatı puanla<br/>opportunity_scanner"]
    B --> C["🛠 Çirkin ama çalışan MVP<br/>(Bölüm 2)"]
    C --> D["🏭 Müşteri sahasında PoC<br/>Öncesi / Sonrası raporu"]
    D --> E["💰 Ücretli pilot<br/>(Bölüm 3)"]
    E --> F["📈 Nakit akışıyla ölçeklen"]
    D -. "veri tutmadı" .-> A
    E -. "geri bildirim" .-> C
```

---

<a id="bolum-1"></a>
## 🧭 Bölüm 1: Epistemik Zihniyet ve Fırsat Taraması (Ideation)

Teknoloji girişimlerinin %90'ı, ortada gerçek bir sorun yokken, yeni çıkan bir teknolojiye (framework veya AI modeli) "problem uydurmaya" çalıştığı için batar (**Ölüm Vadisi**).

### 1.1. B2C İllüzyonu ve B2B Gerçekliği
- **B2C (Son Kullanıcı):** Müşteri sadakatsizdir, pazarlama (CAC) maliyetleri devasadır. Milyonlarca uygulamanın olduğu bir mezarlıktır.
- **B2B (Kurumsal ve Sanayi):** Gerçek para ve sürdürülebilirlik buradadır. Şirketlerin enerji yaktığı, güvenlik açığı verdiği, Excel tablolarında boğulduğu, insan hatasının yüksek olduğu "sıkıcı" ve "kirli" süreçler altın madenidir.

### 1.2. Problemi Epistemik Olarak Algılamak
Müşteriye "Yapay zeka ister misiniz?" diye sorulmaz. Olay yerindeki (sahadaki) acı tespit edilir.
- **Yanlış Soru:** "Kameralara YOLOv10 entegre edip satabilir miyim?"
- **Doğru Soru:** "Bu fabrikada geçen ay baret takılmadığı için kaç iş kazası oldu ve duruş maliyeti (downtime) ne kadardı?"

### 1.3. Fırsatı Sayıya Dök

Sezgiyle değil, kriterle karar ver. [`scripts/opportunity_scanner.py`](scripts/opportunity_scanner.py) saha gözlemlerini 1-5 arası puanlar ve 0-100 arası tek bir skora indirger:

| Kriter | Ağırlık | Soru |
| :--- | :-: | :--- |
| Acı (`pain`) | %30 | Problem para, zaman veya can kaybettiriyor mu? |
| Bütçe (`budget`) | %25 | Müşterinin bunu çözmek için ayırdığı para var mı? |
| Edge uyumu (`edge_fit`) | %20 | Gecikme, gizlilik veya bağlantısızlık yerel işlemeyi zorunlu kılıyor mu? |
| Erişim (`access`) | %15 | Karar vericiye ve sahaya ulaşabiliyor musun? |
| Rekabet (`competition`) | −%10 | Pazar kalabalık mı? (yüksek puan skoru düşürür) |

```text
$ python scripts/opportunity_scanner.py
 #  Fırsat                                       Sektör             Acı    Bütçe     Edge   Erişim  Rekabet   Skor  Karar
 1  Fabrikada KKD ve yasak bölge denetimi        Üretim               5        4        5        3        3   81.2  PoC'ye değer
 2  Veri merkezinde sunucu uyku planlaması       Enerji               4        5        3        3        2   72.5  PoC'ye değer
 3  SOC alarm gürültüsünün süzülmesi             Siber Güvenlik       4        4        4        2        4   62.5  Sahada doğrula
 4  Depoda palet sayımı ve hasar tespiti         Lojistik             3        3        4        4        3   58.8  Sahada doğrula
 5  Genel amaçlı sohbet botu arayüzü             B2C                  2        1        1        5        5   22.5  Ele
```

Puanlar örnek değerlerdir; kendi saha notlarını [`scripts/opportunities.json`](scripts/opportunities.json) biçiminde bir dosyaya yazıp `python scripts/opportunity_scanner.py dosyam.json` ile çalıştır.

### 1.4. OODA Döngüsü: Akıncı Hızı

| Adım | Kurucu için anlamı |
| :--- | :--- |
| **Observe** (Gözlemle) | Sahadaki problemi yerinde gör. |
| **Orient** (Konumlan) | Elindeki teknoloji yığınıyla en hızlı nasıl çözersin? |
| **Decide** (Karar ver) | MVP için en kritik tek özelliği seç. |
| **Act** (Harekete geç) | Prototipi sahaya sür, geri bildirim al, döngüyü tekrarla. |

📎 Ayrıntı: [Fırsat Tarama Rehberi](guides/opportunity-scanning.md) · Araç: [`scripts/opportunity_scanner.py`](scripts/opportunity_scanner.py)

---

<a id="bolum-2"></a>
## 🛠 Bölüm 2: Ürün İnşası ve Mimari (Build & Architecture)

Mükemmel ürün diye bir şey yoktur, "zamanında çıkmış ürün" vardır. Akademik hantallıktan uzaklaş, alaylı pragmatizmini kullan.

### 2.1. Yalın Yeni Girişim (Lean Startup) ve MVP
- **MVP (Minimum Viable Product):** Ürünün en seksi hali değil, müşterinin kanayan yarasını durduran en çirkin ama çalışan ilk versiyonudur.
- **Erken Optimizasyon Kibri:** Ortada faturasını ödeyen tek bir müşteri yokken, mikroservisler (Kubernetes) kurmak, sistemin kaldırabileceğinden fazla yükü simüle etmek enerjiyi israf etmektir.

### 2.2. Edge-Native ve Otonom Sistemler Doktrini
Her veriyi buluta (AWS, GCP) göndermek; gecikme (latency), güvenlik (KVKK/GDPR) ve maliyet felaketidir.
- **İradeyi Merkezden Uca Taşı:** Karar mekanizmasını (LLM veya Vision modeli) verinin doğduğu cihaza (Edge - Jetson Nano, Raspberry Pi) indir. İnternet kopsa bile (Air-gapped) sistem çalışmaya devam etsin.

```mermaid
flowchart TB
    subgraph Bulut["☁️ Bulut-merkezli (kırılgan)"]
        K1["Kamera / Sensör"] -- "ham veri internete çıkar" --> S1["Uzak sunucu"]
        S1 -- "gecikmeli karar" --> A1["Alarm"]
    end
    subgraph Uc["📟 Edge-Native (otonom)"]
        K2["Kamera / Sensör"] --> E2["Uç cihaz<br/>Jetson · Raspberry Pi"]
        E2 -- "yerel karar" --> A2["Alarm / PLC"]
        E2 -. "yalnızca özet, isteğe bağlı" .-> D2["Dashboard"]
    end
```

| | Bulut-merkezli | Edge-Native |
| :--- | :--- | :--- |
| **Gecikme** | Ağ gidiş-dönüşüne bağlı | Cihaz üzerinde, ağdan bağımsız |
| **Gizlilik (KVKK/GDPR)** | Ham veri tesis dışına çıkar | Ham veri tesiste kalır |
| **İnternet kesintisi** | Sistem durur | Sistem çalışmaya devam eder |
| **Maliyet modeli** | Veriyle büyüyen aylık fatura | Bir kerelik donanım |
| **Zorluk** | Kolay başlangıç | Model optimizasyonu ve saha kurulumu gerekir |

### 2.3. MVP Kontrol Listesi

Sahaya çıkmadan önce kendine sor:

- [ ] Çözdüğüm problemi **tek cümleyle** ve müşterinin kelimeleriyle anlatabiliyor muyum?
- [ ] Başarıyı gösterecek **tek bir sayı** belirledim mi? (duruş süresi, kWh, yanlış alarm sayısı...)
- [ ] O sayının **bugünkü değerini** biliyor muyum? ("Öncesi" yoksa "sonrası" da yoktur.)
- [ ] Sistem **internet kesilince** de çalışıyor mu?
- [ ] Ham veri **tesisin dışına çıkmadan** çalışabiliyor mu?
- [ ] Kurulum **bir günde** bitiyor mu?
- [ ] Çıkardığım her özellik, o tek sayıyı iyileştiriyor mu? İyileştirmiyorsa **sil**.

### 2.4. Referans Teknoloji Yığını

Müfredatın hedeflediği yığın ([`requirements.txt`](requirements.txt)). Referans implementasyonlar bunların hiçbirini gerektirmez; saha sürümüne geçerken devreye girerler.

| Katman | Araçlar | Nerede kullanılır? |
| :--- | :--- | :--- |
| **Görüntü işleme** | Ultralytics YOLO, OpenCV, TensorRT | Edge-Sentinel kamera modu |
| **Yerel LLM** | Ollama, Llama / Mistral ailesi, Transformers, LangChain | Siber-Akıncı bulgu özeti |
| **Pekiştirmeli öğrenme** | Gymnasium, Stable-Baselines3 | Q-Optimize'ın PPO/DQN sürümü |
| **Uç donanım** | NVIDIA Jetson, Raspberry Pi, Coral TPU | Yerel çıkarım |
| **Dağıtım** | Docker, Ubuntu | Air-gapped kurulum |
| **Kalite** | pytest, ruff, GitHub Actions | Bu repodaki CI |


📎 Ayrıntı: [Epistemik Teknoloji Felsefesi Manifestosu](manifesto/manifesto.md) · Donanım Planlayıcı: [`scripts/edge_hardware_sizer.py`](scripts/edge_hardware_sizer.py) · Air-Gap Kurulum: [`deploy/`](deploy/README.md)

---

<a id="bolum-3"></a>
## 💼 Bölüm 3: Go-To-Market ve Satış (Traction)

Dünyanın en iyi otonom mimarisini kursan da, onu bir sanayi müşterisine veya holdinge satamıyorsan o sadece pahalı bir hobi projesidir.

### 3.1. Kavram Kanıtı (PoC - Proof of Concept)
- Sistemin tamamını kurma. Kendi donanımını (Edge cihazını) alıp fabrikaya/ofise git.
- Sistemi 1-2 haftalığına entegre et, "Öncesi ve Sonrası" verilerini (örneğin enerji tasarrufu veya tespit edilen güvenlik ihlali) raporla. Görmeyen göz (B2B müşterisi) inovasyona inanmaz.

### 3.2. Pilot Uygulama ve Nakit Akışı (Bootstrapping)
- Kapsamı dondurulmuş (ücretsiz veya sembolik kurulum bedelli) PoC'den sonra ufak bütçeli bir pilot projeye geç.
- VC (Girişim Sermayesi) kapılarında sunum dosyalarıyla sürünme; senin ilk ve en iyi yatırımcın, faturanı kesen ilk müşterindir. Nakit akışı (Cash-flow) operasyonel bağımsızlığın tek anahtarıdır.

### 3.3. "Öncesi ve Sonrası" Raporu Nasıl Görünür?

Müşteri mimari diyagramına değil, tek bir tabloya bakar. Q-Optimize'ın simülasyon çıktısı bu raporun iskeletidir:

```text
                          Maliyet  Enerji kWh   Karşılanamayan yük
Tüm sunucular açık         110.85       672.1                0.00%
Q-learning politikası       94.19       555.7                0.02%

Maliyet tasarrufu: %15.0
```

> Bu rakamlar sentetik tarife ve yük profilinden gelir. Gerçek PoC'de "öncesi" sütununu müşterinin kendi sayacından, "sonrası" sütununu sahada çalışan sistemden doldurursun.

### 3.4. 12 Haftalık İcra Takvimi

| Faz | Hafta | Konu |
| :--- | :-: | :--- |
| **1. Zihniyet ve Problem** | 1 | B2B vs B2C analizi |
| | 2 | Fırsat taraması: sektörel acı noktaları |
| | 3 | Epistemik filtreleme: hangi problem çözülmeye değer? |
| **2. Mimariden Ürüne** | 4 | Edge-Native düşünmek |
| | 5 | MVP tasarımı |
| | 6 | Donanım ve yazılım entegrasyonu |
| **3. Sahaya İniş** | 7 | PoC yönetimi: müşteri sahasında canlı test |
| | 8 | Veri temelli raporlama (ROI) |
| | 9 | Geri bildirim döngüleri ve pivot |
| **4. Büyüme** | 10 | B2B satış stratejileri |
| | 11 | Bootstrapping ve finansal otonomi |
| | 12 | Ekosistem inşası |

### 3.5. B2B Satış Hunisi

```mermaid
flowchart TD
    A["Saha ziyareti<br/>acıyı yerinde gör"] --> B["Ölçüm<br/>'öncesi' değerini kaydet"]
    B --> C["Taahhütlü PoC<br/>1-2 hafta, kendi donanımınla"]
    C --> D{"Sayı iyileşti mi?"}
    D -- Evet --> E["Öncesi / Sonrası raporu<br/>karar vericiye sun"]
    D -- Hayır --> F["Pivot et veya bırak"]
    F --> A
    E --> G["Ücretli pilot<br/>küçük bütçe, net kapsam"]
    G --> H["İlk fatura 🧾"]
    H --> I["Referans müşteri<br/>bir sonraki satışın anahtarı"]
```

### 3.6. PoC Kontrol Listesi

| Aşama | Yapılacaklar |
| :--- | :--- |
| **Öncesi** | Başarı metriğini ve hedefini müşteriyle **yazılı** olarak belirle · "Öncesi" verisini topla · Süreyi ve kapsamı sınırla · Sahadaki sorumlu kişiyi netleştir |
| **Sırası** | Sistemi kendi donanımınla kur, müşterinin altyapısına yük olma · Her gün veriyi kaydet · Sorunları gizleme, not al · Operatörlerle konuş, sadece yöneticiyle değil |
| **Sonrası** | Tek sayfalık "Öncesi / Sonrası" raporu hazırla · Tasarrufu müşterinin para birimiyle ifade et · Pilot teklifini aynı toplantıda sun · Olumsuz sonucu da dürüstçe raporla |

### 3.7. Saha Görüşmesinde Sorulacak Sorular

1. "Bu sorun en son ne zaman yaşandı ve size neye mal oldu?"
2. "Bugün bunu nasıl çözüyorsunuz? Kim, ne kadar zaman harcıyor?"
3. "Daha önce bir çözüm denediniz mi? Neden işe yaramadı?"
4. "Bu sorun çözülse hangi sayı değişir ve o sayıya kim bakıyor?"
5. "Verinizin tesis dışına çıkmasında bir kısıt var mı?"
6. "Bu iş için bütçe kararını kim veriyor?"

> Dikkat: Hiçbirinde "yapay zeka" kelimesi geçmiyor.

📎 Ayrıntı: [12 Haftalık Girişimcilik Müfredatı](guides/entrepreneurship-curriculum.md) · [Saha PoC Vaka Şablonları](guides/poc-case-studies.md) · ROI Aracı: [`scripts/poc_roi_calculator.py`](scripts/poc_roi_calculator.py)

---

<a id="bolum-4"></a>
## 🚀 Bölüm 4: Uygulamalı Deep-Tech Bilişim Fikirleri (Playbook)

Aşağıdaki projeler, basit "API Wrapper" konseptlerinden sıyrılmış, C/C++, Python, GPU optimizasyonları ve donanım entegrasyonu gerektiren gerçek girişim fırsatlarıdır.

1. **[Edge-Sentinel](projects/edge-sentinel/README.md) (Otonom İş Güvenliği):** Kameralardan gelen görüntüyü buluta atmadan, uç cihazlarda (Jetson) yerel olarak işleyip baret takmama veya tehlikeli bölge ihlalini milisaniyeler içinde tespit eden kapalı devre sistem.
2. **[Siber-Akıncı](projects/siber-akinci/README.md) (Otonom SOC Ajanı):** Şirketlerin siber güvenlik loglarını (SIEM) yerel ağda (Local LLM) inceleyerek, "yanlış alarmları" (false-positive) eleyen ve sadece gerçek tehditleri güvenlik ekiplerine raporlayan otonom siber savunma ajanı.
3. **[Q-Optimize](projects/q-optimize/README.md) (Enerji Tahsis Motoru):** Büyük veri merkezleri veya üretim hatlarında IoT sensörlerinden anlık veri alıp, Pekiştirmeli Öğrenme (Reinforcement Learning) ile hangi sunucunun uyku moduna geçeceğini otonom hesaplayan enerji optimizasyon yazılımı.

<p align="center">
  <a href="projects/edge-sentinel/README.md"><img src="assets/edge-sentinel.png" alt="Edge-Sentinel: Otonom İş Güvenliği Ağı" width="100%"></a>
  <a href="projects/siber-akinci/README.md"><img src="assets/siber-akinci.png" alt="Siber-Akıncı: Otonom Tehdit İstihbarat Ajanı" width="100%"></a>
  <a href="projects/q-optimize/README.md"><img src="assets/q-optimize.png" alt="Q-Optimize: Otonom Enerji Tahsis Motoru" width="100%"></a>
</p>

### Girişim Kartları

Her proje bir kod örneğinden önce bir **iş hipotezidir**. Sahada doğrulanana kadar hipotez olarak kalır.

| | 🦺 Edge-Sentinel | 🛡 Siber-Akıncı | ⚡ Q-Optimize |
| :--- | :--- | :--- | :--- |
| **Acı** | İş kazaları ve duruş maliyeti; manuel denetim yetişmiyor | Analistler yanlış alarmlar içinde boğuluyor | Yük düşükken de tam güçte çalışan sunucular |
| **Hedef müşteri (hipotez)** | Üretim tesisleri, şantiyeler | Logunu dışarı çıkaramayan kurumlar | Veri merkezleri, üretim hatları |
| **Neden edge / yerel?** | Milisaniyelik tepki, görüntü tesisten çıkamaz | Loglar kurum dışına çıkamaz | Karar anlık yük verisine bağlı |
| **Kanıt metriği** | Tespit edilen ihlal sayısı, tepki süresi | İncelenen satır başına gerçek bulgu | Maliyet ve kWh: öncesi / sonrası |
| **MVP kapsamı** | Baret + yasak bölge, tek kamera | SSH + web logu, kural tabanlı tespit | Tek küme, tarife + yük ile uyku planı |
| **Bilinçli olarak dışarıda** | Yüz tanıma, bulut paneli | Otomatik müdahale, SIEM yerine geçme | Donanım kontrolü, gerçek zamanlı piyasa |

### Mimari: Üç Proje, Tek Desen

Üçü de aynı iskeleti izler: **yerelde algıla → yerelde karar ver → yalnızca sonucu bildir.**

```mermaid
flowchart LR
    subgraph ES["Edge-Sentinel"]
        direction LR
        ES1["Kamera"] --> ES2["Detector"] --> ES3["SafetyAnalyzer + ImmobilityTracker"] --> ES4["AlarmManager"]
    end
    subgraph SA["Siber-Akıncı"]
        direction LR
        SA1["SSH / Web logları"] --> SA2["parse_line"] --> SA3["ThreatAnalyzer"] --> SA4["Bulgular<br/>(+ yerel LLM özeti)"]
    end
    subgraph QO["Q-Optimize"]
        direction LR
        QO1["Yük + Tarife"] --> QO2["EnergyEnv"] --> QO3["QLearning / DoubleQ Agent"] --> QO4["Uyku planı"]
    end
```

<details>
<summary><b>🦺 Edge-Sentinel</b> — örnek çıktı</summary>

```text
$ python projects/edge-sentinel/main.py --seed 1 --frames 50 --interval 0
[2026-11-29 16:08:01,237] INFO Simülasyon modu (kamera/model yok)
[2026-11-29 16:08:01,238] INFO Kare akışı dinleniyor (Edge-AI modu)...
[2026-11-29 16:08:01,238] WARNING ALARM: Baret ihlali tespit edildi
[2026-11-29 16:08:01,238] WARNING ALARM: Yasak bölge ihlali: Pres Hattı
[2026-11-29 16:08:01,239] INFO Özet: 50 kare, 2 alarm, ortalama gecikme 0.04 ms
```

Buradaki gecikme yalnızca analiz mantığına aittir (simüle tespitler); gerçek bir modelin çıkarım süresini içermez. Ayrıntı: [projects/edge-sentinel](projects/edge-sentinel/README.md)

</details>

<details>
<summary><b>🛡 Siber-Akıncı</b> — örnek çıktı</summary>

```text
$ python projects/siber-akinci/agent.py
35 log satırı incelendi, 35 olay ayrıştırıldı, 6 gerçek tehdit raporlandı.
[CRITICAL] 203.0.113.45    T1110      8 başarısız denemenin ardından 'admin' hesabına başarılı giriş
           -> Hesabı kilitle, oturumları sonlandır, parolayı sıfırla ve IP'yi engelle.
[HIGH    ] 192.0.2.88      T1083      Dizin gezinme (path traversal) denemesi (1 istek)
           -> IP'yi WAF'ta engelle ve hedef uç noktanın girdi doğrulamasını denetle.
[HIGH    ] 192.0.2.88      T1190      SQL injection denemesi (2 istek)
           -> IP'yi WAF'ta engelle ve hedef uç noktanın girdi doğrulamasını denetle.
[HIGH    ] 192.0.2.99      T1059.007  XSS denemesi (1 istek)
           -> IP'yi WAF'ta engelle ve hedef uç noktanın girdi doğrulamasını denetle.
... (6 bulgunun ilk 4'ü gösterilmiştir)
```

Parolasını bir kez yanlış yazıp giren kullanıcı veya anahtarla giren servis hesabı raporlanmaz. Ayrıntı: [projects/siber-akinci](projects/siber-akinci/README.md)

</details>

<details>
<summary><b>⚡ Q-Optimize</b> — örnek çıktı</summary>

```text
$ python projects/q-optimize/optimizer.py
Saat   Tarife  Yük  Aksiyon  Aktif / Uykuda
03:00  0.08    150 Uyut     ####....
05:00  0.08    183 Uyut     ##......
09:00  0.15    400 Uyandır  #####...
15:00  0.15    650 Sabit    #######.
20:00  0.28    465 Uyut     #####...
23:00  0.12    275 Uyut     ###.....
... (24 saatin 6'sı gösterilmiştir)
```

Ajan gece yük düşükken sunucuları uyutur, sabah yük artmadan uyandırır. Ayrıntı: [projects/q-optimize](projects/q-optimize/README.md)

</details>

<a id="projeleri-calistirma"></a>
### Projeleri Çalıştırma

Her proje, ek paket kurmadan (yalnızca Python 3.10+ standart kütüphanesiyle) çalışan bir referans implementasyon içerir:

```bash
git clone https://github.com/bahattinyunus/Autonomous-Founders.git
cd Autonomous-Founders

# Birleşik Kurucu CLI ile tüm araçlar:
python scripts/founder_cli.py doctor
python scripts/founder_cli.py scan --markdown
python scripts/founder_cli.py roi --scenario Edge-Sentinel --markdown
python scripts/founder_cli.py sizer --cameras 4 --fps 15 --llm-b 7 --fanless

# Projeleri doğrudan veya CLI üzerinden çalıştırma:
python projects/edge-sentinel/main.py --seed 1 --simulate-hazards
python projects/siber-akinci/agent.py --firewall ufw
python projects/q-optimize/optimizer.py --telemetry projects/q-optimize/samples/datacenter_telemetry.csv --benchmark
```

| Proje | Şu an çalışan | Henüz yok |
| :--- | :--- | :--- |
| Edge-Sentinel | KKD, yasak bölge, düşme ve hareketsizlik algılama, JSONL olay kaydı, alarm bastırma | Eğitilmiş saha KKD ağırlıkları, Jetson üzerinde gerçek TensorRT gecikme ölçümü |
| Siber-Akıncı | SSH/web loglarında brute-force, SQLi, traversal, XSS, command injection, SSRF, keşif; `iptables`/`ufw`/`nftables`/`fail2ban` kural üretimi; ArcSight CEF + canlı akış (`follow_lines`); yerel Ollama özeti | Doğrudan SIEM soket/ajan entegrasyonu |
| Q-Optimize | CSV telemetri + PUE soğutma profili, Q-Learning & Double Q-Learning ve reaktif eşik politikası kıyaslaması | Canlı DCIM/IPMI donanım kontrolü, PPO/DQN sinir ağı politikası |

Testler ve lint:

```bash
pip install -r requirements-dev.txt
pytest -q && ruff check .
```

Müfredatın hedeflediği tam yığın (torch, ultralytics, transformers, stable-baselines3...) için: `pip install -r requirements.txt`

---

<a id="bolum-5"></a>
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

<a id="maksimler"></a>
## 🗡 Kurucu Maksimleri

> **"Sahada terlemeyen kod, laboratuvarda halüsinasyon görür."**

> **"Müşterinin faturası, yatırımcının çekinden daha değerlidir."**

> **"Zeka uçta başlar, irade kurucuda biter."**

> **"Mükemmeliyetçilik, analitik felcin kibar adıdır."**

> **"Bulut başkasının bilgisayarıdır."**

Tamamı: [Epistemik Teknoloji Felsefesi Manifestosu](manifesto/manifesto.md)

---

<a id="repo-yapisi"></a>
## 🗂 Repo Yapısı

```text
Autonomous-Founders/
├── README.md                      # Müfredatın kendisi (bu dosya)
├── manifesto/
│   └── manifesto.md               # Epistemik Teknoloji Felsefesi (8 bölüm, 10 maksim)
├── guides/
│   ├── entrepreneurship-curriculum.md   # 12 haftalık saha icra el kitabı
│   ├── opportunity-scanning.md          # 5 kriterli fırsat tarama rubriği & mülakat matrisi
│   ├── poc-case-studies.md              # 3 B2B PoC vaka şablonu + mutabakat tutanağı
│   ├── b2b-sales-playbook.md            # B2B satış, itiraz yönetimi & fiyatlandırma el kitabı
│   └── edge-field-engineering.md        # Saha kurulum, PoE/UPS, termal tasarım & SAT protokolü
├── assets/                        # Nano Banana AI görselleri (PNG) + SVG bannerlar
├── scripts/
│   ├── founder_cli.py             # Birleşik Otonom Kurucu CLI (doctor/scan/audit/roi/price/sizer/...)
│   ├── opportunity_scanner.py     # Ağırlıklı B2B fırsat puanlama + aksiyon önerisi
│   ├── opportunities.json         # Varsayılan 8 kalemlik B2B fırsat havuzu
│   ├── poc_readiness_audit.py     # 7 kapılı saha PoC hazırlık ve risk denetçisi
│   ├── poc_roi_calculator.py      # PoC öncesi/sonrası ROI, NPV ve geri ödeme hesaplayıcı
│   ├── poc_scenarios.json         # PoC ROI senaryo tanımları
│   ├── b2b_pricing_modeler.py     # Hibrit / HaaS / Tasarruf Paylaşımı B2B teklif modelleyici
│   ├── edge_hardware_sizer.py     # Uç donanım boyutlandırma ve Bulut-Uç 36 ay TCO
│   ├── hardware_catalog.json      # Uç donanım kataloğu (8 cihaz profili)
│   ├── render_3d_visuals.py       # WebGL2 raymarching ile 3B görsel üretici
│   └── generate_visuals.py        # İsteğe bağlı Gemini (Nano Banana) görsel üretici
├── projects/
│   ├── README.md                  # Uygulamalı Deep-Tech projeleri özeti
│   ├── edge-sentinel/             # İş güvenliği: KKD, yasak bölge, düşme & hareketsizlik
│   ├── siber-akinci/              # Log analizi, firewall kural üretimi & SIEM CEF
│   └── q-optimize/                # CSV telemetri + Q-Learning / Double Q-Learning
├── deploy/                        # Air-gapped Docker Compose, Dockerfiles & systemd servisi
├── tests/                         # 80+ pytest birim ve entegrasyon testi
├── .github/workflows/ci.yml       # Her push'ta ruff + pytest
├── .dockerignore                  # Docker build bağlamı dışlama kuralları
├── .gitignore
├── LICENSE
├── pyproject.toml
├── requirements.txt               # Müfredatın hedeflediği tam yığın
└── requirements-dev.txt           # pytest + ruff + pyyaml
```

---

<a id="yol-haritasi"></a>
## 🧱 Yol Haritası

- [x] Müfredat (12 hafta detaylı el kitabı), genişletilmiş manifesto ve saha rehberleri
- [x] Üç proje için bağımlılıksız çalışan referans implementasyonlar
- [x] Fırsat puanlama, PoC hazırlık denetimi (`audit`), PoC ROI/NPV, B2B teklif modelleme (`price`), uç donanım TCO ve birleşik CLI
- [x] B2B satış / itiraz yönetimi el kitabı ve uç donanım saha mühendisliği (SAT) rehberi
- [x] Edge-Sentinel: düşme ve hareketsizlik algılama + JSONL olay kaydı + vardiya özet raporu (`--report-json`)
- [x] Siber-Akıncı: canlı akış (`follow_lines`), otomatik firewall kural üretimi, ArcSight CEF ve MITRE Markdown raporu (`--report-md`)
- [x] Q-Optimize: CSV telemetri + PUE soğutma profili, Double Q-Learning kıyaslaması ve karbon/plan dışa aktarma (`--export-plan`)
- [x] Air-gapped Docker Compose, root'suz Dockerfile'lar ve Jetson/Ubuntu `systemd` şablonu
- [x] 3 referans B2B PoC vaka kurgusu ve mutabakat tutanağı şablonu
- [x] 80+ pytest testi ve GitHub Actions CI
- [ ] Edge-Sentinel: eğitilmiş saha KKD ağırlıkları ve Jetson üzerinde gerçek TensorRT gecikme ölçümü
- [ ] Q-Optimize: canlı IPMI/DCIM güç kontrolü ve PPO/DQN karşılaştırması

---

<a id="sozluk"></a>
## 📖 Sözlük

| Terim | Anlamı |
| :--- | :--- |
| **Air-gapped** | İnternete veya dış ağlara bağlı olmadan çalışan sistem. |
| **Alaylı** | Diplomayla değil, sahada yaparak öğrenen geliştirici. |
| **B2B / B2C** | Kurumdan kuruma / kurumdan son kullanıcıya satış. |
| **Bootstrapping** | Yatırım almadan, müşteri geliriyle büyüme. |
| **CAC** | Müşteri edinme maliyeti (Customer Acquisition Cost). |
| **Deep-Tech** | Değeri arayüzden değil, mühendislik ve bilimsel derinlikten gelen teknoloji. |
| **Edge / Uç** | Verinin doğduğu yerdeki cihaz; karar orada verilir. |
| **False-positive** | Gerçekte tehdit olmayan olay için üretilen yanlış alarm. |
| **KKD** | Kişisel koruyucu donanım (baret, yelek...). |
| **KVKK / GDPR** | Kişisel verilerin korunmasına dair Türkiye ve AB mevzuatı. |
| **MVP** | Müşterinin sorununu çözen, çalışan en küçük ürün. |
| **OODA** | Gözlemle, konumlan, karar ver, harekete geç döngüsü. |
| **PoC** | Kavram kanıtı; fikrin müşteri sahasında kısa süreli denemesi. |
| **RL** | Pekiştirmeli öğrenme; ajanın ödül sinyaliyle politika öğrenmesi. |
| **ROI** | Yatırımın geri dönüşü. |
| **SIEM / SOC** | Güvenlik olay yönetim sistemi / güvenlik operasyon merkezi. |
| **SLA** | Hizmet seviyesi taahhüdü; Q-Optimize'da "karşılanamayan yük" bunu ölçer. |
| **Ölüm Vadisi** | Ürün var ama henüz gelir yokken girişimlerin çoğunun battığı dönem. |

---


<a id="sss"></a>
## ❓ Sık Sorulan Sorular

<details>
<summary><b>GPU'm veya Jetson'ım yok, projeleri çalıştırabilir miyim?</b></summary>

Evet. Varsayılan modların hepsi yalnızca Python standart kütüphanesiyle, sıradan bir dizüstünde çalışır. GPU ve uç donanım, Edge-Sentinel'in kamera + YOLO modu gibi gerçek saha kurulumları için gerekir.

</details>

<details>
<summary><b>Bu projeler üretime hazır mı?</b></summary>

Hayır. Bunlar fikri kanıtlayan referans implementasyonlardır: Edge-Sentinel simüle tespitlerle, Q-Optimize sentetik yük profiliyle doğrulanmıştır; Siber-Akıncı'da tespiti kurallar yapar, yerel LLM yalnızca özetler. Sahaya çıkmadan önce kendi verinle doğrulaman gerekir.

</details>

<details>
<summary><b>Neden B2C değil de B2B?</b></summary>

Çünkü B2B'de acı ölçülebilir ve bütçesi vardır. Fırsat tarayıcıdaki örnek tabloda "sohbet botu arayüzü" satırının neden en altta kaldığına bak: erişim kolay, ama acı, bütçe ve savunulabilirlik düşük.

</details>

<details>
<summary><b>"Alaylı" olmak ne demek, diploma şart mı?</b></summary>

Değil. Bu müfredatın ölçütü sertifika değil, çalışan repo ve çözülen problemdir.

</details>

---

<a id="katki"></a>
## 🤝 Katkıda Bulunma

Bu repo, girişimcilik ruhuna sahip geliştiriciler, donanım mühendisleri ve sistem mimarları için açık uçlu bir vizyon belgesidir. Yeni otonom sistem mimarileri, B2B pazarlama taktikleri veya Deep-Tech fırsatları eklemek isterseniz Pull Request (PR) atmaktan çekinmeyin.

Katkı adımları:

1. Repoyu fork'la ve bir dal aç: `git checkout -b ozellik/yeni-fikir`
2. Değişikliğini yap; kod eklediysen testini de ekle.
3. `pytest -q && ruff check .` temiz geçsin.
4. Pull Request aç ve çözdüğün **saha problemini** bir cümleyle anlat.

## 📄 Lisans

[MIT](LICENSE) — kullan, değiştir, sahaya sür.

---

<div align="center">

**Maintainer:** B. Yunus ÇETİN

*AI Researcher & Developer | Epistemic Technology Philosophy*

⭐ Bu müfredat işine yaradıysa repoya bir yıldız bırak.

*Autonomous-Founders — Zeka uçta başlar, irade kurucuda biter.*

</div>

---

<!-- ARAT-DYNAMICS-BRAND -->
<div align="center">

<h3>Autonomous Founders — ROBOTİK</h3>

<p>
  <i>Otonom sistemler ve gerçek dünya mühendisliği için geliştirilen robotik çözüm.</i>
</p>

<p>
  <a href="https://github.com/ARAT-DYNAMICS">
    <img src="https://img.shields.io/badge/ARAT_DYNAMICS-ENGINEERING-0B1F3A?style=for-the-badge" alt="Arat Dynamics Engineering" />
  </a>
  <a href="https://github.com/bahattinyunus/Autonomous-Founders#readme">
    <img src="https://img.shields.io/badge/PROJECT%20FOCUS-ROBOT%C4%B0K-C8102E?style=for-the-badge" alt="PROJECT FOCUS: ROBOTİK" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/OPEN_SOURCE-ARAT_DYNAMICS-1E293B?style=for-the-badge" alt="Open source by Arat Dynamics" />
  </a>
</p>

<p>
  <strong>Building What Comes Next</strong><br/>
  <sub>Tasarım &amp; Mühendislik: <a href="https://github.com/ARAT-DYNAMICS"><strong>Arat Dynamics</strong></a> &nbsp;·&nbsp; <a href="https://github.com/bahattinyunus"><strong>Bahattin Yunus ÇETİN</strong></a></sub>
</p>

<p>
  <sub><a href="https://github.com/bahattinyunus/Autonomous-Founders#readme">↑ Başa Dön</a></sub>
</p>

</div>
<!-- /ARAT-DYNAMICS-BRAND -->
