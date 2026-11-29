# Edge-Sentinel: Otonom Endüstriyel İş Güvenliği Ağı

## Proje Vizyonu
Fabrika sahalarında iş güvenliğini (ISG) milisaniyelik tepki süreleriyle, internet bağımsız ve KVKK uyumlu şekilde sağlamak.

## Mimari
- **Donanım:** NVIDIA Jetson Orin / Nano veya benzeri Edge cihazlar.
- **Yazılım:** Python/C++, OpenCV, Ultralytics YOLOv10 (TensorRT ile optimize edilmiş).
- **Veri Akışı:** Kamera -> Edge Processing -> Yerel Alarm / Dashboard.

## Kurulum
```bash
cd projects/edge-sentinel
pip install -r requirements.txt
python main.py
```

## Temel Özellikler
- Baret ve yelek kontrolü.
- Tehlikeli bölge (forbidden zone) ihlal tespiti.
- Düşme ve hareketsizlik algılama.
- Düşük gecikme süresi (<30ms).
