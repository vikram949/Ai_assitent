import pyautogui
import pyperclip
import ollama
import base64
import time
import subprocess
import os
from PIL import Image
import io

# ============================================================
# VISION MODEL
# ============================================================
VISION_MODEL = "llava:7b"

# ============================================================
# SCREEN CAPTURE
# ============================================================
def capture_screen() -> str:
    """Screen ka screenshot lo aur base64 mein convert karo"""
    screenshot = pyautogui.screenshot()
    
    # Compress karo — llava ke liye zyada bada nahi chahiye
    screenshot = screenshot.resize((1280, 720), Image.LANCZOS)
    
    buffer = io.BytesIO()
    screenshot.save(buffer, format="PNG", optimize=True)
    buffer.seek(0)
    
    return base64.b64encode(buffer.read()).decode("utf-8")


# ============================================================
# SCREEN SAMAJHNA — Riya dekhe kya chal raha hai
# ============================================================
def understand_screen(question: str = None) -> str:
    """
    Screen dekh ke samjho kya chal raha hai.
    Optional: specific question pooch sakte ho screen ke baare mein.
    """
    try:
        img_b64 = capture_screen()
        
        prompt = question if question else (
            "Describe what is currently on the screen in 2-3 short lines. "
            "Focus on: which app is open, what content is visible, what can be done here."
        )
        
        response = ollama.chat(
            model=VISION_MODEL,
            messages=[{
                "role": "user",
                "content": prompt,
                "images": [img_b64]
            }],
            options={"num_predict": 150, "temperature": 0.3}
        )
        
        return response['message']['content'].strip()
        
    except Exception as e:
        return f"Screen dekh nahi payi: {e}"


# ============================================================
# SMART ACTION EXECUTOR
# Riya screen dekh ke decide karegi kya karna hai
# ============================================================
def execute_screen_action(user_command: str) -> str:
    """
    User ka command + current screen dekh ke action lo.
    Example: "YouTube pe Gulzaar Chhaniwala search kar"
    """
    try:
        img_b64 = capture_screen()
        
        # LLaVA se poochho — screen dekh ke exact steps batao
        planning_prompt = f"""You are an AI assistant controlling a Windows PC.
        
User wants to: "{user_command}"

Look at the current screen and tell me EXACTLY what to do as a JSON list of steps.
Each step should be one of these actions:
- {{"action": "click", "x": 100, "y": 200, "reason": "click on search bar"}}
- {{"action": "type", "text": "what to type", "reason": "type search query"}}  
- {{"action": "key", "key": "enter", "reason": "press enter to search"}}
- {{"action": "hotkey", "keys": ["ctrl", "a"], "reason": "select all"}}
- {{"action": "wait", "seconds": 1, "reason": "wait for page to load"}}
- {{"action": "scroll", "x": 500, "y": 400, "amount": 3, "reason": "scroll down"}}
- {{"action": "done", "message": "Task complete message in Hinglish"}}

Respond ONLY with a valid JSON array. No explanation, no markdown, just JSON array.
Example: [{{"action": "click", "x": 500, "y": 50, "reason": "address bar"}}, {{"action": "type", "text": "youtube.com", "reason": "navigate"}}, {{"action": "key", "key": "enter", "reason": "go"}}]"""

        response = ollama.chat(
            model=VISION_MODEL,
            messages=[{
                "role": "user", 
                "content": planning_prompt,
                "images": [img_b64]
            }],
            options={"num_predict": 500, "temperature": 0.1}
        )
        
        raw = response['message']['content'].strip()
        
        # JSON extract karo
        import json
        import re
        
        # JSON array dhundho
        match = re.search(r'\[.*\]', raw, re.DOTALL)
        if not match:
            return f"Samajh nahi aaya screen, Boss. LLaVA ne kaha: {raw[:100]}"
        
        steps = json.loads(match.group())
        
        # Steps execute karo
        result_msg = ""
        for step in steps:
            action = step.get("action", "")
            reason = step.get("reason", "")
            
            if action == "click":
                x, y = int(step["x"]), int(step["y"])
                pyautogui.click(x, y)
                time.sleep(0.3)
                
            elif action == "type":
                text = step["text"]
                # Clipboard se type karo — special characters ke liye better
                pyperclip.copy(text)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(0.2)
                
            elif action == "key":
                pyautogui.press(step["key"])
                time.sleep(0.3)
                
            elif action == "hotkey":
                pyautogui.hotkey(*step["keys"])
                time.sleep(0.3)
                
            elif action == "wait":
                time.sleep(float(step.get("seconds", 1)))
                
            elif action == "scroll":
                pyautogui.scroll(int(step.get("amount", 3)), x=int(step.get("x", 500)), y=int(step.get("y", 400)))
                time.sleep(0.2)
                
            elif action == "done":
                result_msg = step.get("message", "Ho gaya Boss!")
                break
        
        return result_msg if result_msg else "Ho gaya Boss! ✅"
        
    except Exception as e:
        return f"Action mein error aaya Boss: {e}"


# ============================================================
# VS CODE MEIN TEXT LIKHNA
# Special handler — reliable hai
# ============================================================
def type_in_vscode(text: str) -> str:
    """VS Code mein text type karo"""
    try:
        time.sleep(0.5)
        # Editor area pe click karo (center of screen generally safe hai)
        screen_w, screen_h = pyautogui.size()
        pyautogui.click(screen_w // 2, screen_h // 2)
        time.sleep(0.3)
        
        # Type karo
        pyperclip.copy(text)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.2)
        
        return f"Boss, VS Code mein likh diya: '{text[:50]}...' ✅" if len(text) > 50 else f"Boss, VS Code mein likh diya: '{text}' ✅"
    except Exception as e:
        return f"VS Code mein likhne mein error: {e}"


# ============================================================
# YOUTUBE SEARCH — Reliable dedicated handler
# ============================================================
def youtube_search(query: str) -> str:
    """YouTube pe kuch search karo — screen dekh ke"""
    try:
        import urllib.parse
        encoded = urllib.parse.quote(query)
        url = f"https://www.youtube.com/results?search_query={encoded}"
        
        import webbrowser
        webbrowser.open(url)
        time.sleep(2)
        
        return f"Boss, YouTube pe '{query}' search kar diya! 🎵"
    except Exception as e:
        return f"YouTube search mein error: {e}"


# ============================================================
# MAIN VISION COMMAND HANDLER
# riyabrain.py aur riya_cmd.py dono isko call kar sakte hain
# ============================================================
def handle_vision_command(user_input: str) -> str:
    """
    Smart router — decide karta hai kaunsa action lena hai.
    """
    text = user_input.lower().strip()
    
    # --- YOUTUBE SEARCH ---
    youtube_triggers = ["youtube pe", "youtube par", "youtube mein", "यूट्यूब पे", "यूट्यूब पर"]
    search_triggers = ["search kar", "search karo", "dhundho", "ढूंढो", "खोजो"]
    
    if any(yt in text for yt in youtube_triggers) and any(st in text for st in search_triggers):
        # Query extract karo
        query = text
        for remove in youtube_triggers + search_triggers + ["riya", "रिया", "boss", "please", "zara"]:
            query = query.replace(remove, "")
        query = query.strip()
        if query:
            return youtube_search(query)
    
    # --- VS CODE MEIN LIKHNA ---
    vscode_triggers = ["vs code mein", "vscode mein", "code mein", "वीएस कोड में", "editor mein"]
    write_triggers = ["likh", "likho", "type kar", "लिख", "लिखो", "write"]
    
    if any(vs in text for vs in vscode_triggers) and any(wt in text for wt in write_triggers):
        # Text extract karo
        content = text
        for remove in vscode_triggers + write_triggers + ["riya", "रिया", "boss", "please"]:
            content = content.replace(remove, "")
        content = content.strip()
        if content:
            return type_in_vscode(content)
    
    # --- SCREEN DEKHO ---
    if any(w in text for w in ["screen dekho", "kya dikh raha", "kya chal raha", "स्क्रीन देखो", "dekh ke bata"]):
        return understand_screen()
    
    # --- GENERIC SCREEN ACTION (LLaVA decide karega) ---
    # Ye tab use hoga jab koi complex task ho
    complex_triggers = [
        "screen pe", "screen par", "dekh ke", "wahan", "us pe click",
        "स्क्रीन पे", "देख के", "वहाँ"
    ]
    if any(ct in text for ct in complex_triggers):
        return execute_screen_action(user_input)
    
    return None  # Kuch match nahi hua


# ============================================================
# QUICK TEST
# ============================================================
if __name__ == "__main__":
    print("Screen samajhna test kar raha hoon...")
    result = understand_screen()
    print(f"Screen mein: {result}")
    
    print("\nYouTube search test:")
    print(youtube_search("Gulzaar Chhaniwala"))