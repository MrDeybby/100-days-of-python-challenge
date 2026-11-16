import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = Path(__file__).resolve().parent / "exchange_rates.json"


class CurrencyConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Currency Converter")
        self.geometry("700x420")
        self.minsize(620, 360)
        self.configure(bg="#f3f4f6")

        self.rates = self.load_rates()
        self.build_ui()

    def load_rates(self):
        if not DATA_FILE.exists():
            return {
                "USD": 1.0,
                "MXN": 18.5,
                "EUR": 0.92,
                "GBP": 0.79,
                "JPY": 157.0,
            }

        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if isinstance(data, dict) and data:
                return data
        except (json.JSONDecodeError, OSError):
            pass

        return {
            "USD": 1.0,
            "MXN": 18.5,
            "EUR": 0.92,
            "GBP": 0.79,
            "JPY": 157.0,
        }

    def build_ui(self):
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#f3f4f6")
        self.style.configure("Card.TFrame", background="#ffffff")
        self.style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#111827", background="#f3f4f6")
        self.style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#6b7280", background="#ffffff")
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), background="#2563eb", foreground="#ffffff")
        self.style.configure("Secondary.TButton", font=("Segoe UI", 10, "bold"), background="#e5e7eb", foreground="#111827")

        container = ttk.Frame(self, padding=25)
        container.pack(fill="both", expand=True)

        title = ttk.Label(container, text="Convertidor de monedas", style="Title.TLabel")
        title.pack(anchor="w")
        ttk.Label(container, text="Consulta tasas y convierte entre divisas", style="Sub.TLabel").pack(anchor="w", pady=(4, 18))

        card = ttk.Frame(container, padding=20, style="Card.TFrame")
        card.pack(fill="both", expand=True)

        form = ttk.Frame(card)
        form.pack(fill="x")

        ttk.Label(form, text="Cantidad", font=("Segoe UI", 11, "bold"), background="#ffffff").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.amount_entry = ttk.Entry(form, width=18, font=("Segoe UI", 12))
        self.amount_entry.grid(row=1, column=0, padx=(0, 18), sticky="w")

        ttk.Label(form, text="Moneda origen", font=("Segoe UI", 11, "bold"), background="#ffffff").grid(row=0, column=1, sticky="w", pady=(0, 8))
        self.from_currency = ttk.Combobox(form, values=list(self.rates.keys()), state="readonly", width=12, font=("Segoe UI", 11))
        self.from_currency.grid(row=1, column=1, padx=(0, 18), sticky="w")
        self.from_currency.set("USD")

        ttk.Label(form, text="Moneda destino", font=("Segoe UI", 11, "bold"), background="#ffffff").grid(row=0, column=2, sticky="w", pady=(0, 8))
        self.to_currency = ttk.Combobox(form, values=list(self.rates.keys()), state="readonly", width=12, font=("Segoe UI", 11))
        self.to_currency.grid(row=1, column=2, sticky="w")
        self.to_currency.set("MXN")

        ttk.Button(form, text="Convertir", command=self.convert, style="Primary.TButton").grid(row=2, column=0, columnspan=3, sticky="w", pady=(20, 0))

        result_frame = ttk.Frame(card, padding=(0, 20, 0, 0))
        result_frame.pack(fill="x")

        ttk.Label(result_frame, text="Resultado", font=("Segoe UI", 12, "bold"), background="#ffffff").pack(anchor="w")
        self.result_var = tk.StringVar(value="0.00")
        ttk.Label(result_frame, textvariable=self.result_var, font=("Segoe UI", 24, "bold"), foreground="#1d4ed8", background="#ffffff").pack(anchor="w", pady=(8, 0))

    def validate_amount(self):
        value = self.amount_entry.get().strip()
        if value == "":
            raise ValueError("Ingresa una cantidad para convertir.")
        try:
            amount = float(value)
        except ValueError as exc:
            raise ValueError("La cantidad debe ser un número válido.") from exc

        if amount < 0:
            raise ValueError("La cantidad no puede ser negativa.")

        return amount

    def convert(self):
        try:
            amount = self.validate_amount()
            from_currency = self.from_currency.get()
            to_currency = self.to_currency.get()

            if from_currency not in self.rates or to_currency not in self.rates:
                raise ValueError("Selecciona monedas válidas.")

            usd_base = amount / self.rates[from_currency]
            converted = usd_base * self.rates[to_currency]
            self.result_var.set(f"{converted:,.2f} {to_currency}")

        except ValueError as exc:
            messagebox.showerror("Entrada inválida", str(exc))


if __name__ == "__main__":
    app = CurrencyConverterApp()
    app.mainloop()
