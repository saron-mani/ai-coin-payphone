#!/usr/bin/env bash
# Helper to connect Bluetooth headset, switch to HSP/HFP, and configure PipeWire split routing.
# Usage: ./scripts/setup_audio.sh <BLUETOOTH_MAC> [3.5MM_SINK_NAME]
# Example: ./scripts/setup_audio.sh 14:15:22:33:4A:CF

set -e

BT_MAC="${1:?Usage: $0 <BLUETOOTH_MAC> [OUTPUT_SINK]}"
BT_UNDERSCORE="${BT_MAC//:/_}"
OUTPUT_SINK="${2:-alsa_output.platform-3f00b840.mailbox.stereo-fallback}"

echo "==> Unblocking Bluetooth and connecting to ${BT_MAC}..."
sudo rfkill unblock bluetooth
bluetoothctl connect "${BT_MAC}"
sleep 2

echo "==> Switching BlueZ card to headset-head-unit (HSP/HFP)..."
pactl set-card-profile "bluez_card.${BT_UNDERSCORE}" headset-head-unit
sleep 1

echo "==> Detecting BlueZ microphone source ID..."
SOURCE_ID=$(pactl list sources short | grep "bluez_input" | head -n 1 | awk '{print $1}')

if [ -n "${SOURCE_ID}" ]; then
    echo "==> Setting default microphone source to ID ${SOURCE_ID}..."
    pactl set-default-source "${SOURCE_ID}" || wpctl set-default "${SOURCE_ID}"
else
    echo "WARNING: Could not find a bluez_input source. Run 'pactl list sources short' manually."
fi

echo "==> Setting default speaker sink to ${OUTPUT_SINK} (150% volume)..."
pactl set-default-sink "${OUTPUT_SINK}" || true
pactl set-sink-volume @DEFAULT_SINK@ 150% || true

echo "==> Current PipeWire defaults:"
pactl info | grep -E "Default Sink|Default Source"
