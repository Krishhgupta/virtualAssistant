import speech_recognition as sr
import pyttsx3
import openai
import os
import subprocess
import webbrowser
import pyautogui
import time
from datetime import datetime


OPENAI_API_KEY = "demokey" 
client = openai.OpenAI(api_key=OPENAI_API_KEY)

lang = "en"
conversation_history = []

SYSTEM_PROMPT = """You are Jarvis, a smart personal assistant running on Windows.
Answer concisely in 1-3 sentences. If asked to do something on the PC, say you'll try.
Respond in the same language the user speaks."""



def speak(text):
    print(f"Jarvis: {text}")
    if lang == "hi":
        try:
            from gtts import gTTS
            import pygame
            tts = gTTS(text=text, lang="hi")
            tts.save("reply.mp3")
            pygame.mixer.init()
            pygame.mixer.music.load("reply.mp3")
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            pygame.mixer.music.unload()
            os.remove("reply.mp3")
        except Exception as e:
            print(f"Hindi TTS error: {e}")
    else:
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            if len(voices) > 1:
                engine.setProperty('voice', voices[1].id)
            engine.setProperty('rate', 175)
            engine.setProperty('volume', 1.0)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as e:
            print(f"TTS error: {e}")



def listen():
    r = sr.Recognizer()
    r.energy_threshold = 300        
    r.dynamic_energy_threshold = True
    r.pause_threshold = 0.8

    lang_code = "hi-IN" if lang == "hi" else "en-US"

    try:
        mic_list = sr.Microphone.list_microphone_names()
        if not mic_list:
            print("ERROR: No microphone found!")
            return ""
    except Exception as e:
        print(f"Mic check error: {e}")
        return ""

    with sr.Microphone() as source:
        print("Listening...")
        try:
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
            text = r.recognize_google(audio, language=lang_code)
            print(f"You said: {text}")
            return text.lower()
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            print("Could not understand audio")
            return ""
        except sr.RequestError as e:
            print(f"STT error: {e}")
            return ""
        except Exception as e:
            print(f"Unexpected listen error: {e}")
            return ""


# ── ASK OPENAI ───────────────────────────────────────────
def ask_openai(user_input):
    try:
        conversation_history.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *conversation_history
            ],
            max_tokens=300,
            temperature=0.7
        )

        reply = response.choices[0].message.content.strip()
        conversation_history.append({"role": "assistant", "content": reply})

        
        if len(conversation_history) > 20:
            conversation_history.pop(0)
            conversation_history.pop(0)

        return reply

    except openai.AuthenticationError:
        return "API key is invalid. Please check your OpenAI key."
    except openai.RateLimitError:
        return "Rate limit reached. Please wait a moment."
    except Exception as e:
        return f"AI error: {str(e)}"



def handle_pc_command(text):
    """Returns True if a PC command was handled, False if should go to AI."""
    global lang  

    
    if "hindi mode" in text or "switch to hindi" in text:
        lang = "hi"
        speak("ठीक है, अब मैं हिंदी में बात करूंगा।")
        return True
    if "english mode" in text or "switch to english" in text:
        lang = "en"
        speak("Switched to English mode.")
        return True

    # --- Open apps ---
    if "open notepad" in text:
        subprocess.Popen("notepad.exe")
        speak("Opening Notepad.")
        return True

    if "open calculator" in text:
        subprocess.Popen("calc.exe")
        speak("Opening Calculator.")
        return True

    if "open file explorer" in text or "open explorer" in text:
        subprocess.Popen("explorer.exe")
        speak("Opening File Explorer.")
        return True

    if "open task manager" in text:
        subprocess.Popen("taskmgr.exe")
        speak("Opening Task Manager.")
        return True

    if "open chrome" in text:
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        opened = False
        for path in chrome_paths:
            if os.path.exists(path):
                subprocess.Popen(path)
                speak("Opening Chrome.")
                opened = True
                break
        if not opened:
            webbrowser.open("https://www.google.com")
            speak("Could not find Chrome, opening default browser instead.")
        return True

    if "open spotify" in text:
        spotify_path = os.path.join(
            os.path.expanduser("~"),
            "AppData", "Roaming", "Spotify", "Spotify.exe"
        )  
        if os.path.exists(spotify_path):
            subprocess.Popen(spotify_path)
            speak("Opening Spotify.")
        else:
            webbrowser.open("https://open.spotify.com")
            speak("Spotify app not found, opening in browser.")
        return True

    if "open vs code" in text or "open vscode" in text:
        vscode_path = os.path.join(
            os.path.expanduser("~"),
            "AppData", "Local", "Programs", "Microsoft VS Code", "Code.exe"
        )
        if os.path.exists(vscode_path):
            subprocess.Popen(vscode_path)
            speak("Opening VS Code.")
        else:
            speak("VS Code not found on this system.")
        return True

    
    if "search" in text:
        query = text.replace("search", "").replace("for", "").strip()
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            speak(f"Searching for {query}")
        else:
            speak("What would you like me to search for?")
        return True

    if "open youtube" in text:
        webbrowser.open("https://www.youtube.com")
        speak("Opening YouTube.")
        return True

    if "open google" in text:
        webbrowser.open("https://www.google.com")
        speak("Opening Google.")
        return True

   
    if "take screenshot" in text or "screenshot" in text:
        try:
            screenshot = pyautogui.screenshot()
            path = os.path.join(os.path.expanduser("~"), "Desktop", "screenshot.png")
            screenshot.save(path)
            speak("Screenshot saved to your Desktop.")
        except Exception as e:
            speak(f"Could not take screenshot: {e}")
        return True

    if "increase volume" in text:
        for _ in range(5):
            pyautogui.press("volumeup")
        speak("Volume increased.")
        return True

    if "decrease volume" in text or "lower volume" in text:
        for _ in range(5):
            pyautogui.press("volumedown")
        speak("Volume decreased.")
        return True

    if "mute" in text:
        pyautogui.press("volumemute")
        speak("Muted.")
        return True

    if "shutdown" in text:
        speak("Shutting down in 10 seconds.")
        os.system("shutdown /s /t 10")
        return True

    if "restart" in text:
        speak("Restarting in 10 seconds.")
        os.system("shutdown /r /t 10")
        return True

    if "lock" in text and "screen" in text:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        speak("Screen locked.")
        return True

    if "cancel shutdown" in text or "abort shutdown" in text:
        os.system("shutdown /a")
        speak("Shutdown cancelled.")
        return True

   
    if "what time" in text or "current time" in text:
        now = datetime.now().strftime("%I:%M %p")
        speak(f"The time is {now}")
        return True

    if "what date" in text or "today's date" in text or "what day" in text:
        today = datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {today}")
        return True

    return False  


def main():
    print("=" * 50)
    print("JARVIS - Virtual Assistant")
    print("=" * 50)

    
    try:
        mic_list = sr.Microphone.list_microphone_names()
        print(f"Microphones found: {len(mic_list)}")
        for i, name in enumerate(mic_list):
            print(f"  [{i}] {name}")
    except Exception as e:
        print(f"WARNING: Could not list microphones: {e}")

    speak("Hello! I am Jarvis, your personal assistant. How can I help you?")

    while True:
        text = listen()

        if not text:
            continue

        
        if text.strip() in ["exit", "quit", "goodbye", "bye jarvis", "bye"]:
            speak("Goodbye! Have a great day.")
            break

       
        handled = handle_pc_command(text)
        if not handled:
            print("Thinking...")
            reply = ask_openai(text)
            speak(reply)


if __name__ == "__main__":
    main()