import tkinter as tk
from tkinter import messagebox, ttk
import threading
import requests

try:
    from deep_translator import GoogleTranslator
except ImportError:
    GoogleTranslator = None


LANGUAGES = {
    "Español": "es",
    "Inglés": "en",
    "Francés": "fr",
    "Alemán": "de",
    "Italiano": "it",
    "Portugués": "pt",
    "Chino simplificado": "zh-CN",
    "Japónés": "ja",
    "Coreano": "ko",
    "Árabe": "ar",
    "Ruso": "ru",
    "Hindi": "hi",
    "Holandés": "nl",
    "Polaco": "pl",
}


class LanguageTranslatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Traductor de idiomas")
        self.geometry("820x620")
        self.minsize(720, 520)
        self.configure(bg="#eef2ff")

        self.translating = False
        self.build_ui()

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")
        style.configure("Label.TLabel", font=("Segoe UI", 10, "bold"), foreground="#334155", background="#ffffff")

        container = ttk.Frame(self, padding=24)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Traductor de idiomas", style="Title.TLabel").pack(anchor="w")
        ttk.Label(container, text="Traductor multilingüe · Entrada manual", foreground="#64748b", background="#eef2ff", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 16))

        card = ttk.Frame(container, style="Card.TFrame", padding=18)
        card.pack(fill="both", expand=True)

        language_row = ttk.Frame(card, style="Card.TFrame")
        language_row.pack(fill="x", pady=(0, 12))

        source_frame = ttk.Frame(language_row, style="Card.TFrame")
        source_frame.pack(side="left", fill="x", expand=True)
        ttk.Label(source_frame, text="Traducir desde", style="Label.TLabel").pack(anchor="w")

        language_names = ["Detección automática"] + list(LANGUAGES.keys())
        self.source_language = tk.StringVar(value="Detección automática")
        ttk.Combobox(source_frame, textvariable=self.source_language, values=language_names, state="readonly", font=("Segoe UI", 10)).pack(fill="x", pady=(6, 0))

        ttk.Button(language_row, text="⇄", width=4, command=self.swap_languages).pack(side="left", padx=12, pady=(18, 0))

        target_frame = ttk.Frame(language_row, style="Card.TFrame")
        target_frame.pack(side="left", fill="x", expand=True)
        ttk.Label(target_frame, text="Traducir a", style="Label.TLabel").pack(anchor="w")

        self.target_language = tk.StringVar(value="Inglés")
        ttk.Combobox(target_frame, textvariable=self.target_language, values=list(LANGUAGES.keys()), state="readonly", font=("Segoe UI", 10)).pack(fill="x", pady=(6, 0))

        text_row = ttk.Frame(card, style="Card.TFrame")
        text_row.pack(fill="both", expand=True)

        source_box = ttk.Frame(text_row, style="Card.TFrame")
        source_box.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ttk.Label(source_box, text="Texto original", style="Label.TLabel").pack(anchor="w")

        self.source_text = tk.Text(source_box, height=12, wrap="word", font=("Segoe UI", 11), relief="solid", bd=1, padx=10, pady=10)
        self.source_text.pack(fill="both", expand=True, pady=(6, 0))

        target_box = ttk.Frame(text_row, style="Card.TFrame")
        target_box.pack(side="left", fill="both", expand=True, padx=(8, 0))
        ttk.Label(target_box, text="Traducción", style="Label.TLabel").pack(anchor="w")

        self.result_text = tk.Text(target_box, height=12, wrap="word", font=("Segoe UI", 11), relief="solid", bd=1, padx=10, pady=10, background="#f8fafc")
        self.result_text.pack(fill="both", expand=True, pady=(6, 0))

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x", pady=(14, 0))

        ttk.Button(actions, text="Traducir", command=self.translate_text).pack(side="left")
        ttk.Button(actions, text="Limpiar", command=self.clear_text).pack(side="left", padx=(8, 0))
        ttk.Button(actions, text="Copiar traducción", command=self.copy_translation).pack(side="right")

        self.status_var = tk.StringVar(value="Listo")
        ttk.Label(card, textvariable=self.status_var, foreground="#64748b", background="#ffffff", font=("Segoe UI", 9)).pack(anchor="w", pady=(10, 0))

    def language_code(self, language_name):
        if language_name == "Detección automática":
            return "auto"
        return LANGUAGES.get(language_name, "auto")

    def translate_text(self):
        if GoogleTranslator is None:
            messagebox.showerror("Falta una dependencia", "Instala deep-translator con: pip install -r day79/requirements.txt")
            return

        if getattr(self, "translating", False):
            return

        text = self.source_text.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Texto vacío", "Escribe o pega el texto que quieres traducir.")
            return

        source = self.language_code(self.source_language.get())
        target = self.language_code(self.target_language.get())

        if source != "auto" and source == target:
            messagebox.showwarning("Idiomas iguales", "Selecciona idiomas diferentes.")
            return

        self.translating = True
        self.status_var.set("Traduciendo...")
        threading.Thread(target=self.perform_translation, args=(text, source, target), daemon=True).start()

    def perform_translation(self, text, source, target):
        translated = None
        error_message = None

        try:
            translator = GoogleTranslator(source=source, target=target)
            translated = translator.translate(text)
        except Exception as google_error:
            error_message = str(google_error)

            # Alternativa pública si Google devuelve el límite de solicitudes.
            try:
                fallback_source = "es" if source == "auto" else source
                response = requests.get(
                    "https://api.mymemory.translated.net/get",
                    params={"q": text, "langpair": f"{fallback_source}|{target}"},
                    timeout=15,
                    headers={"User-Agent": "Day79-Translator/1.0"},
                )
                response.raise_for_status()
                data = response.json()

                candidate = str(data.get("responseData", {}).get("translatedText", "")).strip()

                for match in data.get("matches", []):
                    possible = str(match.get("translation", "")).strip()
                    if possible and possible.lower() != text.lower():
                        candidate = possible
                        break

                if candidate and candidate.lower() != text.lower():
                    translated = candidate
            except Exception:
                pass

        self.after(0, lambda: self.finish_translation(translated, error_message))

    def finish_translation(self, translated, error_message):
        self.translating = False

        if translated:
            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", translated)
            if error_message:
                self.status_var.set("Traducción completada mediante proveedor alternativo")
            else:
                self.status_var.set("Traducción completada")
            return

        self.status_var.set("No se pudo completar la traducción")
        messagebox.showerror(
            "Error de traducción",
            "Google Translate está limitando las solicitudes en este momento.\n"
            "Se intentó un proveedor alternativo, pero no fue posible traducir.\n"
            "Espera unos minutos y vuelve a intentarlo.",
        )

    def swap_languages(self):
        source_name = self.source_language.get()
        target_name = self.target_language.get()

        if source_name == "Detección automática":
            messagebox.showinfo("Intercambio", "Primero traduce para detectar el idioma o selecciona uno manualmente.")
            return

        self.source_language.set(target_name)
        self.target_language.set(source_name)

        source = self.source_text.get("1.0", "end").strip()
        result = self.result_text.get("1.0", "end").strip()

        self.source_text.delete("1.0", "end")
        self.source_text.insert("1.0", result)
        self.result_text.delete("1.0", "end")

        if source:
            self.status_var.set("Idiomas intercambiados")

    def clear_text(self):
        self.source_text.delete("1.0", "end")
        self.result_text.delete("1.0", "end")
        self.status_var.set("Listo")
        self.source_text.focus_set()

    def copy_translation(self):
        translation = self.result_text.get("1.0", "end").strip()
        if not translation:
            messagebox.showwarning("Sin traducción", "No hay texto traducido para copiar.")
            return

        self.clipboard_clear()
        self.clipboard_append(translation)
        self.status_var.set("Traducción copiada al portapapeles")


if __name__ == "__main__":
    app = LanguageTranslatorApp()
    app.mainloop()
