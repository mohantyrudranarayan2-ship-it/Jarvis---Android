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
import math
from kivy.graphics import Color, Ellipse, Line
from kivy.graphics.texture import Texture
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.widget import Widget

class SiriOrb(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.state = "idle"
        self.t = 0.0
        self.level = 0.0
        self.glow = self._make_glow(128)
        Clock.schedule_interval(self.animate, 1 / 30)

    def _make_glow(self, size):
        data = bytearray()
        half = (size - 1) / 2
        for y in range(size):
            for x in range(size):
                d = math.hypot(x - half, y - half) / half
                alpha = int(255 * max(0.0, 1 - d) ** 1.4)
                data.extend((255, 255, 255, alpha))
        texture = Texture.create(size=(size, size), colorfmt="rgba")
        texture.blit_buffer(bytes(data), colorfmt="rgba", bufferfmt="ubyte")
        return texture

    def _circle(self, x, y, radius, rgba):
        Color(*rgba)
        Ellipse(texture=self.glow, pos=(x - radius, y - radius),
                size=(radius * 2, radius * 2))

    def animate(self, dt):
        self.t += dt
        targets = {"idle": 0.12, "listening": 0.8, "thinking": 0.35, "speaking": 1.0}
        self.level += (targets[self.state] - self.level) * 0.12
        t = self.t
        cx, cy = self.center
        base = min(self.width, self.height) * 0.30
        pulse = 1 + self.level * 0.18 * math.sin(t * 7) + 0.03 * math.sin(t * 1.5)
        r = base * pulse
        blue = (0.10, 0.55, 1.0)
        pink = (1.0, 0.20, 0.65)
        purple = (0.55, 0.20, 1.0)
        self.canvas.clear()
        with self.canvas:
            self._circle(cx, cy, r * 1.6, (*purple, 0.55))
            speed = 0.8 + self.level * 2
            for i, rgb in enumerate((blue, pink, purple)):
                angle = t * speed + i * 2 * math.pi / 3
                x = cx + math.cos(angle) * r * 0.35
                y = cy + math.sin(angle) * r * 0.35
                self._circle(x, y, r * 1.05, (*rgb, 0.95))
            self._circle(cx, cy, r * 0.55, (1, 1, 1, 0.75))
            for i, rgb in enumerate((blue, pink, purple)):
                points = []
                for step in range(61):
                    p = step / 60
                    fade = math.sin(math.pi * p) ** 2
                    wave = math.sin(p * 14 + t * (5 + i) + i * 2)
                    points.append(self.x + p * self.width)
                    points.append(cy + wave * fade * base * 0.6 * self.level)
                Color(*rgb, 0.85)
                Line(points=points, width=1.3)


class MicButton(ButtonBehavior, Widget):
    pass


KV = r"""
#:import dp kivy.metrics.dp

<DarkButton@Button>:
    background_normal: ""
    background_color: (0.09, 0.09, 0.13, 1)
    color: (0.85, 0.85, 0.95, 1)

<DarkInput@TextInput>:
    multiline: False
    background_normal: ""
    background_active: ""
    background_color: (0.08, 0.08, 0.11, 1)
    foreground_color: (1, 1, 1, 1)
    cursor_color: (1, 0.3, 0.7, 1)
    padding: dp(10), dp(11)

<MicButton>:
    size_hint: None, None
    size: dp(84), dp(84)
    canvas:
        Color:
            rgba: (0.75, 0.2, 0.85, 1) if self.state == "normal" else (0.45, 0.1, 0.55, 1)
        Ellipse:
            pos: self.pos
            size: self.size
        Color:
            rgba: (1, 1, 1, 1)
        RoundedRectangle:
            pos: self.center_x - dp(9), self.center_y - dp(5)
            size: dp(18), dp(29)
            radius: [dp(9)]
        Line:
            circle: (self.center_x, self.center_y + dp(4), dp(16), 90, 270)
            width: dp(1.6)
        Line:
            points: [self.center_x, self.center_y - dp(12), self.center_x, self.center_y - dp(22)]
            width: dp(1.6)

BoxLayout:
    orientation: "vertical"
    padding: dp(14)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: (0, 0, 0, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(42)
        spacing: dp(8)
        Spinner:
            id: language
            text: "English"
            values: ["English", "Hindi", "Odia"]
            size_hint_x: 0.32
            background_normal: ""
            background_color: (0.09, 0.09, 0.13, 1)
        DarkInput:
            id: api_key
            hint_text: "Gemini API key"
            password: True
    SiriOrb:
        id: orb
    Label:
        text: app.status_text
        font_size: "17sp"
        color: (0.8, 0.75, 1, 1)
        size_hint_y: None
        height: dp(30)
    ScrollView:
        id: scroll
        do_scroll_x: False
        size_hint_y: 0.7
        Label:
            id: output
            text: app.log_text
            color: (0.9, 0.9, 0.95, 1)
            text_size: self.width, None
            size_hint_y: None
            height: self.texture_size[1]
            halign: "left"
            on_height: scroll.scroll_y = 0 if self.height > scroll.height else 1
    BoxLayout:
        size_hint_y: None
        height: dp(44)
        spacing: dp(8)
        DarkInput:
            id: prompt
            hint_text: "Yahan type karein"
            on_text_validate: app.send_text()
        DarkButton:
            text: "Send"
            size_hint_x: None
            width: dp(70)
            on_release: app.send_text()
    BoxLayout:
        size_hint_y: None
        height: dp(84)
        DarkButton:
            text: "Camera"
            size_hint: 1, None
            height: dp(42)
            pos_hint: {"center_y": 0.5}
            on_release: app.open_camera()
        AnchorLayout:
            size_hint_x: None
            width: dp(120)
            MicButton:
                on_release: app.mic_pressed()
        DarkButton:
            text: "Weather"
            size_hint: 1, None
            height: dp(42)
            pos_hint: {"center_y": 0.5}
            on_release: app.weather_shortcut()
"""

LANGS = {
    "English": ("en-IN", "English"),
    "Hindi": ("hi-IN", "Hindi"),
    "Odia": ("or-IN", "Odia"),
}

class JarvisApp(App):
    status_text = StringProperty("Boliye, mai sun raha hu...")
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
            if who == "YOU":
                self.set_state("thinking")
            elif who == "JARVIS":
                seconds = min(15, max(2, len(message) * 0.07))
                self.set_state("speaking", seconds)
        Clock.schedule_once(update)

    def set_state(self, state, seconds=0):
        texts = {
            "idle": "Boliye, mai sun raha hu...",
            "listening": "Sun raha hu...",
            "thinking": "Soch raha hu...",
            "speaking": "Jawab de raha hu...",
        }
        self.root.ids.orb.state = state
        self.status_text = texts[state]
        if getattr(self, "idle_event", None):
            self.idle_event.cancel()
            self.idle_event = None
        if seconds:
            self.idle_event = Clock.schedule_once(lambda dt: self.set_state("idle"), seconds)

    def mic_pressed(self):
        self.set_state("listening", 6)
        self.start_voice()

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
        low = text.lower().strip().rstrip("?.!।")
        joined = low.replace(" ", "")
        short = len(low.split()) <= 6
        wants_open = any(w in low for w in ("kholo", "khol do", "open", "खोल", "ଖୋଲ"))
        apps = (
            ("WhatsApp", "com.whatsapp", "https://web.whatsapp.com",
             ("whatsapp", "व्हाट्सएप", "व्हाट्सऐप", "व्हाट्सअप", "वॉट्सएप", "वॉट्सऐप", "ହ୍ୱାଟ୍ସଆପ")),
            ("YouTube", "com.google.android.youtube", "https://www.youtube.com",
             ("youtube", "यूट्यूब", "ୟୁଟ୍ୟୁବ")),
            ("Instagram", "com.instagram.android", "https://www.instagram.com",
             ("instagram", "इंस्टाग्राम", "ଇନଷ୍ଟାଗ୍ରାମ")),
        )
        action = None
        result = ""
        if short and wants_open:
            for name, package, url, words in apps:
                if any(word in joined for word in words):
                    action = lambda n=name, p=package, u=url: self.launch_app(n, p, u)
                    break
            if action is None and any(w in low for w in ("camera", "कैमरा", "କ୍ୟାମେରା")):
                action = self.launch_camera
            elif action is None and any(w in low for w in ("google", "गूगल", "ଗୁଗୁଲ")):
                action = lambda: self.open_url("https://www.google.com", "Google khol raha hu.")
        if action is None and short and (
                low == "call" or any(w in low for w in (
                    "call karo", "call lagao", "open dialer", "कॉल करो", "कॉल लगाओ", "କଲ୍ କର"))):
            action = self.launch_dialer

        if action is None:
            if low == "time" or (short and any(w in low for w in (
                    "time kya", "what time", "kitne baje", "टाइम क्या", "समय क्या",
                    "कितने बजे", "ସମୟ କେତେ"))):
                result = "Abhi time hai " + datetime.datetime.now().strftime("%I:%M %p")
            elif low == "date" or (short and any(w in low for w in (
                    "date kya", "what is the date", "today's date", "aaj ki date", "डेट क्या",
                    "तारीख क्या", "आज की तारीख", "ଆଜି ତାରିଖ"))):
                result = "Aaj ki date hai " + datetime.datetime.now().strftime("%d %B %Y")
            elif low.startswith("weather "):
                result = self.get_weather(text[8:].strip())
            elif low.startswith("search "):
                query = text[7:].strip()
                url = "https://www.google.com/search?q=" + quote_plus(query)
                action = lambda: self.open_url(url, "Search kar raha hu: " + query)
            else:
                result = self.ask_gemini(text, language, key)

        def finish(_):
            self.speak(action() if action else result)
        Clock.schedule_once(finish)

    def ask_gemini(self, prompt, language, api_key):
        if not api_key:
            return "Upar apni Gemini API key daaliye."
        try:
            response = requests.post(
                "https://generativelanguage.googleapis.com/v1beta/models/"
                "gemini-3.8-flash:generateContent",
                headers={"x-goog-api-key": api_key},
                json={
                    "system_instruction": {"parts": [{"text":
                        f"You are JARVIS, a helpful Android assistant. Reply in {language}. "
                        "Be concise. Use plain text without markdown."}]},
                    "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                },
                timeout=45)
            if response.status_code != 200:
                return f"Gemini API error {response.status_code}: {response.text[:300]}"
            parts = response.json()["candidates"][0]["content"]["parts"]
            return "".join(part.get("text", "") for part in parts).strip()
        except Exception as exc:
            return f"AI connection error: {exc}"

    def open_url(self, url, message):
        webbrowser.open(url)
        return message

    def launch_app(self, name, package, url):
        if platform != "android":
            return self.open_url(url, f"{name} khol raha hu.")
        try:
            intent = self.activity.getPackageManager().getLaunchIntentForPackage(package)
            if intent is None:
                return f"{name} phone me nahi mila."
            self.activity.startActivity(intent)
            return f"{name} khol raha hu."
        except Exception as exc:
            return f"{name} nahi khula: {exc}"

    def launch_camera(self):
        return self._launch_action("android.media.action.STILL_IMAGE_CAMERA", "Camera")

    def launch_dialer(self):
        return self._launch_action("android.intent.action.DIAL", "Dialer")

    def _launch_action(self, action_name, label):
        if platform != "android":
            return f"{label} sirf Android APK me khulega."
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            self.activity.startActivity(Intent(action_name))
            return f"{label} khol raha hu."
        except Exception as exc:
            return f"{label} nahi khula: {exc}"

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

    def on_start(self):
        if platform == "android":
            from android import activity
            activity.bind(on_activity_result=self.on_voice_result)

    def on_voice_result(self, request_code, result_code, data):
        if request_code != 4172:
            return
        spoken = ""
        try:
            if result_code == -1 and data is not None:
                from jnius import autoclass
                RecognizerIntent = autoclass("android.speech.RecognizerIntent")
                matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
                if matches is not None and matches.size() > 0:
                    spoken = matches.get(0)
        except Exception as exc:
            self.log("ERROR", f"Voice result nahi mila: {exc}")

        def send(_):
            if spoken:
                self.root.ids.prompt.text = spoken
                self.send_text()
            else:
                self.set_state("idle")
        Clock.schedule_once(send)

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
