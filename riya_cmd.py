import subprocess
import os
import webbrowser
import psutil
import json
import time
import urllib.parse
from pathlib import Path
import pyautogui
import shutil

APP_MAP = {
    "chrome":       r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "edge":         r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "firefox":      r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "vs code":      r"C:\Users\{user}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "vscode":       r"C:\Users\{user}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "visual studio code": r"C:\Users\{user}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "git bash":     r"C:\Program Files\Git\git-bash.exe",
    "terminal":     "wt",
    "cmd":          "cmd",
    "powershell":   "powershell",
    "notepad":      "notepad",
    "notepad++":    r"C:\Program Files\Notepad++\notepad++.exe",
    "vlc":          r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    "spotify":      r"C:\Users\{user}\AppData\Roaming\Spotify\Spotify.exe",
    "word":         r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    "excel":        r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
    "powerpoint":   r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
    "calculator":   "calc",
    "paint":        "mspaint",
    "file explorer":"explorer",
    "task manager": "taskmgr",
    "settings":     "ms-settings:",
}

WEBSITE_MAP = {
    "youtube":      "https://www.youtube.com",
    "google":       "https://www.google.com",
    "github":       "https://www.github.com",
    "gmail":        "https://mail.google.com",
    "whatsapp":     "https://web.whatsapp.com",
    "instagram":    "https://www.instagram.com",
    "twitter":      "https://www.twitter.com",
    "stackoverflow":"https://stackoverflow.com",
    "chatgpt":      "https://chat.openai.com",
    "spotify":      "https://open.spotify.com",
    "leetcode":     "https://www.leetcode.com",
    "wikipedia":    "https://www.wikipedia.org",
    "netflix":      "https://www.netflix.com",
}

TRAINED_FILE = "riya_trained_commands.json"

def load_trained():
    if Path(TRAINED_FILE).exists():
        with open(TRAINED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_trained(data):
    with open(TRAINED_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

trained_commands = load_trained()

def find_app_on_system(app_name: str):
    user = os.environ.get("USERNAME", "User")
    for key, path in APP_MAP.items():
        if app_name.lower() in key.lower():
            real_path = path.replace("{user}", user)
            if os.path.exists(real_path):
                return real_path
            found = shutil.which(path)
            if found:
                return found
    found = shutil.which(app_name)
    if found:
        return found
    return None

def open_app(app_name: str) -> str:
    app_name_lower = app_name.lower().strip()
    if app_name_lower in trained_commands:
        path = trained_commands[app_name_lower]
        try:
            subprocess.Popen(path, shell=True)
            return f"Boss, {app_name} khol diya! ✅"
        except:
            pass
    app_path = find_app_on_system(app_name_lower)
    if app_path:
        try:
            subprocess.Popen(app_path, shell=True)
            return f"Boss, {app_name} khol diya! ✅"
        except Exception as e:
            return f"Boss, {app_name} khul nahi raha: {e}"
    search_url = f"https://www.microsoft.com/store/search?q={app_name.replace(' ', '+')}"
    webbrowser.open(search_url)
    return f"Boss, {app_name} install nahi mila. Store pe search kar diya! 🔍"

def open_in_chrome(url: str) -> str:
    user = os.environ.get("USERNAME", "User")
    chrome_path = APP_MAP["chrome"].replace("{user}", user)
    if not url.startswith("http"):
        if url in WEBSITE_MAP:
            url = WEBSITE_MAP[url]
        elif "." in url:
            url = f"https://{url}"
        else:
            url = f"https://www.{url}.com"
    if os.path.exists(chrome_path):
        subprocess.Popen([chrome_path, url])
        return f"Boss, Chrome mein khol diya! 🌐"
    else:
        webbrowser.open(url)
        return f"Boss, browser mein khol diya! 🌐"

def search_on_edge(query: str) -> str:
    edge_path = APP_MAP["edge"]
    encoded = urllib.parse.quote(query)
    search_url = f"https://www.bing.com/search?q={encoded}"
    if os.path.exists(edge_path):
        subprocess.Popen([edge_path, search_url])
    else:
        webbrowser.open(search_url)
    return f"Boss, '{query}' Edge pe search kar diya! 🔍"

def change_volume(action: str) -> str:
    action = action.lower().strip()
    if action in ["up", "badhao", "increase", "zyada"]:
        pyautogui.press('volumeup', presses=5)
        return "Boss, volume badha diya! 🔊"
    elif action in ["down", "kam", "decrease"]:
        pyautogui.press('volumedown', presses=5)
        return "Boss, volume kam kar diya! 🔉"
    elif action in ["mute", "band", "chup"]:
        pyautogui.press('volumemute')
        return "Boss, mute kar diya! 🔇"
    return f"Volume action samajh nahi aaya Boss."

def get_system_stats() -> str:
    try:
        battery = psutil.sensors_battery()
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory()
        bat_text = f"{battery.percent}% ({'Charging ⚡' if battery.power_plugged else 'Battery 🔋'})" if battery else "Unknown"
        ram_text = f"{ram.percent}% used ({round(ram.used/1e9,1)}GB/{round(ram.total/1e9,1)}GB)"
        return f"Boss:\n🔋 {bat_text}\n💻 CPU: {cpu}%\n🧠 RAM: {ram_text}"
    except Exception as e:
        return f"Stats nahi mili: {e}"

def train_command(trigger: str, action_path: str) -> str:
    trigger = trigger.lower().strip()
    trained_commands[trigger] = action_path
    save_trained(trained_commands)
    return f"Done Boss! '{trigger}' yaad kar liya! 🧠✅"

def youtube_search(query: str) -> str:
    """YouTube pe directly search karo — query ke saath URL open karo"""
    query = query.strip()
    if not query:
        return open_in_chrome("https://www.youtube.com")
    encoded = urllib.parse.quote(query)
    url = f"https://www.youtube.com/results?search_query={encoded}"
    webbrowser.open(url)
    return f"Boss, YouTube pe '{query}' search kar diya! 🎵"

def extract_youtube_query(text: str) -> str:
    """YouTube command se search query nikalo"""
    for remove in [
        "youtube", "यूट्यूब", "युटुब", "utube", "you tube",
        "mein search kar", "pe search kar", "par search kar", "mein search karo",
        "में सर्च कर", "पे सर्च कर", "पर सर्च कर",
        "search kar", "search karo", "सर्च कर", "सर्च करो",
        "dhundho", "ढूंढो", "kholo", "खोल", "open kar", "open karo",
        "aur", "और", "ke video", "के वीडियो", "ke gaane", "के गाने",
        "ka video", "का वीडियो", "chrome", "play kar", "चलाओ",
        "pe", "par", "mein", "पे", "पर", "में",
    ]:
        text = text.replace(remove, " ")
    return " ".join(text.split()).strip()

def execute_command(user_input: str) -> str:
    text = user_input.lower().strip()

    # Filler words hata do
    for filler in ["रिया", "riya", "boss", "please", "zara", "जरा", "मुझे", "mujhe", "priya", "प्रिया"]:
        text = text.replace(filler, " ")
    text = " ".join(text.split()).strip()

    # --- TRAIN COMMAND ---
    if ("train kar" in text or "train karo" in text) and "=" in text:
        parts = text.split("=")
        trigger = parts[0].replace("train kar", "").replace("train karo", "").replace("ko", "").strip()
        path = parts[1].strip()
        return train_command(trigger, path)

    # --- SYSTEM STATS ---
    if any(w in text for w in ["status", "battery", "cpu", "ram", "stats", "बैटरी", "स्टेटस"]):
        return get_system_stats()

    # --- YOUTUBE --- (search query ke saath)
    if any(w in text for w in ["youtube", "यूट्यूब", "युटुब", "utube", "you tube"]):
        if "edge" in text:
            return search_on_edge("youtube")
        query = extract_youtube_query(text)
        if query and len(query) > 1:
            return youtube_search(query)
        else:
            return open_in_chrome("https://www.youtube.com")

    # --- VS CODE ---
    if any(w in text for w in ["vs code", "vscode", "visual studio", "वीएस कोड", "vs kode", "vs cod", "वी एस कोड"]):
        return open_app("vs code")

    # --- SPOTIFY ---
    if "spotify" in text:
        return open_app("spotify")

    # --- CHROME MEIN SITE ---
    if "chrome" in text or "क्रोम" in text:
        for site in WEBSITE_MAP.keys():
            if site in text:
                return open_in_chrome(site)
        words = text
        for remove in ["chrome", "mein", "kholo", "खोलो", "खोल", "open", "chalao", "क्रोम", "में", "पर"]:
            words = words.replace(remove, " ")
        words = " ".join(words.split()).strip()
        if words and len(words) > 1:
            return open_in_chrome(words)

    # --- EDGE SEARCH ---
    if any(w in text for w in ["edge", "dhundo", "ढूंढो", "खोजो"]):
        query = text
        for remove in ["edge pe", "edge par", "edge mein", "edge", "dhundo", "ढूंढो", "खोजो"]:
            query = query.replace(remove, " ")
        query = " ".join(query.split()).strip()
        if query and len(query) > 1:
            return search_on_edge(query)

    # --- VOLUME ---
    if any(w in text for w in ["volume", "awaaz", "आवाज़", "आवाज", "sound", "वॉल्यूम"]):
        if any(w in text for w in ["up", "badhao", "zyada", "increase", "बढ़ाओ"]):
            return change_volume("up")
        elif any(w in text for w in ["down", "kam", "decrease", "कम"]):
            return change_volume("down")
        elif any(w in text for w in ["mute", "band", "chup", "बंद", "चुप"]):
            return change_volume("mute")

    # --- GENERIC APP OPEN ---
    open_words = ["kholo", "open", "chalao", "start", "launch", "chala",
                  "खोल", "खोलो", "चलाओ", "चालू", "चला", "ओपन"]
    if any(w in text for w in open_words):
        app = text
        for w in open_words:
            app = app.replace(w, " ")
        for filler in ["mujhe", "मुझे", "ko", "को", "kar", "करो", "do", "दो", "karo"]:
            app = app.replace(filler, " ")
        app = " ".join(app.split()).strip()
        if app and len(app) > 1:
            return open_app(app)

    # --- DIRECT APP NAME ---
    for app_key in list(APP_MAP.keys()) + list(trained_commands.keys()):
        if app_key in text:
            return open_app(app_key)

    return None

if __name__ == "__main__":
    print(execute_command("youtube kholo gulzaar chhaniwala search kar"))
    print(execute_command("यूट्यूब खोल और गुलजार छानीवाला के वीडियो सर्च कर"))
    print(execute_command("vs code kholo"))