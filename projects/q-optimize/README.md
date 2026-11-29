<img src="../../assets/q-optimize.svg" alt="Q-Optimize" width="100%">

# Q-Optimize: Otonom Enerji Tahsis Motoru

## Proje Vizyonu
Büyük veri merkezleri veya üretim hatlarında anlık yük verisini alıp, Pekiştirmeli Öğrenme (Reinforcement Learning) ile hangi sunucunun ne zaman uyku moduna geçeceğini otonom hesaplayarak enerji maliyetini düşürmek.

## Mimari
- **Ortam (`EnergyEnv`):** 24 saatlik bölüm; üç zamanlı tarife, gürültülü iş yükü ve N sunuculu bir küme. Aktif sunucu boşta ve yük altında enerji tüketir, uykudaki sunucu çok az tüketir, uyandırmanın enerji bedeli vardır.
- **Durum:** (saat, aktif sunucu sayısı). **Aksiyonlar:** Sabit tut / bir sunucuyu uyut / bir sunucuyu uyandır.
- **Ödül:** −(enerji maliyeti + karşılanamayan yük cezası). Ceza, ajanın SLA'yı bozarak tasarruf etmesini engeller.
- **Ajan (`QLearningAgent`):** Tablo tabanlı, epsilon-greedy Q-learning. Yalnızca standart kütüphane.

## Kullanım
```bash
python optimizer.py --episodes 5000 --servers 8 --seed 42 --save q_table.json
```

Çıktı bir "Öncesi ve Sonrası" raporudur: tüm sunucular açıkken ve öğrenilen politikayla günlük maliyet, enerji ve karşılanamayan yük oranı ile saatlik uyku planı. Varsayılan ayarlarla simülasyonda yaklaşık **%15** maliyet tasarrufu, %0,02 karşılanamayan yük ile elde edilir.

> Bu sonuç sentetik tarife ve yük profiline aittir; gerçek tesis için `tariff`, `base_demand` ve sunucu güç parametreleri saha verisiyle değiştirilmelidir.

## Yol Haritası
- [ ] Gerçek IoT/sayaç verisinden ortam üretimi
- [ ] Gymnasium arayüzü ve PPO/DQN (Stable-Baselines3) karşılaştırması
- [ ] Canlı şebeke fiyatı entegrasyonu
