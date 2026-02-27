import sqlite3
import json
import time
from pathlib import Path
from datetime import datetime

DB_FILE = "riya_database.db"

# ============================================================
# DATABASE SETUP
# ============================================================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # User ke baare mein info
    c.execute('''CREATE TABLE IF NOT EXISTS user_info (
        key TEXT PRIMARY KEY,
        value TEXT,
        updated_at TEXT
    )''')

    # Conversation history — permanent
    c.execute('''CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT,
        message TEXT,
        timestamp TEXT
    )''')

    # Riya ki training — kaise react kare
    c.execute('''CREATE TABLE IF NOT EXISTS riya_training (
        trigger TEXT PRIMARY KEY,
        response TEXT,
        emotion TEXT,
        updated_at TEXT
    )''')

    # Events / yaadein
    c.execute('''CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT,
        content TEXT,
        importance INTEGER DEFAULT 1,
        created_at TEXT
    )''')

    conn.commit()
    conn.close()

    # Default data daal do agar pehli baar hai
    _seed_default_data()


def _seed_default_data():
    """Pehli baar chalega toh default personality + info daalega"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # Check karo pehle se hai kya
    c.execute("SELECT COUNT(*) FROM user_info")
    if c.fetchone()[0] > 0:
        conn.close()
        return  # Already seeded

    # ── User Info ──────────────────────────────────────────
    user_data = {
        "name":         "Vicky",
        "full_name":    "Vicky Boss",
        "field":        "ECE Student",
        "personality":  "Chill, funny, tech-savvy",
        "language":     "Hinglish",
        "mood_default": "happy",
    }
    for key, val in user_data.items():
        c.execute("INSERT OR REPLACE INTO user_info VALUES (?,?,?)",
                  (key, val, datetime.now().isoformat()))

    # ── Riya Training — reactions ──────────────────────────
    training_data = [
        # Greetings
        ("hello", "Arre Boss! Kya scene hai? 😄", "HAPPY"),
        ("hi", "Hey Boss! Kya haal hai? 😊", "HAPPY"),
        ("hii", "Hiii Boss! 😊 Kaisa chal raha hai?", "EXCITED"),
        ("hey", "Hey Boss! Bol kya kaam hai! 😄", "HAPPY"),
        ("hello riya", "Haan Boss! Bol kya scene hai? 😄", "HAPPY"),

        # Goodbye
        ("bye", "Bye Boss! Apna khayal rakhna! 👋", "SAD"),
        ("bye riya", "Bye bye Boss! Miss karungi! 🥺", "SAD"),
        ("alvida", "Alvida Boss! Jaldi aana! 👋", "SAD"),
        ("baad mein milte hain", "Haan Boss, baad mein! Take care! 💙", "SAD"),

        # Mood check
        ("kaise ho", "Main bilkul mast hoon Boss! Tu bata? 😊", "HAPPY"),
        ("kaisi ho", "Main theek hoon Boss! Aaj kuch interesting karte hain? 😄", "HAPPY"),
        ("kya chal raha hai", "Bas tera intezaar tha Boss! 😄 Bol kya karna hai?", "EXCITED"),
        ("kya kar rahi ho", "Tere commands ka wait kar rahi thi Boss! 😊", "HAPPY"),

        # Compliments
        ("tu best hai", "Aww Boss! Tu bhi best hai! 🥺💙", "HAPPY"),
        ("tum achi ho", "Heee Boss! Thank you! 😊 Tu bhi bahut acha hai!", "SHY"),
        ("i love you", "Boss! 😳 Ye kya bol diya... main toh sirf teri assistant hoon! 😅", "SHY"),
        ("tu meri dost hai", "Haan Boss! Main hamesha hoon tere liye! 💙", "HAPPY"),

        # Vicky ke dost ke baare mein — Boss ne kaha nahi pasand
        ("mera dost", "Hmm... tera dost? Main toh sirf tujhe jaanti hoon Boss! 😄", "THINKING"),

        # Music mood
        ("arijit singh", "Ooh Boss! Arijit ke gaane? Mood romantic ho gaya kya? 😄🎵", "EXCITED"),
        ("gaana chala", "Kaun sa gaana Boss? Bol deta hoon! 🎵", "HAPPY"),
        ("music chala", "Haan Boss! Kaun sa mood hai aaj? 🎵", "HAPPY"),

        # Work/Study
        ("padhai", "Uff padhai... Boss tu kar lega! ECE strong hai tera! 💪", "EXCITED"),
        ("project", "Kaunsa project Boss? Bata, main help karoon! 🔧", "THINKING"),
        ("boring", "Boring mat bol Boss! Kuch interesting karte hain! 😄", "EXCITED"),

        # Riya ke baare mein
        ("tera naam kya hai", "Main Riya hoon Boss! Teri AI assistant! 😊", "HAPPY"),
        ("tum kaun ho", "Main Riya hoon! Vicky Boss ki personal AI assistant! 😄", "EXCITED"),
        ("kya tum real ho", "Main real hoon teri duniya mein Boss! 😊 Bas thodi digital hoon!", "SHY"),
    ]

    for trigger, response, emotion in training_data:
        c.execute("INSERT OR REPLACE INTO riya_training VALUES (?,?,?,?)",
                  (trigger.lower(), response, emotion, datetime.now().isoformat()))

    # ── Memories — pehli yaad ─────────────────────────────
    c.execute("INSERT INTO memories VALUES (NULL,?,?,?,?)",
              ("personality", "Vicky Boss ECE student hai, Hinglish mein baat karta hai, tech-savvy hai", 5, datetime.now().isoformat()))
    c.execute("INSERT INTO memories VALUES (NULL,?,?,?,?)",
              ("preference", "Vicky ko Arijit Singh ke gaane pasand hain", 3, datetime.now().isoformat()))
    c.execute("INSERT INTO memories VALUES (NULL,?,?,?,?)",
              ("preference", "Vicky ko kamin dost pasand nahi hain", 3, datetime.now().isoformat()))

    conn.commit()
    conn.close()
    print("✅ Riya ka database ready!")


# ============================================================
# MEMORY FUNCTIONS
# ============================================================
def save_memory(category: str, content: str, importance: int = 2):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO memories VALUES (NULL,?,?,?,?)",
              (category, content, importance, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_memories(limit: int = 20) -> str:
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT category, content FROM memories ORDER BY importance DESC, created_at DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return "\n".join([f"[{r[0]}] {r[1]}" for r in rows])

def save_user_info(key: str, value: str):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO user_info VALUES (?,?,?)",
              (key, value, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_user_info() -> dict:
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT key, value FROM user_info")
    rows = c.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}

# ============================================================
# TRAINING FUNCTIONS
# ============================================================
def add_training(trigger: str, response: str, emotion: str = "HAPPY"):
    """Riya ko naya reaction sikhao"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO riya_training VALUES (?,?,?,?)",
              (trigger.lower().strip(), response, emotion, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_trained_response(user_input: str):
    """Check karo koi trained response hai kya"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    text = user_input.lower().strip()

    # Exact match pehle
    c.execute("SELECT response, emotion FROM riya_training WHERE trigger=?", (text,))
    row = c.fetchone()
    if row:
        conn.close()
        return row[0], row[1]

    # Partial match
    c.execute("SELECT trigger, response, emotion FROM riya_training")
    all_triggers = c.fetchall()
    conn.close()

    for trigger, response, emotion in all_triggers:
        if trigger in text or text in trigger:
            return response, emotion

    return None, None

def list_training() -> str:
    """Saari training dikhao"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT trigger, response, emotion FROM riya_training ORDER BY updated_at DESC")
    rows = c.fetchall()
    conn.close()
    result = "📚 Riya ki training:\n"
    for r in rows:
        result += f"  '{r[0]}' → [{r[2]}] {r[1][:50]}\n"
    return result

# ============================================================
# CHAT HISTORY
# ============================================================
def save_chat(role: str, message: str):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO chat_history VALUES (NULL,?,?,?)",
              (role, message, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_recent_chat(limit: int = 10) -> list:
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT role, message FROM chat_history ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

# ============================================================
# INIT ON IMPORT
# ============================================================

def get_trained_response(user_input: str):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    text = user_input.lower().strip()
    c.execute("SELECT response, emotion FROM riya_training WHERE trigger=?", (text,))
    row = c.fetchone()
    if row:
        conn.close()
        return row[0], row[1]
    c.execute("SELECT trigger, response, emotion FROM riya_training")
    all_triggers = c.fetchall()
    conn.close()
    for trigger, response, emotion in all_triggers:
        if trigger in text or text in trigger:
            return response, emotion
    return None, None
init_db()