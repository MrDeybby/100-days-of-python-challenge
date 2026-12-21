import datetime
import json
import math
import random
import re
import tkinter as tk
import unicodedata
from pathlib import Path
from tkinter import ttk

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem.snowball import SnowballStemmer
    from nltk.tokenize import word_tokenize
except ImportError:
    nltk = None
    stopwords = None
    SnowballStemmer = None
    word_tokenize = None


BASE_DIR = Path(__file__).resolve().parent
INTENTS_FILE = BASE_DIR / "intents.json"


class NLTKChatbot:
    def __init__(self):
        self.intents = self.load_intents()
        self.stemmer = SnowballStemmer("spanish") if SnowballStemmer else None
        self.stop_words = set()

        if nltk is not None:
            self.ensure_nltk_resources()

        if stopwords is not None:
            try:
                self.stop_words = set(stopwords.words("spanish"))
            except LookupError:
                self.stop_words = set()

        self.stop_words.update({
            "hola", "por", "favor", "quiero", "necesito", "dime",
            "puedes", "puede", "como", "cual", "donde", "mucho",
        })

        self.pattern_documents = []
        self.pattern_tags = []
        self.document_frequency = {}

        for intent in self.intents:
            for pattern in intent["patterns"]:
                tokens = self.preprocess(pattern)
                self.pattern_documents.append(tokens)
                self.pattern_tags.append(intent["tag"])

                for token in set(tokens):
                    self.document_frequency[token] = self.document_frequency.get(token, 0) + 1

    def load_intents(self):
        if not INTENTS_FILE.exists():
            return []

        with INTENTS_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    def ensure_nltk_resources(self):
        resources = (
            ("tokenizers/punkt", "punkt"),
            ("tokenizers/punkt_tab", "punkt_tab"),
            ("corpora/stopwords", "stopwords"),
        )

        for resource_path, resource_name in resources:
            try:
                nltk.data.find(resource_path)
            except LookupError:
                try:
                    nltk.download(resource_name, quiet=True)
                except Exception:
                    pass

    def normalize_text(self, text):
        text = text.lower()
        text = unicodedata.normalize("NFKD", text)
        text = "".join(character for character in text if not unicodedata.combining(character))
        text = re.sub(r"[^a-zñ0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def preprocess(self, text):
        normalized = self.normalize_text(text)
        if not normalized:
            return []

        if word_tokenize is not None:
            try:
                tokens = word_tokenize(normalized, language="spanish")
            except (LookupError, Exception):
                tokens = normalized.split()
        else:
            tokens = normalized.split()

        processed = []
        for token in tokens:
            if token in self.stop_words:
                continue

            if self.stemmer:
                token = self.stemmer.stem(token)

            if len(token) > 1:
                processed.append(token)

        return processed

    def term_frequency(self, tokens):
        frequency = {}
        for token in tokens:
            frequency[token] = frequency.get(token, 0) + 1

        if not tokens:
            return frequency

        total = len(tokens)
        return {token: count / total for token, count in frequency.items()}

    def tfidf_vector(self, tokens):
        tf = self.term_frequency(tokens)
        vector = {}
        total_documents = max(len(self.pattern_documents), 1)

        for token, frequency in tf.items():
            df = self.document_frequency.get(token, 0)
            if df:
                idf = math.log((total_documents + 1) / (df + 1)) + 1
                vector[token] = frequency * idf

        return vector

    def cosine_similarity(self, first, second):
        if not first or not second:
            return 0.0

        dot_product = sum(value * second.get(token, 0.0) for token, value in first.items())
        first_norm = math.sqrt(sum(value * value for value in first.values()))
        second_norm = math.sqrt(sum(value * value for value in second.values()))

        if not first_norm or not second_norm:
            return 0.0

        return dot_product / (first_norm * second_norm)

    def find_intent(self, text):
        processed_message = self.preprocess(text)
        message_vector = self.tfidf_vector(processed_message)
        best_tag = None
        best_score = 0.0

        for pattern_tokens, tag in zip(self.pattern_documents, self.pattern_tags):
            pattern_vector = self.tfidf_vector(pattern_tokens)
            score = self.cosine_similarity(message_vector, pattern_vector)

            if score > best_score:
                best_score = score
                best_tag = tag

        normalized = self.normalize_text(text)
        if "hola" in normalized or "buen" in normalized:
            best_tag = "saludo"
            best_score = max(best_score, 0.5)

        if "hora" in normalized:
            best_tag = "hora"
            best_score = max(best_score, 0.5)

        if "fecha" in normalized or "que dia" in normalized:
            best_tag = "fecha"
            best_score = max(best_score, 0.5)

        if best_score < 0.18:
            return "desconocido"

        return best_tag

    def response_for(self, text):
        tag = self.find_intent(text)

        intent = next((item for item in self.intents if item["tag"] == tag), None)
        if intent is None:
            return "No estoy seguro de haber entendido tu mensaje."

        response = random.choice(intent["responses"])

        if response == "__HORA__":
            now = datetime.datetime.now()
            return f"Son las {now.strftime('%H:%M:%S')}"

        if response == "__FECHA__":
            now = datetime.datetime.now()
            return f"Hoy es {now.strftime('%A, %d de %B de %Y')}"

        return response


class ChatbotApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Chatbot inteligente con NLTK")
        self.geometry("780x620")
        self.minsize(650, 520)
        self.configure(bg="#eef2ff")

        self.chatbot = NLTKChatbot()
        self.build_ui()
        self.after(100, self.entry.focus_set)
        self.after(250, lambda: self.add_message(
            "bot",
            "Hola, soy Noli. Estoy usando NLTK para procesar y comprender tus mensajes.",
        ))

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")

        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Chatbot con NLTK", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(container, text="Preprocesamiento: normalización, tokenización y stemming", foreground="#64748b", background="#eef2ff", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=(4, 12))

        chat_card = ttk.Frame(container, style="Card.TFrame", padding=10)
        chat_card.grid(row=2, column=0, sticky="nsew")

        self.chat = tk.Text(chat_card, wrap="word", state="disabled", font=("Segoe UI", 11), relief="flat", background="#f8fafc", padx=12, pady=12)
        self.chat.pack(fill="both", expand=True)

        input_card = ttk.Frame(container, style="Card.TFrame", padding=12)
        input_card.grid(row=3, column=0, sticky="ew", pady=(12, 0))

        ttk.Label(
            input_card,
            text="Escribe tu mensaje",
            font=("Segoe UI", 10, "bold"),
            foreground="#334155",
            background="#ffffff",
        ).pack(anchor="w", pady=(0, 6))

        input_frame = ttk.Frame(input_card, style="Card.TFrame")
        input_frame.pack(fill="x")

        self.entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 12),
            relief="solid",
            bd=1,
            background="#ffffff",
            foreground="#0f172a",
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.entry.bind("<Return>", lambda event: self.send_message())

        self.send_button = tk.Button(
            input_frame,
            text="Enviar",
            command=self.send_message,
            font=("Segoe UI", 10, "bold"),
            background="#4f46e5",
            foreground="#ffffff",
            activebackground="#4338ca",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=8,
        )
        self.send_button.pack(side="left")

        self.entry.focus_set()

        container.grid_rowconfigure(0, weight=0)
        container.grid_rowconfigure(1, weight=0)
        container.grid_rowconfigure(2, weight=1)
        container.grid_rowconfigure(3, weight=0)
        container.grid_columnconfigure(0, weight=1)

    def add_message(self, sender, message):
        self.chat.configure(state="normal")

        if self.chat.index("end-1c") != "1.0":
            self.chat.insert("end", "\n\n")

        label = "Tú" if sender == "user" else "Noli"
        self.chat.insert("end", f"{label}: {message}")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def send_message(self):
        text = self.entry.get().strip()
        if not text:
            return

        self.entry.delete(0, "end")
        self.add_message("user", text)

        processed = " ".join(self.chatbot.preprocess(text))
        response = self.chatbot.response_for(text)

        self.add_message("bot", f"{response}\nProcesado: {processed or '(sin tokens)'}")


if __name__ == "__main__":
    app = ChatbotApp()
    app.mainloop()
