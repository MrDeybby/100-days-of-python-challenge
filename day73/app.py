import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

try:
    import tensorflow as tf
    from tensorflow import keras
except ImportError:
    tf = None
    keras = None


CANVAS_SIZE = 280
MODEL_PATH = Path(__file__).resolve().parent / "digit_model.keras"


class DigitRecognizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Reconocimiento de dígitos escritos")
        self.geometry("760x620")
        self.minsize(700, 580)
        self.configure(bg="#eef2ff")

        self.model = None
        self.model_loading = False
        self.last_prediction = None

        self.image = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 0)
        self.draw = ImageDraw.Draw(self.image)
        self.last_point = None

        self.build_ui()

        if keras is None:
            self.status_var.set("Instala TensorFlow con: pip install -r day73/requirements.txt")
        else:
            threading.Thread(target=self.load_or_train_model, daemon=True).start()

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")
        style.configure("Status.TLabel", font=("Segoe UI", 10), foreground="#475569", background="#ffffff")

        container = ttk.Frame(self, padding=24)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Reconocedor de dígitos", style="Title.TLabel").pack(anchor="w")
        ttk.Label(container, text="Dibuja un número del 0 al 9", foreground="#64748b", background="#eef2ff", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 14))

        content = ttk.Frame(container)
        content.pack(fill="both", expand=True)

        left = ttk.Frame(content, style="Card.TFrame", padding=16)
        left.pack(side="left", fill="y", padx=(0, 18))

        self.canvas = tk.Canvas(left, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="black", highlightthickness=2, highlightbackground="#cbd5e1", cursor="pencil")
        self.canvas.pack()
        self.canvas.bind("<B1-Motion>", self.draw_line)
        self.canvas.bind("<ButtonRelease-1>", self.schedule_prediction)

        buttons = ttk.Frame(left, style="Card.TFrame")
        buttons.pack(fill="x", pady=(12, 0))
        ttk.Button(buttons, text="Limpiar", command=self.clear_canvas).pack(side="left")

        right = ttk.Frame(content, style="Card.TFrame", padding=20)
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(right, text="Predicción", font=("Segoe UI", 12, "bold"), foreground="#334155", background="#ffffff").pack(anchor="w")
        self.prediction_var = tk.StringVar(value="—")
        tk.Label(right, textvariable=self.prediction_var, font=("Segoe UI", 64, "bold"), fg="#4f46e5", bg="#ffffff").pack(pady=(8, 16))

        ttk.Label(right, text="Confianza", font=("Segoe UI", 12, "bold"), foreground="#334155", background="#ffffff").pack(anchor="w")
        self.confidence_var = tk.StringVar(value="Esperando dibujo")
        ttk.Label(right, textvariable=self.confidence_var, style="Status.TLabel").pack(anchor="w", pady=(6, 12))

        ttk.Separator(right).pack(fill="x", pady=(4, 12))

        ttk.Label(right, text="Estado del modelo", font=("Segoe UI", 12, "bold"), foreground="#334155", background="#ffffff").pack(anchor="w")
        self.status_var = tk.StringVar(value="Preparando modelo...")
        ttk.Label(right, textvariable=self.status_var, style="Status.TLabel", wraplength=260).pack(anchor="w", pady=(6, 12))

        self.prediction_frame = ttk.Frame(right, style="Card.TFrame")
        self.prediction_frame.pack(fill="x", pady=(8, 0))

        self.prediction_bars = []
        for digit in range(10):
            row = ttk.Frame(self.prediction_frame, style="Card.TFrame")
            row.pack(fill="x", pady=1)
            ttk.Label(row, text=str(digit), width=3, foreground="#475569", background="#ffffff").pack(side="left")
            bar = ttk.Progressbar(row, length=180, maximum=100)
            bar.pack(side="left", fill="x", expand=True)
            self.prediction_bars.append(bar)

        self.prediction_job = None

    def draw_line(self, event):
        point = (event.x, event.y)
        if self.last_point is not None:
            self.canvas.create_line(self.last_point, point, width=18, fill="#ffffff", capstyle="round", smooth=True)
            self.draw.line([self.last_point, point], fill=255, width=18)
        else:
            radius = 9
            self.canvas.create_oval(event.x - radius, event.y - radius, event.x + radius, event.y + radius, fill="#ffffff", outline="#ffffff")
            self.draw.ellipse((event.x - radius, event.y - radius, event.x + radius, event.y + radius), fill=255)

        self.last_point = point

    def schedule_prediction(self, event=None):
        self.last_point = None
        if self.prediction_job is not None:
            self.after_cancel(self.prediction_job)
        self.prediction_job = self.after(350, self.predict_digit)

    def preprocess(self):
        bbox = self.image.getbbox()
        if bbox is None:
            return None

        digit = self.image.crop(bbox)
        width, height = digit.size
        side = max(width, height)
        square = Image.new("L", (side, side), 0)
        square.paste(digit, ((side - width) // 2, (side - height) // 2))
        square = square.resize((20, 20), Image.Resampling.LANCZOS)

        canvas = Image.new("L", (28, 28), 0)
        canvas.paste(square, (4, 4))
        canvas = canvas.filter(ImageFilter.GaussianBlur(0.35))

        array = np.asarray(canvas, dtype="float32") / 255.0
        return array.reshape(1, 28, 28, 1)

    def predict_digit(self):
        if self.model is None:
            self.prediction_var.set("—")
            self.confidence_var.set("El modelo todavía se está preparando")
            return

        sample = self.preprocess()
        if sample is None:
            self.prediction_var.set("—")
            self.confidence_var.set("Esperando dibujo")
            return

        probabilities = self.model.predict(sample, verbose=0)[0]
        predicted = int(np.argmax(probabilities))
        confidence = float(probabilities[predicted]) * 100

        self.prediction_var.set(str(predicted))
        self.confidence_var.set(f"{confidence:.1f}% de confianza")
        for digit, bar in enumerate(self.prediction_bars):
            bar["value"] = float(probabilities[digit] * 100)

    def clear_canvas(self):
        self.canvas.delete("all")
        self.image = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 0)
        self.draw = ImageDraw.Draw(self.image)
        self.last_point = None
        self.prediction_var.set("—")
        self.confidence_var.set("Esperando dibujo")
        for bar in self.prediction_bars:
            bar["value"] = 0

    def load_or_train_model(self):
        if MODEL_PATH.exists():
            try:
                model = keras.models.load_model(MODEL_PATH)
                self.after(0, lambda: self.finish_model_load(model, "Modelo cargado desde caché"))
                return
            except Exception:
                pass

        self.after(0, lambda: self.status_var.set("Descargando MNIST y entrenando el modelo..."))

        (train_images, train_labels), (test_images, test_labels) = keras.datasets.mnist.load_data()
        train_images = train_images.astype("float32") / 255.0
        test_images = test_images.astype("float32") / 255.0
        train_images = train_images[..., None]
        test_images = test_images[..., None]

        model = keras.Sequential([
            keras.layers.Input(shape=(28, 28, 1)),
            keras.layers.Conv2D(32, 3, activation="relu"),
            keras.layers.MaxPooling2D(),
            keras.layers.Conv2D(64, 3, activation="relu"),
            keras.layers.MaxPooling2D(),
            keras.layers.Flatten(),
            keras.layers.Dense(128, activation="relu"),
            keras.layers.Dropout(0.25),
            keras.layers.Dense(10, activation="softmax"),
        ])
        model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])

        model.fit(train_images, train_labels, epochs=3, batch_size=128, validation_split=0.1, verbose=0)
        loss, accuracy = model.evaluate(test_images, test_labels, verbose=0)
        model.save(MODEL_PATH)

        self.after(0, lambda: self.finish_model_load(model, f"Modelo listo — precisión MNIST: {accuracy:.1%}"))

    def finish_model_load(self, model, message):
        self.model = model
        self.model_loading = False
        self.status_var.set(message)


if __name__ == "__main__":
    app = DigitRecognizerApp()
    app.mainloop()
