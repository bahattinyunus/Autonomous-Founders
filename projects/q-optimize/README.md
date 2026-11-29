# Q-Optimize: Otonom Enerji Tahsis Motoru

## Proje Vizyonu
Endüstriyel tesislerin ve veri merkezlerinin enerji maliyetini Reinforcement Learning (RL) ile otonom olarak düşürmek.

## Mimari
- **Ortam (`EnergyEnv`):** 24 saatlik bölüm; üç zamanlı tarife, gürültülü tesis yükü ve kayıplı (%90 verim) bir batarya.
- **Durum:** (saat, batarya seviyesi). **Aksiyonlar:** Bekle / Şarj / Deşarj. **Ödül:** −(şebekeden çekilen kWh × tarife).
- **Ajan (`QLearningAgent`):** Tablo tabanlı, epsilon-greedy Q-learning. Yalnızca standart kütüphane.

## Kullanım
```bash
python optimizer.py --episodes 5000 --seed 42 --save q_table.json
```

Çıktı; bataryasız temel maliyeti, öğrenilen politikanın maliyetini ve saatlik planı gösterir. Varsayılan ayarlarla
simülasyonda yaklaşık **%15** maliyet tasarrufu elde edilir (gece ucuz tarifede şarj, 17:00-22:00 tepe tarifesinde deşarj).

> Bu sonuç sentetik tarife ve yük profiline aittir; gerçek tesis için `tariff` ve `base_demand` fonksiyonları saha verisiyle değiştirilmelidir.

## Yol Haritası
- [ ] Gerçek sayaç/IoT verisinden ortam üretimi
- [ ] Gymnasium arayüzü ve PPO/DQN (Stable-Baselines3) karşılaştırması
- [ ] Canlı şebeke fiyatı entegrasyonu
