import os
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class DataVisualizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Data Visualizer")
        self.geometry("1200x760")
        self.minsize(950, 650)
        self.configure(bg="#eef2ff")

        self.file_path = None
        self.dataframe = None

        self.build_ui()

    def build_ui(self):
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#eef2ff")
        self.style.configure("Card.TFrame", background="#ffffff")
        self.style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1f2937", background="#eef2ff")
        self.style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"), foreground="#374151", background="#ffffff")
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), background="#4f46e5", foreground="#ffffff")
        self.style.configure("Secondary.TButton", font=("Segoe UI", 10, "bold"), background="#e2e8f0", foreground="#0f172a")

        root = ttk.Frame(self, padding=20)
        root.pack(fill="both", expand=True)

        header = ttk.Frame(root, style="Card.TFrame", padding=18)
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(header, text="Visualizador de datos", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Carga un archivo CSV o Excel y genera gráficos según tus columnas.", foreground="#475569", background="#ffffff", font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 0))

        toolbar = ttk.Frame(root, style="Card.TFrame", padding=14)
        toolbar.pack(fill="x", pady=(0, 12))

        ttk.Button(toolbar, text="Seleccionar archivo", command=self.load_file, style="Primary.TButton").pack(side="left")
        self.file_label = ttk.Label(toolbar, text="Sin archivo cargado", foreground="#475569", background="#ffffff", font=("Segoe UI", 10, "bold"))
        self.file_label.pack(side="left", padx=(14, 0))

        panel = ttk.Frame(root)
        panel.pack(fill="both", expand=True)

        controls = ttk.Frame(panel, style="Card.TFrame", padding=16)
        controls.pack(side="left", fill="y", padx=(0, 16))

        ttk.Label(controls, text="Configuración del gráfico", style="Header.TLabel", background="#ffffff").pack(anchor="w", pady=(0, 10))

        ttk.Label(controls, text="Eje X", background="#ffffff", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.x_var = tk.StringVar()
        self.x_combo = ttk.Combobox(controls, textvariable=self.x_var, state="readonly", width=24)
        self.x_combo.pack(fill="x", pady=(4, 12))

        ttk.Label(controls, text="Eje Y", background="#ffffff", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.y_var = tk.StringVar()
        self.y_combo = ttk.Combobox(controls, textvariable=self.y_var, state="readonly", width=24)
        self.y_combo.pack(fill="x", pady=(4, 12))

        ttk.Label(controls, text="Tipo de gráfico", background="#ffffff", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.chart_type = ttk.Combobox(controls, values=["Línea", "Barras", "Dispersión"], state="readonly", width=24)
        self.chart_type.pack(fill="x", pady=(4, 12))
        self.chart_type.set("Línea")

        ttk.Button(controls, text="Generar gráfico", command=self.generate_chart, style="Secondary.TButton").pack(fill="x", pady=(6, 0))

        chart_area = ttk.Frame(panel, style="Card.TFrame", padding=10)
        chart_area.pack(side="left", fill="both", expand=True)

        self.chart_container = ttk.Frame(chart_area)
        self.chart_container.pack(fill="both", expand=True)

        self.empty_label = ttk.Label(self.chart_container, text="Cargue un archivo para empezar a visualizar los datos.", foreground="#64748b", background="#ffffff", font=("Segoe UI", 12))
        self.empty_label.pack(expand=True)

    def load_file(self):
        path = filedialog.askopenfilename(
            title="Selecciona un archivo CSV o Excel",
            filetypes=[("CSV", "*.csv"), ("Excel", "*.xlsx *.xls"), ("Todos", "*.*")],
        )

        if not path:
            return

        self.file_path = Path(path)
        self.file_label.config(text=self.file_path.name)

        try:
            if self.file_path.suffix.lower() == ".csv":
                self.dataframe = pd.read_csv(self.file_path)
            else:
                self.dataframe = pd.read_excel(self.file_path)

            if self.dataframe.empty:
                messagebox.showwarning("Archivo vacío", "El archivo seleccionado no contiene filas de datos.")
                return

            columns = list(self.dataframe.columns)
            self.x_combo['values'] = columns
            self.y_combo['values'] = columns

            if columns:
                self.x_var.set(columns[0])
                self.y_var.set(columns[-1] if len(columns) > 1 else columns[0])

            self.empty_label.pack_forget()
            self.generate_chart()

        except Exception as exc:
            messagebox.showerror("Error al cargar archivo", f"No se pudo leer el archivo:\n{exc}")

    def generate_chart(self):
        if self.dataframe is None:
            messagebox.showwarning("Sin datos", "Primero debes cargar un archivo CSV o Excel.")
            return

        x_column = self.x_var.get()
        y_column = self.y_var.get()

        if not x_column or not y_column:
            messagebox.showwarning("Faltan columnas", "Debes seleccionar un eje X y un eje Y.")
            return

        if x_column not in self.dataframe.columns or y_column not in self.dataframe.columns:
            messagebox.showwarning("Columnas inválidas", "Las columnas seleccionadas no existen en el conjunto de datos.")
            return

        for widget in self.chart_container.winfo_children():
            widget.destroy()

        fig = Figure(figsize=(8, 5), dpi=100, facecolor="#ffffff")
        ax = fig.add_subplot(111)
        ax.set_facecolor("#ffffff")

        x_values = self.dataframe[x_column]
        y_values = self.dataframe[y_column]

        chart_type = self.chart_type.get()

        if chart_type == "Línea":
            ax.plot(x_values, y_values, color="#4f46e5", marker="o", linewidth=2)
            ax.set_title(f"{y_column} vs {x_column}")
        elif chart_type == "Barras":
            ax.bar(x_values, y_values, color="#6366f1")
            ax.set_title(f"{y_column} por {x_column}")
        else:
            ax.scatter(x_values, y_values, color="#10b981", s=50)
            ax.set_title(f"{y_column} vs {x_column}")

        ax.set_xlabel(x_column)
        ax.set_ylabel(y_column)
        ax.grid(True, linestyle="--", alpha=0.5)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)


if __name__ == "__main__":
    app = DataVisualizerApp()
    app.mainloop()
