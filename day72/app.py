from tkinter import BOTH, END, LEFT, RIGHT, VERTICAL, Y, W, EW, NW, X
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

import threading

from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

try:
    from transformers import pipeline
except ImportError:
    pipeline = None


class SentimentAnalyzerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Analizador de sentimiento")
        self.geometry("760x620")
        self.minsize(680, 560)
        self.configure(bg="#eef2ff")

        self.vader = SentimentIntensityAnalyzer()
        self.spanish_pipeline = None
        self.spanish_loading = False
        self.build_ui()

        if pipeline is not None:
            self.load_spanish_model()

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")
        style.configure("Label.TLabel", font=("Segoe UI", 10, "bold"), foreground="#334155", background="#ffffff")
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), background="#4f46e5", foreground="#ffffff")

        container = ttk.Frame(self, padding=24)
        container.pack(fill=BOTH, expand=True)

        ttk.Label(container, text="Analizador de sentimiento", style="Title.TLabel").pack(anchor=W)
        ttk.Label(container, text="TextBlob + VADER · Entrada en vivo", foreground="#64748b", background="#eef2ff", font=("Segoe UI", 10)).pack(anchor=W, pady=(4, 14))

        input_card = ttk.Frame(container, style="Card.TFrame", padding=16)
        input_card.pack(fill=X, pady=(0, 12))

        ttk.Label(input_card, text="Escribe o pega un texto", style="Label.TLabel").pack(anchor=W)
        self.text_input = tk.Text(input_card, height=6, wrap="word", font=("Segoe UI", 11), relief="solid", bd=1)
        self.text_input.pack(fill=X, pady=(8, 10))
        self._live_job = None
        self._last_analyzed_text = None
        self.text_input.bind("<KeyRelease>", self.schedule_live_analysis)
        self.text_input.bind("<<Paste>>", lambda event: self.after(50, self.schedule_live_analysis))
        self.text_input.bind("<<Modified>>", self.handle_text_modified)

        buttons = ttk.Frame(input_card, style="Card.TFrame")
        buttons.pack(fill=X)
        ttk.Button(buttons, text="Limpiar", command=self.clear_all).pack(side=LEFT)

        results_card = ttk.Frame(container, style="Card.TFrame", padding=16)
        results_card.pack(fill=BOTH, expand=True)

        ttk.Label(results_card, text="Resultados", style="Label.TLabel").pack(anchor=W)

        metrics = ttk.Frame(results_card, style="Card.TFrame")
        metrics.pack(fill=X, pady=(12, 10))

        self.textblob_label = tk.StringVar(value="TextBlob: —")
        self.vader_label = tk.StringVar(value="VADER: —")
        self.final_label = tk.StringVar(value="Resultado combinado: —")

        ttk.Label(metrics, textvariable=self.textblob_label, font=("Segoe UI", 11), foreground="#1d4ed8", background="#ffffff").pack(anchor=W, pady=3)
        ttk.Label(metrics, textvariable=self.vader_label, font=("Segoe UI", 11), foreground="#0369a1", background="#ffffff").pack(anchor=W, pady=3)
        ttk.Label(metrics, textvariable=self.final_label, font=("Segoe UI", 12, "bold"), foreground="#0f172a", background="#ffffff").pack(anchor=W, pady=(8, 0))

        ttk.Separator(results_card).pack(fill=X, pady=10)
        ttk.Label(results_card, text="Detalle", style="Label.TLabel").pack(anchor=W)

        self.detail = scrolledtext.ScrolledText(results_card, height=10, wrap="word", font=("Segoe UI", 10), relief="flat", background="#f8fafc")
        self.detail.pack(fill=BOTH, expand=True, pady=(8, 0))
        self.detail.configure(state="disabled")

    def classify_textblob(self, polarity):
        if polarity > 0.1:
            return "Positivo"
        if polarity < -0.1:
            return "Negativo"
        return "Neutral"

    def classify_vader(self, compound):
        if compound >= 0.05:
            return "Positivo"
        if compound <= -0.05:
            return "Negativo"
        return "Neutral"

    def schedule_live_analysis(self, event=None):
        if self._live_job is not None:
            self.after_cancel(self._live_job)

        self._live_job = self.after(250, self.analyze_live)

    def analyze_live(self, event=None):
        self._live_job = None
        text = self.text_input.get("1.0", END).strip()
        if not text:
            self.reset_results()
            self._last_analyzed_text = None
            return

        if text == self._last_analyzed_text:
            return

        self.update_results(text)
        self._last_analyzed_text = text

    def update_results(self, text):
        blob = TextBlob(text)
        tb_polarity = blob.sentiment.polarity
        tb_subjectivity = blob.sentiment.subjectivity
        tb_label = self.classify_textblob(tb_polarity)

        vader_scores = self.vader.polarity_scores(text)
        compound = vader_scores["compound"]
        vader_label = self.classify_vader(compound)

        spanish_label = None
        spanish_score = None

        if self.spanish_pipeline is not None:
            try:
                spanish_result = self.spanish_pipeline(text[:512])[0]
                raw_label = str(spanish_result["label"]).upper()
                spanish_score = float(spanish_result["score"])

                if raw_label in {"POS", "POSITIVE", "LABEL_2"}:
                    spanish_label = "Positivo"
                elif raw_label in {"NEG", "NEGATIVE", "LABEL_0"}:
                    spanish_label = "Negativo"
                else:
                    spanish_label = "Neutral"
            except Exception:
                spanish_label = None

        if spanish_label is not None:
            combined = spanish_label
        elif tb_label == vader_label:
            combined = tb_label
        elif tb_label == "Neutral":
            combined = vader_label
        elif vader_label == "Neutral":
            combined = tb_label
        else:
            combined = "Mixto"

        self.textblob_label.set(f"TextBlob: {tb_label} — polaridad {tb_polarity:.3f}, subjetividad {tb_subjectivity:.3f}")
        self.vader_label.set(f"VADER: {vader_label} — compound {compound:.3f}")
        self.final_label.set(f"Resultado combinado: {combined}")

        detail = (
            f"Texto analizado: {len(text)} caracteres\n\n"
            f"TextBlob\n"
            f"• Polaridad: {tb_polarity:.3f} (−1 negativo, +1 positivo)\n"
            f"• Subjetividad: {tb_subjectivity:.3f} (0 objetivo, 1 subjetivo)\n\n"
            f"VADER\n"
            f"• Positivo: {vader_scores['pos']:.3f}\n"
            f"• Neutral: {vader_scores['neu']:.3f}\n"
            f"• Negativo: {vader_scores['neg']:.3f}\n"
            f"• Compound: {compound:.3f}\n"
        )

        if spanish_label is not None:
            detail += (
                f"\nModelo pre-entrenado en español\n"
                f"• Resultado: {spanish_label}\n"
                f"• Confianza: {spanish_score:.3f}\n"
            )

        self.detail.configure(state="normal")
        self.detail.delete("1.0", END)
        self.detail.insert("1.0", detail)
        self.detail.configure(state="disabled")

    def reset_results(self):
        self.textblob_label.set("TextBlob: —")
        self.vader_label.set("VADER: —")
        self.final_label.set("Resultado combinado: —")
        self.detail.configure(state="normal")
        self.detail.delete("1.0", END)
        self.detail.configure(state="disabled")

    def clear_all(self):
        self.text_input.delete("1.0", END)
        self.reset_results()
        self.text_input.focus_set()

    def handle_text_modified(self, event=None):
        if self.text_input.edit_modified():
            self.text_input.edit_modified(False)
            self.schedule_live_analysis()

    def load_spanish_model(self):
        if self.spanish_loading:
            return

        self.spanish_loading = True
        self.final_label.set("Cargando modelo de español...")

        def worker():
            try:
                model = pipeline(
                    "sentiment-analysis",
                    model="pysentimiento/robertuito-sentiment-analysis",
                    tokenizer="pysentimiento/robertuito-sentiment-analysis",
                )
                self.after(0, lambda: self.finish_spanish_model_load(model))
            except Exception as exc:
                self.after(0, lambda: self.finish_spanish_model_error(exc))

        threading.Thread(target=worker, daemon=True).start()

    def finish_spanish_model_load(self, model):
        self.spanish_pipeline = model
        self.spanish_loading = False
        self.final_label.set("Modelo de español listo — escriba un texto")

    def finish_spanish_model_error(self, error):
        self.spanish_loading = False
        self.final_label.set(f"Modelo español no disponible: {error.__class__.__name__}")


if __name__ == "__main__":
    app = SentimentAnalyzerApp()
    app.mainloop()
