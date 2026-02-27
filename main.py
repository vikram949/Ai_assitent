import speech_recognition as sr
import os
import pygame
import threading
import time
import riya_ui
import riyabrain

pygame.init()
pygame.mixer.init()

ai_status   = "🚀 System start ho raha hai..."
is_speaking = False

EXIT_KEYWORDS = [
    "band karo", "bye", "alvida", "बंद करो", "बाय",
    "chalo bye", "ok bye", "shut down", "exit", "close karo"
]

# Agent steps ka status UI mein dikhao
def on_agent_step(msg):
    global ai_status
    ai_status = msg

riyabrain.set_status_callback(on_agent_step)

def ai_brain_thread():
    global ai_status, is_speaking

    time.sleep(1.5)
    ai_status = "🔊 Swagat kar rahi hoon..."
    is_speaking = True
    riyabrain.speak_text("[EXCITED] Namaste Vicky Boss! Main Riya hoon. Boliye kya kaam hai!")
    is_speaking = False
    ai_status = "🎙️ Bol Boss, sun rahi hoon..."

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 150
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    while True:
        try:
            with sr.Microphone() as source:
                ai_status = "⚙️ Mic ready..."
                recognizer.adjust_for_ambient_noise(source, duration=0.4)
                ai_status = "🎙️ Bol Boss, sun rahi hoon..."

                try:
                    audio = recognizer.listen(source, timeout=6, phrase_time_limit=12)
                except sr.WaitTimeoutError:
                    continue

                ai_status = "⏳ Sun rahi hoon..."

                try:
                    user_text = recognizer.recognize_google(audio, language="hi-IN")
                except sr.UnknownValueError:
                    try:
                        user_text = recognizer.recognize_google(audio, language="en-IN")
                    except:
                        ai_status = "❓ Samajh nahi aaya..."
                        continue

                if not user_text.strip():
                    continue

                print(f"\n👤 Boss: {user_text}")

                if any(word in user_text.lower() for word in EXIT_KEYWORDS):
                    is_speaking = True
                    riyabrain.speak_text("[SAD] Theek hai Boss, phir milenge! Ram Ram Sa! 👋")
                    time.sleep(2)
                    os._exit(0)

                ai_status = "🧠 Soch rahi hoon..."
                ai_reply = riyabrain.get_ai_response(user_text)
                print(f"🌸 Riya: {ai_reply}")

                is_speaking = True
                ai_status = "🔊 Bol rahi hoon..."
                riyabrain.speak_text(ai_reply)
                is_speaking = False
                ai_status = "🎙️ Bol Boss, sun rahi hoon..."

        except Exception as e:
            print(f"❌ Error: {e}")
            ai_status = "⚠️ Error..."
            time.sleep(1)
            ai_status = "🎙️ Bol Boss, sun rahi hoon..."

if __name__ == "__main__":
    print("🚀 Riya start ho rahi hai...")

    brain_task = threading.Thread(target=ai_brain_thread, daemon=True)
    brain_task.start()

    clock = pygame.time.Clock()
    try:
        while True:
            riya_ui.keep_window_alive()
            if is_speaking:
                riya_ui.animate_talking(ai_status)
            else:
                riya_ui.show_idle(ai_status)
            clock.tick(30)
    except KeyboardInterrupt:
        os._exit(0)