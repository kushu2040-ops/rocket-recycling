# 🚀 Rocket Recycling — RL Control Center

> A professional desktop application wrapping the [jiupinjia/rocket-recycling](https://github.com/jiupinjia/rocket-recycling) PPO simulation with a full GUI, live parameter sliders, real-time stats, and a dark aerospace theme.

---

## ✨ Features

| Feature | Description |
|---|---|
| **One-click launch** | Double-click `launch.bat` — no terminal needed |
| **Live simulation canvas** | Renders the rocket physics in-window (OpenCV → Qt) with HUD overlay |
| **Control panel** | 15+ sliders across Physics, Reward Shaping, PPO Hyperparameters |
| **Real-time reward chart** | pyqtgraph-powered live reward curve (raw + moving avg) |
| **Metric cards** | Episode count, avg/best reward, success rate, steps/sec, device |
| **Task selector** | Toggle between Hovering and Landing missions |
| **Rocket selector** | Switch between Falcon 9 and Starship body shapes |
| **Training controls** | Start, Pause, Resume, Reset, Save, Load, Inference |
| **Auto-save** | Checkpoint saved every 1000 episodes automatically |
| **GPU support** | CUDA-accelerated training (RTX 3050 / VRAM-aware defaults) |
| **Dark aerospace theme** | Electric blue accents, monospace fonts, fully custom QSS |
| **Keyboard shortcuts** | `Space` pause · `T` train · `R` reset · `I` inference · `Ctrl+S` save |
| **Splash screen** | Programmatic splash on launch |

---

## 🗂️ Project Structure

```
rocket-recycling-main/
├── app.py                  ← Entry point (run this!)
├── launch.bat              ← Double-click launcher (Windows)
├── setup.bat               ← One-time environment setup
├── rocket_app.spec         ← PyInstaller spec (build .exe)
├── generate_icon.py        ← Generates assets/rocket.png
├── requirements_app.txt    ← All dependencies
│
├── app/                    ← GUI package
│   ├── __init__.py
│   ├── main_window.py      ← QMainWindow – top-level wiring
│   ├── control_panel.py    ← Left sidebar with all sliders
│   ├── render_canvas.py    ← Simulation display widget
│   ├── stats_panel.py      ← Bottom stats strip + live chart
│   ├── sim_engine.py       ← QThread running PPO training/inference
│   └── styles.py           ← Dark theme stylesheet + palette
│
├── assets/                 ← Icons and images
│   └── rocket.png
│
├── rocket.py               ← Original: 2D physics environment
├── ppo.py                  ← Original: PPO-Clip + GAE agent
├── training_visuals.py     ← Original: matplotlib reward curve
├── utils.py                ← Original: geometry helpers
├── example_train.py        ← Original: terminal training script
├── example_inference.py    ← Original: terminal inference script
├── hover.jpg               ← Background image (hover task)
└── landing.jpg             ← Background image (landing task)
```

---

## ⚡ Quick Start

### Step 1 — Install PyTorch (CUDA 12.1 for RTX 3050)

Open a terminal in this folder and run:

```bat
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### Step 2 — Install remaining dependencies

```bat
pip install PyQt6 pyqtgraph numpy==1.26.4 opencv-python matplotlib
```

Or use the helper script:
```bat
setup.bat
```

### Step 3 — Generate icon (optional, one-time)

```bat
python generate_icon.py
```

### Step 4 — Launch

```bat
python app.py
```
or double-click **`launch.bat`**

---

## 🎮 How to Use

### Training from scratch
1. Select **Task Mode** (Hovering or Landing)
2. Adjust any sliders you want to experiment with
3. Click **▶ Start Training**
4. Watch the rocket learn in real time!
5. The checkpoint saves automatically every 1000 episodes

### Running inference on a trained model
1. Click **📂 Load** to pick a `.pt` checkpoint
   — OR — let training auto-save and it'll appear automatically
2. Click **🎞 Run Inference** to watch the trained agent

### Keyboard shortcuts
| Key | Action |
|---|---|
| `T` | Start / Stop training |
| `Space` | Pause / Resume |
| `R` | Reset episode |
| `I` | Run inference |
| `Ctrl+S` | Save checkpoint now |

---

## 🎛️ Slider Reference

### Environment · Physics
| Slider | What it does |
|---|---|
| **Drag Coefficient** | Air drag; terminal speed ≈ √(g/k). Higher = more drag |
| **Max Episode Steps** | How long each episode can last before timeout |

### Reward · Shaping
| Option | What it does |
|---|---|
| **Hover reward** | `Legacy` = simple distance+pose · `Shaped v1` = precision tracking |
| **Landing reward** | `Shaped v1` (recommended) = progressive braking potential |

### PPO · Hyperparameters
| Slider | What it does |
|---|---|
| **Learning Rate** | Log-scale: Adam step size (1e-5 → 1e-2) |
| **Discount γ** | How much future rewards matter (0.99 = standard) |
| **GAE λ** | Advantage estimation smoothing (0.95 = standard) |
| **Clip ε** | PPO trust-region clipping (0.2 = standard) |
| **Entropy Coeff** | Exploration bonus magnitude |
| **PPO Epochs** | Gradient reuse passes per rollout |
| **Mini-batch Size** | Gradient batch size |
| **Rollout Steps** | Steps collected per environment per update |
| **Parallel Envs** | Number of simultaneous simulation environments |
| **Sim Speed** | Rendering speed multiplier (doesn't affect training speed) |

---

## 🔨 Build Standalone `.exe`

```bat
pip install pyinstaller
pyinstaller rocket_app.spec
```

Output: `dist/RocketRecycling.exe` (~200–300 MB with CUDA libraries)

---

## 🖥️ System Requirements

| Component | Minimum | Recommended |
|---|---|---|
| OS | Windows 10 | Windows 11 |
| Python | 3.9+ | 3.13.5 |
| CPU | Any x64 | Intel/AMD 6+ cores |
| RAM | 8 GB | 16 GB |
| GPU | CPU-only mode | NVIDIA RTX (CUDA 12.1+) |
| VRAM | — | 4 GB (RTX 3050) |
| Storage | 2 GB | 5 GB |

---

## 📚 Credits

- Original RL environment & PPO implementation: [jiupinjia/rocket-recycling](https://github.com/jiupinjia/rocket-recycling) by Zhengxia Zou
- GUI wrapper, desktop application, theming: College Major Project
