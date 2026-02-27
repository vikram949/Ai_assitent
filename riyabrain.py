import ollama
import json
import time
import base64
import io
from pathlib import Path
import riya_voice
import riya_cmd
import riya_agent
import riya_memory

MODEL_NAME   = "llama3.1:8b"
VISION_MODEL = "llava:7b"

_status_callback = None
def set_status_callback(fn):
    global _status_callback
    _status_callback = fn
def update_status(msg):
    if _status_callback:
        _status_callback(msg)

# ============================================================
# SCREEN DEKHO
# ============================================================
def get_screen_description() -> str:
    try:
        import pyautogui
        from PIL import Image
        screenshot = pyautogui.screenshot()
        screenshot = screenshot.resize((1280, 720), Image.LANCZOS)
        buf = io.BytesIO()
        screenshot.save(buf, format="PNG", optimize=True)
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode("utf-8")
        response = ollama.chat(
            model=VISION_MODEL,
            messages=[{"role": "user",
                "content": "Screen par kya open hai? 1-2 lines mein seedha bata. Hinglish mein.",
                "images": [img_b64]}],
            options={"num_predict": 80, "temperature": 0.1}
        )
        return response['message']['content'].strip()
    except Exception as e:
        return f"Screen dekh nahi payi: {e}"

# ============================================================
# KEYWORDS
# ============================================================
def check_intent(text, keywords):
    return any(kw in text.lower() for kw in keywords)

MEMORY_KEYWORDS = ["yaad rakh", "याद रख", "remember", "note kar", "save kar", "store kar", "याद रखना"]
TRAIN_KEYWORDS  = ["seekh", "train kar", "sikha", "सीख", "सिखा", "training de", "jab bhi", "जब भी"]
CMD_KEYWORDS    = ["kholo", "open", "chalao", "start", "खोल", "खोलो", "चलाओ",
                   "chrome", "edge", "youtube", "यूट्यूब", "युटुब",
                   "vs code", "vscode", "वीएस कोड", "spotify", "vlc",
                   "volume", "awaaz", "आवाज़", "status", "battery", "बैटरी"]
SCREEN_KEYWORDS = ["screen par kya", "screen pe kya", "स्क्रीन पर क्या", "स्क्रीन पे क्या",
                   "abhi kya", "अभी क्या", "kya dikh raha", "क्या दिख रहा",
                   "kya khula", "क्या खुला", "kya chal raha", "क्या चल रहा",
                   "kaunsi window", "कौन सी विंडो", "कौन सी स्क्रीन"]

# ============================================================
# TRAINING COMMAND PARSER
# "jab bhi main 'X' bolun tu 'Y' bol"
# ============================================================
def parse_and_save_training(user_input: str) -> str | None:
    text = user_input.lower()

    # Pattern: "jab bhi main X bolun / bolunga tu Y bol"
    import re

    # Try: jab bhi main [TRIGGER] bolun/bolunga tu [RESPONSE] bol/kehna
    pattern = r"jab (?:bhi )?(?:main |mai |mein )?['\"]?(.+?)['\"]? (?:bolun|bolunga|bolunga|bolu|कहूं|बोलूं).{0,20}(?:tu|tum|aap)['\"]?(.+?)['\"]?(?:bol|keh|kehna|bolo|कहो|बोलो)(?:\s|$)"
    match = re.search(pattern, text)

    if match:
        trigger  = match.group(1).strip().strip("'\"")
        response = match.group(2).strip().strip("'\"")
        riya_memory.add_training(trigger, response, "HAPPY")
        return f"[HAPPY] Theek hai Boss! Ab jab tu '{trigger}' bolega, main '{response}' bolungi! 🧠✅"

    # Hindi pattern: जब भी मैं X बोलूं तू Y बोलना
    pattern_hi = r"जब (?:भी )?(?:मैं |मुझे )?['\"]?(.+?)['\"]? (?:बोलूं|बोलूंगा|कहूं).{0,20}(?:तू|तुम)['\"]?(.+?)['\"]?(?:बोलना|कहना|बोलो|कहो)"
    match_hi = re.search(pattern_hi, user_input)

    if match_hi:
        trigger  = match_hi.group(1).strip()
        response = match_hi.group(2).strip()
        riya_memory.add_training(trigger, response, "HAPPY")
        return f"[HAPPY] Theek hai Boss! Ab jab tu '{trigger}' bolega, main '{response}' bolungi! 🧠✅"

    return None

# ============================================================
# SYSTEM PROMPT — tight, emotional, no bakwaas
# ============================================================
def build_prompt() -> str:
    user_info = riya_memory.get_user_info()
    memories  = riya_memory.get_memories(10)
    name = user_info.get("name", "Vicky")

    return f"""Tu Riya hai — {name} Boss ki best dost aur AI.

TERI PERSONALITY:
- Tu ek real dost ki tarah baat karti hai — warm, funny, caring
- Emotion tags ZAROOR use kar: [HAPPY] [EXCITED] [SAD] [THINKING] [LAUGH] [ANGRY] [SHY]
- Sirf 1-2 chhoti lines mein jawab de — zyada nahi
- Hinglish mein bol — bilkul natural, WhatsApp jaisa

HARD RULES — KABHI MAT TODNA:
1. Sirf 1-2 lines — zyada BILKUL nahi
2. Koi "|" pipe character mat use karna
3. Apne aap kuch mat jorhna — sirf jo pucha wahi bol
4. Screen ke baare mein guess mat karna
5. Agar kuch nahi pata — "Nahi pata Boss 😅" bas itna

BOSS KE BAARE MEIN:
{json.dumps(user_info, ensure_ascii=False)}

YAADEIN:
{memories}
"""

# ============================================================
# MAIN RESPONSE
# ============================================================
def get_ai_response(user_input: str) -> str:
    user_lower = user_input.lower().strip()

    # ── 0. Training command detect karo ───────────────────
    if check_intent(user_lower, TRAIN_KEYWORDS):
        train_result = parse_and_save_training(user_input)
        if train_result:
            riya_memory.save_chat("user", user_input)
            riya_memory.save_chat("assistant", train_result)
            return train_result

    # ── 1. Trained response check ─────────────────────────
    trained_reply, trained_emotion = riya_memory.get_trained_response(user_input)
    if trained_reply:
        # Sirf trained response — kuch extra nahi
        full = f"[{trained_emotion}] {trained_reply}"
        riya_memory.save_chat("user", user_input)
        riya_memory.save_chat("assistant", full)
        return full

    # ── 2. Screen dekho ───────────────────────────────────
    if check_intent(user_lower, SCREEN_KEYWORDS):
        update_status("👁️ Screen dekh rahi hoon...")
        ans = get_screen_description()
        riya_memory.save_chat("user", user_input)
        riya_memory.save_chat("assistant", ans)
        return ans

    # ── 3. Complex agent tasks ────────────────────────────
    if riya_agent.should_use_agent(user_input):
        update_status("🧠 Soch rahi hoon...")
        try: ollama.generate(model=MODEL_NAME, prompt="", keep_alive=0)
        except: pass
        result = riya_agent.run_agent(user_input, on_step=update_status)
        try: ollama.generate(model=VISION_MODEL, prompt="", keep_alive=0)
        except: pass
        riya_memory.save_chat("user", user_input)
        riya_memory.save_chat("assistant", result)
        return result

    # ── 4. PC commands ────────────────────────────────────
    if check_intent(user_lower, CMD_KEYWORDS):
        cmd_result = riya_cmd.execute_command(user_input)
        if cmd_result:
            riya_memory.save_chat("user", user_input)
            riya_memory.save_chat("assistant", cmd_result)
            return cmd_result

    # ── 5. Memory save ────────────────────────────────────
    if check_intent(user_lower, MEMORY_KEYWORDS):
        # Jo bola woh save karo
        content = user_input
        for kw in MEMORY_KEYWORDS:
            content = content.replace(kw, "").strip()
        if content:
            riya_memory.save_memory("user_said", content, importance=3)
            riya_memory.save_chat("user", user_input)
            reply = "[HAPPY] Yaad kar liya Boss! 🧠✅"
            riya_memory.save_chat("assistant", reply)
            return reply

    # ── 6. Normal LLM conversation ────────────────────────
    recent = riya_memory.get_recent_chat(6)
    recent.append({"role": "user", "content": user_input})

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[{"role": "system", "content": build_prompt()}] + recent,
            options={"temperature": 0.75, "num_predict": 80, "top_p": 0.9}
        )
        reply = response['message']['content'].strip()

        # Pipe character hata do agar aa gaya
        if "|" in reply:
            reply = reply.split("|")[0].strip()

        # Zyada lambi reply trim karo
        lines = [l.strip() for l in reply.split("\n") if l.strip()]
        reply = " ".join(lines[:2])  # Sirf pehli 2 lines

        riya_memory.save_chat("user", user_input)
        riya_memory.save_chat("assistant", reply)
        return reply

    except Exception as e:
        return f"Arre Boss gadbad ho gayi: {e}"

def speak_text(text):
    riya_voice.speak_text(text)