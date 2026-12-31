# The AI Coin Payphone (AI Coin Phone Booth)

> **TinkerHub ScrapHack '26** — Turning vintage hardware scrap into a screen-free AI learning station.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Hardware-Raspberry%20Pi-A22846?logo=raspberrypi&logoColor=white)
![Groq API](https://img.shields.io/badge/AI-Groq%20Whisper%20%2B%20LLM-F55036)
![License](https://img.shields.io/badge/License-MIT-green)

**Presented by Team FAHHH!** — Saron Mani, Shilpa Sunder, and Amaljith Baby  
**Mentored by:** Ejo James

---

## Why We Built This

Schools strictly ban smartphones to keep students focused—leaving kids locked out of exploring modern conversational AI tools. **The AI Coin Payphone** upcycles a decommissioned retro coin-box landline telephone into a hands-on, **screen-free AI learning booth**:

- **Safe AI Exposure:** Voice-first interaction without smartphones or screen addiction.
- **Curio-Box Learning:** Students drop a coin or token to ask science, math, or history questions in quick conversational chunks.
- **E-Waste Upcycling:** Breathes new life into scrap public payphones using low-cost embedded electronics.

<p align="center">
  <img src="assets/images/coin-box-base.png" alt="Retro Coin Box Payphone Base" width="380" />
</p>

---

## How It Works

1. **Insert Coin:** An IR obstacle sensor (`GPIO 17`) mounted along the coin chute detects fast coin drops (`< 0.5s` blockage duration, preventing users from tricking it with a finger).
2. **Double-Beep & Listen:** A passive buzzer (`GPIO 22`) emits an `880 Hz` double beep signaling the user to speak into the Bluetooth handset microphone.
3. **Cloud AI Pipeline:**
   - Captures speech locally via `SpeechRecognition` (`pause_threshold = 1.2s`).
   - Transcribes audio using **Groq Whisper (`whisper-large-v3`)**.
   - Generates a short, conversational answer via **Groq LLM (`openai/gpt-oss-20b`)**.
4. **Mechanical Feedback:** A servo motor (`GPIO 18`, externally powered) rotates by `5°` for `1.2s` and snaps back to `0°` right after the AI generates its answer.
5. **Single-Beep & Playback:** `gTTS` synthesizes the reply into speech, the buzzer plays a single `0.3s` beep, and `mpg321` plays the answer through the 3.5mm external speaker (overdriven to `150%` via PipeWire).

```text
[Coin Drop] ──► IR Sensor (GPIO 17, < 0.5s)
                      │
                      ▼
        Passive Buzzer Double-Beep (GPIO 22, 880Hz)
                      │
                      ▼
      Bluetooth Handset Mic (PipeWire HSP/HFP) ──► temp.wav
                      │
                      ▼
         Groq API (whisper-large-v3 -> openai/gpt-oss-20b)
                      │
                      ▼
         Servo Kick Feedback (GPIO 18, 5° for 1.2s)
                      │
                      ▼
     gTTS (response.mp3) ──► Single Beep ──► 3.5mm Speaker (150%)
```

---

## Hardware Build Gallery

| Raspberry Pi + GPIO Breadboard | Full Hackathon Bench Setup | Disassembled Coin Chute & IR Sensor |
| :---: | :---: | :---: |
| ![Raspberry Pi Breadboard](assets/images/raspberry-pi-breadboard.png) | ![Hackathon Bench Setup](assets/images/hackathon-bench-setup.png) | ![Coin Chute Assembly](assets/images/coin-chute-assembly.png) |

---

## Hardware & Pinout Overview

| Component | GPIO (BCM) | Physical Pin | Key Detail |
| :--- | :---: | :---: | :--- |
| **IR Coin-Drop Sensor** | `GPIO 17` | Pin 11 | Active-low, filters drops `< 0.5s` |
| **Passive Buzzer** | `GPIO 22` | Pin 15 | `PWMOutputDevice` at `880 Hz` |
| **Servo Motor** | `GPIO 18` | Pin 12 | `AngularServo` (`5°` kick), **external 5V + common GND** |
| **Speaker** | 3.5mm Jack | Audio Out | Split-routed via PipeWire at `150%` |
| **Microphone** | Bluetooth | Wireless | BlueZ `headset-head-unit` (HSP/HFP) |

See [docs/HARDWARE_WIRING.md](docs/HARDWARE_WIRING.md) for the full schematic and power safety notes.

---

## Repository Structure

```text
ai-coin-payphone/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example
├── .gitignore
├── src/
│   └── caller.py                         # Main Raspberry Pi AI booth script
├── scripts/
│   ├── setup_env.sh                      # Installs APT + Python dependencies
│   ├── setup_audio.sh                    # Bluetooth HSP/HFP & PipeWire routing helper
│   └── run_booth.sh                      # Launches caller.py with ALSA/JACK noise filtered
├── systemd/
│   └── aibooth.service                   # Optional headless auto-boot user service
├── docs/
│   ├── HARDWARE_WIRING.md                # GPIO pinout, buzzer PWM, external servo power
│   ├── AUDIO_BLUETOOTH_SETUP.md          # PipeWire + BlueZ split audio guide
│   ├── AUTOSTART_GUIDE.md                # systemd user service + linger setup
│   ├── TROUBLESHOOTING.md                # Real fixes from the hackathon
│   └── presentation/
│       └── ScrapHack_AI_Coin_Phone_Booth.pdf
└── assets/
    └── images/                           # Hardware build & team photos
```

---

## Quick Start

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/saron-mani/ai-coin-payphone.git
cd ai-coin-payphone
chmod +x scripts/*.sh
./scripts/setup_env.sh
```

### 2. Configure Your Groq API Key

```bash
cp .env.example .env
nano .env
```

Set `GROQ_API_KEY` to your key from the [Groq Console](https://console.groq.com/keys). *(Never commit `.env` to GitHub—it is already listed in `.gitignore`.)*

### 3. Connect Bluetooth Handset & Split Audio

```bash
./scripts/setup_audio.sh <YOUR_HEADSET_MAC>
```

For manual step-by-step PipeWire commands, see [docs/AUDIO_BLUETOOTH_SETUP.md](docs/AUDIO_BLUETOOTH_SETUP.md).

### 4. Run the AI Coin Payphone

```bash
./scripts/run_booth.sh
```

*(Want it to launch automatically on Raspberry Pi boot? Follow [docs/AUTOSTART_GUIDE.md](docs/AUTOSTART_GUIDE.md).)*

---

## Documentation & Pitch Deck

- [Hardware & GPIO Wiring Guide](docs/HARDWARE_WIRING.md)
- [Audio & Bluetooth Setup (PipeWire + BlueZ)](docs/AUDIO_BLUETOOTH_SETUP.md)
- [Headless Auto-Start with systemd](docs/AUTOSTART_GUIDE.md)
- [Troubleshooting & Hackathon Fixes](docs/TROUBLESHOOTING.md)
- [ScrapHack '26 Presentation PDF](docs/presentation/ScrapHack_AI_Coin_Phone_Booth.pdf)
- [LinkedIn Carousel (5 slides)](docs/presentation/LinkedIn_Carousel.pdf)

---

## Team FAHHH! & Credits

Built with scrap, solder, and caffeine at **TinkerHub ScrapHack '26**.

- **Saron Mani**
- **Shilpa Sunder**
- **Amaljith Baby**
- **Mentor:** Ejo James

| Team FAHHH! & Friends at ScrapHack '26 | Special Thanks |
| :---: | :---: |
| ![Team ScrapHack](assets/images/team-scraphack.jpg) | ![Special Thanks](assets/images/scraphack-thanks.jpg) |

*Sahayathinum pinthunakkum snehathode oraayiram poochendukal!*

---

## Acknowledgements

- Fab Lab MEC for the Raspberry Pi.
- Fab Lab MEC for the breadboards, passive buzzer, and IR sensors.
- A senior student for the SD card.
- Mentor Ejo James for his guidance and support.
- TinkerHub MEC for ScrapHack '26 at SPDK Hall.
