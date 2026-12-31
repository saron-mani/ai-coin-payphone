# Troubleshooting & Hackathon Fixes

Real issues encountered while building **The AI Coin Payphone** during ScrapHack '26 and how we solved them.

---

## 1. Passive Buzzer Won't Stop Beeping After First Trigger
- **Symptom:** Using `gpiozero.TonalBuzzer`, calling `buzzer.stop()` failed to stop the tone, leaving GPIO 22 stuck oscillating or HIGH.
- **Cause:** Known issue between `TonalBuzzer` and the `lgpio` pin factory on newer Python 3.13 / Raspberry Pi OS builds.
- **Fix:** Switched to `PWMOutputDevice(22, frequency=880, initial_value=0)` and explicitly toggled `buzzer.value = 0.5` (on) and `buzzer.value = 0` (off).

---

## 2. Raspberry Pi Overheating & Sudden Reboots When Servo Moves
- **Symptom:** The moment the AI generated text and triggered the `5°` servo movement, the Pi overheated and rebooted immediately.
- **Cause:** Voltage brownout / overcurrent draw on the Pi's 5V rail (aggravated if the servo arm encounters mechanical resistance).
- **Fix:**
  1. Disconnected the servo's red `+5V` wire from the Raspberry Pi immediately.
  2. Powered the servo from an **isolated external 5V supply** while tying the external `GND` to a Raspberry Pi `GND` pin (common ground).
  3. Checked CPU temperature after recovery using `vcgencmd measure_temp`.

---

## 3. Bluetooth Error: `org.bluez.Error.Failed br-connection-page-timeout`
- **Symptom:** `bluetoothctl connect <MAC>` timed out repeatedly.
- **Cause:** The headset was asleep, already connected to a smartphone, or the Pi's Bluetooth cache/radio stalled after a power cycle.
- **Fix:**
  1. Turn off Bluetooth on nearby smartphones/laptops and force the headset into active pairing mode.
  2. Run `sudo rfkill unblock bluetooth && sudo systemctl restart bluetooth`.
  3. Remove the stale profile (`bluetoothctl remove <MAC>`), re-scan, `pair`, `trust`, and `connect`.

---

## 4. PipeWire Error: `Failure: No such entity` on `pactl set-default-source`
- **Symptom:** Running `pactl set-default-source bluez_input.14:15:22:33:4A:CF` failed even though the exact name appeared in `pactl list sources short`.
- **Cause:** Two common culprits:
  1. MAC address mismatch when switching to a different Bluetooth headset.
  2. Colons (`:`) in PipeWire's `bluez_input` node name breaking `pactl` argument parsing.
- **Fix:** Use the **numeric source ID** from `pactl list sources short | grep bluez` (e.g., `pactl set-default-source 86` or `wpctl set-default 86`).

---

## 5. ALSA / JACK Warning Spam in Terminal
- **Symptom:** `PyAudio` / `SpeechRecognition` prints dozens of harmless ALSA and JACK stderr warnings when initializing the microphone.
- **Fix:** Launch using `./scripts/run_booth.sh` or filter stderr directly:
  ```bash
  python src/caller.py 2> >(grep -v -i 'ALSA\|jack' >&2)
  ```
