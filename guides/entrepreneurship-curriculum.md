# 12 Haftalık Deep-Tech ve B2B Girişimcilik İcra El Kitabı

Bu el kitabı, mühendislik kökenli kurucuların "alaylı" saha disipliniyle derin teknoloji (Deep-Tech) ve endüstriyel B2B pazarlarında nasıl ölçülebilir değer, çalışan uç sistem ve faturalanabilir gelir üreteceğini hafta hafta tanımlar. Müfredat teorik bir okuma listesi değil, doğrulanabilir çıktılara dayalı 12 haftalık bir icra protokolüdür.

## Çalışma Disiplini ve İcra Kuralları

Bu programı uygulayan her kurucu veya çekirdek ekip aşağıdaki dört değişmez çalışma kuralına tabidir:

1. **Her Hafta Sonunda Somut Kanıt Üretme Kuralı:** Her Cuma saat 18:00 itibarıyla dışarıdan bir gözün denetleyebileceği fiziksel veya dijital bir kanıt (görüşme tutanağı, çalışan kod, 24 saatlik stres testi logu, imzalı PoC raporu veya kesilmiş fatura) üretilmek zorundadır. "Araştırdık", "kafamızda netleşti" veya "mimariyi tartıştık" gibi soyut ifadeler teslim çıktısı sayılmaz.
2. **"Sahaya Çıkmayan Hafta Sıfır Haftadır" İlkesi:** Müşteri operatörüyle, fabrika/kurum sahasıyla, gerçek üretim verisiyle veya hedef uç donanımla doğrudan temas edilmeyen bir hafta takvimde geçmiş olsa bile müfredatta **sıfır hafta** kabul edilir. Yalnızca monitör başında geçen haftalarda müfredat sayacı ilerlemez; o hafta baştan tekrar edilir.
3. **Sayısal Geçiş Kapıları (Go / Pivot / Kill):** Her haftanın sonunda keskin ve ölçülebilir bir eşik bulunur. Eşiği geçen kurucu bir sonraki haftaya ilerler (**Go**), kısmi doğrulama alan kurucu kapsamı daraltarak haftayı tekrarlar (**Pivot**), eşik altında kalan kurucu ise batık maliyet yanılgısına kapılmadan problemi sonlandırır (**Kill**).
4. **Önce Kısıtlar, Sonra Kod:** Endüstriyel ve kurumsal sahalarda internet kesintisi, veri mahremiyeti (KVKK/GDPR), toz, titreşim, yüksek sıcaklık, eski PLC/SCADA protokolleri ve çok katmanlı satın alma süreçleri birer istisna değil, tasarımın başlangıç kısıtlarıdır.

### 12 Haftalık Faz Haritası

| Faz | Kapsam | Temel Odak | Faz Sonu Somut Kanıtı | Sayısal Çıkış Eşiği |
| :--- | :--- | :--- | :--- | :--- |
| **Faz 1** | Hafta 1–3 | Epistemik Zihniyet ve Problem Tespiti | Epistemik Filtre Raporu + Saha Tutanakları | Fırsat Skoru >= 70/100, Kayıp >= 25.000 USD/yıl |
| **Faz 2** | Hafta 4–6 | Mimariden Ürüne — Edge-Native İnşa | Uç Donanımda Çalışan MVP + Stres Logu | Çevrimdışı %100 Süreklilik, 24s Bellek Sızıntısı = 0 |
| **Faz 3** | Hafta 7–9 | Sahaya İniş, PoC ve Doğrulama | Müşteri Teyitli Canlı PoC ROI Raporu | 7 Gün Uptime >= %98, Doğrulanmış İyileşme >= %20 |
| **Faz 4** | Hafta 10–12 | B2B Satış, Nakit Akışı ve Ölçeklenme | İlk Ticari Fatura + `v1.0.0` Dağıtım Paketi | Brüt Marj >= %65, Yeni Saha Kurulumu <= 60 dk |

### Haftalık Standart İcra Ritmi

- **Pazartesi (Hipotez ve Randevu Kilitleme):** Haftalık hipotezin yazılması, ölçülecek metriğin tanımlanması ve saha görüşme/kurulum saatlerinin kesinleştirilmesi.
- **Salı – Çarşamba (Saha Teması ve Gözlem):** Fabrika, depo, operasyon merkezi veya müşteri ağında bizzat bulunarak veri toplama, kurulum veya operatör gözlemi yapılması.
- **Perşembe (Dar Kapsamlı Mühendislik İnşası):** Sahadan gelen gerçek kısıtlara göre terminalde çekirdek kodun, yapılandırmanın ve otomatik testlerin yazılması.
- **Cuma (Kanıt Arşivleme ve Kapı Kararı):** Teslim çıktısının depoya işlenmesi, sayısal eşik kontrolünün yapılması ve Go / Pivot / Kill kararının kayıt altına alınması.

---

## Faz 1: Epistemik Zihniyet ve Problem Tespiti (Hafta 1–3)

İlk fazın amacı tek satır ürün kodu yazmadan önce paranın, operasyonel acının ve yapısal verimsizliğin nerede biriktiğini kanıtlamaktır. Kimsenin fatura ödemeyeceği bir problemi kusursuz mühendislikle çözmek, teknik kurucuların bir numaralı batış nedenidir.

### Hafta 1: B2B vs B2C Analizi ve Endüstriyel Değer Zinciri

- **Odak & Teori:** Tüketici uygulamalarının dikkat ekonomisi ve yüksek müşteri edinme maliyeti (CAC) sarmalına karşılık; üretim, lojistik, enerji ve siber güvenlik gibi B2B dikeylerde plansız duruş (downtime), fire, iş güvenliği ve regülasyon cezalarının yarattığı sürdürülebilir birim ekonomi.
- **Saha Görevi:**
  - **Saha Adımı:** Üç farklı B2B dikey seçin (örneğin talaşlı imalat, soğuk zincir depolama, KOBİ iç ağ güvenliği) ve her dikeyden en az 2 tesis/operasyon yöneticisiyle yüz yüze veya telefonla görüşerek son 3 aydaki plansız kayıp kalemlerini sorgulayın.
  - **Terminal / Doğrulama Adımı:** Toplanan kayıp rakamlarını saatlik duruş maliyeti, vardiya sayısı ve yıllık tekrar frekansıyla çarparak her dikey için birim tesis kayıp tablosunu hesaplayın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Üç dikeyi yıllık kayıp büyüklüğü, karar verici sayısı, veri erişim zorluğu ve mevcut alternatif maliyetine göre kıyaslayan `sektor-deger-zinciri-analizi.md` belgesi.
  - **Kabul Kriteri:** Her dikey için tahmini değil, görüşülen yöneticilerin teyit ettiği gerçek birim maliyet rakamlarının (TL/saat veya USD/olay) belgede yer alması.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** En az bir dikeyde tesis veya kurum başına yıllık doğrulanabilir finansal kayıp >= 25.000 USD.
  - **Pivot:** Yıllık kayıp 10.000–25.000 USD arasındaysa daha yüksek hacimli veya çoklu vardiyalı üst segmente odaklan.
  - **Kill:** Yıllık kayıp < 10.000 USD veya problem yalnızca "olsa güzel olur" düzeyindeyse dikeyi tamamen terk et.
- **Sık Yapılan Hata (Anti-Pattern):** Sektör raporlarındaki milyar dolarlık küresel pazar büyüklüklerine (TAM) aldanıp tek bir fabrikanın çözümü hangi bütçe kaleminden ödeyeceğini sormamak.
- **Repodaki Araç / Referans:** Otonom kurucu ilkeleri için [`../manifesto/manifesto.md`](../manifesto/manifesto.md) ve genel depo mimarisi için [`../README.md`](../README.md).

### Hafta 2: Sektörel Fırsat Taraması ve Acı Noktası Madenciliği

- **Odak & Teori:** İnsanların beyan ettiği dilekler ile sahadaki gerçek darboğazları ayırma disiplini. Müşteriye "böyle bir yazılım yapsak alır mısınız?" diye sormak yerine mevcut iş akışındaki sürtünmeyi, manuel tutulan çizelgeleri, kör noktaları ve vardiya devir kayıplarını yerinde gözlemleme tekniği.
- **Saha Görevi:**
  - **Saha Adımı:** Seçilen dikeyde en az 10 saha çalışanı (vardiya amiri, kalite kontrol operatörü, bakım mühendisi, IT/OT sorumlusu) ile görüşün ve en az 2 tesiste operasyon hattını 2 saat boyunca sessizce izleyip kronometreyle zaman/hata kaybı tutun.
  - **Terminal / Doğrulama Adımı:** Görüşme notlarını `opportunities.json` şemasına uygun biçimde acı şiddeti, tekrar sıklığı ve mevcut geçici çözümler (workaround) olarak yapılandırın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** 10 görüşmenin tarih/rol bazlı ham özetlerini ve darboğaz frekans matrisini içeren `saha-aci-noktalari-envanteri.json` ve özet Markdown tablosu.
  - **Kabul Kriteri:** Görüşmelerin en az yarısının masa başı yöneticilerle değil, bizzat sahada problemi yaşayan operatör veya teknik sorumlularla yapılmış olması.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** Görüşülen 10 kişinin en az 6'sında aynı operasyonel darboğazın ilk 3 kritik sorun arasında bağımsız olarak tekrarlanması.
  - **Pivot:** Sorunlar 3–5 kişide kümeleniyor ancak farklı departmanlara dağılıyorsa hedef kullanıcı ve istasyon tanımını daralt.
  - **Kill:** Aynı problemin tekrar sayısı < 3 ise kendi önyargını kabul et ve problem hipotezini iptal et.
- **Sık Yapılan Hata (Anti-Pattern):** Görüşmenin ilk 5 dakikasında kendi aklındaki yapay zeka fikrini anlatıp karşı tarafı nezaketen "evet, çok işimize yarar" demeye yönlendirmek.
- **Repodaki Araç / Referans:** Saha tarama metodolojisi için [`./opportunity-scanning.md`](./opportunity-scanning.md) ve örnek fırsat veri şeması için [`../scripts/opportunities.json`](../scripts/opportunities.json).

### Hafta 3: Epistemik Filtreleme ve Problem Doğrulama Matrisi

- **Odak & Teori:** Tespit edilen her acı noktası derin teknoloji ile çözülmeye değer değildir. Aday problemlerin; teknik yapılabilirlik, uçta gerçek zamanlı çalışma zorunluluğu, veri mahremiyeti hassasiyeti, entegrasyon sürtünmesi ve yatırım geri dönüş süresi (payback period) eksenlerinde puanlanarak elenmesi.
- **Saha Görevi:**
  - **Saha Adımı:** En yüksek puanlı 2 problem için potansiyel müşterilere geri dönüp "bu kaybı 7 günlük saha testinde %20 azaltırsak bütçe onayı verecek imza yetkisi kimde ve canlı test için hat açar mısınız?" sorusunu yöneltin.
  - **Terminal / Doğrulama Adımı:** Aday fırsatları `python scripts/opportunity_scanner.py` ile skorlayın ve duyarlılık analizini birim testlerle doğrulayın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Aday problemlerin ağırlıklı skorlarını, elenme gerekçelerini ve geri ödeme süresi hesabını içeren `epistemik-filtre-raporu.md` dosyası.
  - **Kabul Kriteri:** En az 2 kurumdan "prototip hazır olduğunda sahamızda 1 haftalık deneme yapabiliriz" yönünde yazılı (e-posta/mesaj) ön teyit alınması.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** En az 1 problemde toplam fırsat skoru >= 70/100, müşteri yatırım geri dönüş süresi <= 6 ay ve >= 2 canlı PoC sahası ön onayı.
  - **Pivot:** Skor 50–69.9 arasındaysa ERP/PLC yazma entegrasyonunu çıkarıp salt-okunur (read-only) gözlem kapsamına küçült.
  - **Kill:** Skor < 50 veya sertifikasyon/regülasyon süreci ilk satışı > 12 ay geciktiriyorsa problemi ele.
- **Sık Yapılan Hata (Anti-Pattern):** Basit bir fotosel sensör veya 50 satırlık deterministik kural ile çözülecek probleme sırf mühendislik egosu için ağır derin öğrenme modeli dayatmak.
- **Repodaki Araç / Referans:** Fırsat skorlama motoru için [`../scripts/opportunity_scanner.py`](../scripts/opportunity_scanner.py) ve testleri için [`../tests/test_opportunity_scanner.py`](../tests/test_opportunity_scanner.py).

> **Faz 1 Çıkış Kapısı:** Elinde >= 70 puanlı problem raporu ve en az 2 kurumdan canlı PoC sahası ön teyidi olmayan kurucu Faz 2'ye geçemez; kod yazmaya başlamak yasaktır.

---

## Faz 2: Mimariden Ürüne — Edge-Native İnşa (Hafta 4–6)

Problem sahada doğrulandıktan sonra mühendislik fazı başlar. Hedef her işi yapan hantal bir platform değil; fabrikanın veya kurumun yerel ağında buluta bağımlı olmadan çalışan, tek bir problemi cerrahi hassasiyetle çözen uç-yerel (Edge-Native) çekirdektir.

### Hafta 4: Edge-Native Mimari ve Veri Egemenliği Tasarımı

- **Odak & Teori:** Sanayi tesisleri ve kritik kurumlar ham kamera görüntüsünü, üretim reçetesini veya iç ağ loglarını dış buluta çıkarmak istemez; üstelik internet koptuğunda üretim hattı durmaz. Veriyi doğduğu yerde işleyen, sıfır-güven (zero-trust) ve çevrimdışı-öncelikli (offline-first) mimari tasarım.
- **Saha Görevi:**
  - **Saha Adımı:** PoC yapılacak tesisin ağ topolojisini, mevcut veri kaynaklarını (RTSP kamera, Modbus/OPC-UA, syslog, CSV çıktısı), pano elektrik/ısı durumunu ve IT güvenlik duvarı kurallarını yerinde inceleyin.
  - **Terminal / Doğrulama Adımı:** Veri giriş formatlarını, yerel disk rotasyon sınırlarını, kesinti anı tamponlama (ring buffer) yapısını ve maksimum gecikme bütçesini şema olarak tanımlayın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Sistem sınır diyagramını, veri akış yönünü, gizlilik/anonimleştirme katmanını ve donanım bütçesini tanımlayan `edge-mimari-kontrati.md` belgesi.
  - **Kabul Kriteri:** Müşteri IT/OT sorumlusunun mimari şemayı inceleyip "bu yapı iç ağ güvenlik politikamızı ihlal etmiyor" onayını vermesi.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** Dış internet kablosu fiziksel olarak çekildiğinde %100 yerel çalışma sürekliliği ve uçtan uca yerel karar gecikmesi bütçesi <= 100 ms.
  - **Pivot:** Gecikme 100–300 ms arasındaysa çözünürlüğü veya veri örnekleme frekansını düşürerek hattı sadeleştir.
  - **Kill:** Mimari zorunlu olarak kesintisiz dış bulut GPU bağlantısı gerektiriyorsa tasarımı çöpe atıp yerel modele dön.
- **Sık Yapılan Hata (Anti-Pattern):** Geliştirici bilgisayarında dış API çağrılarıyla prototip yazıp "sonra uca taşırız" diyerek kurulum günü fabrikanın hava boşluklu (air-gapped) ağında kilitlenmek.
- **Repodaki Araç / Referans:** Referans uç mimariler için [`../projects/README.md`](../projects/README.md) ve yerel siber savunma ajanı için [`../projects/siber-akinci/README.md`](../projects/siber-akinci/README.md).

### Hafta 5: Dar Kapsamlı Fonksiyonel MVP ve Deterministik Çekirdek

- **Odak & Teori:** MVP yarım çalışan geniş kapsamlı bir yazılım değil, tek bir kritik işlevde uçtan uca güvenilir karar üreten dar kapsamlı çekirdektir. Olasılıksal yapay zeka veya sezgisel optimizasyon çıktılarının etrafına deterministik iş kuralları ve güvenlik sınırları örme prensibi.
- **Saha Görevi:**
  - **Saha Adımı:** Müşteri sahasından en az 1 saatlik gerçek kayıt (video kesiti, geçmiş vardiya iş emirleri veya ham ağ logları) toplayın ve 50 örnek olayı vardiya uzmanı ile birlikte doğru sonuçlarıyla (ground truth) etiketleyin.
  - **Terminal / Doğrulama Adımı:** Görsel arayüz (dashboard) yazmadan, doğrudan saha verisini okuyup yapılandırılmış karar/alarm çıktısı (JSON, webhook, lokal log) üreten çekirdek modülü ve `pytest` birim testlerini yazın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Tek komutla çalışan çekirdek modül, dışsallaştırılmış yapılandırma dosyası (`config.json`) ve gerçek saha örneği üzerinde koşan otomatik birim test paketi.
  - **Kabul Kriteri:** Temiz bir sanal ortamda `pytest` koşulduğunda tüm çekirdek ve sınır durumu (edge-case) testlerinin sıfır hatayla geçmesi.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** Birim testlerde %100 geçiş ve sahadan alınan etiketli doğrulama veri setinde >= %85 temel isabet/optimizasyon başarımı.
  - **Pivot:** Başarım %70–84 arasındaysa ön işleme filtrelerini, bölge maskelerini veya kısıt ağırlıklarını sıkılaştır.
  - **Kill:** Başarım < %70 ve saha veri kalitesi fiziksel olarak iyileştirilemiyorsa sensör konumunu veya veri kaynağını değiştir.
- **Sık Yapılan Hata (Anti-Pattern):** Çekirdek algoritma sahadaki tozlu ve ters ışıklı kamera açısında çalışmazken 2 hafta boyunca süslü web yönetim paneli ve kullanıcı giriş ekranı kodlamak.
- **Repodaki Araç / Referans:** Kısıt tabanlı optimizasyon çekirdeği için [`../projects/q-optimize/optimizer.py`](../projects/q-optimize/optimizer.py) ve bölge yapılandırması için [`../projects/edge-sentinel/zones.example.json`](../projects/edge-sentinel/zones.example.json).

### Hafta 6: Donanım-Yazılım Entegrasyonu ve Uçta Çıkarım Optimizasyonu

- **Odak & Teori:** Model niceleme (FP16/INT8 quantization), bellek ayak izi kontrolü, uç donanım hızlandırıcılar (Jetson, TPU, ONNX/OpenVINO) ve bekçi servisleri (`systemd` watchdog) ile yazılımın 7/24 gözetimsiz çalışacak endüstriyel kutu haline getirilmesi.
- **Saha Görevi:**
  - **Saha Adımı:** Hedef uç donanımı gerçek saha koşullarına benzer sıcaklık ve ağ ortamında kurun; çalışırken fişi çekip takarak (power-cycle) sistemin müdahalesiz toparlanmasını fiziksel olarak test edin.
  - **Terminal / Doğrulama Adımı:** Çıkarım hattını hedef donanıma optimize edin ve 24 saat boyunca kesintisiz yük altında bellek, CPU/GPU sıcaklığı ve gecikme yüzdeliklerini (p50, p95, p99) kaydedin.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Hedef uç cihazdan alınmış 24 saatlik `stres-testi-telemetri.log` dosyası ve otomatik başlatma servis tanımı.
  - **Kabul Kriteri:** 24 saatlik çalışmanın başındaki ve sonundaki RAM kullanımı arasında doğrusal artış (memory leak) olmadığının grafik veya tablo ile kanıtlanması.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** 24 saatte bellek sızıntısı = 0, termal denge altında >= 15 FPS (veya >= 500 olay/sn log işleme) ve elektrik kesintisi sonrası <= 15 saniyede otonom yeniden başlama.
  - **Pivot:** Termal kısma (throttling) nedeniyle hız düşüyorsa modeli küçült, kare atlama uygula veya pasif soğutmalı endüstriyel kasaya geç.
  - **Kill:** Gereken donanım maliyeti müşterinin 6 aylık geri ödeme eşiğini aşıyorsa mimariyi daha hafif algoritmayla yeniden kur.
- **Sık Yapılan Hata (Anti-Pattern):** Masaüstü RTX 4090 ekran kartında 80 FPS çalışan modeli sahadaki 15W güç bütçeli gömülü cihaza PoC sabahı ilk kez yüklemeye çalışmak.
- **Repodaki Araç / Referans:** Gerçek zamanlı uç görü hattı için [`../projects/edge-sentinel/main.py`](../projects/edge-sentinel/main.py) ve uç test senaryoları için [`../tests/test_edge_sentinel.py`](../tests/test_edge_sentinel.py).

> **Faz 2 Çıkış Kapısı:** Hedef donanımda 24 saatlik kesintisiz stres testini ve fiş çekme (power-cycle) kurtarma testini geçmeyen hiçbir sistem müşteri sahasına götürülemez.

---

## Faz 3: Sahaya İniş, PoC ve Doğrulama (Hafta 7–9)

Laboratuvar bitti; gerçek dünyanın gürültüsü başlıyor. Bu fazın amacı "algoritmamız çalışıyor" demek değil, müşterinin kendi sahasında ve kendi verisiyle "bu sistem bize her ay şu kadar saat ve para kazandırıyor" cümlesini müşteriye kurdurmaktır.

### Hafta 7: Canlı Saha Kurulumu ve 7 Günlük PoC Yönetimi

- **Odak & Teori:** PoC (Proof of Concept) ucu açık ücretsiz bir Ar-Ge projesi değildir; başlangıç ve bitiş günü, başarı eşiği ve başarılı olunduğunda geçilecek ticari aşama önceden yazılı olarak bağlanmış 7 günlük (168 saat) kontrollü saha deneyidir.
- **Saha Görevi:**
  - **Saha Adımı:** Kurulumdan önce 1 sayfalık "PoC Başarı ve Kabul Kriteri Tutanağı" imzalatın; uç cihazı müşteri sahasına kurun ve mevcut üretimi durdurmadan paralel (shadow mode) veya operatör uyarı modunda canlıya alın.
  - **Terminal / Doğrulama Adımı:** Günlük sağlık özetlerini (uptime, işlenen veri hacmi, yakalanan olay sayısı, sistem hataları) yerel olarak arşivleyen günlük doğrulama betiğini çalıştırın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** İmzalı PoC başlangıç tutanağı, saha montaj/kurulum kontrol listesi ve 168 saatlik canlı çalışmadan üretilen zaman damgalı olay kayıtları.
  - **Kabul Kriteri:** Kurulumun sahada mevcut operasyonu aksatmadan tamamlanması ve 7 gün boyunca ham telemetrinin eksiksiz kaydedilmesi.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** Saha kurulum süresi <= 2 saat, 168 saatlik pencerede çalışma süresi (uptime) >= %98 ve vardiya operatörlerinin sistemi kapatma ihtiyacı duymaması.
  - **Pivot:** Uptime %90–97 arasındaysa ağ/güç dalgalanması kaynaklı kopmaları izole edip PoC süresini 3 gün uzat.
  - **Kill:** Sistem mevcut üretim hattını yavaşlatıyor veya iş güvenliği riski yaratıyorsa deneyi derhal durdurup sahadan çekil.
- **Sık Yapılan Hata (Anti-Pattern):** Başarı ölçütü ve bitiş tarihi bağlamadan sahaya cihaz bırakıp aylarca süren ücretsiz "pilot cehenneminde" (pilot purgatory) erimek.
- **Repodaki Araç / Referans:** Saha kurulum yönergeleri için [`../projects/edge-sentinel/README.md`](../projects/edge-sentinel/README.md) ve saha log örneği için [`../projects/siber-akinci/samples/sample_logs.txt`](../projects/siber-akinci/samples/sample_logs.txt).

### Hafta 8: Telemetri, Birim Ekonomi ve ROI Kanıtlama

- **Odak & Teori:** Fabrika müdürü, operasyon direktörü veya CFO F1-skoru, mAP veya loss eğrisi satın almaz; önlenen duruş saati, azalan fire tonajı, erken yakalanan siber anomali ve kazanılan vardiya kapasitesi satın alır. Teknik telemetriyi finansal birim ekonomiye çevirme sanatı.
- **Saha Görevi:**
  - **Saha Adımı:** 7 günlük PoC boyunca yakalanan olayları vardiya amiri ve kalite/bakım sorumlusuyla masada tek tek doğrulayın; müşterinin kendi birim maliyet çarpanlarıyla finansal etkiyi birlikte hesaplayın.
  - **Terminal / Doğrulama Adımı:** PoC öncesi baz çizgisi (baseline) verisi ile 7 günlük PoC telemetrisini kıyaslayan istatistiksel özet ve yıllık projeksiyon tablosunu üretin.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Üst yönetime sunulmaya hazır, akademik jargondan arındırılmış 1 sayfalık `poc-roi-kanit-raporu.md` (önce/sonra metrikleri, doğrulanmış kritik olaylar ve geri ödeme süresi).
  - **Kabul Kriteri:** Müşteri operasyon sorumlusunun rapordaki ölçüm ve tasarruf hesabını yazılı olarak ("rakamlar saha gerçekliğimizle uyumludur") teyit etmesi.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** Hedeflenen kayıp, süre veya hata metriğinde >= %20 doğrulanmış iyileşme ve müşteri teknik sorumlusunun yazılı veri teyidi.
  - **Pivot:** İyileşme %10–19 arasındaysa en yüksek kayıp üreten darboğaz vardiya veya alt istasyona odaklanarak kapsamı keskinleştir.
  - **Kill:** İyileşme < %10 ise rakamları eğip bükmeden dürüstçe raporu kapat ve kök problemi yeniden değerlendir.
- **Sık Yapılan Hata (Anti-Pattern):** Karar verici toplantısına 35 slaytlık model mimarisiyle girip "geçen hafta bu kutu bize net kaç TL kazandırdı?" sorusuna cevap verememek.
- **Repodaki Araç / Referans:** Verimlilik ve kazanç metrikleri için [`../projects/q-optimize/README.md`](../projects/q-optimize/README.md) ve doğrulama testleri için [`../tests/test_q_optimize.py`](../tests/test_q_optimize.py).

### Hafta 9: Saha Geri Bildirim Döngüleri ve Mimari Sertleştirme

- **Odak & Teori:** Gece vardiyasındaki aydınlatma farkı, kamera önünden geçen forklift, beklenmedik log satırı veya operatörün sık çalan uyarıları görmezden gelmesi (alert fatigue) yalnızca sahada ortaya çıkar. Saha hatalarını kalıcı regresyon testlerine dönüştürerek mimariyi sertleştirme döngüsü.
- **Saha Görevi:**
  - **Saha Adımı:** Operatörlerle 30 dakikalık geri bildirim seansı yapıp hangi uyarıların gerçekten aksiyon aldırdığını, hangilerinin gürültü yarattığını kayıt altına alın.
  - **Terminal / Doğrulama Adımı:** Tüm yanlış pozitif (false positive) ve kaçırılan olayları sınıflandırın; çoklu kare/zaman penceresi doğrulaması (debounce/cooldown) ekleyip saha uç vakalarını `tests/` altına kalıcı test olarak yazın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Saha uç vakalarını kapsayan genişletilmiş regresyon test paketi, kalibre edilmiş eşik dosyası ve `v0.2-field-hardened` sürüm etiketi.
  - **Kabul Kriteri:** İlk PoC haftasındaki ham veri tekrar oynatıldığında (replay) yanlış alarm oranının belirlenen eşiğin altına düştüğünün kanıtlanması.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** Yanlış pozitif oranının <= %5 seviyesine inmesi, en kritik 5 saha uç vakasının otomatik testlere eklenmesi ve müşterinin ticari sözleşme görüşmesini kabul etmesi.
  - **Pivot:** Yanlış pozitif oranı %5–15 arasındaysa kural motoru ile model çıktısını birleştiren çift kademeli doğrulama katmanı ekle.
  - **Kill:** Operatörler alarmları tamamen kapatıyor ve iş akışına entegre edilemiyorsa bildirim/aksiyon mekanizmasını baştan tasarla.
- **Sık Yapılan Hata (Anti-Pattern):** Sahada karşılaşılan her istisna için koda müşteriye özel yamalı `if-else` blokları gömüp bakımı imkansız çatallanmış (forked) kod tabanı yaratmak.
- **Repodaki Araç / Referans:** Anomali skorlama ve ajan yapısı için [`../projects/siber-akinci/agent.py`](../projects/siber-akinci/agent.py) ve ajan testleri için [`../tests/test_siber_akinci.py`](../tests/test_siber_akinci.py).

> **Faz 3 Çıkış Kapısı:** Müşteri tarafından yazılı teyit edilmiş >= %20 ROI raporu ve <= %5 yanlış alarm oranına indirilmiş sertleştirilmiş sürüm olmadan ölçekli satışa çıkılmaz.

---

## Faz 4: B2B Satış, Nakit Akışı ve Ölçeklenme (Hafta 10–12)

Sahada çalışan ve değeri kanıtlanmış teknoloji, tahsil edilmiş faturaya ve tekrarlanabilir kurulum paketine dönüşmediği sürece pahalı bir hobi projesidir. Son faz, mühendislik başarısını finansal olarak otonom bir B2B girişime dönüştürür.

### Hafta 10: Kurumsal B2B Satış Mühendisliği ve Karar Verici Haritası

- **Odak & Teori:** Muhafazakar sanayi ve kurumsal yapılarda tek bir alıcı yoktur; teknik şampiyon (üretim/bakım müdürü), teknik engelleyici (IT/KVKK/İSG birimi), ekonomik alıcı (CFO/Genel Müdür) ve satın alma komitesi vardır. PoC kanıtını çok katmanlı kurumsal satışa dönüştürme stratejisi.
- **Saha Görevi:**
  - **Saha Adımı:** İlk PoC vaka analizini referans alarak aynı dikeydeki 10 benzer kuruma ulaşın; en az 5 kurumda karar verici haritasını çıkarıp IT güvenlik/KVKK sorularını peşinen yanıtlayan "Teknik Güven Paketi" ile teklif toplantısı yapın.
  - **Terminal / Doğrulama Adımı:** Hedef kurumları `opportunity_scanner.py` ile aciliyet ve bütçe erişimine göre sıralayıp 60 günlük satış kapanış takvimini oluşturun.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** 10 nitelikli kurumu kapsayan B2B satış boru hattı (pipeline) tablosu, standart IT/KVKK yerel veri güvenliği dokümanı ve >= 2 kuruma gönderilmiş resmi ticari teklif.
  - **Kabul Kriteri:** Gönderilen tekliflerin yalnızca teknik mühendise değil, bütçe onay yetkisi olan ekonomik alıcıya ve satın alma birimine ulaşmış olması.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** En az 5 aktif nitelikli kurumsal fırsat, >= 2 resmi ticari teklif ve <= 60 gün içinde kapanması takvimlenmiş satın alma süreci.
  - **Pivot:** Teklifler yıllık yatırım (CAPEX) onayında takılıyorsa aylık/üç aylık operasyonel gider (OPEX) bütçesinden ödenebilen kiralama paketine dön.
  - **Kill:** Satış döngüsü > 9 ay sürüyor ve her kurum tamamen farklı özel yazılım şartı koşuyorsa müşteri segmentini değiştir.
- **Sık Yapılan Hata (Anti-Pattern):** Yalnızca teknolojiyi beğenen saha mühendisiyle aylarca konuşup imza yetkilisini ve tedarikçi kayıt prosedürünü son hafta öğrenmek.
- **Repodaki Araç / Referans:** Fırsat önceliklendirme betiği için [`../scripts/opportunity_scanner.py`](../scripts/opportunity_scanner.py) ve saha doğrulama ilkeleri için [`./opportunity-scanning.md`](./opportunity-scanning.md).

### Hafta 11: Bootstrapping, Fiyatlama Mimarisi ve Finansal Otonomi

- **Odak & Teori:** Yatırımcı sunumu peşinde koşmak yerine müşteri faturasıyla büyümek (bootstrapping), kurucuya tam mühendislik ve strateji bağımsızlığı sağlar. Donanım ve devreye alma maliyetini peşin karşılayan, yazılım/model güncellemesini ise yıllık tekrarlayan gelire (ARR) bağlayan fiyatlama mimarisi.
- **Saha Görevi:**
  - **Saha Adımı:** "Peşin Kurulum + Yıllık Uç Yazılım Lisansı" modelinde sözleşmeyi müzakere edin, hizmet seviyesi anlaşması (SLA) sınırlarını netleştirin ve ilk ticari faturayı keserek ön ödemeyi tahsil edin.
  - **Terminal / Doğrulama Adımı:** Donanım BOM (malzeme listesi) maliyeti, kurulum adam-saat gideri, garanti/yedek cihaz payı ve yazılım lisans gelirini içeren 12 aylık birim ekonomi modelini hesaplayın.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** 12 aylık nakit akışı ve marj tablosu (`birim-ekonomi-ve-fiyatlama.md`), standart B2B lisans/SLA sözleşmesi ve kesilmiş ilk ticari fatura (veya imzalı satın alma siparişi / PO).
  - **Kabul Kriteri:** İlk tahsilatın donanım ve kurulum cebinden çıkacak nakit maliyetinin tamamını (%100'ünü) ilk günden karşılaması.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** İlk ücretli sözleşmenin imzalanması, yazılım/hizmet brüt marjının >= %65 olması ve müşteri edinme geri dönüş süresinin <= 4 ay kalması.
  - **Pivot:** Brüt marj %40–64 arasındaysa yerinde müdahale gereksinimini azaltacak uzaktan sağlık izleme ve otomatik kurtarma araçları ekle.
  - **Kill:** Brüt marj < %40 ve her satış kurucunun haftalarca sahada manuel mesai harcamasını gerektiriyorsa danışmanlık tuzağını durdur.
- **Sık Yapılan Hata (Anti-Pattern):** İlk logoyu kazanmak uğruna donanımı zararına verip sözleşmeye 7/24 sınırsız ücretsiz yerinde servis maddesi eklemek.
- **Repodaki Araç / Referans:** Finansal bağımsızlık manifestosu için [`../manifesto/manifesto.md`](../manifesto/manifesto.md) ve modüler optimizasyon paketi için [`../projects/q-optimize/README.md`](../projects/q-optimize/README.md).

### Hafta 12: Tekrarlanabilir Dağıtım Paketi ve Ekosistem İnşası

- **Odak & Teori:** Kurucu bizzat terminale girip elle kod düzeltmeden kurulamayan hiçbir sistem ölçeklenemez. Tekil bir PoC projesini; şema tabanlı yapılandırma, konteyner/paket izolasyonu, zorunlu CI/CD kalite kapıları ve standart kurulum betikleriyle tekrarlanabilir bir ürüne dönüştürmek.
- **Saha Görevi:**
  - **Saha Adımı:** İkinci müşteri sahasında (veya bağımsız ikinci üretim hattında) kaynak koda tek satır dokunmadan, yalnızca JSON/YAML yapılandırma dosyasını düzenleyerek sistemi devreye alın ve süreyi kronometreyle ölçün.
  - **Terminal / Doğrulama Adımı:** Müşteriye özel tüm sabit kodlanmış (hardcoded) değerleri temizleyin, `pyproject.toml` ve CI iş akışındaki lint/test kapılarını %100 yeşil hale getirip `v1.0.0` sürümünü paketleyin.
- **Teslim Çıktısı (Deliverable):**
  - **Ana Çıktı:** Tek komutluk uç kurulum betiği, yeşil geçen CI hattı, saha teknisyeni devreye alma kılavuzu ve 2 bağımsız sahada çalışan `v1.0.0` ana ürün paketi.
  - **Kabul Kriteri:** Kurucu dışında teknik bir personelin kılavuzu takip ederek sıfır bir uç cihazı <= 60 dakikada canlıya alabilmesi.
- **Geçiş Kapısı (Go / Pivot / Kill Kriteri):**
  - **Go:** Yeni bir sahada sıfırdan devreye alma süresi <= 60 dakika, otomatik test/lint geçişi %100 ve >= 2 sahada tek ana kod tabanının (single codebase) çalışması.
  - **Pivot:** Kurulum 60–180 dakika sürüyorsa kamera/veri kalibrasyonu ve ağ testi adımlarını otomatik kurulum sihirbazına dönüştür.
  - **Kill:** Her yeni müşteride kod tabanının > %20'si baştan yazılıyorsa yeni satış almayı durdurup çekirdek soyutlama katmanını yeniden inşa et.
- **Sık Yapılan Hata (Anti-Pattern):** Henüz ikinci müşteriyi canlıya almadan "küresel platform ve üçüncü parti uygulama mağazası" yazmaya kalkışarak erken soyutlama (premature abstraction) batağına saplanmak.
- **Repodaki Araç / Referans:** Sürekli entegrasyon hattı için [`../.github/workflows/ci.yml`](../.github/workflows/ci.yml), proje yapılandırması için [`../pyproject.toml`](../pyproject.toml) ve referans modüller için [`../projects/README.md`](../projects/README.md).

> **Faz 4 Çıkış Kapısı:** İlk faturasını tahsil etmiş ve ikinci sahada <= 60 dakikada tek kod tabanıyla kurulum yapmış kurucu, Ar-Ge aşamasını bitirip ölçeklenebilir Deep-Tech şirketi fazına geçmiştir.

---

## Mezuniyet Kontrol Listesi

On ikinci haftanın sonunda bir kurucunun bu icra el kitabından mezun sayılması için elinde yatırımcı sunumu değil, aşağıdaki **6 somut ve denetlenebilir kanıtın** tamamı eksiksiz bulunmalıdır:

- [ ] **1. Doğrulanmış Problem ve Epistemik Skor Dosyası:** En az 10 saha görüşmesi tutanağına dayanan, yıllık kayıp etkisi >= 25.000 USD hesaplanmış ve `opportunity_scanner.py` değerlendirmesinden >= 70/100 puan almış problem dosyası.
  - *Denetim Kanıtı:* Tarih/rol kayıtlı görüşme envanteri ve `epistemik-filtre-raporu.md`.
- [ ] **2. Çevrimdışı Çalışan Edge-Native Çekirdek ve Yeşil Test Paketi:** Dış internet bağlantısı fiziksel olarak kesikken yerel ağda %100 süreklilikle çalışan, tüm birim ve regresyon testlerinden geçen modüler kod tabanı.
  - *Denetim Kanıtı:* `edge-mimari-kontrati.md` ve sıfır hatayla geçen `pytest` / CI çıktısı.
- [ ] **3. 24 Saatlik Uç Donanım Stres ve Kurtarma Kaydı:** Hedef uç donanım üzerinde 24 saat boyunca sıfır bellek sızıntısı, kararlı termal profil ve elektrik kesintisi sonrası <= 15 saniyede otonom ayağa kalkma kanıtı.
  - *Denetim Kanıtı:* Zaman damgalı `stres-testi-telemetri.log` ve servis yapılandırma dosyası.
- [ ] **4. Müşteri Onaylı Canlı PoC ve ROI Teyit Tutanağı:** Gerçek müşteri sahasında 168 saat boyunca >= %98 çalışma süresiyle koşmuş ve müşteri operasyon sorumlusunun >= %20 kayıp/süre iyileşmesini yazılı onayladığı PoC raporu.
  - *Denetim Kanıtı:* İmzalı PoC protokolü ve müşteri teyitli `poc-roi-kanit-raporu.md`.
- [ ] **5. Tahsil Edilmiş İlk Ticari Fatura veya Bağlayıcı Sipariş (PO):** Hibe, kuluçka desteği veya yarışma ödülü değil; doğrudan çözülen problem karşılığında B2B müşteriye kesilmiş ticari fatura veya imzalı satın alma siparişi (>= %65 yazılım brüt marjı ile).
  - *Denetim Kanıtı:* Resmi fatura / PO kaydı ve `birim-ekonomi-ve-fiyatlama.md`.
- [ ] **6. <= 60 Dakikalık Tekrarlanabilir `v1.0.0` Dağıtım Paketi:** Kaynak koda dokunmadan yalnızca yapılandırma dosyası değiştirilerek ikinci bir müşteri sahasında 60 dakika altında devreye alınmış standart ürün sürümü.
  - *Denetim Kanıtı:* Kurulum otomasyon betiği, saha devreye alma kılavuzu ve 2. saha çalışma logu.

---

## Kurucu Maksimleri

1. **"Sahada terlemeyen kod, laboratuvarda halüsinasyon görür."**
2. **"Müşterinin faturası, yatırımcının çekinden daha değerlidir."**
3. **"Zeka uçta başlar, irade kurucuda biter."**
