import subprocess
import pygame
import os
import time
import re

# ============================================================
# EMOTION → VOICE STYLE MAPPING
# edge-tts ke saath rate aur pitch control milta hai
# ============================================================
EMOTION_STYLES = {
    "[HAPPY]":    {"rate": "+15%", "pitch": "+5Hz"},
    "[EXCITED]":  {"rate": "+25%", "pitch": "+10Hz"},
    "[SAD]":      {"rate": "-10%", "pitch": "-5Hz"},
    "[THINKING]": {"rate": "-5%",  "pitch": "+0Hz"},
    "[SHY]":      {"rate": "+5%",  "pitch": "+3Hz"},
    "[ANGRY]":    {"rate": "+10%", "pitch": "-3Hz"},
    "[LAUGH]":    {"rate": "+20%", "pitch": "+8Hz"},
}

DEFAULT_RATE  = "+10%"
DEFAULT_PITCH = "+0Hz"

# ============================================================
# BETTER VOICE: hi-IN-SwaraNeural — feminine, natural
# Alt voices tu try kar sakta hai:
#   hi-IN-MadhurNeural  (male)
#   hi-IN-SwaraNeural   (female — recommended)
# ============================================================
VOICE = "hi-IN-SwaraNeural"


def speak_text(text: str):
    if not text:
        return

    # Emotion tag detect karo
    rate  = DEFAULT_RATE
    pitch = DEFAULT_PITCH

    for tag, style in EMOTION_STYLES.items():
        if tag in text:
            rate  = style["rate"]
            pitch = style["pitch"]
            break

    # Saare tags aur extra characters hata do
    clean_text = text
    for tag in EMOTION_STYLES.keys():
        clean_text = clean_text.replace(tag, "")

    # Markdown, asterisks, brackets hata do — voice mein weird lagte hain
    clean_text = re.sub(r'[\*\[\]\(\)\#\_`]', '', clean_text)
    clean_text = clean_text.replace('"', '').replace("'", "")
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()

    if not clean_text:
        return

    filename = f"riya_audio_{int(time.time())}.mp3"

    try:
        # Edge TTS se audio generate karo
        result = subprocess.run(
            [
                "edge-tts",
                "--voice", VOICE,
                "--text", clean_text,
                "--write-media", filename,
                f"--rate={rate}",
                f"--pitch={pitch}",
            ],
            capture_output=True,
            timeout=15  # 15 sec se zyada nahi wait karega
        )

        if not os.path.exists(filename):
            print(f"❌ Voice file nahi bani: {result.stderr.decode()}")
            return

        # Audio play karo
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050)

        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.05)

        pygame.mixer.music.unload()

    except subprocess.TimeoutExpired:
        print("❌ Voice timeout ho gaya — TTS slow tha")
    except Exception as e:
        print(f"❌ Voice Error: {e}")
    finally:
        # File cleanup
        if os.path.exists(filename):
            try:
                os.remove(filename)
            except:
                pass


# ============================================================
# QUICK TEST — directly run karo to test voice
# ============================================================
if __name__ == "__main__":
    pygame.init()
    pygame.mixer.init()
    speak_text("[EXCITED] Vicky Boss! Main Riya hoon, ab thoda better bolti hoon!")
    time.sleep(1)
    speak_text("[HAPPY] Kya scene hai Boss? Batao kya kaam hai!")