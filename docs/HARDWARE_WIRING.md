# Hardware & GPIO Wiring Guide

This guide covers the complete physical wiring for **The AI Coin Payphone** on a Raspberry Pi using `gpiozero` with the `lgpio` pin factory.

---

## GPIO Pinout Summary

| Component | Signal / Pin | Raspberry Pi GPIO (BCM) | Physical Pin | Power Source | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **IR Coin-Drop Sensor** | OUT / Signal | `GPIO 17` | Pin 11 | Pi `3.3V` / `5V` + `GND` | Active-low (`active_state=False`). Rejects blockages `>= 0.5s`. |
| **Passive Buzzer** | Signal (`+` / `I/O`) | `GPIO 22` | Pin 15 | Pi `3.3V` (if 3-pin) + `GND` (Pin 14) | Driven at `880 Hz` via `PWMOutputDevice`. |
| **Servo Motor** | Signal (Orange/Yellow) | `GPIO 18` | Pin 12 | **External 5V Supply** + **Common GND** (Pin 6) | Hardware PWM pin. Rotates `5°` for `1.2s`. |
| **Speaker Output** | 3.5mm TRS Jack | Built-in Audio | 3.5mm Port | Self-powered external speaker | Overdriven to `150%` via PipeWire (`pactl`). |
| **Handset Mic Input** | Bluetooth HSP/HFP | Onboard Bluetooth | Wireless | Headset battery | Paired via `bluetoothctl` in `headset-head-unit` mode. |

---

## Critical Servo Power Warning (Common Ground Circuit)

> **Do NOT power the servo motor from the Raspberry Pi's 5V pin.**
> During hackathon testing, powering the servo directly off the Pi caused sudden current spikes, voltage brownouts, board overheating, and immediate reboots.

Wire the servo using a dedicated external 5V wall adapter (e.g., stripped USB power cable) while sharing a **common ground** with the Raspberry Pi:

```text
  [External 5V Adapter]                [Servo Motor]               [Raspberry Pi]
   +5V (Red) -------------------------> VCC (Red)
   GND (Black) ------+----------------> GND (Brown/Black)
                     |
                     +-------------------------------------------> GND (Pin 6)
                                        Signal (Orange/Yellow) <-- GPIO 18 (Pin 12)
```

### Mechanical Check Before Powering On
Before running the script, gently rotate the servo horn by hand while powered off to verify nothing inside the telephone casing obstructs its `5°` travel path. A physically stalled servo draws maximum stall current and will overheat rapidly.

---

## Passive Buzzer Wiring

This build uses a **passive buzzer** (not an active buzzer). Active buzzers oscillate internally on DC power, whereas passive buzzers require a square-wave PWM signal (`880 Hz` in this project).

- **Bare 2-pin passive buzzer:**
  - Longer leg (`+`) → **GPIO 22** (Physical Pin 15)
  - Shorter leg (`-`) → **GND** (Physical Pin 14)
- **3-pin passive buzzer breakout module:**
  - `VCC` (`+`) → **3.3V** (Physical Pin 1 or 17)
  - `GND` (`-`) → **GND** (Physical Pin 14)
  - `I/O` (`S`) → **GPIO 22** (Physical Pin 15)

---

## IR Coin-Drop Sensor Logic

The IR obstacle sensor is mounted directly along the disassembled payphone coin chute:
- A falling coin breaks the IR beam very briefly (typically `< 0.5s`).
- `caller.py` measures the exact blockage duration between `wait_for_active()` and `wait_for_inactive()`.
- Any blockage lasting `0.5s` or longer (e.g., a finger or paper stuck in the slot) is ignored so users cannot trick the coin mechanism.
