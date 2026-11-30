<img src="../../assets/edge-sentinel.png" alt="Edge-Sentinel" width="100%">

# Edge-Sentinel: Otonom Endüstriyel İş Güvenliği Ağı

## Proje Vizyonu
Fabrika sahalarında iş güvenliğini (İSG) milisaniyelik tepki süreleriyle, internet bağımsız ve KVKK uyumlu şekilde sağlamak.

## Mimari
- **Donanım:** NVIDIA Jetson Orin / Nano veya benzeri Edge cihazlar.
- **Veri Akışı:** Kamera -> `Detector` -> `SafetyAnalyzer` + `ImmobilityTracker` -> `AlarmManager` -> Yerel alarm ve JSONL olay kaydı.
- **Detector:** `SimulatedDetector` (`track_id` takibi ve opsiyonel `simulate_hazards` moduyla bağımlılıksız, tohumlanabilir simülasyon) veya `YoloDetector` (Ultralytics).
- **SafetyAnalyzer:** Kişi kutusunun baş bandında baret, gövde bandında yelek arar; ayak noktasını yasak bölge poligonlarıyla karşılaştırır; en-boy oranından (`width / height >= fall_aspect_ratio`) düşme şüphesini (`fall_detected`) tespit eder.
- **ImmobilityTracker:** `track_id` sahibi `person` tespitlerinin ardışık karelerdeki merkez yer değiştirmesini izler; belirlenen kare eşiği boyunca (`--idle-frames`) hareketsiz kalan işçiler için `immobility` ihlali üretir.
- **AlarmManager ve JSONL Denetim Kaydı:** Aynı ihlal türü/bölge için alarmı `--cooldown` süresince tekrarlamaz; `--events-jsonl` verildiğinde yükseltilen her alarmı (`timestamp`, `frame`, `kind`, `zone`, `bbox`, `message`) JSON satırı olarak dosyaya yazar.

## Kullanım
```bash
cd projects/edge-sentinel

# Simülasyon (ek paket gerekmez)
python main.py --frames 100 --seed 1 --zones zones.example.json

# Düşme/hareketsizlik senaryoları ve JSONL olay dışa aktarımı ile simülasyon
python main.py --frames 120 --seed 3 --simulate-hazards --idle-frames 15 --events-jsonl events.jsonl

# Düşme kontrolünü kapatarak yalnızca KKD + bölge + hareketsizlik denetimi
python main.py --frames 100 --no-fall-check --idle-frames 20 --events-jsonl events.jsonl

# Gerçek kamera + YOLO
pip install -r requirements.txt
python main.py --source 0 --model kkd_model.pt --zones zones.example.json --events-jsonl events.jsonl
```

### CLI Bayrakları
- `--source`: Kamera indeksi veya video yolu (verilmezse simülasyon çalışır).
- `--model`: YOLO ağırlık dosyası yolu (veya `AI_MODEL_PATH` ortam değişkeni).
- `--zones`: Yasak bölge poligonlarını içeren JSON dosyası.
- `--frames`: Simülasyonda işlenecek kare sayısı (varsayılan: `100`).
- `--interval`: Simülasyonda kareler arası bekleme süresi, saniye (varsayılan: `0.05`).
- `--cooldown`: Aynı ihlal türünün tekrar bildirilme bekleme süresi, saniye (varsayılan: `5.0`).
- `--events-jsonl`: Yükseltilen alarmların JSONL formatında kaydedileceği dosya yolu.
- `--no-fall-check`: Düşme şüphesi (`fall_detected`) kontrolünü devre dışı bırakır.
- `--idle-frames`: Hareketsizlik (`immobility`) alarmı için ardışık kare eşiği (`0` verilirse devre dışı, varsayılan: `15`).
- `--simulate-hazards`: Simülasyon modunda zaman zaman düşme ve hareketsizlik durumları üretir.
- `--seed`: Deterministik simülasyon için rastgelelik tohumu.

`--model` yerine `AI_MODEL_PATH`, log seviyesi için `LOG_LEVEL` ortam değişkeni kullanılabilir.
Alarmı PLC/GPIO'ya bağlamak için `EdgeSentinel(on_alarm=...)` parametresine kendi fonksiyonunuzu verin.

## Mevcut Durum
- [x] Baret ve yelek kontrolü
- [x] Yasak bölge (forbidden zone) ihlal tespiti (JSON ile tanımlı poligonlar)
- [x] Alarm tekrar bastırma ve gecikme ölçümü
- [x] Düşme ve hareketsizlik algılama (`SafetyAnalyzer` en-boy oranı + `ImmobilityTracker`)
- [x] Yapılandırılmış JSONL alarm olay kaydı (`--events-jsonl`)
- [ ] TensorRT ile optimize edilmiş model ve Jetson üzerinde gecikme ölçümü

> Kamera modu `person`, `helmet`, `vest` sınıflarını (veya `hardhat`, `safety vest` gibi eş adlarını) üreten bir YOLO modeli bekler; model repoya dahil değildir ve bu mod yalnızca simülasyon üzerinden doğrulanmıştır.
