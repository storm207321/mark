import os
import psutil
import requests
import screen_brightness_control as sbc
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

def adjust_volume(level: int) -> str:
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume.iid, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        clamped = max(0, min(100, level)) / 100.0
        volume.SetMasterVolumeLevelScalar(clamped, None)
        return f"Audio output calibrated to {level} percent, sir."
    except Exception as e:
        return f"Unable to modify volume: {e}"

def mute_volume() -> str:
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume.iid, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMute(1, None)
        return "Audio output muted, sir."
    except Exception as e:
        return f"Unable to mute: {e}"

def adjust_brightness(level: int) -> str:
    try:
        clamped = max(0, min(100, level))
        sbc.set_brightness(clamped)
        return f"Display luminance set to {level} percent, sir."
    except Exception as e:
        return f"Unable to adjust display brightness: {e}"

def get_weather() -> str:
    """Safe, keyless weather diagnostics via Open-Meteo."""
    try:
        ip_res = requests.get("https://ipapi.co/json/", timeout=3).json()
        lat = ip_res.get("latitude", 13.0827)
        lon = ip_res.get("longitude", 80.2707)
        city = ip_res.get("city", "your area")

        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        w_res = requests.get(url, timeout=3).json()
        current = w_res.get("current", {})
        temp = current.get("temperature_2m")
        humidity = current.get("relative_humidity_2m")
        wind = current.get("wind_speed_10m")
        
        return f"Conditions in {city}: {temp} degrees Celsius, humidity at {humidity} percent, wind speeds at {wind} kilometers per hour, sir."
    except Exception:
        return "I am currently unable to access environmental telemetry, sir. Network offline."

def take_screenshot() -> str:
    try:
        save_dir = os.path.join(os.path.expanduser("~"), "Pictures")
        os.makedirs(save_dir, exist_ok=True)
        file_path = os.path.join(save_dir, f"Mark_Screenshot_{int(psutil.time.time())}.png")
        pyautogui.screenshot(file_path)
        return "Visual buffer saved to your Pictures directory, sir."
    except Exception as e:
        return f"Screenshot failed: {e}"

def window_minimize_all() -> str:
    pyautogui.hotkey('win', 'd')
    return "Desktop cleared, all active windows minimized."

def close_active_window() -> str:
    pyautogui.hotkey('alt', 'f4')
    return "Terminated the active foreground window."

def get_telemetry() -> str:
    cpu = psutil.cpu_percent(interval=0.3)
    ram = psutil.virtual_memory().percent
    battery = psutil.sensors_battery()
    
    report = f"CPU processing load is at {cpu} percent. Memory utilization stands at {ram} percent."
    if battery:
        report += f" Battery capacity is at {battery.percent} percent."
    return report