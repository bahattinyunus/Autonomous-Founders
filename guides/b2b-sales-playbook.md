# B2B Deep-Tech Satış, İtiraz Yönetimi ve Fiyatlandırma El Kitabı

Bu rehber, otonom sistemler ve Edge-AI ürünleri geliştiren teknik kurucuların **ilk fatura** ve **tekrarlanabilir B2B satış** sürecini yönetmesi için hazırlanmıştır. Müfredatın [Bölüm 3](../README.md#bolum-3) ve [PoC Vaka Şablonları](poc-case-studies.md) doktrinini saha müzakeresi düzeyine indirger.

---

## 1. B2B Karar Mekanizması: Üç Farklı Şapka

Sanayi veya kurumsal bir müşteride tek bir "müşteri" yoktur; aynı anda üç farklı onay kapısı vardır:

| Rol | Neye bakar? | En büyük korkusu | Ona ne vermelisin? |
| :--- | :--- | :--- | :--- |
| **Ekonomik Alıcı** (Genel Müdür / CFO / Fabrika Sahibi) | Nakit akışı, geri ödeme süresi, duruş/enerji faturası | Bütçenin boşa gitmesi ve görünmeyen gizli maliyetler | [`poc_roi_calculator.py`](../scripts/poc_roi_calculator.py) "Öncesi / Sonrası" raporu + 3 teklif paketi |
| **Teknik / Operasyon Alıcısı** (Bakım / İSG / SOC Müdürü) | Günlük iş yükünün azalması, yanlış alarm oranı | Sahada sürekli arıza çıkaran, ek mesai yaratan kırılgan kutu | Canlı demo yerine 7–14 günlük saha PoC'si ve sade alarm akışı |
| **Veto Sahibi** (IT / Bilgi Güvenliği / Hukuk) | Ağ güvenliği, KVKK/GDPR, erişim yetkileri | Dışarıya veri sızması, üretim ağının durması | Air-gapped mimari, salt-okunur entegrasyon, sıfır bulut bağımlılığı |

> **Altın Kural:** Teknik alıcıyı ikna edip veto sahibini (IT/OT) atlayan kurucu, PoC'yi kazansa bile sözleşme masasında 6 ay bekler. İlk hafta IT/OT ile tek sayfalık mimari diyagramını paylaşın.

---

## 2. İlk Temas ve Saha Ziyareti Senaryosu

Soğuk aramada veya OSB ziyaretinde "Yapay zeka / derin öğrenme satıyoruz" cümlesi kapıyı kapatır. Doğrudan **ölçülebilir acı** üzerinden girin:

- **Yanlış Açılış:** *"Fabrikanız için YOLOv8 tabanlı akıllı kamera sistemi geliştirdik, demo yapabilir miyiz?"*
- **Doğru Açılış:** *"Geçen ay pres hattınızda yaşanan plansız duruşların ve İSG ramak kala kayıtlarının saatlik maliyetini ölçtük; mevcut kameralarınıza internete çıkmayan küçük bir kutu bağlayıp 14 günde bu kaybı %30 düşürüp düşüremediğimizi kendi sayacınızla test edebilir miyiz?"*

---

## 3. En Sık Gelen 6 B2B İtiraz ve Karşı Hamleler

| # | Müşteri İtirazı | Gerçek Sebep | Karşı Hamle ve Kanıt |
| :-: | :--- | :--- | :--- |
| 1 | **"Bütçemiz yıl sonuna kadar kapalı."** | CapEx onayı zor, harcama kalemi yok | **HaaS (Sıfır CapEx)** veya **Tasarruf Paylaşımı** modeline geç (`founder_cli.py price`). Faturayı OPEX/bakım bütçesinden kestir. |
| 2 | **"Görüntülerimiz / loglarımız dışarı çıkamaz."** | KVKK, ticari sır, müşteri denetimi | Air-gapped Docker Compose / yerel Jetson mimarisini göster; ağ kablosunu çıkarıp canlı test teklif et. |
| 3 | **"Daha önce bir girişimle denedik, yürümedi."** | Önceki ekip bulut API'si ile gecikme/yanlış alarm üretti | 14 günlük kapsamı dondurulmuş PoC teklif et; başarı metriği tutmazsa ücret talep etme. |
| 4 | **"IT ekibimiz yeni cihaz bağlanmasına izin vermiyor."** | Kurumsal ağa yabancı cihaz riski | Fiziksel olarak izole (VLAN / air-gapped) veya yalnızca pasif SPAN/mirror port dinleyen kurulum öner. |
| 5 | **"Fiyatınız pahalı."** | Değer para birimine çevrilmemiş | Fiyatı maliyetle değil, müşterinin aylık kaybıyla kıyasla (ROI < 6 ay ve > 3x getiri tablosu sun). |
| 6 | **"Bizim kendi ekibimiz bunu içeride yazar."** | Mühendislik egosu / zaman maliyeti körlüğü | 6 aylık mühendislik maaş maliyeti + saha bakım yükünü göster; ilk yıl TCO avantajını kanıtla. |

---

## 4. Üç Ticari Fiyatlandırma Modeli (`b2b_pricing_modeler.py`)

Tek bir fiyat vermek "Al ya da bırak" ikilemi yaratır. CFO masasına daima **3 seçenekli** bir teklif matrisiyle oturun:

```bash
python scripts/founder_cli.py price \
  --hardware 90000 --setup 35000 --support 6000 \
  --client-savings 120000 --months 12 --markdown
```

1. **Hibrit (CapEx + Aylık SaaS):** Donanım ve kurulum bedeli peşin alınır; kurucunun ilk gün nakit çıkışı sıfırlanır. Aylık abonelik düzenli tekrarlayan gelir (MRR) sağlar.
2. **HaaS (Hizmet Olarak Donanım — Sıfır CapEx):** Donanım kurucuda kalır, müşteri tek kuruş ilk yatırım yapmadan aylık hizmet bedeli öder. CapEx bütçesi kilitli fabrikalarda en hızlı kapanan modeldir.
3. **Tasarruf Paylaşımı (Outcome-Based):** Yalnızca kurulum ücreti peşin alınır; sistemin kanıtladığı aylık tasarrufun %20–%30'u fatura edilir. Q-Optimize gibi elektrik faturasından doğrudan ölçülen projelerde ikna bariyerini sıfırlar.

---

## 5. PoC'den Yıllık Sözleşmeye Kapanış Protokolü

1. **PoC Başlamadan Önce Kapanış Tarihini Takvime İşle:** 14. günün saat 14:00'ünde "Öncesi / Sonrası Değerlendirme Toplantısı"nı 1. günden davet olarak gönderin.
2. **Aynı Toplantıda Pilot Sözleşmesini Masaya Koy:** Başarılı PoC raporuyla birlikte 12 aylık ticari teklifi (Hibrit / HaaS / Paylaşım) aynı sunumun son slaydında verin.
3. **Referans Maddesiyle İndirim Ver:** Fiyat indirimi istendiğinde asla karşılıksız indirim yapmayın; *"İlk 3 ay %15 indirim karşılığında 2 benzer OSB tesisine referans araması ve anonim vaka çalışması"* isteyin.
