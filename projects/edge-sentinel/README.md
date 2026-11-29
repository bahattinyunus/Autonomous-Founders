<img src="../../assets/edge-sentinel.svg" alt="Edge-Sentinel" width="100%">

# Edge-Sentinel: Otonom Endüstriyel İş Güvenliği Ağı

## Proje Vizyonu
Fabrika sahalarında iş güvenliğini (ISG) milisaniyelik tepki süreleriyle, internet bağımsız ve KVKK uyumlu şekilde sağlamak.

## Mimari
- **Donanım:** NVIDIA Jetson Orin / Nano veya benzeri Edge cihazlar.
- **Veri Akışı:** Kamera -> `Detector` -> `SafetyAnalyzer` -> `AlarmManager` -> Yerel alarm.
- **Detector:** `SimulatedDetector` (bağımlılıksız, tohumlanabilir) veya `YoloDetector` (Ultralytics).
- **SafetyAnalyzer:** Kişi kutusunun baş bandında baret, gövde bandında yelek arar; ayak noktasını yasak bölge poligonlarıyla karşılaştırır.
- **AlarmManager:** Aynı ihlal türü/bölge için alarmı `--cooldown` süresince tekrarlamaz.

## Kullanım
```bash
# Simülasyon (ek paket gerekmez)
python main.py --frames 100 --seed 1 --zones zones.example.json

# Gerçek kamera + YOLO
pip install -r requirements.txt
python main.py --source 0 --model kkd_model.pt --zones zones.example.json
```

`--model` yerine `AI_MODEL_PATH`, log seviyesi için `LOG_LEVEL` ortam değişkeni kullanılabilir.
Alarmı PLC/GPIO'ya bağlamak için `EdgeSentinel(on_alarm=...)` parametresine kendi fonksiyonunuzu verin.

## Mevcut Durum
- [x] Baret ve yelek kontrolü
- [x] Yasak bölge (forbidden zone) ihlal tespiti (JSON ile tanımlı poligonlar)
- [x] Alarm tekrar bastırma ve gecikme ölçümü
- [ ] Düşme ve hareketsizlik algılama
- [ ] TensorRT ile optimize edilmiş model ve Jetson üzerinde gecikme ölçümü

> Kamera modu `person`, `helmet`, `vest` sınıflarını (veya `hardhat`, `safety vest` gibi eş adlarını) üreten bir YOLO modeli bekler; model repoya dahil değildir ve bu mod yalnızca simülasyon üzerinden doğrulanmıştır.
