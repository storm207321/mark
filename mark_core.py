import datetime
import random
import re
import threading
import urllib.parse
import speech_recognition as sr
import wikipediaapi
import security_guard as sec
import system_controller as ctl
import voice_engine
from voice_engine import speak

# --- J.A.R.V.I.S. CADENCE & VOCABULARY ---
RAPID_CONFIRMATIONS = [
    "Yes, sir.",
    "On it, sir.",
    "Right away, sir.",
    "Instantly, sir.",
    "Consider it done, sir.",
    "Right on it, sir.",
    "Working on that now, sir."
]

CONVERSATIONAL_GREETINGS = [
    "At your service, sir.",
    "Online and fully operational, sir.",
    "Yes, sir? What are your orders?",
    "Awaiting your command, sir."
]

def fast_speak(text: str):
    """Fires speech asynchronously to prevent halting command execution."""
    threading.Thread(target=speak, args=(text,), daemon=True).start()

def acknowledge():
    fast_speak(random.choice(RAPID_CONFIRMATIONS))

class MarkAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        
        # --- ULTRA-FAST RESPONSE TUNING ---
        # Immediate cut-off when user stops talking
        self.recognizer.pause_threshold = 0.35
        self.recognizer.non_speaking_duration = 0.15
        
        # Medium/Heavy noise suppression
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.12
        self.recognizer.dynamic_energy_ratio = 1.6
        self.recognizer.energy_threshold = 300

        self.WAKE_WORDS = ["hey mark", "hello mark", "hi mark", "mark"]
        self.is_active = False

        self.wiki = wikipediaapi.Wikipedia(
            user_agent="MarkAI-J.A.R.V.I.S.-Core/3.0",
            language="en"
        )

    def calibrate_environment(self):
        """Run once on startup to baseline noise without lagging the loop."""
        print("[Calibrating acoustic sensors for ambient noise...]")
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.8)

    def listen_microphone(self, timeout_sec: int = 4, phrase_limit: int = 5) -> str:
        # Never record when Mark is speaking to avoid mic feedback loops
        if voice_engine.IS_SPEAKING:
            return ""

        with sr.Microphone() as source:
            try:
                print("[Listening...]", end="\r", flush=True)
                audio_stream = self.recognizer.listen(
                    source,
                    timeout=timeout_sec,
                    phrase_time_limit=phrase_limit
                )

                # High-speed transcription
                try:
                    text = self.recognizer.recognize_google(audio_stream)
                    clean_text = sec.sanitize_user_input(text.lower())
                    print(f"\n[Heard]: {clean_text}")
                    return clean_text
                except (sr.RequestError, ConnectionError):
                    # Offline Fallback
                    try:
                        text = self.recognizer.recognize_sphinx(audio_stream)
                        clean_text = sec.sanitize_user_input(text.lower())
                        print(f"\n[Heard (Offline)]: {clean_text}")
                        return clean_text
                    except Exception:
                        return ""
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                return ""
            except Exception as e:
                print(f"\n[Acoustic Warning]: {e}")
                return ""

    def process_command(self, raw_input: str) -> bool:
        command = raw_input.lower().strip()

        # Wake word check alone
        if command in self.WAKE_WORDS:
            fast_speak(random.choice(CONVERSATIONAL_GREETINGS))
            return True

        # Strip prefix for natural chained commands (e.g., "Hey Mark open Brave")
        for trigger in self.WAKE_WORDS:
            if command.startswith(trigger):
                command = command.replace(trigger, "", 1).strip()
                break

        if not command:
            fast_speak(random.choice(CONVERSATIONAL_GREETINGS))
            return True

        print(f"[Command Processed]: {command}")

        # 1. SHUTDOWN & STANDBY
        if any(w in command for w in ["shutdown", "terminate", "power down"]):
            speak("Deactivating system protocols. Standing down, sir.")
            raise SystemExit(0)

        elif any(w in command for w in ["standby", "go to sleep", "sleep"]):
            fast_speak("Entering low power standby mode, sir. Simply call me when required.")
            self.is_active = False
            return True

        # 2. CONVERSATIONAL J.A.R.V.I.S. INTELLIGENCE
        elif "how are you" in command or "status" in command:
            fast_speak("Operating at 100% capacity, sir. All core diagnostics nominal.")

        elif "who are you" in command:
            fast_speak("I am Mark, an autonomous intelligence built for rapid system management.")

        elif "thank you" in command or "thanks" in command:
            fast_speak("Always at your service, sir.")

        # 3. HIGH PRIORITY APPLICATION LAUNCHES (Parallel Threading)
        elif "open brave" in command or "brave" in command:
            acknowledge()
            threading.Thread(
                target=lambda: sec.safe_launch_process("brave") or sec.safe_open_url("https://www.google.com"),
                daemon=True
            ).start()

        elif "open chrome" in command or "browser" in command:
            acknowledge()
            threading.Thread(
                target=lambda: sec.safe_launch_process("chrome") or sec.safe_open_url("https://www.google.com"),
                daemon=True
            ).start()

        elif "open youtube" in command:
            acknowledge()
            threading.Thread(target=lambda: sec.safe_open_url("https://www.youtube.com"), daemon=True).start()

        elif "open notepad" in command:
            acknowledge()
            threading.Thread(target=lambda: sec.safe_launch_process("notepad"), daemon=True).start()

        elif "open calculator" in command:
            acknowledge()
            threading.Thread(target=lambda: sec.safe_launch_process("calculator"), daemon=True).start()

        elif "open terminal" in command or "command prompt" in command:
            acknowledge()
            threading.Thread(target=lambda: sec.safe_launch_process("cmd"), daemon=True).start()

        elif "task manager" in command:
            acknowledge()
            threading.Thread(target=lambda: sec.safe_launch_process("taskmanager"), daemon=True).start()

        # 4. WEB SEARCH PROTOCOLS
        elif "search youtube for" in command:
            query = command.split("search youtube for")[-1].strip()
            fast_speak(f"Accessing YouTube for {query}, sir.")
            threading.Thread(
                target=lambda: sec.safe_open_url(f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"),
                daemon=True
            ).start()

        elif "search google for" in command or "google search" in command:
            query = command.replace("search google for", "").replace("google search", "").strip()
            fast_speak(f"Running Google query for {query}, sir.")
            threading.Thread(
                target=lambda: sec.safe_open_url(f"https://www.google.com/search?q={urllib.parse.quote(query)}"),
                daemon=True
            ).start()

        # 5. TELEMETRY & HARDWARE CONTROL
        elif "time" in command:
            current_time = datetime.datetime.now().strftime("%I:%M %p")
            fast_speak(f"The local time is {current_time}, sir.")

        elif "weather" in command:
            acknowledge()
            threading.Thread(target=lambda: speak(ctl.get_weather()), daemon=True).start()

        elif any(k in command for k in ["battery", "system telemetry", "hardware check"]):
            acknowledge()
            threading.Thread(target=lambda: speak(ctl.get_telemetry()), daemon=True).start()

        elif "volume to" in command or "set volume" in command:
            nums = re.findall(r'\d+', command)
            if nums:
                level = int(nums[0])
                acknowledge()
                threading.Thread(target=lambda: speak(ctl.adjust_volume(level)), daemon=True).start()
            else:
                fast_speak("Please specify a target audio level, sir.")

        elif "mute" in command:
            threading.Thread(target=lambda: speak(ctl.mute_volume()), daemon=True).start()

        elif "brightness to" in command or "set brightness" in command:
            nums = re.findall(r'\d+', command)
            if nums:
                level = int(nums[0])
                acknowledge()
                threading.Thread(target=lambda: speak(ctl.adjust_brightness(level)), daemon=True).start()
            else:
                fast_speak("Please specify a target brightness percentage, sir.")

        elif "screenshot" in command:
            acknowledge()
            threading.Thread(target=lambda: speak(ctl.take_screenshot()), daemon=True).start()

        elif "minimize" in command or "show desktop" in command:
            ctl.window_minimize_all()

        elif "close window" in command:
            ctl.close_active_window()

        # 6. ENCYCLOPEDIA INTELLIGENCE
        elif any(k in command for k in ["who is", "what is", "tell me about"]):
            topic = command.replace("who is", "").replace("what is", "").replace("tell me about", "").strip()
            fast_speak(f"Querying neural archives on {topic}...")
            
            def fetch_wiki():
                try:
                    page = self.wiki.page(topic)
                    if page.exists():
                        speak(page.summary[0:240])
                    else:
                        sec.safe_open_url(f"https://www.google.com/search?q={urllib.parse.quote(topic)}")
                except Exception:
                    speak("External database query unreachable.")

            threading.Thread(target=fetch_wiki, daemon=True).start()

        else:
            fast_speak("Command unrecognized, sir. Standing by.")

        return True

    def start_loop(self):
        self.calibrate_environment()
        speak("Mark is Ready sir !.")

        while True:
            heard_text = self.listen_microphone(timeout_sec=4, phrase_limit=5)
            if not heard_text:
                continue

            self.process_command(heard_text)

if __name__ == "__main__":
    assistant = MarkAssistant()
    try:
        assistant.start_loop()
    except KeyboardInterrupt:
        print("\n[Manual termination initiated by user]")