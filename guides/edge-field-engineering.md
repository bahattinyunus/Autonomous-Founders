# Uç Donanım Saha Mühendisliği ve Air-Gap Devreye Alma Rehberi

Laboratuvarda çalışan bir model, fabrika zemininde sıcaklık, toz, elektrik dalgalanması ve ağ kopmaları altında dakikalar içinde çökebilir. Bu el kitabı, [Bölüm 2](../README.md#bolum-2) ve [`deploy/`](../deploy/README.md) yapılandırmalarının sahadaki fiziksel kurulum standartlarını belirler.

---

## 1. Sahaya İnmeden Önce 7 Kapılı Hazırlık Denetimi

Kurulum çantasını arabaya koymadan önce [`scripts/poc_readiness_audit.py`](../scripts/poc_readiness_audit.py) ile hazırlık durumunu kontrol edin:

```bash
python scripts/founder_cli.py audit --markdown
```

Zorunlu 5 blokaj kapısı (`baseline`, `single_metric`, `airgap`, `kvkk_local`, `sponsor`) yeşil olmadan saha kurulumu başlatılmaz.

---

## 2. Donanım ve Ağ Boyutlandırma (`edge_hardware_sizer.py`)

### Kamera ve Bant Genişliği Bütçesi
- **1080p H.264 RTSP akışı:** Kamera başına ortalama `4–6 Mbps` kararlı bant genişliği tüketir.
- **4 kamera** için tek 100 Mbps Fast Ethernet portu sınırda kalabilir; sahada daima **Gigabit PoE+ Switch** kullanın.
- **PoE Güç Bütçesi:** Standart bir IP kamera `7–12 W` (IR LED gece açıkken `15 W`) çeker. 4 kamera + Jetson Orin NX (`25 W`) + switch kayıpları için en az `120 W` endüstriyel güç kaynağı ve **600 VA / 1000 VA Online UPS** planlayın.

```bash
python scripts/founder_cli.py sizer --cameras 4 --fps 15 --llm-b 7 --quant int4 --fanless
```

### Termal Tasarım ve Muhafaza (IP65 / Pano İçi)
- Fabrika panoları yaz aylarında **50–58 °C** sıcaklığa ulaşır.
- Fanlı tüketici mini-PC'leri metal tozu ve yağ buharı yüzünden 3–6 ayda fan kilitlenmesi yaşar; tozlu sahalarda **fansız alüminyum soğutuculu (IP65)** kasa (ör. Jetson Orin NX endüstriyel şasi) tercih edin.
- Jetson üzerinde yüksek performans + kararlı termal profil için güç modunu kilitleyin:
  ```bash
  sudo nvpmodel -m 0 && sudo jetson_clocks
  ```

---

## 3. Elektrik Kesintisi ve Watchdog Dayanıklılığı

Sanayi tesislerinde hafta sonu bakımında şalterlerin indirilmesi normaldir. Sistem insan müdahalesi olmadan kendi başına ayağa kalkmalıdır:

1. **BIOS / Carrier Board:** "Auto Power On After AC Loss" ayarını mutlaka `Always On` yapın.
2. **Salt-Okunur Kök / Docker `read_only: true`:** Ani güç kesintisinde dosya sistemi bozulmasını önlemek için [`deploy/docker-compose.airgap.yml`](../deploy/docker-compose.airgap.yml) içindeki `read_only: true` ve `tmpfs: /tmp` yapısını koruyun.
3. **Systemd Otomatik Başlatma:** Konteynersiz kurulumlarda [`deploy/systemd/autonomous-founder@.service`](../deploy/systemd/autonomous-founder@.service) şablonunu kullanın; log taşmasını önlemek için `journald` maksimum disk sınırını (`/etc/systemd/journald.conf` -> `SystemMaxUse=500M`) sabitleyin.

---

## 4. Saha Kabul Testi (SAT — Site Acceptance Test) Protokolü

Kurulumu teslim etmeden önce müşteri teknik sorumlusuyla aşağıdaki 5 testi canlı yapıp imzalayın:

| # | Test Adımı | Beklenen Sonuç | Kanıt |
| :-: | :--- | :--- | :--- |
| 1 | **Air-Gap Ağ Testi** | Dış internet kablosu çekildiğinde çıkarım ve alarm akışı kesintisiz devam eder | `docker network inspect ... --format '{{.Internal}}'` -> `true` |
| 2 | **Fiş Çekme Kurtarma Testi** | Cihazın elektriği kesilip geri verildiğinde <= 60 sn içinde servis otomatik başlar | `systemctl status autonomous-founder@edge-sentinel` -> `active` |
| 3 | **Yapay İhlal / Log Testi** | Test baret ihlali veya örnek saldırı logu <= 2 sn içinde alarm/CEF üretir | JSONL olay satırı / CEF çıktısı |
| 4 | **Yük Altında Termal Test** | 30 dk tam yükte CPU/GPU sıcaklığı < 80 °C, bellek kullanımı sabit kalır | `tegrastats` / `docker stats` kaydı |
| 5 | **Tek Komutla Geri Alma** | Müşteri isterse tek komutla sistem sıfır iz bırakarak durdurulabilir | `docker compose down` / `systemctl disable --now` |
