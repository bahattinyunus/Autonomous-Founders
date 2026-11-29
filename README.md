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
   git clone https://github.com/bahattinyunus/Autonomous-Founders.git
   cd Autonomous-Founders
   ```

2. **Set up the virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Run it.** The reference implementations and the scanner use only the Python standard library, so nothing else is required for the default (simulation / rule-based) modes.

4. **Optional extras:**
   ```bash
   pip install -r requirements-dev.txt                    # pytest + ruff
   pip install -r projects/edge-sentinel/requirements.txt  # real camera + YOLO mode
   pip install -r requirements.txt                         # full deep-tech stack (torch, transformers, ...)
   ```

---

## 💡 Usage Guidelines

### 1. Market Analysis
Score and rank B2B opportunities (pain, budget, edge fit, access, competition) from `scripts/opportunities.json` or your own file:
```bash
python scripts/opportunity_scanner.py
python scripts/opportunity_scanner.py my_field_notes.json --sector Enerji --json
```

### 2. Running the Projects
Each project in `projects/` is a self-contained, runnable reference implementation:
```bash
# Edge-Sentinel: PPE + forbidden-zone analysis on a simulated detection stream
python projects/edge-sentinel/main.py --frames 100 --seed 1

# Siber-Akıncı: detect brute force, SQLi, traversal, XSS and recon in SSH/web logs
python projects/siber-akinci/agent.py                       # bundled sample log
python projects/siber-akinci/agent.py /var/log/auth.log --json --fail-on high

# Q-Optimize: train a Q-learning agent for battery/tariff arbitrage and compare to baseline
python projects/q-optimize/optimizer.py --episodes 5000
```

### 3. Studying the Curriculum
Navigate to `guides/` to explore the structured entrepreneurship roadmap and technical deep-dives.

---

## ⚙️ Configuration

System-wide settings can be configured via environment variables or project-specific `.env` files.

- `AI_MODEL_PATH`: Path to local YOLO weights for Edge-Sentinel's camera mode (same as `--model`).
- `LOG_LEVEL`: `INFO`, `DEBUG`, or `ERROR` (Edge-Sentinel).
- `OLLAMA_HOST` / `OLLAMA_MODEL`: Local LLM endpoint and model for Siber-Akıncı's `--llm` option (default `http://localhost:11434`, `llama3`).

Refer to individual project `README.md` files in `projects/` for detailed configuration options.

---

## 📦 Dependency Requirements

The default modes of all projects run on the standard library alone. The broader stack targeted by the curriculum:
- **Core AI:** `torch`, `torchvision`, `ultralytics`
- **LLM Stack:** `transformers`, `langchain`, `bitsandbytes`
- **Optimization:** `gymnasium`, `stable-baselines3`
- **Infrastructure:** `docker`, `requests`, `pyyaml`

See [requirements.txt](requirements.txt) for the full list of versions.

---

## 🧪 Testing

```bash
pip install -r requirements-dev.txt
pytest -q
ruff check .
```

The same checks run on every push and pull request via GitHub Actions (`.github/workflows/ci.yml`).

---

## ⚠️ Limitations & Troubleshooting

### Known Limitations
- **Reference Implementations:** Edge-Sentinel's camera mode needs a YOLO model trained on `person` / `helmet` / `vest` classes (not bundled) and has only been exercised in simulation. Siber-Akıncı's detection is rule-based; the LLM only summarizes findings. Q-Optimize runs on a simulated tariff and load profile.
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
