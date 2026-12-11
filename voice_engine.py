import asyncio
import os
import tempfile
import time
import edge_tts
import pygame
import pyttsx3

# Initialize mixer with settings optimized for Edge-TTS audio playback
try:
    pygame.mixer.init(frequency=24000, size=-16, channels=2, buffer=512)
except Exception:
    pygame.mixer.init()

# --- Local Offline Engine Setup ---
OFFLINE_TTS = pyttsx3.init()
OFFLINE_TTS.setProperty("rate", 185)

# Attempt to pick a male voice for offline fallback if available
voices = OFFLINE_TTS.getProperty("voices")
if voices:
    male_voice = next((v.id for v in voices if "david" in v.name.lower() or "male" in v.name.lower()), voices[0].id)
    OFFLINE_TTS.setProperty("voice", male_voice)

# --- Online Edge TTS (J.A.R.V.I.S. / Ryan British Cadence) ---
VOICE_MODEL = "en-GB-RyanNeural"

# Global state to prevent mic self-triggering while Mark is talking
IS_SPEAKING = False


async def _synthesize_neural(text: str, file_path: str):
    """Synthesizes text into high-quality neural speech."""
    communicator = edge_tts.Communicate(
        text=text,
        voice=VOICE_MODEL,
        rate="+4%",
        pitch="-3Hz"
    )
    await communicator.save(file_path)


def _run_async(coro):
    """Safely runs an async coroutine across all Python thread environments."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    if loop.is_running():
        # If an event loop is already active in this thread, run in a separate task
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            return pool.submit(asyncio.run, coro).result()
    else:
        return loop.run_until_complete(coro)


def speak(text: str):
    """
    Speaks the provided text.
    Uses online British neural TTS first; falls back cleanly to offline SAPI5.
    """
    global IS_SPEAKING
    if not text or not text.strip():
        return

    text = text.strip()
    print(f"\n[MARK]: {text}")
    IS_SPEAKING = True

    # Use a temporary file to keep the workspace clean
    temp_dir = tempfile.gettempdir()
    cache_file = os.path.join(temp_dir, f"mark_tts_{int(time.time() * 1000)}.mp3")

    played_online = False

    try:
        # 1. Primary: Online Neural Voice
        try:
            _run_async(_synthesize_neural(text, cache_file))

            if os.path.exists(cache_file) and os.path.getsize(cache_file) > 0:
                pygame.mixer.music.load(cache_file)
                pygame.mixer.music.play()

                clock = pygame.time.Clock()
                while pygame.mixer.music.get_busy():
                    clock.tick(30)

                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                played_online = True
        except Exception:
            # Fall through to offline TTS on network failure or API error
            played_online = False

        # 2. Secondary: Offline Fallback (pyttsx3)
        if not played_online:
            try:
                OFFLINE_TTS.say(text)
                OFFLINE_TTS.runAndWait()
            except Exception as e:
                print(f"[Offline Voice Error]: {e}")

    finally:
        # Guarantee microphone listening is re-enabled
        IS_SPEAKING = False

        # Safe removal of cache file (avoiding Windows file lock crashes)
        if os.path.exists(cache_file):
            for _ in range(3):
                try:
                    os.remove(cache_file)
                    break
                except PermissionError:
                    time.sleep(0.05)
                except Exception:
                    break


if __name__ == "__main__":
    speak("Voice security protocols active. Auditory channels nominal, sir.")