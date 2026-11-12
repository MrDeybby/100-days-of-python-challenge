import csv
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


DATA_FILE = Path(__file__).resolve().parent / "day67_stock_data.csv"


class StockDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Market Control Panel")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg="#edf2f7")

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#edf2f7")
        self.style.configure("Card.TFrame", background="#ffffff")
        self.style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground="#1f2937", background="#edf2f7")
        self.style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"), foreground="#374151", background="#ffffff")
        self.style.configure("Value.TLabel", font=("Segoe UI", 16, "bold"), foreground="#111827", background="#ffffff")
        self.style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#6b7280", background="#ffffff")
        self.style.configure("Main.TButton", font=("Segoe UI", 10, "bold"))

        self.stock_data = self.load_stock_data()
        self.stock_names = sorted(self.stock_data.keys())

        if not self.stock_names:
            messagebox.showerror("Sin datos", "No se encontraron acciones en el archivo CSV.")
            self.destroy()
            return

        self.build_ui()
        self.display_stock(self.stock_names[0])

    def load_stock_data(self):
        stock_data = {}

        if not DATA_FILE.exists():
            return stock_data

        with DATA_FILE.open("r", newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                stock = row.get("stock", "").strip()
                date = row.get("date", "").strip()
                price_text = row.get("price", "").strip()

                if not stock or not date or not price_text:
                    continue

                try:
                    price = float(price_text)
                except ValueError:
                    continue

                stock_data.setdefault(stock, []).append({"date": date, "price": price})

        for values in stock_data.values():
            values.sort(key=lambda item: item["date"])

        return stock_data

    def build_ui(self):
        header = ttk.Frame(self, padding=(20, 20, 20, 10))
        header.pack(fill="x")

        ttk.Label(header, text="Panel de control del mercado", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Seguimiento de precios por acción", style="Sub.TLabel").pack(anchor="w", pady=(4, 0))

        content = ttk.Frame(self, padding=(20, 10, 20, 20))
        content.pack(fill="both", expand=True)

        left_panel = ttk.Frame(content, padding=12, style="Card.TFrame")
        left_panel.pack(side="left", fill="y", padx=(0, 20))

        ttk.Label(left_panel, text="Acciones", style="Header.TLabel").pack(anchor="w", pady=(0, 10))

        self.stock_var = tk.StringVar(value=self.stock_names[0])
        self.stock_combo = ttk.Combobox(
            left_panel,
            textvariable=self.stock_var,
            values=self.stock_names,
            state="readonly",
            width=22,
            font=("Segoe UI", 11)
        )
        self.stock_combo.pack(fill="x", pady=(0, 16))
        self.stock_combo.bind("<<ComboboxSelected>>", self.on_stock_change)

        self.summary_frame = ttk.Frame(left_panel, padding=8, style="Card.TFrame")
        self.summary_frame.pack(fill="x")

        ttk.Label(self.summary_frame, text="Último precio", style="Sub.TLabel").pack(anchor="w")
        self.last_price_label = ttk.Label(self.summary_frame, text="$0.00", style="Value.TLabel")
        self.last_price_label.pack(anchor="w", pady=(4, 10))

        ttk.Label(self.summary_frame, text="Cambio", style="Sub.TLabel").pack(anchor="w")
        self.change_label = ttk.Label(self.summary_frame, text="0.00%", style="Value.TLabel")
        self.change_label.pack(anchor="w", pady=(4, 10))

        right_panel = ttk.Frame(content)
        right_panel.pack(side="left", fill="both", expand=True)

        stats = ttk.Frame(right_panel, padding=12, style="Card.TFrame")
        stats.pack(fill="x", pady=(0, 12))

        self.stat_labels = {}
        for index, label in enumerate(["Precio actual", "Máximo", "Mínimo", "Variación"]):
            frame = ttk.Frame(stats, padding=(10, 8, 10, 8), style="Card.TFrame")
            frame.grid(row=0, column=index, padx=8, pady=4, sticky="nsew")
            ttk.Label(frame, text=label, style="Sub.TLabel").pack(anchor="w")
            value = ttk.Label(frame, text="--", style="Value.TLabel")
            value.pack(anchor="w", pady=(4, 0))
            self.stat_labels[label] = value

        self.chart_frame = ttk.Frame(right_panel, padding=10, style="Card.TFrame")
        self.chart_frame.pack(fill="both", expand=True)

        self.chart_canvas = None

    def on_stock_change(self, event=None):
        stock = self.stock_var.get()
        self.display_stock(stock)

    def display_stock(self, stock):
        data = self.stock_data.get(stock, [])
        if not data:
            return

        dates = [item["date"] for item in data]
        prices = [item["price"] for item in data]

        last_price = prices[-1]
        first_price = prices[0]
        change = last_price - first_price
        change_pct = (change / first_price * 100) if first_price else 0

        self.last_price_label.configure(text=f"${last_price:,.2f}")
        self.change_label.configure(text=f"{change_pct:+.2f}%")
        self.change_label.configure(foreground="#065f46" if change_pct >= 0 else "#b91c1c")

        self.stat_labels["Precio actual"].configure(text=f"${last_price:,.2f}")
        self.stat_labels["Máximo"].configure(text=f"${max(prices):,.2f}")
        self.stat_labels["Mínimo"].configure(text=f"${min(prices):,.2f}")
        self.stat_labels["Variación"].configure(text=f"{change_pct:+.2f}%")

        for key, widget in self.stat_labels.items():
            if key == "Variación":
                if change_pct >= 0:
                    widget.configure(foreground="#065f46")
                else:
                    widget.configure(foreground="#b91c1c")
            else:
                widget.configure(foreground="#111827")

        figure = Figure(figsize=(8, 4), dpi=100)
        axis = figure.add_subplot(111)
        axis.plot(dates, prices, color="#2563eb", marker="o", linewidth=2.5)
        axis.set_title(f"Tendencia de {stock}")
        axis.set_xlabel("Fecha")
        axis.set_ylabel("Precio")
        axis.grid(True, linestyle="--", alpha=0.5)
        figure.autofmt_xdate()

        if self.chart_canvas is not None:
            self.chart_canvas.get_tk_widget().destroy()

        self.chart_canvas = FigureCanvasTkAgg(figure, master=self.chart_frame)
        self.chart_canvas.draw()
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)


if __name__ == "__main__":
    app = StockDashboard()
    app.mainloop()
