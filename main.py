import datetime
import threading
import webbrowser
from urllib.parse import quote_plus

import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.utils import platform
from kivy.core.window import Window

KV = r"""
#:import dp kivy.metrics.dp
<NeonButton@Button>:
    background_normal: ""
    background_down: ""
    background_color: (0.02, 0.30, 0.42, 1)
    color: (0.55, 0.94, 1, 1)
    bold: True
    size_hint_y: None
    height: dp(46)

BoxLayout:
    orientation: "vertical"
    padding: dp(14)
    spacing: dp(9)
    canvas.before:
        Color:
            rgba: (0.012, 0.035, 0.07, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(48)
        Label:
            text: "[b]J.A.R.V.I.S.[/b]"
            markup: True
            color: (0.2, 0.86, 1, 1)
            font_size: "27sp"
        Label:
            text: "PERSONAL AI • ANDROID"
            color: (0.45, 0.73, 0.82, 1)
            font_size: "10sp"
    BoxLayout:
        size_hint_y: None
        height: dp(110)
        canvas.before:
            Color:
                rgba: (0.02, 0.13, 0.22, 1)
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(16)]
        Label:
            text: "[b]◉[/b]\\nARC REACTOR\\nSYSTEM READY"
            markup: True
            color: (0.25, 0.88, 1, 1)
            font_size: "19sp"
    BoxLayout:
        size_hint_y: None
        height: dp(42)
        Label:
            text: "LANGUAGE"
            color: (0.55, 0.8, 0.88, 1)
            size_hint_x: .34
        Spinner:
            id: language
            text: "English"
            values: ["English", "Hindi", "Odia"]
            background_normal: ""
            background_color: (0.03, 0.22, 0.32, 1)
            color: (0.75, 0.96, 1, 1)
    TextInput:
        id: api_key
        hint_text: "OpenAI API key (session only; do not share it)"
        password: True
        multiline: False
        size_hint_y: None
        height: dp(44)
        background_color: (0.03, 0.10, 0.16, 1)
        foreground_color: (0.9, 0.97, 1, 1)
        cursor_color: (0.2, 0.85, 1, 1)
    TextInput:
        id: prompt
        hint_text: "Ask JARVIS or type: time / weather Bhubaneswar / search topic"
        multiline: False
        size_hint_y: None
        height: dp(48)
        background_color: (0.03, 0.10, 0.16, 1)
        foreground_color: (0.9, 0.97, 1, 1)
        cursor_color: (0.2, 0.85, 1, 1)
        on_text_validate: app.send_text()
    GridLayout:
        cols: 2
        size_hint_y: None
        height: dp(100)
        spacing: dp(8)
        NeonButton:
            text: "🎙 VOICE"
            on_release: app.start_voice()
        NeonButton:
            text: "SEND"
            on_release: app.send_text()
        NeonButton:
            text: "CAMERA"
            on_release: app.open_camera()
        NeonButton:
            text: "WEATHER"
            on_release: app.weather_shortcut()
    ScrollView:
        do_scroll_x: False
        canvas.before:
            Color:
                rgba: (0.005, 0.018, 0.035, 1)
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(12)]
        Label:
            id: output
            text: app.log_text
            color: (0.77, 0.92, 0.98, 1)
            text_size: self.width - dp(20), None
            size_hint_y: None
            height: self.texture_size[1] + dp(20)
            halign: "left"
            valign: "top"
            padding: dp(10), dp(10)
    Label:
        text: "Voice recognition and TTS use Android services; language availability varies by device."
        color: (0.4, 0.65, 0.74, 1)
        font_size: "9sp"
        size_hint_y: None
        height: dp(22)
"""

LANGS = {
    "English": ("en-IN", "English"),
    "Hindi": ("hi-IN", "Hindi"),
    "Odia": ("or-IN", "Odia"),
}

class JarvisApp(App):
    log_text = StringProperty("[SYSTEM] JARVIS ready. Add your API key for AI chat.")

    def build(self):
        Window.clearcolor = (0.012, 0.035, 0.07, 1)
        self.speech = None
        self.tts = None
        self._init_android_services()
        return Builder.load_string(KV)

    def log(self, who, message):
        def update(_):
            self.log_text += f"\n[{who}] {message}\n"
        Clock.schedule_once(update)

    def _init_android_services(self):
        if platform != "android":
            return
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            self.activity = PythonActivity.mActivity
            Locale = autoclass("java.util.Locale")
            TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
            self.tts = TextToSpeech(self.activity, None)
            self.log("SYSTEM", "Android text-to-speech service initialized.")
        except Exception as exc:
            self.log("SYSTEM", f"Android TTS unavailable: {exc}")

    def speak(self, text):
        self.log("JARVIS", text)
        if platform == "android" and self.tts is not None:
            try:
                from jnius import autoclass
                Locale = autoclass("java.util.Locale")
                language = self.root.ids.language.text
                locale_tag = LANGS[language][0]
                loc = Locale.forLanguageTag(locale_tag)
                self.tts.setLanguage(loc)
                TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
                self.tts.speak(text, TextToSpeech.QUEUE_FLUSH, None, "jarvis_utterance")
            except Exception as exc:
                self.log("AUDIO", f"TTS unavailable: {exc}")

    def send_text(self):
        text = self.root.ids.prompt.text.strip()
        if not text:
            return
        self.root.ids.prompt.text = ""
        self.log("YOU", text)
        key = self.root.ids.api_key.text.strip()
        lang = self.root.ids.language.text
        threading.Thread(target=self._handle, args=(text, lang, key), daemon=True).start()

    def _handle(self, text, language, key):
        low = text.lower().strip()
        if low in ("time", "what time is it") or "समय" in text or "ସମୟ" in text:
            result = "Current time: " + datetime.datetime.now().strftime("%I:%M %p")
        elif low == "date" or "तारीख" in text or "ତାରିଖ" in text:
            result = "Today's date: " + datetime.datetime.now().strftime("%d %B %Y")
        elif low.startswith("weather "):
            result = self.get_weather(text[8:].strip())
        elif low.startswith("search "):
            query = text[7:].strip()
            webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
            result = "Opening search results for " + query
        elif "open youtube" in low or "यूट्यूब खोल" in text or "ୟୁଟ୍ୟୁବ୍ ଖୋଲ" in text:
            webbrowser.open("https://www.youtube.com")
            result = "Opening YouTube."
        elif "open google" in low or "गूगल खोल" in text or "ଗୁଗୁଲ୍ ଖୋଲ" in text:
            webbrowser.open("https://www.google.com")
            result = "Opening Google."
        else:
            result = self.ask_openai(text, language, key)
        self.speak(result)

    def ask_openai(self, prompt, language, api_key):
        if not api_key:
            return "Please enter your OpenAI API key above to enable the AI brain. Basic commands work without it."
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}",
                         "Content-Type": "application/json"},
                json={"model": "gpt-4o-mini",
                      "messages": [
                          {"role": "system", "content":
                           f"You are JARVIS, a helpful Android assistant. Reply in {language}. "
                           "For Odia, use natural Odia script. Be concise and safe."},
                          {"role": "user", "content": prompt}],
                      "temperature": 0.5},
                timeout=45)
            if response.status_code != 200:
                return f"OpenAI API returned {response.status_code}: {response.text[:500]}"
            return response.json()["choices"][0]["message"]["content"].strip()
        except Exception as exc:
            return f"AI connection error: {exc}"

    def get_weather(self, city):
        try:
            geo = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                               params={"name": city, "count": 1, "language": "en", "format": "json"},
                               timeout=15)
            geo.raise_for_status()
            hits = geo.json().get("results", [])
            if not hits:
                return f"City not found: {city}"
            p = hits[0]
            weather = requests.get("https://api.open-meteo.com/v1/forecast",
                                   params={"latitude": p["latitude"], "longitude": p["longitude"],
                                           "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m"},
                                   timeout=15)
            weather.raise_for_status()
            c = weather.json()["current"]
            return (f"{p['name']}: {c['temperature_2m']}°C, feels like "
                    f"{c['apparent_temperature']}°C, humidity {c['relative_humidity_2m']}%, "
                    f"wind {c['wind_speed_10m']} km/h.")
        except Exception as exc:
            return f"Weather error: {exc}"

    def weather_shortcut(self):
        self.root.ids.prompt.text = "weather Bhubaneswar"
        self.send_text()

    def start_voice(self):
        if platform != "android":
            self.log("ERROR", "Voice recognition is available in the Android APK.")
            return
        try:
            from jnius import autoclass, PythonJavaClass, java_method
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.RECORD_AUDIO])
            Intent = autoclass("android.content.Intent")
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            activity = PythonActivity.mActivity
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                            RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            locale = LANGS[self.root.ids.language.text][0]
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, locale)
            intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak to JARVIS")
            activity.startActivityForResult(intent, 4172)
            self.log("SYSTEM", "Android voice input opened. If your Android build does not return the result, use the text box.")
        except Exception as exc:
            self.log("ERROR", f"Voice recognition could not start: {exc}")

    def open_camera(self):
        if platform != "android":
            self.log("ERROR", "Camera is available in the Android APK.")
            return
        try:
            from jnius import autoclass
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.CAMERA])
            Intent = autoclass("android.content.Intent")
            MediaStore = autoclass("android.provider.MediaStore")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(MediaStore.ACTION_IMAGE_CAPTURE)
            PythonActivity.mActivity.startActivityForResult(intent, 4173)
            self.log("SYSTEM", "Camera app opened. JARVIS does not save or identify faces.")
        except Exception as exc:
            self.log("ERROR", f"Camera could not open: {exc}")

if __name__ == "__main__":
    JarvisApp().run()
