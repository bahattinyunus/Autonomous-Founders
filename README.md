# 🚀 Afilli Dursun: Autonomous-Founders Framework

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Deep-Tech](https://img.shields.io/badge/Focus-Deep--Tech-red.svg)](#)
[![Edge-AI](https://img.shields.io/badge/Focus-Edge--AI-green.svg)](#)

> **"Afilli Dursun"** (Let it look fancy) — A comprehensive manifesto and technical framework for the next generation of autonomous technology founders.

---

## 📖 Project Overview

**Afilli Dursun** (Autonomous-Founders) is a strategic blueprint and educational repository designed for technical founders who want to move beyond simple AI wrappers. It focuses on **Deep-Tech**, **Edge-AI**, and **Autonomous Systems** that solve real-world B2B problems in industrial, cybersecurity, and energy sectors.

This project provides a complete roadmap from **0 to 1**, emphasizing local intelligence, hardware integration, and epistemic technology philosophy.

---

## ✨ Key Features

- **Epistemic Philosophy Manifesto:** A philosophical foundation for building sovereign technology.
- **0-to-1 Entrepreneurship Curriculum:** A structured roadmap for technical founders.
- **Edge-Sentinel:** Real-time, local computer vision for industrial safety.
- **Siber-Akıncı:** Autonomous, local LLM-based cyber threat intelligence agents.
- **Q-Optimize:** Reinforcement Learning motor for industrial energy optimization.
- **Opportunity Scanning Scripts:** Automated tools for B2B market gap analysis.

---

## 🛠 Technical Specifications

| Component | Technology Stack | Use Case |
| :--- | :--- | :--- |
| **Edge Vision** | YOLOv10, TensorRT, OpenCV | Industrial Safety & Quality |
| **LLM Agents** | Llama-3, Mistral, LangChain | Cybersecurity & SOC Automation |
| **Optimization** | Stable-Baselines3, Gymnasium | Energy & Logistics |
| **Deployment** | Docker, Ubuntu, ROS2 | Distributed & Air-gapped Systems |
| **Edge Hardware** | NVIDIA Jetson, Coral TPU | Low-latency local processing |

---

## 🚀 Getting Started

### Prerequisites

- **OS:** Ubuntu 22.04 LTS (Recommended) or Windows with WSL2.
- **Hardware:** NVIDIA GPU (for local AI models) or Edge devices like Jetson.
- **Environment:** Python 3.10 or higher.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/Autonomous-Founders.git
   cd Autonomous-Founders
   ```

2. **Set up the virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize sub-projects:**
   ```bash
   # For Edge-Sentinel
   cd projects/edge-sentinel && pip install -r requirements.txt
   ```

---

## 💡 Usage Guidelines

### 1. Market Analysis
Run the opportunity scanner to identify high-potential B2B sectors:
```bash
python scripts/opportunity_scanner.py
```

### 2. Running Autonomous Agents
Each project in the `projects/` directory is self-contained. For example, to start the Cyber-Sentinel agent:
```bash
python projects/siber-akinci/agent.py
```

### 3. Studying the Curriculum
Navigate to `guides/` to explore the structured entrepreneurship roadmap and technical deep-dives.

---

## ⚙️ Configuration

System-wide settings can be configured via environment variables or project-specific `.env` files.

- `AI_MODEL_PATH`: Path to local model weights (e.g., `.pt`, `.onnx`).
- `EDGE_DEVICE_TYPE`: `jetson`, `tpu`, or `cpu`.
- `LOG_LEVEL`: `INFO`, `DEBUG`, or `ERROR`.

Refer to individual project `README.md` files in `projects/` for detailed configuration options.

---

## 📦 Dependency Requirements

The framework relies on several core libraries:
- **Core AI:** `torch`, `torchvision`, `ultralytics`
- **LLM Stack:** `transformers`, `langchain`, `bitsandbytes`
- **Optimization:** `gymnasium`, `stable-baselines3`
- **Infrastructure:** `docker`, `requests`, `pyyaml`

See [requirements.txt](requirements.txt) for the full list of versions.

---

## ⚠️ Limitations & Troubleshooting

### Known Limitations
- **Hardware Dependency:** Local LLM agents require significant VRAM (min 8GB-16GB for 7B models).
- **Edge Performance:** TensorRT optimization is mandatory for real-time vision on Jetson devices.
- **Air-gapped Sync:** Initial model downloads require an internet connection.

### Troubleshooting
- **CUDA Errors:** Ensure your NVIDIA drivers and CUDA toolkit are compatible with the `torch` version installed.
- **Memory Leaks:** When running multiple agents, use Docker containers to isolate resources.
- **Model Loading Issues:** Verify the checksums of local weight files if models fail to initialize.

---

## 🤝 Contribution Guidelines

We welcome contributions from "Alaylı" (self-taught) developers and system architects!

1. **Fork the project.**
2. **Create your Feature Branch** (`git checkout -b feature/AmazingFeature`).
3. **Commit your Changes** (`git commit -m 'Add some AmazingFeature'`).
4. **Push to the Branch** (`git push origin feature/AmazingFeature`).
5. **Open a Pull Request.**

Please ensure your code adheres to the project's **Epistemic Philosophy**.

---

## 📞 Contact Information

**Maintainer:** B. Yunus ÇETİN
- **Role:** AI Researcher & Developer | Epistemic Technology Philosophy
- **Profile:** [arch-yunus](https://github.com/arch-yunus)
- **Manifesto:** See [manifesto.md](manifesto/manifesto.md)

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
*Autonomous-Founders: Built for those who build the future.*
