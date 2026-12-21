import re
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


BASE_DIR = Path(__file__).resolve().parent
NEWS_FILE = BASE_DIR / "news.csv"
MODEL_FILE = BASE_DIR / "fake_news_model.joblib"


class FakeNewsModel:
    def __init__(self):
        self.model = None
        self.metrics = None

    def preprocess(self, text):
        text = str(text).lower()
        text = re.sub(r"[^a-záéíóúüñ0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def train(self):
        data = pd.read_csv(NEWS_FILE)
        data["text"] = data["text"].apply(self.preprocess)

        X_train, X_test, y_train, y_test = train_test_split(
            data["text"],
            data["label"],
            test_size=0.25,
            random_state=42,
            stratify=data["label"],
        )

        model = Pipeline([
            ("tfidf", TfidfVectorizer(
                ngram_range=(1, 2),
                min_df=1,
                sublinear_tf=True,
            )),
            ("classifier", LogisticRegression(
                class_weight="balanced",
                max_iter=1000,
                random_state=42,
            ))
        ])

        model.fit(X_train, y_train)
        predictions = model.predict(X_test)

        self.metrics = {
            "accuracy": accuracy_score(y_test, predictions),
            "matrix": confusion_matrix(y_test, predictions),
            "report": classification_report(
                y_test,
                predictions,
                target_names=["Posible falsa", "Verificada/real"],
                zero_division=0,
            ),
        }

        joblib.dump(model, MODEL_FILE)
        self.model = model
        return self.metrics

    def load_or_train(self):
        if MODEL_FILE.exists():
            try:
                self.model = joblib.load(MODEL_FILE)
                return self.train_metrics_placeholder()
            except Exception:
                pass

        return self.train()

    def train_metrics_placeholder(self):
        if self.metrics is None:
            self.metrics = {
                "accuracy": None,
                "matrix": None,
                "report": "Modelo cargado desde caché.",
            }
        return self.metrics

    def predict(self, text):
        if self.model is None:
            raise RuntimeError("El modelo todavía no está preparado.")

        clean_text = self.preprocess(text)
        if not clean_text:
            raise ValueError("El texto no puede estar vacío.")

        prediction = int(self.model.predict([clean_text])[0])
        probabilities = self.model.predict_proba([clean_text])[0]
        confidence = float(probabilities[prediction])

        label = "Verificada/real" if prediction == 1 else "Posible noticia falsa"
        return label, confidence


class FakeNewsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Detector de noticias falsas")
        self.geometry("900x680")
        self.minsize(760, 580)
        self.configure(bg="#eef2ff")

        self.detector = FakeNewsModel()
        self.build_ui()
        self.train_model()

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"), foreground="#334155", background="#ffffff")

        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Detector de noticias falsas", style="Title.TLabel").pack(anchor="w")
        ttk.Label(container, text="Machine Learning · TF-IDF · Regresión logística", foreground="#64748b", background="#eef2ff", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 12))

        card = ttk.Frame(container, style="Card.TFrame", padding=16)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="Texto de la noticia", style="Header.TLabel").pack(anchor="w")
        self.text_input = tk.Text(card, height=9, wrap="word", font=("Segoe UI", 11), relief="solid", bd=1, padx=10, pady=10)
        self.text_input.pack(fill="x", pady=(8, 10))

        examples = ttk.Frame(card, style="Card.TFrame")
        examples.pack(fill="x", pady=(0, 10))
        ttk.Label(examples, text="Ejemplo:", style="Header.TLabel").pack(side="left")
        ttk.Button(examples, text="Noticia real", command=lambda: self.load_example("real")).pack(side="left", padx=(8, 4))
        ttk.Button(examples, text="Noticia falsa", command=lambda: self.load_example("fake")).pack(side="left")

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x")
        ttk.Button(actions, text="Analizar noticia", command=self.analyze_text).pack(side="left")
        ttk.Button(actions, text="Limpiar", command=self.clear_all).pack(side="left", padx=(8, 0))

        result_frame = ttk.Frame(card, style="Card.TFrame")
        result_frame.pack(fill="x", pady=(14, 8))

        self.result_var = tk.StringVar(value="Esperando noticia...")
        ttk.Label(result_frame, textvariable=self.result_var, font=("Segoe UI", 16, "bold"), foreground="#1d4ed8", background="#ffffff").pack(anchor="w")

        self.confidence_var = tk.StringVar(value="Confianza: —")
        ttk.Label(result_frame, textvariable=self.confidence_var, font=("Segoe UI", 10), foreground="#475569", background="#ffffff").pack(anchor="w", pady=(6, 0))

        metrics_frame = ttk.LabelFrame(card, text="Evaluación del modelo", padding=12)
        metrics_frame.pack(fill="both", expand=True, pady=(12, 0))

        self.accuracy_var = tk.StringVar(value="Precision (accuracy): entrenando...")
        ttk.Label(metrics_frame, textvariable=self.accuracy_var, style="Header.TLabel").pack(anchor="w")

        self.metrics_text = tk.Text(metrics_frame, height=7, wrap="word", state="disabled", font=("Consolas", 9), relief="flat", background="#f8fafc")
        self.metrics_text.pack(fill="both", expand=True, pady=(8, 0))

    def train_model(self):
        try:
            metrics = self.detector.load_or_train()
            if metrics["accuracy"] is not None:
                self.accuracy_var.set(f"Precision (accuracy): {metrics['accuracy']:.1%}")
                details = "Matriz de confusión:\n"
                details += str(metrics["matrix"])
                details += "\n\nReporte:\n"
                details += metrics["report"]
            else:
                self.accuracy_var.set("Precision (accuracy): disponible después de entrenar")
                details = metrics["report"]

            self.update_metrics(details)
        except Exception as error:
            messagebox.showerror("Error al preparar modelo", str(error))
            self.accuracy_var.set("No fue posible preparar el modelo")

    def update_metrics(self, text):
        self.metrics_text.configure(state="normal")
        self.metrics_text.delete("1.0", "end")
        self.metrics_text.insert("1.0", text)
        self.metrics_text.configure(state="disabled")

    def load_example(self, kind):
        if kind == "real":
            text = "El periódico publicó datos verificables sobre el índice de desempleo regional después de revisar fuentes oficiales."
        else:
            text = "Comparte este mensaje antes de cinco minutos o tu cuenta será borrada automáticamente."

        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", text)

    def analyze_text(self):
        text = self.text_input.get("1.0", "end").strip()

        try:
            label, confidence = self.detector.predict(text)
        except ValueError as error:
            messagebox.showwarning("Texto vacío", str(error))
            return
        except Exception as error:
            messagebox.showerror("Error de análisis", str(error))
            return

        self.result_var.set(label)
        self.confidence_var.set(f"Confianza: {confidence:.1%}")

        if label == "Posible noticia falsa":
            self.result_var.configure(foreground="#dc2626")
        else:
            self.result_var.configure(foreground="#16a34a")

    def clear_all(self):
        self.text_input.delete("1.0", "end")
        self.result_var.set("Esperando noticia...")
        self.result_var.configure(foreground="#1d4ed8")
        self.confidence_var.set("Confianza: —")
        self.text_input.focus_set()


if __name__ == "__main__":
    app = FakeNewsApp()
    app.mainloop()
