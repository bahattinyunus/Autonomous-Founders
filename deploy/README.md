# Air-Gapped ve Uç Sistem (Edge) Saha Dağıtım Rehberi

Bu dizin, **Autonomous-Founders** projelerinin (`edge-sentinel`, `siber-akinci`, `q-optimize`) internet bağlantısı bulunmayan (air-gapped) fabrikalarda, OT (Operasyonel Teknoloji) ağlarında, kapalı veri merkezlerinde ve Ubuntu / NVIDIA Jetson uç cihazlarında üretim standartlarında çalıştırılması için gereken konteyner ve `systemd` altyapısını içerir.

## Mimari Güvenlik Prensipleri

1. **Sıfır Dış Ağ Bağımlılığı (`internal: true`):** `docker-compose.airgap.yml` içindeki `airgap_net` köprü ağı varsayılan ağ geçidini (default gateway) devre dışı bırakır. Konteynerler dış internete paket gönderemez.
2. **Root Olmayan Çalışma (`founder` - UID/GID `10001`):** Tüm imajlar ve `systemd` servisleri en az yetki prensibiyle yalnızca düşük yetkili `founder` kullanıcısı üzerinden çalışır.
3. **Değiştirilemez Kök Dosya Sistemi (`read_only: true`):** Konteyner kök dizini salt-okunurdur; geçici çıktılar yalnızca RAM üzerindeki `/tmp` (`tmpfs`) alanına yazılabilir.
4. **Yetki Yükseltme Engeli:** Konteynerlerde `no-new-privileges:true` ve `cap_drop: [ALL]`, `systemd` tarafında `NoNewPrivileges=yes` ve `ProtectSystem=strict` zorunludur.

---

## Dizin İçeriği

| Dosya | Açıklama |
| :--- | :--- |
| `Dockerfile.edge-sentinel` | Edge-Sentinel iş güvenliği ve yasak bölge denetim konteyneri (`python:3.12-slim`) |
| `Dockerfile.siber-akinci` | Siber-Akıncı yerel log analizi ve MITRE ATT&CK tehdit tespit konteyneri |
| `Dockerfile.q-optimize` | Q-Optimize Q-learning sunucu enerji ve uyku planlama konteyneri |
| `docker-compose.airgap.yml` | Dış ağa kapalı (`internal: true`), kaynak sınırlı üçlü konteyner orkestrasyonu |
| `systemd/autonomous-founder@.service` | Ubuntu ve NVIDIA Jetson cihazlar için şablon `systemd` saha servisi |

---

## Adım 1: Hazırlık Makinesinde (İnternetli Ortam) İmajların Derlenmesi ve Paketlenmesi

Saha ortamına çıkmadan önce, internet erişimi olan güvenli bir hazırlık (staging) makinesinde depo kök dizinindeyken imajları derleyin:

```bash
# Depo kök dizinine geçin
cd Autonomous-Founders

# 1. Üç servis imajını derleyin (varsayılan hafif mod)
docker build -f deploy/Dockerfile.edge-sentinel -t autonomous-founders/edge-sentinel:1.0.0 .
docker build -f deploy/Dockerfile.siber-akinci  -t autonomous-founders/siber-akinci:1.0.0 .
docker build -f deploy/Dockerfile.q-optimize    -t autonomous-founders/q-optimize:1.0.0 .

# Not: Edge-Sentinel içinde gerçek kamera + YOLO (OpenCV & Ultralytics) katmanı gerekiyorsa:
# docker build --build-arg INSTALL_CV=1 -f deploy/Dockerfile.edge-sentinel -t autonomous-founders/edge-sentinel:1.0.0 .
```

Derlenen tüm imajları tek bir `.tar` arşivine kaydedin ve bütünlük kontrolü için SHA-256 özetini üretin:

```bash
mkdir -p dist-airgap

docker save -o dist-airgap/autonomous-founders-images-1.0.0.tar \
  autonomous-founders/edge-sentinel:1.0.0 \
  autonomous-founders/siber-akinci:1.0.0 \
  autonomous-founders/q-optimize:1.0.0

sha256sum dist-airgap/autonomous-founders-images-1.0.0.tar > dist-airgap/autonomous-founders-images-1.0.0.tar.sha256
```

---

## Adım 2: Fiziksel Taşıma (USB / Taşınabilir SSD ile Air-Gap Geçişi)

Kurumsal OT güvenlik prosedürlerine uygun olarak yazma korumalı USB bellek veya taşınabilir diske aşağıdaki dosyaları kopyalayın:

1. `dist-airgap/autonomous-founders-images-1.0.0.tar`
2. `dist-airgap/autonomous-founders-images-1.0.0.tar.sha256`
3. Depo kodu (en az `deploy/` ve `projects/` dizinleri)
4. (Varsa) Saha YOLO ağırlık dosyası (`ppe_yolov8n.pt`) ve tesise özel `zones.json`

Fabrika / saha sunucusuna medyayı taktıktan sonra önce dosya bütünlüğünü doğrulayın:

```bash
sha256sum -c autonomous-founders-images-1.0.0.tar.sha256
```

---

## Adım 3: Air-Gapped Saha Sunucusunda Konteynerlerin Çalıştırılması

İnternet bağlantısı olmayan hedef makinede imajları yerel Docker motoruna yükleyin ve `docker compose` ile başlatın:

```bash
# 1. Arşivdeki imajları Docker'a yükleyin
docker load -i autonomous-founders-images-1.0.0.tar

# 2. Yüklenen imajları kontrol edin
docker images "autonomous-founders/*"

# 3. Depo kök dizininden air-gap compose yığınını derleme yapmadan başlatın
docker compose -f deploy/docker-compose.airgap.yml up --no-build -d

# 4. Logları ve çıktıları inceleyin
docker compose -f deploy/docker-compose.airgap.yml logs -f
```

### Air-Gap İzolasyonunun Doğrulanması

Saha kabul testinde (SAT) ağın dışarıya tamamen kapalı olduğunu aşağıdaki komutlarla kanıtlayabilirsiniz:

```bash
# Internal bayrağının true olduğunu doğrulayın
docker network inspect autonomous_founders_airgap_net --format '{{.Internal}}'
# Beklenen çıktı: true

# Dış IP erişiminin engellendiğini doğrulayın (Network is unreachable dönmelidir)
docker compose -f deploy/docker-compose.airgap.yml run --rm --no-deps --entrypoint python siber-akinci -c "import urllib.request; urllib.request.urlopen('http://1.1.1.1', timeout=2)"
```

Gerçek saha loglarını ve bölge tanımlarını bağlamak için `deploy/docker-compose.airgap.yml` içindeki salt-okunur (`:ro`) `volumes` yollarını kendi sunucu yollarınızla (örneğin `/var/log/auth.log:/var/log/target/auth_and_access.log:ro`) eşleştirebilirsiniz.

---

## Adım 4: NVIDIA Jetson (Orin / Xavier) ve NVIDIA Container Runtime Notları

NVIDIA Jetson ailesi (`aarch64` / ARM64, JetPack 5.x veya 6.x) üzerinde GPU hızlandırmalı çıkarım yaparken aşağıdaki noktalara dikkat edin:

1. **Mimari Uyumu (`linux/arm64`):** Hazırlık makineniz `x86_64` ise imajları `docker buildx build --platform linux/arm64` ile çapraz derleyin veya doğrudan internete çıkan bir Jetson geliştirme kitinde derleyip `docker save` alın.
2. **NVIDIA Container Runtime:** Jetson cihazda `nvidia-container-toolkit` paketinin kurulu olduğundan emin olun (`sudo nvidia-ctk runtime configure --runtime=docker && sudo systemctl restart docker`).
3. **Compose GPU ve Kamera Erişimi:** Gerçek RTSP veya USB/CSI kamera ve TensorRT/CUDA kullanımı için `edge-sentinel` servisine şu alanları ekleyin:
   ```yaml
   runtime: nvidia
   environment:
     NVIDIA_VISIBLE_DEVICES: all
     NVIDIA_DRIVER_CAPABILITIES: compute,utility,video
     AI_MODEL_PATH: /models/ppe_yolov8n.engine
   devices:
     - /dev/video0:/dev/video0
   volumes:
     - /opt/models:/models:ro
   ```
4. **L4T Taban İmaj Seçeneği:** Jetson üzerinde yerel TensorRT ve JetPack kütüphanelerini doğrudan kullanmak için `Dockerfile.edge-sentinel` içindeki `FROM` satırını JetPack sürümünüze uygun `nvcr.io/nvidia/l4t-pytorch` veya `dustynv/ultralytics` taban imajıyla değiştirip internetli hazırlık aşamasında aynı şekilde `.tar` paketine kaydedebilirsiniz.

---

## Adım 5: Konteynersiz Saha Cihazlarında `systemd` Kurulumu

Docker kullanılmayan düşük kaynaklı endüstriyel Ubuntu PC'lerde veya doğrudan Jetson İşletim Sistemi üzerinde servisleri `systemd` şablon birimi (`autonomous-founder@.service`) ile çalıştırabilirsiniz:

```bash
# 1. Düşük yetkili sistem kullanıcısını oluşturun (sistem logları için gerekirse -G video,adm ekleyin)
sudo groupadd --system founder
sudo useradd --system --gid founder --groups video --home-dir /nonexistent --shell /usr/sbin/nologin founder

# 2. Projeyi /opt altına salt-okunur şekilde kopyalayın
sudo mkdir -p /opt/autonomous-founders
sudo cp -r projects deploy /opt/autonomous-founders/
sudo chown -R root:root /opt/autonomous-founders
sudo chmod -R a+rX /opt/autonomous-founders

# 3. İsteğe bağlı servis ortam değişkenlerini tanımlayın
sudo mkdir -p /etc/autonomous-founders
cat << 'EOF' | sudo tee /etc/autonomous-founders/edge-sentinel.env
LOG_LEVEL=INFO
FOUNDER_ARGS=--zones /opt/autonomous-founders/projects/edge-sentinel/zones.example.json --frames 1000 --interval 0.1
EOF

cat << 'EOF' | sudo tee /etc/autonomous-founders/siber-akinci.env
FOUNDER_ARGS=/var/log/syslog --json --threshold 5 --window 60
EOF

cat << 'EOF' | sudo tee /etc/autonomous-founders/q-optimize.env
FOUNDER_ARGS=--episodes 5000 --servers 8 --seed 42 --save /var/lib/autonomous-founders/q-optimize/q_table.json
EOF

# 4. Şablon systemd birimini kurun ve etkinleştirin
sudo cp /opt/autonomous-founders/deploy/systemd/autonomous-founder@.service /etc/systemd/system/
sudo systemctl daemon-reload

sudo systemctl enable --now autonomous-founder@edge-sentinel.service
sudo systemctl enable --now autonomous-founder@siber-akinci.service
sudo systemctl enable --now autonomous-founder@q-optimize.service
```

### Servis Durumu ve Günlük (Journal) İzleme

```bash
# Servis sağlığını ve cgroup bellek/CPU kullanımını görüntüleyin
systemctl status autonomous-founder@edge-sentinel.service

# Canlı log akışını izleyin
journalctl -u autonomous-founder@edge-sentinel.service -f
```
