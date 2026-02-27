import pyautogui
import pyperclip
import ollama
import base64
import time
import json
import re
from PIL import Image
import io
import webbrowser
import subprocess
import os

VISION_MODEL  = "llava:7b"
MAX_STEPS     = 10
STEP_DELAY    = 0.8

def capture_screen_b64() -> str:
    screenshot = pyautogui.screenshot()
    screenshot = screenshot.resize((1280, 720), Image.LANCZOS)
    buf = io.BytesIO()
    screenshot.save(buf, format="PNG", optimize=True)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")

def safe_type(text: str):
    pyperclip.copy(text)
    time.sleep(0.1)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.2)

def execute_action(step: dict) -> str:
    action = step.get("action", "").lower()
    try:
        if action == "click":
            x, y = int(step["x"]), int(step["y"])
            pyautogui.click(x, y)
            time.sleep(STEP_DELAY)
            return f"Clicked ({x}, {y})"
        elif action == "double_click":
            x, y = int(step["x"]), int(step["y"])
            pyautogui.doubleClick(x, y)
            time.sleep(STEP_DELAY)
            return f"Double clicked ({x}, {y})"
        elif action == "type":
            text = step.get("text", "")
            safe_type(text)
            return f"Typed: {text[:40]}"
        elif action == "key":
            key = step.get("key", "enter")
            pyautogui.press(key)
            time.sleep(0.3)
            return f"Pressed: {key}"
        elif action == "hotkey":
            keys = step.get("keys", [])
            pyautogui.hotkey(*keys)
            time.sleep(0.3)
            return f"Hotkey: {'+'.join(keys)}"
        elif action == "scroll":
            x = int(step.get("x", 640))
            y = int(step.get("y", 360))
            amount = int(step.get("amount", 3))
            pyautogui.scroll(amount, x=x, y=y)
            time.sleep(0.3)
            return f"Scrolled {amount} at ({x},{y})"
        elif action == "open_url":
            url = step.get("url", "")
            webbrowser.open(url)
            time.sleep(2.5)
            return f"Opened URL: {url}"
        elif action == "open_app":
            app = step.get("app", "")
            subprocess.Popen(app, shell=True)
            time.sleep(2)
            return f"Opened app: {app}"
        elif action == "wait":
            secs = float(step.get("seconds", 1.5))
            time.sleep(secs)
            return f"Waited {secs}s"
        elif action == "done":
            return "DONE"
        else:
            return f"Unknown action: {action}"
    except Exception as e:
        return f"Action error: {e}"

def get_next_action(task: str, step_num: int, history: list) -> dict:
    # LLaVA ko pehle unload karo agar llama chal raha ho
    try:
        ollama.generate(model="llava:7b", prompt="", keep_alive=0)  # warm up / ensure loaded
    except:
        pass
    img_b64 = capture_screen_b64()
    screen_w, screen_h = pyautogui.size()
    history_text = "\n".join([f"Step {i+1}: {h}" for i, h in enumerate(history)]) if history else "No steps yet"

    prompt = f"""You are controlling a Windows PC (screen resolution: {screen_w}x{screen_h}).

TASK: {task}

STEPS DONE SO FAR:
{history_text}

Look at the current screenshot carefully. Decide the SINGLE NEXT action to do.

Respond with ONLY a JSON object (no explanation, no markdown):

For clicking: {{"action": "click", "x": 500, "y": 300, "reason": "why"}}
For typing: {{"action": "type", "text": "what to type", "reason": "why"}}
For pressing a key: {{"action": "key", "key": "enter", "reason": "why"}}
For keyboard shortcut: {{"action": "hotkey", "keys": ["ctrl", "t"], "reason": "why"}}
For opening a URL directly: {{"action": "open_url", "url": "https://...", "reason": "why"}}
For opening an app: {{"action": "open_app", "app": "code", "reason": "why"}}
For waiting: {{"action": "wait", "seconds": 2, "reason": "why"}}
For scrolling: {{"action": "scroll", "x": 640, "y": 400, "amount": -3, "reason": "why"}}
When task is complete: {{"action": "done", "message": "Task complete message in Hinglish"}}

IMPORTANT:
- Use EXACT pixel coordinates based on what you see on screen
- If a browser is not open, use open_url to navigate directly
- Only respond with the JSON object, nothing else"""

    try:
        response = ollama.chat(
            model=VISION_MODEL,
            messages=[{"role": "user", "content": prompt, "images": [img_b64]}],
            options={"num_predict": 200, "temperature": 0.1}
        )
        raw = response['message']['content'].strip()
        match = re.search(r'\{[^{}]+\}', raw, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"action": "wait", "seconds": 1, "reason": "Could not parse response"}
    except Exception as e:
        return {"action": "wait", "seconds": 1, "reason": f"LLaVA error: {e}"}

def run_agent(task: str, on_step=None) -> str:
    print(f"\n🤖 Agent start: {task}")
    history = []
    for step_num in range(MAX_STEPS):
        if on_step:
            on_step(f"🧠 Soch rahi hoon... (Step {step_num + 1})")
        action = get_next_action(task, step_num, history)
        reason = action.get("reason", "")
        print(f"  Step {step_num+1}: {action.get('action')} — {reason}")
        if action.get("action") == "done":
            msg = action.get("message", "Ho gaya Boss! ✅")
            print(f"  ✅ {msg}")
            return msg
        result = execute_action(action)
        history.append(f"{action.get('action')}: {reason} → {result}")
        if "error" in result.lower():
            print(f"  ⚠️ {result}")
    return "Boss, task poora nahi ho paya. 🤔"

def should_use_agent(user_input: str) -> bool:
    text = user_input.lower()

    # Ye sab riya_cmd handle karega — AGENT NAHI
    no_agent = [
        "volume", "battery", "status",
        "youtube", "यूट्यूब", "युटुब",
        "vs code", "vscode", "वीएस कोड",
        "spotify", "chrome", "edge",
        "notepad", "calculator", "vlc",
        "search kar", "सर्च कर", "dhundho",
        "kholo", "खोल", "open", "chalao",
    ]
    if any(s in text for s in no_agent):
        return False

    # Agent SIRF in cases mein — genuinely complex UI tasks
    must_use_agent = [
        "gmail mein bhejo", "email compose",
        "form fill kar", "registration kar",
        "login kar", "password dal",
    ]
    return any(m in text for m in must_use_agent)

if __name__ == "__main__":
    result = run_agent("Gmail kholke ek test email compose karo")
    print(f"\nResult: {result}")