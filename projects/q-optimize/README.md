<img src="../../assets/q-optimize.png" alt="Q-Optimize" width="100%">

# Q-Optimize: Otonom Enerji Tahsis Motoru

## Proje Vizyonu
Büyük veri merkezleri veya üretim hatlarında anlık yük ve ortam sıcaklığı verisini alıp, Pekiştirmeli Öğrenme (Reinforcement Learning) ile hangi sunucunun ne zaman uyku moduna geçeceğini otonom hesaplayarak enerji maliyetini ve soğutma yükünü düşürmek.

## Mimari
- **Ortam (`EnergyEnv`):** 24 saatlik bölüm; üç zamanlı tarife veya 24 saatlik CSV telemetri profili, gürültülü iş yükü ve N sunuculu bir küme. Aktif sunucu boşta ve yük altında enerji tüketir, uykudaki sunucu çok az tüketir, uyandırmanın enerji bedeli vardır.
- **CSV Telemetri ve PUE Soğutma Çarpanı (`TelemetryRow`, `load_telemetry_csv`):** `hour,demand,tariff,ambient_c` sütunlarına sahip 24 saatlik veri merkezi telemetrisini doğrular ve yükler. Dış ortam sıcaklığı `ambient_c > 22.0°C` olduğunda `pue = 1.0 + max(0.0, ambient_c - 22.0) * 0.015` formülüyle soğutma ek yükünü toplam enerji tüketimine yansıtır.
- **Durum:** `(saat, aktif sunucu sayısı)`. **Aksiyonlar:** Sabit tut / bir sunucuyu uyut / bir sunucuyu uyandır.
- **Ödül:** `−(enerji maliyeti + karşılanamayan yük cezası)`. Ceza, ajanın SLA'yı bozarak tasarruf etmesini engeller.
- **Ajanlar ve Karşılaştırma Politikaları:**
  - `QLearningAgent`: Tablo tabanlı, epsilon-greedy klasik Q-learning.
  - `DoubleQLearningAgent`: İki bağımsız Q tablosu (`q_a`, `q_b`) kullanarak gürültülü ödüllerdeki aşırı tahmin yanlılığını (maximization bias) azaltan Double Q-Learning.
  - `reactive_threshold_policy`: Saatlik beklenen talebe göre güvenlik paylı eşik kuralıyla sunucu uyutup uyandıran sezgisel baz politika.
  - `always_on_policy`: Tüm sunucuları gün boyu açık tutan referans politika.

## Kullanım

Standart Q-Learning eğitimi ve günlük uyku planı:
```bash
cd projects/q-optimize
python optimizer.py --episodes 5000 --servers 8 --seed 42 --save q_table.json
```

Gerçekçi 24 saatlik veri merkezi telemetrisi ve Double Q-Learning ile çalıştırma:
```bash
python optimizer.py --telemetry samples/datacenter_telemetry.csv --algo double-q --episodes 5000 --save double_q.json
```

Tüm politikaları (`always_on`, `reactive`, `q_learning`, `double_q`) aynı rastgele tohumla karşılaştırma (Benchmark modu):
```bash
python optimizer.py --telemetry samples/datacenter_telemetry.csv --benchmark --episodes 5000 --seed 42
```

Çıktı, her politika için günlük ortalama maliyet, enerji tüketimi (kWh), maliyet tasarrufu yüzdesi ve karşılanamayan yük (SLA ihlali) oranını raporlar. Varsayılan ayarlarla simülasyonda yaklaşık **%15+** maliyet tasarrufu, %0,1'in altında karşılanamayan yük ile elde edilir.

## Telemetri CSV Biçimi
`samples/datacenter_telemetry.csv` dosyası 0..23 saatlerini kapsayan 24 satırdan oluşur:
```csv
hour,demand,tariff,ambient_c
0,210,0.08,19.8
...
14,680,0.15,31.2
```

## Yol Haritası
- [x] 24 saatlik CSV telemetri doğrulaması ve PUE soğutma yükü modellemesi
- [x] Double Q-Learning ve sezgisel eşik politikası ile çoklu benchmark modu
- [ ] Gymnasium arayüzü ve PPO/DQN (Stable-Baselines3) karşılaştırması
- [ ] Canlı şebeke fiyatı ve DCIM/SNMP sensör akışı entegrasyonu
