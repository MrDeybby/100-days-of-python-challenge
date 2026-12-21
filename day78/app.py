import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import cv2
from PIL import Image, ImageTk

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None


MODEL_NAME = "yolov8n.pt"


class ObjectDetectorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Detector de objetos YOLO")
        self.geometry("980x680")
        self.minsize(820, 560)
        self.configure(bg="#eef2ff")

        self.model = None
        self.model_loading = False
        self.camera = None
        self.camera_running = False
        self.static_photo = None

        self.build_ui()
        if YOLO is None:
            self.status_var.set("Instala las dependencias con requirements.txt")
        else:
            threading.Thread(target=self.load_model, daemon=True).start()

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")
        style.configure("Status.TLabel", font=("Segoe UI", 10), foreground="#475569", background="#ffffff")

        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Detector de objetos con YOLO", style="Title.TLabel").pack(anchor="w")
        ttk.Label(container, text="Imágenes estáticas y cámara web en tiempo real", foreground="#64748b", background="#eef2ff", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 12))

        status_frame = ttk.Frame(container, style="Card.TFrame", padding=10)
        status_frame.pack(fill="x", pady=(0, 12))
        ttk.Label(status_frame, text="Estado:", style="Status.TLabel", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.status_var = tk.StringVar(value="Preparando modelo YOLO...")
        ttk.Label(status_frame, textvariable=self.status_var, style="Status.TLabel").pack(side="left", padx=(6, 0))

        notebook = ttk.Notebook(container)
        notebook.pack(fill="both", expand=True)

        self.static_tab = ttk.Frame(notebook, style="Card.TFrame", padding=12)
        self.camera_tab = ttk.Frame(notebook, style="Card.TFrame", padding=12)
        notebook.add(self.static_tab, text="Imagen estática")
        notebook.add(self.camera_tab, text="Cámara web")

        self.build_static_ui()
        self.build_camera_ui()

    def build_static_ui(self):
        toolbar = ttk.Frame(self.static_tab, style="Card.TFrame")
        toolbar.pack(fill="x", pady=(0, 10))

        ttk.Button(toolbar, text="Seleccionar imagen", command=self.select_image).pack(side="left")
        self.image_name_var = tk.StringVar(value="Ninguna imagen seleccionada")
        ttk.Label(toolbar, textvariable=self.image_name_var, style="Status.TLabel").pack(side="left", padx=(10, 0))

        self.static_canvas = tk.Canvas(self.static_tab, bg="#dbe3ef", highlightthickness=0)
        self.static_canvas.pack(fill="both", expand=True)

    def build_camera_ui(self):
        toolbar = ttk.Frame(self.camera_tab, style="Card.TFrame")
        toolbar.pack(fill="x", pady=(0, 10))

        self.start_camera_button = ttk.Button(toolbar, text="Iniciar cámara", command=self.toggle_camera)
        self.start_camera_button.pack(side="left")

        self.camera_canvas = tk.Canvas(self.camera_tab, bg="#111827", highlightthickness=0)
        self.camera_canvas.pack(fill="both", expand=True)

    def load_model(self):
        if self.model_loading:
            return

        self.model_loading = True
        self.after(0, lambda: self.status_var.set("Descargando/cargando modelo YOLOv8 Nano..."))

        try:
            model = YOLO(MODEL_NAME)
            self.model = model
            self.model_loading = False
            self.after(0, lambda: self.status_var.set("Modelo YOLO listo - yolov8n.pt"))
        except Exception as error:
            self.model_loading = False
            self.after(0, lambda: self.status_var.set(f"Error al cargar modelo: {error}"))

    def select_image(self):
        if self.model is None:
            self.status_var.set("Espera a que termine de cargar el modelo")
            return

        path = filedialog.askopenfilename(
            title="Selecciona una imagen",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp *.webp")],
        )
        if not path:
            return

        image_path = Path(path)
        self.image_name_var.set(image_path.name)
        threading.Thread(target=self.detect_static_image, args=(image_path,), daemon=True).start()

    def detect_static_image(self, image_path):
        self.after(0, lambda: self.status_var.set("Detectando objetos en la imagen..."))

        try:
            results = self.model.predict(source=str(image_path), conf=0.25, verbose=False)
            annotated = results[0].plot()
            annotated = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

            detections = []
            if results[0].boxes is not None:
                for box in results[0].boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    name = results[0].names[class_id]
                    detections.append(f"{name}: {confidence:.1%}")

            summary = "Objetos: " + ", ".join(detections) if detections else "No se detectaron objetos"
            self.after(0, lambda: self.status_var.set(summary))
            self.after(0, lambda: self.show_static_image(annotated))
        except Exception as error:
            self.after(0, lambda: self.status_var.set(f"Error al analizar imagen: {error}"))

    def show_static_image(self, image_array):
        height, width = image_array.shape[:2]
        canvas_width = max(self.static_canvas.winfo_width(), 320)
        canvas_height = max(self.static_canvas.winfo_height(), 240)

        scale = min(canvas_width / width, canvas_height / height)
        new_width = max(1, int(width * scale))
        new_height = max(1, int(height * scale))

        pil_image = Image.fromarray(image_array).resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.static_photo = ImageTk.PhotoImage(pil_image)

        self.static_canvas.delete("all")
        x = (canvas_width - new_width) // 2
        y = (canvas_height - new_height) // 2
        self.static_canvas.create_image(x, y, anchor="nw", image=self.static_photo)

    def toggle_camera(self):
        if self.camera_running:
            self.stop_camera()
        else:
            if self.model is None:
                self.status_var.set("Espera a que termine de cargar el modelo")
                return

            self.camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self.camera.isOpened():
                self.camera.release()
                self.camera = cv2.VideoCapture(0)

            if not self.camera.isOpened():
                self.status_var.set("No se pudo abrir la cámara web")
                return

            self.camera_running = True
            self.start_camera_button.configure(text="Detener cámara")
            self.status_var.set("Cámara activa - detección en tiempo real")
            threading.Thread(target=self.camera_loop, daemon=True).start()

    def camera_loop(self):
        while self.camera_running:
            captured, frame = self.camera.read()
            if not captured:
                continue

            frame = cv2.flip(frame, 1)
            results = self.model.predict(frame, conf=0.25, verbose=False)
            annotated = results[0].plot()
            annotated = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

            self.after(0, lambda image=annotated: self.show_camera_image(image))

    def show_camera_image(self, image_array):
        if not self.camera_running:
            return

        height, width = image_array.shape[:2]
        canvas_width = max(self.camera_canvas.winfo_width(), 320)
        canvas_height = max(self.camera_canvas.winfo_height(), 240)

        scale = min(canvas_width / width, canvas_height / height)
        new_width = max(1, int(width * scale))
        new_height = max(1, int(height * scale))

        pil_image = Image.fromarray(image_array).resize((new_width, new_height), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(pil_image)

        self.camera_canvas.delete("all")
        x = (canvas_width - new_width) // 2
        y = (canvas_height - new_height) // 2
        self.camera_canvas.create_image(x, y, anchor="nw", image=photo)
        self.camera_photo = photo

    def stop_camera(self):
        self.camera_running = False
        if self.camera is not None:
            self.camera.release()
            self.camera = None

        self.start_camera_button.configure(text="Iniciar cámara")
        self.status_var.set("Cámara detenida")

    def on_close(self):
        self.stop_camera()
        self.destroy()


if __name__ == "__main__":
    app = ObjectDetectorApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
