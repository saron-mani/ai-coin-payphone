# Audio Routing & Bluetooth Setup (PipeWire + BlueZ)

The AI Coin Payphone uses **split audio routing** managed by PipeWire:
- **Microphone Input:** Bluetooth handset/headset running in **HSP/HFP** (`headset-head-unit`) mode.
- **Speaker Output:** Raspberry Pi built-in **3.5mm audio jack** (`alsa_output.platform-3f00b840.mailbox.stereo-fallback`) boosted to `150%` volume (or optionally routed to the Bluetooth headset speaker).

---

## 1. Pair and Connect the Bluetooth Headset

First, disable Bluetooth on nearby phones/laptops so the headset does not auto-connect elsewhere, then put the headset in pairing mode.

```bash
sudo rfkill unblock bluetooth
bluetoothctl
```

Inside the `bluetoothctl` interactive prompt (replace `<MAC>` with your headset's address, e.g., `14:15:22:33:4A:CF`):

```text
power on
agent on
default-agent
scan on
# Wait for your headset MAC address to appear
scan off
pair <MAC>
trust <MAC>
connect <MAC>
exit
```

---

## 2. Switch Bluetooth Card to Headset Profile (HSP/HFP)

Bluetooth headsets default to **A2DP** (high-quality audio output only, microphone disabled). Switch the card to `headset-head-unit` to enable the microphone:

```bash
# Replace colons with underscores for bluez_card
pactl set-card-profile bluez_card.14_15_22_33_4A_CF headset-head-unit
```

---

## 3. Set Default Microphone (Source) & Speaker (Sink)

Find the exact PipeWire source ID and sink name:

```bash
pactl list sources short | grep bluez
pactl list sinks short
```

> **Tip:** Newer PipeWire versions may include colons (`:`) in `bluez_input` names (e.g., `bluez_input.14:15:22:33:4A:CF`), which can cause `pactl set-default-source <name>` to throw `Failure: No such entity`. Always use the **numeric ID** from the leftmost column instead!

```bash
# Example: setting microphone source by numeric ID (e.g., 86)
pactl set-default-source 86
# Alternative native PipeWire command:
wpctl set-default 86

# Set speaker output to the 3.5mm headphone jack (split routing)
pactl set-default-sink alsa_output.platform-3f00b840.mailbox.stereo-fallback

# Overdrive output volume to 150% for clear booth playback
pactl set-sink-volume @DEFAULT_SINK@ 150%
```

---

## 4. Verify Active Audio Routing

```bash
pactl info | grep -E "Default Sink|Default Source"
wpctl status
```

Look for the `*` asterisk next to your active default sink and source in `wpctl status`. A `SUSPENDED` state when idle is normal—PipeWire wakes the microphone automatically as soon as `caller.py` opens `sr.Microphone()`.

---

## Quick Automation Script

You can run the bundled helper script to apply all of the above in one step:

```bash
chmod +x scripts/setup_audio.sh
./scripts/setup_audio.sh 14:15:22:33:4A:CF
```
