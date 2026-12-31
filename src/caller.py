"""
The AI Coin Payphone — Main Runtime Script
Built for TinkerHub ScrapHack '26 by Team FAHHH!
(Saron Mani, Shilpa Sunder, Amaljith Baby | Mentor: Ejo James)

Hardware Pin Mapping (BCM):
- GPIO 17 (Pin 11): IR Coin-Drop Sensor (active-low digital input)
- GPIO 22 (Pin 15): Passive Buzzer via PWMOutputDevice (880 Hz)
- GPIO 18 (Pin 12): Servo Motor via AngularServo (5-degree kick, external 5V power)
"""

import os
import sys
import time
from pathlib import Path

# Force lgpio pin factory for modern Raspberry Pi OS / Python 3.13 compatibility
os.environ["GPIOZERO_PIN_FACTORY"] = "lgpio"

from dotenv import load_dotenv
import speech_recognition as sr
from groq import Groq
from gtts import gTTS
from gpiozero import DigitalInputDevice, PWMOutputDevice, AngularServo

# Load environment variables from .env (checks project root and current directory)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv()

# --- Configuration ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WHISPER_MODEL = os.getenv("GROQ_WHISPER_MODEL", "whisper-large-v3")
CHAT_MODEL = os.getenv("GROQ_CHAT_MODEL", "openai/gpt-oss-20b")
AUDIO_SINK_VOLUME = os.getenv("AUDIO_SINK_VOLUME", "150%")

# Hardware pins (BCM numbering)
COIN_SENSOR_PIN = 17
BUZZER_PIN = 22
SERVO_PIN = 18

# Operational parameters
COIN_MAX_DURATION_SEC = 0.5      # Fast coin drop threshold (rejects fingers/stuck objects)
BUZZER_FREQ_HZ = 880             # Classic retro beep tone
SERVO_KICK_ANGLE = 5             # Degrees to rotate on AI response
SERVO_HOLD_SEC = 1.2             # Duration to hold servo angle before returning to 0
AMBIENT_ADJUST_SEC = 0.5
PAUSE_THRESHOLD_SEC = 1.2
LISTEN_TIMEOUT_SEC = 10
PHRASE_TIME_LIMIT_SEC = 30

TEMP_WAV_PATH = PROJECT_ROOT / "temp.wav"
RESPONSE_MP3_PATH = PROJECT_ROOT / "response.mp3"

SYSTEM_PROMPT = (
    "You are a helpful, friendly AI inside a retro public coin telephone booth "
    "built for students. Give short, clear, conversational answers."
)


def init_clients():
    if not GROQ_API_KEY:
        print(
            "ERROR: GROQ_API_KEY is not set. Copy .env.example to .env and add your Groq API key.",
            file=sys.stderr,
        )
        sys.exit(1)
    return Groq(api_key=GROQ_API_KEY), sr.Recognizer()


def init_hardware():
    coin_sensor = DigitalInputDevice(COIN_SENSOR_PIN, pull_up=None, active_state=False)
    # Direct PWMOutputDevice avoids the lgpio TonalBuzzer.stop() stuck-HIGH bug
    buzzer = PWMOutputDevice(BUZZER_PIN, frequency=BUZZER_FREQ_HZ, initial_value=0)
    # Servo MUST use an external 5V power supply sharing a common GND with the Pi
    servo = AngularServo(SERVO_PIN, min_angle=-90, max_angle=90, initial_angle=0)
    return coin_sensor, buzzer, servo


def beep_double(buzzer: PWMOutputDevice):
    """Double beep cue signaling the user to start speaking."""
    for _ in range(2):
        buzzer.value = 0.5
        time.sleep(0.1)
        buzzer.value = 0
        time.sleep(0.1)


def beep_single(buzzer: PWMOutputDevice):
    """Single longer beep cue signaling that AI playback is starting."""
    buzzer.value = 0.5
    time.sleep(0.3)
    buzzer.value = 0


def kick_servo(servo: AngularServo):
    """Provides physical feedback by rotating the servo arm by 5 degrees for 1.2s."""
    print(f"Turning servo by {SERVO_KICK_ANGLE} degrees...")
    servo.angle = SERVO_KICK_ANGLE
    time.sleep(SERVO_HOLD_SEC)
    servo.angle = 0


def capture_and_process(client: Groq, recognizer: sr.Recognizer, buzzer: PWMOutputDevice, servo: AngularServo):
    with sr.Microphone() as source:
        print("Adjusting for background noise...")
        recognizer.adjust_for_ambient_noise(source, duration=AMBIENT_ADJUST_SEC)
        recognizer.pause_threshold = PAUSE_THRESHOLD_SEC

        print("Listening! Speak into the handset...")
        beep_double(buzzer)

        try:
            audio_data = recognizer.listen(
                source,
                timeout=LISTEN_TIMEOUT_SEC,
                phrase_time_limit=PHRASE_TIME_LIMIT_SEC,
            )
            print("Silence detected. Processing speech...")

            with open(TEMP_WAV_PATH, "wb") as f:
                f.write(audio_data.get_wav_data())

            with open(TEMP_WAV_PATH, "rb") as audio_file:
                transcription = client.audio.transcriptions.create(
                    file=("temp.wav", audio_file.read()),
                    model=WHISPER_MODEL,
                    response_format="text",
                )
            print(f"\nUser: {transcription}")

            completion = client.chat.completions.create(
                model=CHAT_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": transcription},
                ],
            )

            ai_response = completion.choices[0].message.content
            print(f"AI: {ai_response}\n")

            # Physical mechanical feedback right after text generation
            kick_servo(servo)

            print("Generating audio...")
            tts = gTTS(text=ai_response, lang="en")
            tts.save(str(RESPONSE_MP3_PATH))

            print("Speaking...")
            beep_single(buzzer)
            os.system(f'mpg321 -q "{RESPONSE_MP3_PATH}"')

        except sr.WaitTimeoutError:
            print("No speech detected. Timed out.")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            buzzer.value = 0


def wait_for_valid_coin(coin_sensor: DigitalInputDevice):
    """Waits for a fast coin drop (< 0.5s) to prevent false triggers."""
    print("\nWaiting for a coin...")
    while True:
        coin_sensor.wait_for_active()
        start_time = time.time()

        coin_sensor.wait_for_inactive()
        drop_duration = time.time() - start_time

        if drop_duration < COIN_MAX_DURATION_SEC:
            return drop_duration
        else:
            print(f"Ignored: Sensor blocked for {drop_duration:.2f}s (Not a coin)")


def main():
    client, recognizer = init_clients()
    coin_sensor, buzzer, servo = init_hardware()

    print("AI Telephone Booth Initialized.")
    os.system(f"pactl set-sink-volume @DEFAULT_SINK@ {AUDIO_SINK_VOLUME}")

    try:
        while True:
            duration = wait_for_valid_coin(coin_sensor)
            print(f"\n*** COIN ACCEPTED ({duration:.2f}s)! Activating AI... ***")
            capture_and_process(client, recognizer, buzzer, servo)
    except KeyboardInterrupt:
        print("\nShutting down booth...")
    finally:
        buzzer.value = 0
        servo.angle = 0


if __name__ == "__main__":
    main()
