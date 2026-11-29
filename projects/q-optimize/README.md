# Q-Optimize: Otonom Enerji Tahsis Motoru

## Proje Vizyonu
Endüstriyel tesislerin ve veri merkezlerinin enerji tüketimini Reinforcement Learning (RL) kullanarak otonom olarak optimize etmek ve karbon ayak izini azaltmak.

## Mimari
- **Model:** PPO (Proximal Policy Optimization) / DQN.
- **Kütüphaneler:** Stable-Baselines3, Gymnasium, Pandas.
- **Veri Akışı:** IoT Sensörleri (Yük, Sıcaklık, Fiyat) -> RL Agent -> Cihaz Kontrolü (Aç/Kapat/Kıs).

## Kurulum
```bash
cd projects/q-optimize
pip install -r requirements.txt
python optimizer.py
```

## Temel Özellikler
- Dinamik yük dengeleme.
- Kestirimci enerji yönetimi (Predictive Maintenance entegreli).
- %15-25 arası enerji tasarrufu hedefi.
- Gerçek zamanlı şebeke fiyat entegrasyonu.
