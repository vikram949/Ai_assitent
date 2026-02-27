import webbrowser
import pyautogui
import psutil
import math # Engineering calculations ke liye zaroori hai

def open_website(sitename: str) -> str:
    sitename = sitename.lower().strip()
    forbidden = ["kaam", "apna", "kuch", "area", "theek"]
    if any(word in sitename for word in forbidden) or len(sitename) < 3:
        return "Boss, ye koi valid site nahi lag rahi."

    url = "https://www.youtube.com" if "youtube" in sitename else f"https://www.{sitename}.com"
    webbrowser.open(url)
    return f"Boss, {sitename} khol diya hai."

def change_volume(action: str) -> str:
    pyautogui.press('volumeup' if action == "up" else 'volumedown', presses=5)
    return f"Volume {action} ho gaya."

def get_system_stats():
    try:
        battery = psutil.sensors_battery()
        percent = battery.percent if battery else "Unknown"
        charging = battery.power_plugged if battery else False
        return f"Battery: {percent}%, Charging: {charging}"
    except:
        return "Battery info access nahi ho rahi."

# 🔥 Smart Engineering Calculation Agent
def calculate(expression: str):
    try:
        # LLM math mein galti karta hai, isliye hum Python use karenge
        # Safe math functions allow kar rahe hain (ECE projects ke liye)
        allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
        result = eval(expression, {"__builtins__": None}, allowed_names) 
        return f"Boss, calculation ka result {result} hai."
    except Exception as e:
        return "Maths error! Please check if the expression is correct."