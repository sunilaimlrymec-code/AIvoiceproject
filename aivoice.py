import pyttsx3  
import speech_recognition as sr
import datetime
import webbrowser
import os
import re
import threading
import time
import requests
import tkinter as tk
from tkinter import scrolledtext, messagebox
from urllib.parse import quote_plus

# ---------- Optional modules ----------
try:
    import wikipedia
    WIKI_OK = True
except Exception:
    WIKI_OK = False

try:
    from word2number import w2n
    W2N_OK = True
except Exception:
    W2N_OK = False

# ============== CONFIG ==============
USER_NAME = "sunil"
MIC_INDEX = 1
VOICE_PASSPHRASE = "sunil"
NOTES_PATH = r"C:\Users\sunil\Documents\notes.pdf"
HISTORY_FILE = "gmass_history.txt"
WEATHER_API = "5ed4dcea585d5040e775e465e4295afc"

PATHS = {
    "documents": r"C:\Users\sunil\Documents",
    "downloads": r"C:\Users\sunil\Downloads",
    "desktop": r"C:\Users\sunil\Desktop",
    "pictures": r"C:\Users\sunil\Pictures",
    "music": r"C:\Users\sunil\Music",
}

SITES = {
    "youtube": "https://youtube.com",
    "google": "https://google.com",
    "stackoverflow": "https://stackoverflow.com",
    "instagram": "https://instagram.com",
    "twitter": "https://twitter.com",
    "linkedin": "https://linkedin.com",
    "github": "https://github.com",
    "netflix": "https://netflix.com",
    "spotify": "https://open.spotify.com",
    "whatsapp": "https://web.whatsapp.com",
    "amazon": "https://amazon.in",
    "flipkart": "https://flipkart.com",
    "wikipedia": "https://wikipedia.org",
}

# ===== Music library (optional favorites) =====
MUSIC_LIBRARY = {
    "awarapan": "https://youtu.be/-rePN9cxfaQ?si=NEFWFQtqvSW6oSPm",
    "hale dil": "https://youtu.be/ZuMLl7BI6D4?si=tb94JLwCDRKZB5j7&t=11",
    "woh lamhe": "https://youtu.be/y12BRDS1CHI?si=DA8OGqudsbhkCS-A",
    "zara sa": "https://youtu.be/ZsAOnmByy38?si=CuxSO6HLy1-6X4-l",
    "tu hi mera": "https://youtu.be/yBa3FVQKAvY?si=nhWEoe56mx_E7e7p",
    "shera": "https://youtu.be/knGCfzm4jWs?si=9IAVDr9AoI8447VK",
    "najar ka teer": "https://youtu.be/cehyr946p64?si=oo-755CNWldNu-cR",
    "bulleya": "https://youtu.be/a9Hxkc9YxGE?si=smgSKmH9atzHY17T&t=11",
    "safari": "https://youtu.be/lpeuIu-ZYJY?si=5nW5YT0vbdNNTgLQ",
    "sai baba": "https://youtu.be/QKf_JPbN6Lw?si=km0Oe1-MtDDrW-SA"
}

# ============ SPEECH ===============
engine = pyttsx3.init()
engine.setProperty('rate', 170)
engine.setProperty('volume', 1)

def speak(text):
    log_message("G-MASS: " + str(text))
    print("G-MASS: " + str(text))
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception:
        pass

def listen_once(prompt=None, timeout=6):
    if prompt:
        speak(prompt)
    r = sr.Recognizer()
    try:
        with sr.Microphone(device_index=MIC_INDEX) as source:
            log_message("Listening...")
            r.adjust_for_ambient_noise(source, duration=1)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=8)
        query = r.recognize_google(audio, language='en-in')
        log_message("You: " + str(query))
        return query.lower().strip()
    except Exception:
        return "None"

# ======= HISTORY LOGGER ============
def log_message(msg):
    try:
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write("[" + timestamp + "] " + str(msg) + "\n")
        update_gui(msg)
    except Exception:
        pass

# ======= WEATHER FEATURE ==========
def get_weather(city=None):
    if not city:
        city = "Bangalore"
    try:
        url = "http://api.openweathermap.org/data/2.5/weather?q=" + city + "&appid=" + WEATHER_API + "&units=metric"
        res = requests.get(url).json()
        if "main" in res:
            temp = res["main"]["temp"]
            desc = res["weather"][0]["description"]
            return city.title() + " ka temperature " + str(temp) + "°C hai with " + desc + "."
        return "Weather data not found."
    except:
        return "Weather service unavailable."

# ======= HEALTHCARE MODULE ==========
reminders = []

def _reminder_worker():
    while True:
        now = time.time()
        due = [r for r in reminders if r[0] <= now]
        for ts, msg in due:
            speak("Reminder: " + msg)
            reminders.remove((ts, msg))
        time.sleep(1)

def start_reminder_thread():
    t = threading.Thread(target=_reminder_worker, daemon=True)
    t.start()

def parse_time_to_ts(text):
    text = text.lower()
    now = time.localtime()
    
    match = re.search(r"in\s+(\d+)\s+minute", text)
    if match:
        return time.time() + int(match.group(1)) * 60
    
    match = re.search(r"in\s+(\d+)\s+second", text)
    if match:
        return time.time() + int(match.group(1))
    
    match = re.search(r"at\s+(\d{1,2}):(\d{2})", text)
    if match:
        hh = int(match.group(1))
        mm = int(match.group(2))
        target = list(now)
        target[3] = hh
        target[4] = mm
        target[5] = 0
        ts = time.mktime(tuple(target))
        if ts <= time.time():
            ts += 24 * 3600
        return ts
    return None

def healthcare_module(query):
    if ("what is" in query or "tell me about" in query or "define" in query) and WIKI_OK:
        topic = query.replace("what is", "").replace("tell me about", "").replace("define", "").strip()
        if topic:
            try:
                summary = wikipedia.summary(topic, sentences=2, auto_suggest=False, redirect=True)
                speak(summary)
                return
            except Exception:
                speak("I couldn't fetch a summary.")
                return

    symptoms = {
        "fever cough": "These could indicate a common cold or flu.",
        "fever sore throat": "Possible throat infection or flu.",
        "headache nausea": "Could be migraine or gastric issues.",
        "chest pain": "Chest pain can be serious. Seek emergency care if needed.",
    }
    for combo, msg in symptoms.items():
        if all(word in query for word in combo.split()):
            speak(msg + " This is not medical advice.")
            return

    if "medicine reminder" in query or "remind me" in query:
        ts = parse_time_to_ts(query)
        if ts:
            text = "take your medicine"
            match = re.search(r"remind me (.*) (in|at)", query)
            if match:
                text = match.group(1).strip()
            reminders.append((ts, text))
            human = time.strftime("%H:%M", time.localtime(ts))
            speak("Okay, I will remind you at " + human + ".")
        else:
            speak("Please say a time like 'in 10 minutes' or 'at 21:30'.")
        return

    speak("Healthcare module ready, but I need a clearer request.")

# ======== EDUCATION MODULE ==========
CS_EXPLAINS = {
    "binary search": "Binary search finds an element in a sorted array. O(log n).",
    "bubble sort": "Bubble sort compares and swaps adjacent elements. O(n squared).",
    "stack vs queue": "Stack is LIFO. Queue is FIFO.",
    "hash table": "Hash table maps keys to indices using a hash function.",
}

def safe_eval_math(expr):
    expr = expr.lower()
    expr = expr.replace("plus", "+").replace("minus", "-").replace("divided by", "/")
    expr = expr.replace("divide", "/").replace("times", "").replace("into", "")
    expr = expr.replace("x", "").replace("power", "").replace("^", "*")

    if W2N_OK:
        try:
            expr = str(w2n.word_to_num(expr))
        except Exception:
            pass

    SAFE_MATH_PATTERN = re.compile(r"^[0-9\.\s\+\-\*\/\%\(\)]{1,100}$")
    if not SAFE_MATH_PATTERN.match(expr):
        return "I can only solve basic arithmetic."

    try:
        result = eval(expr, {"_builtins_": {}}, {})
        return str(result)
    except Exception:
        return "Invalid expression."

def education_module(query):
    for key, explanation in CS_EXPLAINS.items():
        if key in query:
            speak(explanation)
            return

    if "solve" in query or "calculate" in query:
        expr = query.replace("solve", "").replace("calculate", "").strip()
        print("Received expression:", expr)
        ans = safe_eval_math(expr)
        print("Evaluated result:", ans)
        speak("The answer is " + ans)
        return

    if "open notes" in query or "my notes" in query:
        if os.path.exists(NOTES_PATH):
            os.startfile(NOTES_PATH)
            speak("Opening your notes.")
        else:
            speak("I couldn't find your notes file.")
        return

    speak("Education module ready, ask me to explain a concept or solve a problem.")

# ======= UTILITIES / COMMANDS ==========
def wish_me():
    hour = int(datetime.datetime.now().hour)
    if 0 <= hour < 12:
        greet = "Good morning " + USER_NAME + "!"
    elif 12 <= hour < 18:
        greet = "Good afternoon " + USER_NAME + "!"
    else:
        greet = "Good evening " + USER_NAME + "!"
    speak(greet)
    speak("I am G-MASS. Say 'G-MASS' whenever you need me.")

def open_folder(name):
    path = PATHS.get(name)
    if path and os.path.exists(path):
        os.startfile(path)
        speak("Opening " + name + ".")
    else:
        speak("I couldn't find your " + name + " folder.")

def open_site(name):
    url = SITES.get(name)
    if url:
        webbrowser.open(url)
        speak("Opening " + name + ".")
    else:
        speak("Site not configured.")

# ======== ENHANCED MUSIC FUNCTION ========
def play_song(song_name):
    """Play song from library or search YouTube"""
    if song_name in MUSIC_LIBRARY:
        webbrowser.open(MUSIC_LIBRARY[song_name])
        speak("Playing " + song_name + " from your library")
        return
    
    search_query = quote_plus(song_name + " song")
    youtube_search_url = "https://www.youtube.com/results?search_query=" + search_query
    webbrowser.open(youtube_search_url)
    speak("Searching YouTube for " + song_name)

# ========== GPT / AI Chat integration ==========
OPENROUTER_API_KEY = "your_openrouter_api_key_here"

def chat_with_openrouter(prompt):
    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": "Bearer " + OPENROUTER_API_KEY},
            json={
                "model": "openai/gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "You are G-MASS, " + USER_NAME + "'s personal assistant."},
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=8
        )
        res = r.json()
        choices = res.get("choices", [{}])
        if choices:
            message = choices[0].get("message", {})
            return message.get("content", "No response")
        return "No response"
    except Exception as e:
        return "Error contacting AI: " + str(e)

# ======== COMMAND HANDLER ==========
def handle_command(query):
    if query == "None":
        return True

    # Healthcare
    if any(k in query for k in ["health", "symptom", "medicine", "remind me", "what is", "define", "tell me about"]):
        healthcare_module(query)
        return True

    # Education
    if any(k in query for k in ["explain", "solve", "calculate", "open notes", "my notes",
                                "stack", "queue", "hash", "binary search", "bubble sort"]):
        education_module(query)
        return True

    # Time / Weather
    if "time" in query:
        speak("The time is " + datetime.datetime.now().strftime("%H:%M"))
        return True

    if "weather" in query:
        city_match = re.search(r"weather in (.*)", query)
        if city_match:
            city = city_match.group(1).strip()
        else:
            city = None
        speak(get_weather(city))
        return True

    # Folders
    if "open documents" in query:
        open_folder("documents")
        return True
    if "open downloads" in query:
        open_folder("downloads")
        return True
    if "open desktop" in query:
        open_folder("desktop")
        return True
    if "open pictures" in query or "open photos" in query:
        open_folder("pictures")
        return True

    # Enhanced Music - now handles ANY song request
    if "play" in query and ("song" in query or "music" in query):
        song_name = query
        for phrase in ["play the song", "play song", "play music", "play"]:
            song_name = song_name.replace(phrase, "").strip()
        
        if song_name:
            play_song(song_name)
        else:
            speak("Which song would you like me to play?")
        return True

    # Open websites
    for site in list(SITES.keys()):
        if "open " + site in query:
            open_site(site)
            return True

    # Generic Open
    match = re.search(r"open\s+([a-z0-9\-\.]+\.(com|in|org|net))", query)
    if match:
        webbrowser.open("https://" + match.group(1))
        speak("Opening " + match.group(1) + ".")
        return True

    # Stop / exit
    if "stop" in query or "exit" in query or "quit" in query:
        speak("Goodbye " + USER_NAME + ", see you soon!")
        return False

    # GPT / AI fallback
    response = chat_with_openrouter(query)
    speak(response)
    return True

# ============== PASS PHRASE VERIFICATION ==============
MAX_ATTEMPTS = 30

def verify_passphrase():
    for attempt in range(MAX_ATTEMPTS):
        q = listen_once("Say your passphrase to continue.", timeout=5)
        if q == VOICE_PASSPHRASE:
            return True
        attempts_left = MAX_ATTEMPTS - attempt - 1
        speak("Incorrect passphrase. Attempts left: " + str(attempts_left))
    return False

# ============== MAIN ===============
def main():
    start_reminder_thread()

    if not verify_passphrase():
        speak("Voice not verified. Access denied.")
        return

    speak("Voice verified. Welcome " + USER_NAME + "!")
    wish_me()

    while True:
        query = listen_once(timeout=8)
        if query == "None":
            continue

        if "g mass" in query or "gmass" in query or "gmas" in query or "gmasp" in query:
            speak("Yes Ankush, I am ready. You can tell me multiple tasks.")

            while True:
                command = listen_once(timeout=8)
                if command == "None":
                    speak("I didn't catch that.")
                    continue
                if not handle_command(command):
                    return

# ============== GUI WITH MODERN FRONTEND ================
text_area = None

def update_gui(msg):
    try:
        if text_area:
            text_area.insert(tk.END, msg + "\n")
            text_area.see(tk.END)
    except:
        pass

def show_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            content = f.read()
        if content:
            messagebox.showinfo("History", content[-1500:])
        else:
            messagebox.showinfo("History", "No history yet.")
    else:
        messagebox.showinfo("History", "No history file found.")

def clear_history():
    if os.path.exists(HISTORY_FILE):
        open(HISTORY_FILE, "w").close()
        messagebox.showinfo("History", "History cleared.")
        if text_area:
            text_area.delete(1.0, tk.END)
    else:
        messagebox.showinfo("History", "No history file found.")

def run_assistant():
    threading.Thread(target=main, daemon=True).start()

# ======= MODERN GUI WINDOW ==========
root = tk.Tk()
root.title("G-MASS AI Assistant")
root.geometry("700x600")
root.configure(bg="#0a0e27")

# Header Frame
header_frame = tk.Frame(root, bg="#1a1f3a", height=80)
header_frame.pack(fill=tk.X)
header_frame.pack_propagate(False)

title_label = tk.Label(header_frame, text="G-MASS", font=("Arial", 28, "bold"),
                      bg="#1a1f3a", fg="#00d9ff")
title_label.pack(pady=5)

subtitle_label = tk.Label(header_frame, text="AI Voice Assistant", font=("Arial", 12),
                         bg="#1a1f3a", fg="#7a8aff")
subtitle_label.pack()

# Status Bar Frame
status_frame = tk.Frame(root, bg="#1a1f3a", height=40)
status_frame.pack(fill=tk.X)
status_frame.pack_propagate(False)

status_label = tk.Label(status_frame, text="● Status: Ready", font=("Arial", 11),
                       bg="#1a1f3a", fg="#00ff88")
status_label.pack(pady=8)

# Console Frame
console_frame = tk.Frame(root, bg="#0a0e27")
console_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

console_label = tk.Label(console_frame, text="Console Output:", font=("Arial", 10, "bold"),
                        bg="#0a0e27", fg="#ffffff", anchor="w")
console_label.pack(anchor="w")

text_area = scrolledtext.ScrolledText(console_frame, wrap=tk.WORD, width=80, height=18,
                                     bg="#1a1f3a", fg="#00ff88", font=("Consolas", 10),
                                     insertbackground="#00ff88", relief=tk.FLAT,
                                     borderwidth=0)
text_area.pack(fill=tk.BOTH, expand=True, pady=5)

# Control Panel Frame
control_frame = tk.Frame(root, bg="#0a0e27")
control_frame.pack(pady=15)

button_config = {
    "font": ("Arial", 11, "bold"),
    "width": 13,
    "height": 2,
    "relief": tk.FLAT,
    "cursor": "hand2",
    "bd": 0
}

btn_run = tk.Button(control_frame, text="▶ START", bg="#00ff88", fg="#0a0e27",
                   command=run_assistant, **button_config)
btn_run.grid(row=0, column=0, padx=8)

btn_history = tk.Button(control_frame, text="📋 HISTORY", bg="#7a8aff", fg="#ffffff",
                       command=show_history, **button_config)
btn_history.grid(row=0, column=1, padx=8)

btn_clear = tk.Button(control_frame, text="🗑 CLEAR", bg="#ff4757", fg="#ffffff",
                     command=clear_history, **button_config)
btn_clear.grid(row=0, column=2, padx=8)

# Footer Frame
footer_frame = tk.Frame(root, bg="#1a1f3a", height=35)
footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
footer_frame.pack_propagate(False)

footer_label = tk.Label(footer_frame, text="Created by " + USER_NAME + " | Say 'G-MASS' to activate voice commands",
                       font=("Arial", 9), bg="#1a1f3a", fg="#7a8aff")
footer_label.pack(pady=8)

root.mainloop()
