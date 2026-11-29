# Siber-Akıncı: Otonom Tehdit İstihbarat Ajanı

## Proje Vizyonu
Şirket ağlarındaki devasa log gürültüsünü (SIEM) yerel bir LLM ile süzerek, gerçek siber tehditleri otonom olarak tespit etmek ve proaktif savunma geliştirmek.

## Mimari
- **Model:** Llama-3 / Mistral (Fine-tuned for Cybersecurity).
- **Altyapı:** Yerel GPU sunucusu (Dockerized), LangChain, Vector DB (ChromaDB/Qdrant).
- **Veri Akışı:** SIEM Logları -> LLM Agent -> Tehdit Analizi -> Otomatik Kural Oluşturma.

## Kurulum
```bash
cd projects/siber-akinci
pip install -r requirements.txt
python agent.py
```

## Temel Özellikler
- False-positive (yanlış alarm) eliminasyonu.
- Otonom sızma testi (Pentest) simülasyonları.
- Zero-day tehdit vektörü analizi.
- Yerel ağda (Air-gapped) çalışma yeteneği.
