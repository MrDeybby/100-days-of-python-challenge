import datetime
import threading
import tkinter as tk
import webbrowser
from tkinter import ttk

import requests
import wikipedia

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    import speech_recognition as sr
except ImportError:
    sr = None


class SpanishAssistant:
    def __init__(self):
        self.name = "Luna"
        try:
            wikipedia.set_lang("es")
        except Exception:
            pass

    def process(self, text):
        query = text.strip().lower()
        if not query:
            return "Escribe o di algo para comenzar."

        if any(word in query for word in ("hola", "buenos días", "buenas tardes", "buenas noches")):
            return f"Hola, soy {self.name}. ¿En qué puedo ayudarte?"

        if any(word in query for word in ("cómo estás", "como estas")):
            return "Estoy lista para ayudarte. ¿Qué necesitas?"

        if "hora" in query:
            now = datetime.datetime.now()
            return f"Son las {now.strftime('%H:%M')} del día {now.strftime('%d de %B')}" 

        if "fecha" in query or "qué día" in query or "que dia" in query:
            now = datetime.datetime.now()
            return f"Hoy es {now.strftime('%A, %d de %B de %Y')}"

        if "clima" in query or "temperatura" in query:
            city = self.extract_city(query)
            if city:
                return self.get_weather(city)
            return "Dime la ciudad. Por ejemplo: ¿Qué clima hace en Madrid?"

        if any(word in query for word in ("busca en wikipedia", "buscar en wikipedia", "wikipedia")):
            topic = self.extract_wikipedia_topic(query)
            if topic:
                return self.search_wikipedia(topic)
            return "¿Qué tema quieres que busque en Wikipedia?"

        if any(word in query for word in ("abre", "abrir", "página", "pagina")):
            url = "https://www.google.com"
            webbrowser.open(url)
            return "He abierto una página en tu navegador."

        if any(word in query for word in ("gracias", "muchas gracias")):
            return "De nada. Estoy aquí para ayudarte."

        if any(word in query for word in ("adiós", "adios", "hasta luego")):
            return "Hasta luego. Que tengas un buen día."

        return "No entendí exactamente. Puedes pedirme la hora, la fecha, el clima de una ciudad o una búsqueda en Wikipedia."

    def extract_city(self, query):
        markers = ("en ", "de ", "para ")
        for marker in markers:
            if marker in query:
                city = query.split(marker, 1)[1]
                city = city.strip(" ?.,")
                if city:
                    return city
        words = query.replace("clima", "").replace("temperatura", "").replace("hace", "")
        city = " ".join(words.strip().split())
        return city or None

    def extract_wikipedia_topic(self, query):
        query = query.lower()
        for marker in ("busca en wikipedia", "buscar en wikipedia"):
            if marker in query:
                return query.split(marker, 1)[1].strip(" ?.,:")
        if "wikipedia" in query:
            topic = query.replace("wikipedia", "")
            topic = topic.replace("busca", "").replace("buscar", "")
            return topic.strip(" ?.,:")
        return None

    def get_weather(self, city):
        try:
            geocoding = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1, "language": "es", "format": "json"},
                timeout=10,
            )
            geocoding.raise_for_status()
            locations = geocoding.json().get("results")
            if not locations:
                return f"No encontré la ciudad {city}."

            location = locations[0]
            latitude = location["latitude"]
            longitude = location["longitude"]
            name = location.get("name", city)

            weather = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
                    "timezone": "auto",
                },
                timeout=10,
            )
            weather.raise_for_status()
            current = weather.json()["current"]

            codes = {
                0: "cielo despejado", 1: "mayormente despejado", 2: "parcialmente nublado",
                3: "nublado", 45: "niebla", 48: "niebla helada", 51: "llovizna ligera",
                61: "lluvia ligera", 63: "lluvia moderada", 65: "lluvia fuerte",
                71: "nevando ligeramente", 73: "nevando moderadamente", 75: "nevando fuerte",
                80: "chubascos ligeros", 81: "chubascos moderados", 95: "tormenta",
            }
            description = codes.get(current["weather_code"], "condiciones variables")

            return (
                f"El clima en {name} es {description}. "
                f"Temperatura: {current['temperature_2m']} grados Celsius, "
                f"sensación térmica: {current['apparent_temperature']} grados, "
                f"humedad: {current['relative_humidity_2m']} por ciento "
                f"y viento: {current['wind_speed_10m']} kilómetros por hora."
            )
        except requests.RequestException:
            return "No pude consultar el clima. Revisa tu conexión a Internet."

    def search_wikipedia(self, topic):
        try:
            summary = wikipedia.summary(topic, sentences=3, auto_suggest=True, redirect=True)
            return f"Wikipedia dice: {summary}"
        except wikipedia.exceptions.DisambiguationError as exc:
            choices = ", ".join(exc.options[:5])
            return f"El término tiene varias opciones: {choices}."
        except wikipedia.exceptions.PageError:
            return f"No encontré una página de Wikipedia sobre {topic}."
        except requests.RequestException:
            return "No pude buscar en Wikipedia. Revisa tu conexión a Internet."


class AssistantApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Asistente virtual Luna")
        self.geometry("850x650")
        self.minsize(720, 560)
        self.configure(bg="#eef2ff")

        self.assistant = SpanishAssistant()
        self.speech_engine = self.create_speech_engine()
        self.build_ui()
        self.after(300, lambda: self.add_message("asistente", "Hola, soy Luna. ¿En qué puedo ayudarte?"))

    def create_speech_engine(self):
        if pyttsx3 is None:
            return None
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty("voices")
            spanish_voice = next((voice for voice in voices if "spanish" in str(voice.name).lower() or "es-" in str(getattr(voice, "languages", [""])).lower()), None)
            if spanish_voice:
                engine.setProperty("voice", spanish_voice.id)
            engine.setProperty("rate", 175)
            return engine
        except Exception:
            return None

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")

        container = ttk.Frame(self, padding=24)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Asistente virtual Luna", style="Title.TLabel").pack(anchor="w")
        ttk.Label(container, text="Hora · fecha · clima · Wikipedia", foreground="#64748b", background="#eef2ff", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 14))

        chat_card = ttk.Frame(container, style="Card.TFrame", padding=12)
        chat_card.pack(fill="both", expand=True)

        self.chat = tk.Text(chat_card, height=20, wrap="word", state="disabled", font=("Segoe UI", 11), relief="flat", background="#f8fafc", padx=12, pady=12)
        self.chat.pack(fill="both", expand=True)

        input_frame = ttk.Frame(container)
        input_frame.pack(fill="x", pady=(12, 0))

        self.entry = ttk.Entry(input_frame, font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda event: self.send_text())

        ttk.Button(input_frame, text="Enviar", command=self.send_text).pack(side="left", padx=(0, 8))
        self.listen_button = ttk.Button(input_frame, text="Hablar", command=self.listen_microphone)
        self.listen_button.pack(side="left")

        if sr is None:
            self.listen_button.state(["disabled"])

    def add_message(self, sender, message, speak=False):
        self.chat.configure(state="normal")
        if self.chat.index("end-1c") != "1.0":
            self.chat.insert("end", "\n\n")

        label = "Tú" if sender == "usuario" else "Luna"
        self.chat.insert("end", f"{label}: {message}")
        self.chat.configure(state="disabled")
        self.chat.see("end")

        if speak and self.speech_engine:
            threading.Thread(target=self.speak, args=(message,), daemon=True).start()

    def speak(self, message):
        try:
            self.speech_engine.say(message)
            self.speech_engine.runAndWait()
        except Exception:
            pass

    def send_text(self):
        text = self.entry.get().strip()
        if not text:
            return

        self.entry.delete(0, "end")
        self.add_message("usuario", text)

        threading.Thread(target=self.answer_request, args=(text,), daemon=True).start()

    def answer_request(self, text):
        response = self.assistant.process(text)
        self.after(0, lambda: self.add_message("asistente", response, speak=True))

    def listen_microphone(self):
        if sr is None:
            return

        self.listen_button.state(["disabled"])
        self.listen_button.configure(text="Escuchando...")

        def worker():
            recognizer = sr.Recognizer()
            try:
                with sr.Microphone() as microphone:
                    recognizer.adjust_for_ambient_noise(microphone, duration=0.7)
                    audio = recognizer.listen(microphone, timeout=5, phrase_time_limit=12)
                text = recognizer.recognize_google(audio, language="es-ES")
            except sr.WaitTimeoutError:
                text = None
                response = "No escuché nada. Inténtalo de nuevo."
            except sr.UnknownValueError:
                text = None
                response = "No pude entender el audio."
            except Exception:
                text = None
                response = "No pude acceder al microfono."

            if text:
                response = self.assistant.process(text)
                self.after(0, lambda: self.add_message("usuario", text))

            self.after(0, lambda: self.add_message("asistente", response, speak=True))
            self.after(0, lambda: self.listen_button.state(["!disabled"]))
            self.after(0, lambda: self.listen_button.configure(text="Hablar"))

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    app = AssistantApp()
    app.mainloop()
