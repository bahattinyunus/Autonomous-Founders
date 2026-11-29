# Saha PoC Vaka Analizleri ve Uygulama Şablonları

> **Önemli Not:** *Bu belgedeki üç vaka, saha PoC sürecinin nasıl kurgulanacağını ve raporlanacağını gösteren referans senaryo şablonlarıdır.* Rakamlar, saha kısıtları ve mimari kararlar; endüstriyel üretim, kapalı ağ (air-gapped) siber güvenlik ve veri merkezi enerji optimizasyonu projelerinde karşılaşacağınız gerçek mühendislik koşullarını modellemek üzere yapılandırılmıştır.

---

## PoC Felsefesi: 14 Günde Kanıt, Sıfır Üretim Kesintisi

Kurumsal müşteriye kalın sunum dosyaları satamazsınız; yalnızca kendi verisiyle kendi sahasında kanıtlanmış sonucu satabilirsiniz. Başarılı bir saha PoC (Proof of Concept) süreci üç temel kurala dayanır:

1. **Mevcut Üretime Sıfır Risk:** Sistem ilk gün asla hattı durdurmaz veya sunucu kapatmaz; önce paralel/gölge modda çalışarak güven inşa eder.
2. **Sıfır Bulut ve Sıfır Altyapı Dayatması:** Müşteriden yeni kablo çekmesini veya güvenlik duvarında dış port açmasını istemek PoC'yi aylar süren IT onaylarına hapseder. Mevcut RTSP, syslog veya SNMP/Prometheus akışına yerel bir kutuyla bağlanılır.
3. **Önceden İmzalanmış Tek Sayfalık Kabul Eşiği:** Deneme başlamadan önce hangi metriğin "başarı" sayılacağı yazılı olarak dondurulur; kapsam kaymasına (scope creep) izin verilmez.

---

## Vaka 1: Otomotiv Yan Sanayi Pres Hattında Edge-Sentinel (14 Günlük PoC)

### 1. Saha Problemi ve Başlangıç Durumu
Organize sanayi bölgesinde 3 vardiya çalışan bir otomotiv sac şekillendirme tesisinde, 400 tonluk eksantrik pres hattında iki kritik kayıp yaşanmaktadır:
- Sac levhanın kalıp içinde milimetrik kayması veya parça çapağının kalıpta kalması sonucu ayda ortalama 2 kez kalıp hasarı ve toplam **14 saat plansız duruş** oluşmaktadır.
- Gece vardiyasındaki görsel kontrol yorgunluğu nedeniyle yüzey yırtığı olan parçalar bir sonraki kaynak istasyonuna geçmekte, aylık hurda ve yeniden işleme maliyeti artmaktadır.
- Fabrika yönetimi üretim görüntülerinin tesis dışına (buluta) çıkmasına ticari sır ve müşteri denetimleri nedeniyle kesin olarak karşıdır.

### 2. Saha Kurulumu ve Mimari (Bulut Yok)
Üretim hattını durdurmadan 3 saatlik vardiya değişim aralığında kurulum tamamlanmıştır:
- **Uç Donanım:** Pano içine DIN ray aparatıyla monte edilen, fansız endüstriyel muhafazalı **1 adet NVIDIA Jetson Orin Nano (8 GB)** kutusu.
- **Görüntü Kaynağı:** Kalıp çıkışını ve tehlikeli bölgeyi zaten izleyen mevcut **2 MP PoE IP kameradan RTSP akışı** yerel switch üzerinden salt okunur olarak alınmıştır (ek kamera maliyeti sıfır).
- **Ağ ve Gizlilik:** Dış internet bağlantısı yoktur. Görüntüler RAM üzerinde işlenir; yalnızca anomali anına ait 5 saniyelik kırpılmış kareler yerel NVMe diske kaydedilir.
- **14 Günlük İşleyiş:** İlk 4 gün yalnızca kayıt ve eşik kalibrasyonu yapılmış, kalan 10 günde operatör masasına konulan yerel uyarı ekranı ve ışıklı ikaz kulesi üzerinden canlı doğrulama gerçekleştirilmiştir.

### 3. Öncesi ve Sonrası Metrik Tablosu (14 Günlük Ölçüm)

| Performans Metriği | PoC Öncesi (Manuel / Mevcut Durum) | PoC Sonrası (Edge-Sentinel 14. Gün) | Değişim / Etki |
| :--- | :--- | :--- | :--- |
| **Uçtan Uca Tespit Gecikmesi** | İnsan tepkisi: `1.5 - 4.0 saniye` (çoğunlukla vuruş sonrası) | `34 ms` (RTSP okuma + TensorRT çıkarım + sinyal) | Anlık kalıp koruma penceresi içinde |
| **Kritik Yüzey/Konum Hatası Yakalama** | `%74` (gece vardiyasında `%62`'ye düşüyor) | `%93.4` (3 vardiyada sabit performans) | Kaçan kusurlu parçada `%74` azalma |
| **Tehlikeli Bölge İhlali Tespiti** | Yalnızca fiziki ışık bariyeri (kör noktalı) | `%98.1` (el/gövde yönelimi erken uyarısı) | Kör nokta kaynaklı İSG riskinin kapanması |
| **Vardiya Başına Yanlış Alarm** | Ölçülmüyor (operatör görsel takibi) | İlk 3 gün `7.2`, kalibrasyon sonrası `1.1 / vardiya` | Operatör güven eşiğinin (`<= 2`) altında |
| **Bulut / Dış Bant Genişliği Tüketimi** | Yok (ancak kayıtlar incelenemiyor) | `0 MB / gün` (%100 yerel işleme) | IT güvenlik onay süresi 1 güne indi |
| **Projeksiyon: Aylık Kayıp Etkisi** | `~380.000 TL / ay` (duruş + hurda) | Beklenen `~135.000 TL / ay` net kayıp önleme | Yatırım geri dönüş süresi `< 3 ay` |

### 4. Öğrenilen Saha Dersleri
- **Işık Parlaması ve Yağlı Yüzey Yansıması:** Laboratuvarda kusursuz çalışan model, sahadaki ilk gün saat 14:30'da çatı pencerelerinden vuran güneş ışığının yağlı sac üzerinde parlaması nedeniyle art arda yanlış "yüzey yırtığı" alarmı üretti. Çözüm olarak modeli yeniden eğitmek yerine kamera pozlama süresi (shutter/exposure) sabitlendi, lens önüne düşük maliyetli **lineer polarize filtre** takıldı ve kalıp dışı parlak bölgeler statik ROI maskesiyle devre dışı bırakıldı. Yanlış alarmlar aynı gün `%80` düştü.
- **Operatör Direnci ("Bizi mi İzliyorsunuz?" Kaygısı):** İkinci gün gece vardiyasında kameranın önüne bez asıldığı fark edildi. Operatörler sistemin mola sürelerini yönetime raporlayacağından endişe ediyordu. Vardiya amiri ve operatörlerle 15 dakikalık şeffaf bir saha demosu yapıldı: Ekranda insan yüzlerinin ve bedenlerinin gerçek zamanlı bulanıklaştırıldığı (privacy mask), sistemin yalnızca kalıp içi sac konumuna baktığı gösterildi. Ayrıca ekran dilindeki "Operatör Hatası" ifadesi **"Hat Koruma Uyarısı"** olarak değiştirildi; operatörler sistemi rakip değil yardımcı olarak benimsedi.

---

## Vaka 2: Savunma Alt Yüklenicisinde Air-Gapped Siber-Akıncı (10 Günlük PoC)

### 1. Saha Problemi ve Başlangıç Durumu
Hassas mekanik ve gömülü alt sistem üreten 180 çalışanlı bir savunma sanayi alt yüklenicisi, üretim ve Ar-Ge ağını fiziksel olarak internetten izole (**Air-Gapped**) işletmektedir:
- İç ağdaki güvenlik duvarları, aktif dizin sunucuları, dosya sunucuları ve 60'tan fazla iş istasyonu günde ortalama **24.500 satır ham log** üretmektedir.
- Tesiste siber güvenlikle de ilgilenen yalnızca 1 sistem yöneticisi vardır; bulut tabanlı EDR/SIEM veya dış API tabanlı yapay zeka servislerinin kullanımı tesis güvenlik yönergesiyle kesin olarak yasaktır.
- Günlük binlerce log satırı arasında USB bellek denemeleri, mesai dışı yetki yükseltme girişimleri ve yanlış yapılandırılmış servis hataları gürültü içinde kaybolmakta, denetim öncesi log incelemesi günler sürmektedir.

### 2. Saha Kurulumu ve Mimari (Air-Gapped)
Tesis içine hiçbir taşınabilir disk sokulmadan, müşteri IT ekibinin sağladığı tek kullanımlık optik medya (DVD/SHA-256 doğrulamalı imaj) üzerinden kurulum yapılmıştır:
- **Yerel Donanım:** Müşterinin mevcut sunucu odasındaki atıl bir **1U yerel sunucu (32 GB RAM, 1x RTX A2000 12 GB GPU)** üzerine konteynerize Siber-Akıncı paketi kuruldu.
- **Veri Toplama:** Mevcut merkezi rsyslog/Windows Event Collector sunucusundan **UDP 514 salt okunur log kopyası (log forwarding)** alındı; hiçbir uç cihaza ajan (agent) kurulmadı.
- **İki Katmanlı İşleme Hattı:**
  1. Deterministik kural ve frekans motoru ile bilinen rutin sistem mesajlarının elenmesi ve olayların zaman penceresinde gruplanması.
  2. Kuantize edilmiş yerel dil/anomali modelinin yalnızca şüpheli olay kümelerini analiz ederek Türkçe kök neden özeti ve aciliyet skoru üretmesi.

### 3. Öncesi ve Sonrası Metrik Tablosu (10 Günlük Ölçüm)

| Performans Metriği | PoC Öncesi (Ham Syslog / Manuel İnceleme) | PoC Sonrası (Siber-Akıncı 10. Gün) | Değişim / Etki |
| :--- | :--- | :--- | :--- |
| **Günlük Ham Log Hacmi** | `~24.500 satır / gün` | `~24.500 satır / gün` (tamamı yerelde işlendi) | `%100` log kapsaması |
| **Analistin Önüne Düşen Günlük Uyarı** | `~410 ham kural uyarısı / gün` | `9 önceliklendirilmiş vaka kartı / gün` | **Yanlış alarm / gürültü eleme oranı: `%97.8`** |
| **Kritik Olay Fark Etme Süresi (MTTD)** | `2 - 5 gün` (haftalık manuel taramada) | `4.2 dakika` (yerel panel + dahili e-posta) | Gerçek zamanlı iç tehdit görünürlüğü |
| **Günlük Log İnceleme Eforu** | `~2.5 saat / gün` (çoğu yarım kalıyor) | `18 dakika / gün` (Türkçe özet kartlarıyla) | Sistem yöneticisine günde `>2 saat` kazanım |
| **Gerçek Güvenlik Bulgusu (10 Günde)** | Gözden kaçan rutin uyarılar | `3 somut bulgu` (mesai dışı SMB taraması, yetkisiz USB, takılı kalmış servis hesabı) | Denetim öncesi kritik açıkların kapatılması |
| **Dış Ağ / İnternet Trafiği** | `0 byte` (Zorunlu kısıt) | `0 byte` (Fiziksel olarak kablosuz/internetsiz) | Tesis güvenlik yönergesine `%100` uyum |

### 4. Yanlış Alarm Eleme Analizi ve Saha Dersleri
- **Gece Yedekleme ve Antivirüs Tarama Fırtınası:** PoC'nin ilk gecesi saat 01:00 ile 02:30 arasında dosya erişim loglarının patlaması nedeniyle sistem 42 adet "Fidye Yazılımı / Toplu Dosya Okuma Şüphesi" uyarısı üretti. Ertesi sabah sistem yöneticisiyle yapılan 20 dakikalık oturumda planlı yedekleme sunucusu IP'si ve imzalı bakım görevleri zamana bağlı **bağlamsal beyaz listeye (contextual baseline)** alındı; yanlış alarm eleme oranı `%89`'dan **`%97.8`** seviyesine çıktı.
- **Kara Kutu Skor Yerine Kanıt Satırı Gösterme:** Güvenlik uzmanı yalnızca "Risk Skoru: 88/100" yazan çıktılara güvenmedi. Her vaka kartının altına modelin kararına dayanak olan **ham 3-5 log satırı ve ilgili makine/kullanıcı adı** doğrudan eklendiğinde doğrulama süresi dakikalardan saniyelere indi.

---

## Vaka 3: Bölgesel Veri Merkezinde Q-Optimize (14 Günlük Gölge Mod + Canlı PoC)

### 1. Saha Problemi ve Başlangıç Durumu
Anadolu'da KOBİ'lere, yerel e-ticaret firmalarına ve kurumsal yedekleme müşterilerine hizmet veren 60 kabinlik bölgesel bir veri merkezinde (Tier-II/III eşdeğeri) enerji maliyeti en büyük gider kalemidir:
- İş yükü gündüz `09:00 - 19:00` saatlerinde zirve yapmakta, gece `00:00 - 07:00` ve hafta sonlarında kapasite kullanımı `%22`'ye düşmektedir; buna rağmen sanallaştırma kümesindeki tüm fiziksel sunucular ve koridor soğutma fanları 7/24 yüksek güç profilinde çalışmaktadır.
- Operasyon ekibi müşteri **SLA (%99.95 erişilebilirlik)** anlaşmalarını ihlal etme korkusuyla hiçbir sunucuyu dinamik güç tasarrufuna veya uyku moduna almaya cesaret edememektedir.

### 2. İki Aşamalı Saha Kurgusu: Önce Gölge Mod, Sonra Kademeli Uyku Planı
Veri merkezi yöneticisinin haklı SLA kaygısını ortadan kaldırmak için PoC kesin iki faz halinde kurgulandı:

- **Faz 1 — Gölge Mod / Shadow Mode (Gün 1 - Gün 7):**
  - Q-Optimize motoru yalnızca salt okunur Prometheus, SNMP ve IPMI telemetrisini (CPU/RAM yükü, kabin giriş sıcaklığı, PDU anlık kW çekişi) dinledi; **hiçbir sunucuya veya soğutma ünitesine yazma/komut yetkisi verilmedi.**
  - Sistem her 15 dakikada bir iş yükü çizelgesini çözerek *"Şu an canlıda olsaydım Küme-B'deki 18 fiziksel düğümden 7'sini boşaltıp derin uyku durumuna alır, ani trafik artışında hangi 2 sıcak yedeği (warm-spare) devrede tutardım"* kararını kaydetti.
  - 7. günün sonunda gerçek trafik sıçramalarıyla simüle edilen kararlar karşılaştırıldı: Sıfır sanal makine kesintisi ve sıfır SLA aşımı matematiksel olarak kanıtlandı.
- **Faz 2 — Kademeli Canlı Mod / Staged Live Mode (Gün 8 - Gün 14):**
  - Yalnızca kritik olmayan iç test, yedekleme ve ikincil web iş yüklerini taşıyan **16 fiziksel sunuculuk pilot kümede** devreye alındı.
  - Güvenlik emniyeti olarak küme genelinde her zaman **en az `%30` anlık baş boşluğu (headroom)** bırakıldı; CPU ortalaması `%65`'i aştığı anda Wake-on-LAN / IPMI üzerinden 90 saniyede düğüm uyandırma kuralı aktif tutuldu.

### 3. Enerji (kWh) ve Maliyet Karşılaştırma Tablosu (16 Sunuculuk Pilot Küme + Koridor Soğutma Etkisi)

| Ölçüm Kalemi | PoC Öncesi Baz Ölçüm (7 Gün) | Faz 1: Gölge Mod Tahmini (Gün 1-7) | Faz 2: Canlı Mod Gerçekleşen (Gün 8-14) | Net Fark / Sonuç |
| :--- | :--- | :--- | :--- | :--- |
| **Pilot Küme Haftalık BT Tüketimi** | `1.612 kWh / hafta` | `1.295 kWh` (simüle edilen) | `1.318 kWh / hafta` | **`-%18.2` BT enerji tasarrufu** |
| **İlişkili Soğutma Yükü Tüketimi** | `645 kWh / hafta` | `530 kWh` (simüle edilen) | `542 kWh / hafta` | **`-%16.0` soğutma yükü düşüşü** |
| **Toplam Haftalık Tüketim (BT + Soğutma)** | `2.257 kWh / hafta` | `1.825 kWh / hafta` | `1.860 kWh / hafta` | Haftada **`397 kWh` net azalma** |
| **Gece Saatleri (01:00-06:00) Ortalama Güç** | `10.4 kW` | `6.8 kW` (tahmin) | `7.1 kW` (gerçekleşen) | Gece boşta tüketimde `-%31.7` düşüş |
| **SLA İhlali / Gecikme Aşımı** | `0 olay` | `0 olay` (doğrulama) | `0 olay` (canlıda sıfır kesinti) | `%100` SLA korunumu |
| **Pilot Küme Aylık Fatura Etkisi** *(4.8 TL/kWh)* | `~46.400 TL / ay` | `~37.500 TL / ay` | `~38.250 TL / ay` | Tek kümede **`~8.150 TL / ay`** tasarruf |
| **Tüm Tesise Yayılım Projeksiyonu (6 Küme)** | `~278.400 TL / ay` | — | `~229.500 TL / ay` | Tesis genelinde **`~48.900 TL / ay`** (`~586.800 TL / yıl`) |

### 4. Öğrenilen Saha Dersleri
- **Gölge Mod Satış Bariyerini Yıktı:** İlk toplantıda "Sunucularımızı otomatik kapatmanıza izin veremeyiz" diyen altyapı yöneticisi, 7 günlük gölge mod raporunda kendi gece trafiğinin saat 02:15'teki yedekleme pikesinde bile sistemin yedek kapasiteyi 15 dakika önceden uyandırdığını görünce canlı faza geçiş iznini bizzat imzaladı.
- **Agresif Aç-Kapa Yerine Kademeli Pencere (Hysteresis):** Sunucuları 5 dakikalık kısa düşüşlerde sürekli uyutup uyandırmak hem donanım ömrünü yorar hem de açılış anındaki ani akım (inrush power) nedeniyle tasarrufu eritir. Minimum uyku süresi **45 dakika** ve kademeli kapatma sınırı (saatte en fazla kümenin `%25`'i) uygulandığında hem donanım kararlılığı hem de net kWh kazancı korundu.

---

## Ek: Kopyalanabilir 1 Sayfalık "PoC Mutabakat ve Başarı Kriteri Tutanağı" Şablonu

Sahaya tek bir kablo bile çekmeden önce aşağıdaki şablonu doldurup müşteri karar vericisiyle karşılıklı imzalayın (veya kurumsal e-posta onayı alın). Bu belge, PoC sonunda yaşanabilecek *"Biz aslında başka özellik de bekliyorduk"* belirsizliğini tamamen ortadan kaldırır.

```markdown
# SAHA KAVRAM KANITLAMA (PoC) MUTABAKAT VE BAŞARI KRİTERİ TUTANAĞI

**Tarih:** [GG.AA.YYYY]  
**Müşteri Kurum:** [Müşteri Şirket Tam Unvanı ve Tesis/Hat Adı]  
**Çözüm Sağlayıcı:** [Girişim / Ekip Unvanı]  
**PoC Proje Kodu ve Adı:** [Örn: POC-2026-04 / Pres Hattı-2 Edge Kalıp ve Kalite Koruma]

---

## 1. Amaç ve Kapsam
Bu çalışmanın amacı, [Tesis / Hat / Sistem Adı] üzerinde yaşanan [Kısa Problem Tanımı: örn. plansız kalıp duruşu / log gürültüsü / gece enerji israfı] probleminin, mevcut üretime zarar vermeden yerel (Edge / On-Premise) mimariyle tespit ve optimize edilebildiğini saha verisiyle doğrulamaktır.

- **Kapsam İçi:** [Örn: Sadece Pres-2 çıkışındaki 1 adet mevcut RTSP kamera ve yerel uyarı ekranı.]
- **Kapsam Dışı (Dondurulmuş Sınır):** ERP/SAP entegrasyonu, mobil uygulama, geçmiş yılların veri göçü ve diğer üretim hatları bu PoC kapsamına dahil değildir; ticari fazda ele alınacaktır.

## 2. Takvim ve Çalışma Modu (Toplam: [10 / 14] Takvim Günü)
- **Başlangıç ve Kurulum Tarihi:** [GG.AA.YYYY]
- **Faz 1 — Gölge Mod ve Kalibrasyon ([X] Gün):** Sistem salt okunur çalışır; üretime/altyapıya müdahale etmez.
- **Faz 2 — Canlı Doğrulama ([Y] Gün):** Sistem belirlenen eşiklerle operatör/uzman uyarısı veya kontrollü aksiyon üretir.
- **Kapanış ve Sonuç Raporu Toplantısı:** [GG.AA.YYYY, Saat: SS:DD]

## 3. Altyapı, Veri Gizliliği ve Güvenlik Taahhüdü
1. Çözüm Sağlayıcı tarafından temin edilen test donanımı ([Donanım Modeli]) PoC süresince emanet olarak tesiste kalır.
2. İşlenen tüm görüntü, log ve sensör verileri **%100 tesis sınırları içinde** kalır; internet veya bulut ortamına ham veri çıkarılmaz.
3. Müşteri, kurulum gününe kadar [RTSP erişimi / salt okunur syslog portu / 220V priz ve saha refakatçisi] hazırlığını tamamlar.

## 4. Ölçülebilir Başarı ve Kabul Kriterleri
Aşağıdaki metriklerin tamamının sağlanması halinde PoC **teknik ve ticari olarak başarılı** kabul edilir:

| # | Başarı Kriteri / Metrik | Mevcut Baz Değer | PoC Kabul Eşiği (Hedef) | Ölçüm Yöntemi |
| :- | :--- | :--- | :--- | :--- |
| 1 | [Örn: Kritik hata / anomali yakalama oranı] | [%X veya Belirsiz] | [>= %85] | Vardiya kayıtları ile çapraz doğrulama |
| 2 | [Örn: Yanlış alarm / gürültü sıklığı] | [X adet / gün] | [<= 2 adet / vardiya] | Yerel sistem logları ve operatör teyidi |
| 3 | [Örn: Uçtan uca tepki gecikmesi / enerji tasarrufu] | [Mevcut değer] | [<= 50 ms / >= %15 kWh] | Otomatik zaman damgası / sayaç farkı |
| 4 | [Örn: Üretim / SLA kesintisi] | [0] | [0 kesinti] | Tesis operasyon raporu |

## 5. PoC Bedeli ve Başarı Sonrası Ticari Geçiş Mutabakatı
- **PoC Kurulum ve Saha Mühendislik Bedeli:** [Örn: 25.000 TL + KDV (Ticari sözleşme imzalandığında ilk faturadan mahsup edilir) / veya Taahhütlü PoC].
- **Ticari Geçiş Şartı:** Bölüm 4'teki kabul kriterlerinin sağlanması durumunda taraflar, kapanış toplantısını izleyen **15 iş günü** içinde [Örn: X TL tek seferlik donanım/devreye alma + Y TL/ay bakım ve lisans] bütçe çerçevesinde kalıcı sözleşme sürecini başlatmayı kabul eder. Kriterler sağlanamazsa test donanımı ek yükümlülük doğmaksızın sökülür.

---

**Müşteri Karar Vericisi**                              **Çözüm Sağlayıcı Temsilcisi**  
Ad Soyad / Unvan: ............................          Ad Soyad / Unvan: ............................  
Tarih ve İmza:                                          Tarih ve İmza:
```
