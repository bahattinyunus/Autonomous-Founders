# 0'dan 1'e Fırsat Tarama Rehberi (Opportunity Scanning)

Bu el kitabı, masa başında varsayım üretmek yerine organize sanayi bölgelerinde,
üretim hatlarında, veri merkezlerinde ve kapalı ağlı tesislerde gerçek,
faturalandırılabilir B2B problemleri tespit etmek için hazırlanmış saha rehberidir.

---

## Fırsat Nerede Saklıdır?

API çağrılarıyla kurulan girişimlerin ömrü, büyük teknoloji şirketlerinin bir
sonraki model güncellemesine kadardır. Kalıcı rekabet üstünlüğü ve yüksek marjlı
sözleşmeler, siber zeka ile fiziksel dünyanın kesiştiği noktada yaratılır.
Müşterinin "olsa güzel olur" dediği vitrin yazılımları değil, çözülmediğinde her
vardiya nakit kanamasına yol açan operasyonel darboğazlar hedeflenmelidir.

### 1. Radara Girmeyen "Çamurlu" Alanlar (B2B)

Herkes son kullanıcıya (B2C) veya ofis ekiplerine havalı arayüzler yapmaya
çalışırken, asıl bütçe ve aciliyet sanayinin gürültülü, tozlu ve entegrasyonu zor
katmanlarındadır. Sahaya çıktığınızda şu beş temel kayıp kategorisinin izini sürün:

1. **Plansız Duruş Maliyeti (Unplanned Downtime)**
   - **Saha Gerçeği:** Seri üretim yapan bir pres, enjeksiyon veya paketleme hattının
     1 saat durması; boşta bekleyen operatör maliyeti, geciken sevkiyat cezası ve
     yeniden kalibrasyon süresiyle on binlerce liralık doğrudan zarardır.
   - **Aranacak Sinyal:** Bakım ekibinin sürekli aynı istasyona koşması, kalıp
     kırılmaları, konveyör sıkışmaları ve vardiya defterindeki "arıza bekledi" notları.
2. **Hurda, İkinci Kalite ve Müşteri İade Kaybı**
   - **Saha Gerçeği:** Son kontrolde insan gözüyle yapılan denetimler vardiya sonuna
     doğru yorgunluk nedeniyle %15-25 oranında hata kaçırır. Bozuk parçayı ilk
     istasyonda yakalamamak, üzerine fazladan boya ve fırın enerjisi harcanmasıdır.
   - **Aranacak Sinyal:** Fabrika köşesinde biriken hurda kasaları, ana sanayiden
     gelen 8D kalite ceza raporları ve yeniden işleme (rework) masaları.
3. **Enerji İsrafı ve Pik Tüketim Cezaları**
   - **Saha Gerçeği:** Yük yokken tam kapasite çalışan kompresörler, senkronize
     edilmemiş soğutma grupları veya gece vardiyasında boşta bekleyen sunucu kümeleri
     aylık faturada doğrudan görünür.
   - **Aranacak Sinyal:** Üretim hacmi düştüğü halde sabit kalan elektrik faturaları,
     pik güç aşım cezaları, sabit zamanlayıcı veya manuel şalter kullanımı.
4. **Regülasyon, KVKK/NIS2 ve İSG Cezaları**
   - **Saha Gerçeği:** Tehlikeli pres veya robot hücresine baretsiz/izinsiz giriş,
     iş kazası kaynaklı hat mühürleme riski ya da dış ağa veri çıkarılması yasak olan
     savunma ve finans tesislerindeki denetimler yönetim kurulunun birincil önceliğidir.
   - **Aranacak Sinyal:** Yakın zamanda geçirilmiş İSG denetim uyarıları, tesis
     güvenlik belgesi yenileme süreçleri, dış bulutu yasaklayan bilgi güvenliği kararları.
5. **Alarm Yorgunluğu ve Manuel Süreç Körlüğü**
   - **Saha Gerçeği:** Günde 15.000 satır güvenlik logu veya yüzlerce sensör uyarısı
     düşen ekranlara bir süre sonra kimse bakmaz; kritik veriler vardiya sonu Excel
     tabloları arasında kaybolur.
   - **Aranacak Sinyal:** Sesi kapatılmış ikaz lambaları, incelenmeden topluca
     kapatılan SIEM/SCADA uyarıları, iki sistem arasında elle veri kopyalayan personel.

### 2. Edge-Native Düşünmek

Her veriyi buluta göndermek hem birim maliyet hem de kurumsal satış döngüsü
açısından stratejik bir hatadır. Fırsatları şu dört eksende değerlendirin:

- **Düşük Gecikme (Low Latency):** Dakikada 120 parça basan bir hatta görüntüyü buluta
  gönderip yanıt beklemek fiziksel olarak imkansızdır. Karar, 10-50 milisaniye içinde
  hattın yanındaki PLC'ye kuru kontak veya Modbus sinyali olarak gitmelidir.
- **Veri Gizliliği ve Egemenliği (Privacy & Air-Gap):** Fabrika içi kameralar, üretim
  reçeteleri ve sistem logları ticari sırdır. "Veriniz tesis dışına çıkmayacak, bulut
  faturası yok" cümlesi IT ve hukuk onay süresini 6 aydan 1 haftaya indirir.
- **İnternet Bağımsızlığı:** Maden ocağı, şantiye, taşradaki trafo merkezi veya çelik
  konstrüksiyonlu fabrika binalarında bağlantı kopuktur. Yerel kutu (Jetson, endüstriyel
  PC) internet kesilse bile üretimi kesintisiz korumalıdır.
- **Bant Genişliği Ekonomisi:** Çoklu 1080p RTSP kameraların 7/24 ham video akışını
  buluta taşımak yüksek altyapı maliyeti doğurur; uçta işleyip yalnızca olay anını
  saklamak sunucu ve hat maliyetini %90 düşürür.

### 3. "Akıncı Ruhu" ile Ürün Geliştirme (OODA Loop)

Hantal tedarikçiler aylarca şartname yazarken, çevik ekibin en büyük silahı hızdır:

- **Observe (Gözlemle):** Toplantı odasında sunum yapma; sarı yeleği giy, vardiya
  amiriyle hattın başında 2 saat geçir ve darboğazı yerinde gör.
- **Orient (Konumlan):** Mevcut altyapıyı haritalandır. Tesiste zaten RTSP akışı veren
  IP kameralar, Modbus konuşan PLC'ler veya syslog basan cihazlar var mı? Sıfırdan
  donanım dayatmak yerine mevcut sinyalin üzerine yerleş.
- **Decide (Karar Ver):** 12 aylık yol haritasını bırak. PoC kapsamında 10-14 günde
  tek bir finansal metriği yerinden oynatacak en küçük ve en sağlam modülü seç.
- **Act (Harekete Geç):** Ön-kurulumlu Edge kutunu sahaya tak, mevcut üretime sıfır
  müdahaleyle (önce gölge modda) çalıştır ve 2. haftanın sonunda yönetimin masasına
  ölçülmüş kayıp raporuyla otur.

---

## 5 Kriterli Fırsat Puanlama Rubriği

Sahadan toplanan her problem fikri kod yazmaya değer değildir. Zamanınızı en yüksek
dönüşümlü işe yatırmak için aday fırsatları `../scripts/opportunity_scanner.py` ile
birebir uyumlu aşağıdaki 5 kriter üzerinden **1 ile 5 arasında** puanlayın.

| Kriter Kodu | Kriter Açıklaması | 1 Puan (Zayıf / Uzak Dur) | 3 Puan (Orta / Koşullu) | 5 Puan (Güçlü / Hemen Gir) |
| :--- | :--- | :--- | :--- | :--- |
| **`pain`** | **Acı Şiddeti ve Sıklığı** | Sorun ayda bir yaşanıyor, geçici iş gücüyle telafi ediliyor. Yönetim gündeminde yok. *Örnek: Haftalık kırtasiye deposu sayımının 2 saat sürmesi.* | Sorun her hafta tekrarlanıyor, vardiya verimini düşürüyor ama hattı durdurmuyor. *Örnek: Kalitecinin günde 45 dakika manuel Excel raporu girmesi.* | Sorun her vardiya nakit kanaması yaratıyor; hat duruşuna, müşteri iadesine veya İSG cezasına yol açıyor. *Örnek: Pres hattında çapak yüzünden kalıp kırılması ve 18 saat duruş.* |
| **`budget`** | **Bütçe ve Ödeme Gücü** | Müşteri hibe/teşvik çıkmadan harcama yapmıyor, kayıp faturada görünmüyor. *Örnek: Küçük atölyede Ar-Ge merakıyla istenen görüntü işleme.* | Bütçe var ancak genel merkez onayı için 3-6 aylık bütçe dönemi beklenmeli. *Örnek: Yıllık yatırım planına girmesi gereken orta ölçekli hat revizyonu.* | Kayıp aylık faturada (elektrik, hurda, SLA cezası) net görünüyor; fabrika/IT müdürünün imza yetkisi içinde. *Örnek: Ayda 450.000 TL hurda çıkaran otomotiv yan sanayi tesisi.* |
| **`edge_fit`** | **Edge / Yerel Mimari Uyumu** | Gecikme veya gizlilik kısıtı yok; standart bir SaaS formu veya bulut API'si işi çözüyor. *Örnek: Bayi sipariş ve teklif takip portalı.* | Yerelde çalışması bant genişliği açısından avantajlı ama zorunlu değil; hibrit yapı yeterli. *Örnek: Gün sonu toplu aktarılan üretim özet panoları.* | Milisaniyelik tepki şart, internet kesintisi kabul edilemez veya dış ağa veri çıkışı regülasyonla kesin yasak. *Örnek: Air-gapped savunma alt yüklenicisinde yerel log analizi.* |
| **`access`** | **Sahaya, Veriye ve Karar Vericiye Erişim** | Karar vericiye ulaşılamıyor, tesise girmek için aylarca ihale bürokrasisi var, veri verilmiyor. *Örnek: Yalnızca kapalı şartnameyle alım yapan kurum.* | Teknik ekip işbirliğine açık ve örnek veri paylaşıyor, ancak saha kurulumu için ek izin gerekiyor. *Örnek: Bakım şefinin desteklediği fakat IT onayının 3 hafta sürdüğü tesis.* | Operasyon/fabrika müdürüyle doğrudan iletişim var; mevcut RTSP/log kaynağına 48 saat içinde kutu bağlama izni veriliyor. *Örnek: OSB'de "Pazartesi gelin hatta deneyelim" diyen fabrika.* |
| **`competition`** | **Rekabet Yoğunluğu (Negatif Ağırlık: −%10)** | **1 Puan (Boş Alan / Yüksek Avantaj):** Bulut rakipleri gizlilik/gecikme yüzünden giremiyor; mevcut çözüm hala insan gözü veya Excel. | **3 Puan (Orta / Pahalı Rakipler):** Sektörde rakipler var ancak fahiş lisans veya hantal entegrasyon nedeniyle şikayet var. | **5 Puan (Kalabalık Pazar / Düşük Avantaj):** Pazarda ucuz, tak-çalıştır rakipler yerleşik; müşteri memnun (negatif ağırlık skoru düşürür). |

### Puanlama İş Akışı ve Karar Eşikleri (`opportunity_scanner.py`)

Saha ziyareti sonrasında notlarınızı [`scripts/opportunity_scanner.py`](../scripts/opportunity_scanner.py) aracındaki
`pain`, `budget`, `edge_fit`, `access`, `competition` anahtarlarıyla değerlendirin (`competition` puanı yükseldikçe toplam skor düşer):

```json
[
  {
    "name": "OSB Pres Hattı Kalıp Koruma ve Yüzey Kontrolü",
    "sector": "Üretim",
    "scores": {
      "pain": 5,
      "budget": 4,
      "edge_fit": 5,
      "access": 5,
      "competition": 2
    },
    "note": "Pres hattında kalıp hasarı ve İSG ihlali birlikte yaşanıyor."
  }
]
```

1. **Kurucu Saha Filtresi (Editoryal Kural):** `pain < 3` veya `budget < 3` ise toplam puan yüksek olsa
   bile projeyi dondurun. Acısı veya bütçesi olmayan müşteriye özel mühendislik yapılmaz.
2. **PoC'ye Değer (Skor >= 70 / 100):** 48 saat içinde kapsamı dondurulmuş
   10-14 günlük PoC mutabakat tutanağını karar vericiye iletin.
3. **Sahada Doğrula / Pivot (Skor 50 - 69.9 / 100):** Eksik kalan kriteri (`access` veya
   `budget`) netleştirmek için kod yazmadan önce 20 dakikalık ek görüşme yapın.
4. **Ele / Arşive Kaldır (Skor < 50 / 100):** Takip notu düşüp bir sonraki tesise geçin.

---

## Saha Mülakat Rehberi: Yanlış Soru vs Doğru Soru Matrisi

Müşteriye "Böyle bir yapay zeka ürünü yapsak kullanır mısınız?" diye sorduğunuzda
sizi kırmamak için "Evet, çok iyi olur" der; ancak fatura aşamasında kaybolur.
Varsayımsal övgü sorularını yasaklayın; geçmiş olayları ve ödenmiş faturaları sorun.

| # | Odak Alanı | Yanlış Soru (Yönlendirmeli / "Ürünümü Beğendin mi?") | Doğru Soru (Geçmiş Olaya ve Faturaya Dayalı) | Doğruladığı Kriter |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Kalite ve İade Acısı** | "Üretim hattında yapay zeka destekli kamera kontrolü ister misiniz?" | "Son 3 ayda müşteriden dönen en pahalı iade partisi hangisiydi ve ceza dahil size toplam maliyeti ne oldu?" | `pain`, `budget` |
| **2** | **Plansız Duruş Kaybı** | "Makinelerinizin arıza yapıp durması sizin için önemli bir sorun mu?" | "Geçen ay bu hat plansız olarak kaç saat durdu ve her 1 saatlik duruşta hangi siparişin sevkiyatı gecikti?" | `pain`, `budget` |
| **3** | **Harcanan Mevcut Bütçe** | "Bu sorunu çözmek için yazılım bütçesi ayırmayı düşünür müsünüz?" | "Bu problemi azaltmak için son 1 yılda ne denediniz, hangi aracı aldınız veya kaç ek personel görevlendirdiniz?" | `budget` |
| **4** | **Alarm Yorgunluğu** | "Loglarınızı ve uyarıları otomatik özetleyen bir ekran beğenir misiniz?" | "Dün vardiya boyunca ekrana kaç uyarı düştü, bunların kaçına gerçekten müdahale edildi, kaçı kapatılıp geçildi?" | `pain`, `competition` |
| **5** | **Gizlilik ve Edge Kısıtı** | "Bulut yerine yerel çalışan kutu çözümümüz size daha cazip gelir mi?" | "Geçmişte bir tedarikçi fabrika verisini veya kamerayı dış sunucuya çıkarmak istediğinde IT/yönetim ne tepki verdi?" | `edge_fit`, `competition` |
| **6** | **Satınalma ve Yetki** | "PoC başarılı olursa ürünümüzü hemen satın alır mısınız?" | "Tesisinizde bu ölçekte bir alımda kimin imzası gerekiyor ve merkez onayına gitmeden kendi bütçenizden üst limitiniz nedir?" | `budget`, `access` |
| **7** | **Teknik Erişim Hızı** | "Fabrikanızın altyapısı yeni nesil IoT dönüşümüne uygun mu?" | "Şu an problemli noktayı gören mevcut bir RTSP kamera, PLC çıkışı veya log sunucusu var mı; Pazartesi gelsek hangi porttan okuruz?" | `access`, `edge_fit` |
| **8** | **Somut Kabul Kriteri** | "Sistemimiz %90 doğrulukla çalışsa sonuçtan memnun kalır mısınız?" | "14 günlük saha denemesi sonunda masanıza hangi tek sayıyı kanıt olarak koyarsak doğrudan sözleşme onayı verirsiniz?" | `budget`, `access` |

**Saha Mülakatında 3 Altın Kural:**
- Görüşmenin ilk 20 dakikasında kendi ürününüzden, modelden veya GPU'dan bahsetmeyin.
- "Çok hurda çıkıyor" gibi yuvarlak ifadeleri kabul etmeyin; adet, saat ve TL sorun.
- Masadan kalkıp mutlaka üretim hattını gezin; operatörle 5 dakika birebir konuşun.

---

## Birim Ekonomisi Hızlı Hesap Şablonu

Müşteriye teklif sunmadan önce, çözümün yarattığı ekonomik değeri fabrika müdürünün
30 saniyede doğrulayabileceği şu zincirle hesaplayın:

```text
[1] Aylık Mevcut Kayıp (TL)       = (Aylık Olay / Saat / Birim) x (Birim Kayıp Maliyeti)
[2] Hedef İyileşme Oranı (%)      = Muhafazakar saha tahmini (%20 ile %50 arası seçilir)
[3] Beklenen Aylık Kazanım (TL)   = [1] Aylık Mevcut Kayıp x [2] Hedef İyileşme Oranı
[4] 14 Günlük PoC Hedefi          = Mevcut kaybın >= %85 tespiti + en az [2] azaltım kanıtı
[5] Fiyatlandırma Üst Sınırı (TL) = [3] Beklenen Aylık Kazanım x 0.25  (Müşteriye >= 4x ROI)
```

### Sayısal Saha Örneği (Otomotiv Yan Sanayi Pres Hattı)

| Hesap Adımı | Saha Verisi ve Formül | Sonuç |
| :--- | :--- | :--- |
| **1. Müşterinin Aylık Kaybı** | `14 saat duruş x 18.000 TL/saat` + `148.000 TL hurda/rework` | **400.000 TL / ay** |
| **2. Hedef İyileşme %** | İlk faz muhafazakar önleme hedefi (sıkışma ve yüzey hatası) | **%30 iyileşme** |
| **3. Beklenen Aylık Kazanım** | `400.000 TL x 0.30` (Yıllık karşılığı: `1.440.000 TL` tasarruf) | **120.000 TL / ay** |
| **4. PoC Hedefi (14 Gün)** | Kritik hatalarda >= %85 yakalama, vardiya başına <= 2 yanlış alarm | **Net Kabul Eşiği** |
| **5. Fiyatlandırma Üst Sınırı** | Aylık lisans/bakım tavanı: `120.000 TL x 0.25` (Geri dönüş <= 3.5 ay) | **30.000 TL / ay** |

- **Go / No-Go Eşiği:** Müşterinin aylık mevcut kaybı `50.000 TL`'nin altındaysa özel
  saha kurulumlu B2B Edge projesine girmeyin; kurulum ve destek eforu marjı eritir.
- **Nakit Akışı Kuralı:** Edge kutu ve devreye alma bedelini kurulumda peşin alın;
  üzerine aylık bakım/güncelleme sözleşmesi (SLA) ekleyin.

---

## Kurucu Tavsiyeleri

- **Mimar Olarak Düşün, Hacker Olarak Kodla:** Sistem elektrik kesintisine ve saha
  gürültüsüne dayanıklı mimariyle tasarlanmalı; ancak ilk PoC kodu aşırı
  mühendislikten uzak, pragmatik ve tek metriğe odaklı olmalıdır.
- **Sertifikaya Değil, Çözüme Odaklan:** Müşteri senin kaç saat eğitim aldığınla değil,
  gece vardiyasında kalıbın kırılıp kırılmadığıyla ilgilenir.
- **Taahhütsüz Ücretsiz PoC Yapma:** Sembolik bir kurulum bedeli faturalandırın ya da
  PoC öncesinde başarı kriteri tuttuğunda ticari sözleşmeye geçileceğini tutanağa bağlayın.
- **Alaylı Esnekliğini Koru:** Akademik hantallıktan kaçın, sonuç odaklı ol; bugün
  hatta %85 doğrulukla çalışan yerel kutu, laboratuvarda bekleyen %99'luk modelden üstündür.
