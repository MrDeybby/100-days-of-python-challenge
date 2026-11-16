import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = Path(__file__).resolve().parent / "tasks.json"


class TaskApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Task Planner")
        self.geometry("900x620")
        self.minsize(760, 500)
        self.configure(bg="#f3f4f6")

        self.tasks = self.load_tasks()

        self.build_ui()
        self.refresh_tasks()

    def build_ui(self):
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#f3f4f6")
        self.style.configure("Card.TFrame", background="#ffffff")
        self.style.configure("Header.TLabel", font=("Segoe UI", 22, "bold"), foreground="#111827", background="#f3f4f6")
        self.style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#6b7280", background="#ffffff")
        self.style.configure("Task.TLabel", font=("Segoe UI", 11), foreground="#111827", background="#ffffff")
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), background="#6366f1", foreground="#ffffff")
        self.style.configure("Secondary.TButton", font=("Segoe UI", 10, "bold"), background="#e5e7eb", foreground="#111827")
        self.style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), background="#ef4444", foreground="#ffffff")

        main = ttk.Frame(self, padding=25)
        main.pack(fill="both", expand=True)

        title_frame = ttk.Frame(main)
        title_frame.pack(fill="x", pady=(0, 18))
        ttk.Label(title_frame, text="Task Planner", style="Header.TLabel").pack(anchor="w")
        ttk.Label(title_frame, text="Organiza tus pendientes con estilo", style="Sub.TLabel").pack(anchor="w")

        form_card = ttk.Frame(main, padding=18, style="Card.TFrame")
        form_card.pack(fill="x", pady=(0, 16))

        ttk.Label(form_card, text="Nueva tarea", font=("Segoe UI", 14, "bold"), background="#ffffff").pack(anchor="w", pady=(0, 10))

        self.task_entry = ttk.Entry(form_card, width=80, font=("Segoe UI", 11))
        self.task_entry.pack(fill="x", pady=(0, 10))

        buttons = ttk.Frame(form_card)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Agregar tarea", command=self.add_task, style="Primary.TButton").pack(side="left", padx=(0, 10))
        ttk.Button(buttons, text="Limpiar", command=self.clear_input, style="Secondary.TButton").pack(side="left")

        list_card = ttk.Frame(main, padding=18, style="Card.TFrame")
        list_card.pack(fill="both", expand=True)

        ttk.Label(list_card, text="Tus tareas", font=("Segoe UI", 14, "bold"), background="#ffffff").pack(anchor="w", pady=(0, 10))

        self.task_list = tk.Listbox(
            list_card,
            height=15,
            font=("Segoe UI", 11),
            bd=0,
            highlightthickness=0,
            bg="#f9fafb",
            activestyle="none",
            relief="flat"
        )
        self.task_list.pack(fill="both", expand=True, pady=(0, 12))

        action_row = ttk.Frame(list_card)
        action_row.pack(fill="x")

        ttk.Button(action_row, text="Marcar como hecha", command=self.mark_done, style="Primary.TButton").pack(side="left", padx=(0, 10))
        ttk.Button(action_row, text="Eliminar", command=self.delete_task, style="Danger.TButton").pack(side="left")

    def load_tasks(self):
        if not DATA_FILE.exists():
            return []

        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                tasks = json.load(file)
            if isinstance(tasks, list):
                return tasks
        except (json.JSONDecodeError, OSError):
            pass

        return []

    def save_tasks(self):
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(self.tasks, file, ensure_ascii=False, indent=2)

    def refresh_tasks(self):
        self.task_list.delete(0, tk.END)
        for task in self.tasks:
            label = f"✅ {task['title']}" if task.get("done") else f"☐ {task['title']}"
            self.task_list.insert(tk.END, label)

    def add_task(self):
        title = self.task_entry.get().strip()
        if not title:
            messagebox.showwarning("Campo vacío", "Escribe el nombre de la tarea antes de guardar.")
            return

        self.tasks.append({"title": title, "done": False})
        self.save_tasks()
        self.task_entry.delete(0, tk.END)
        self.refresh_tasks()

    def clear_input(self):
        self.task_entry.delete(0, tk.END)

    def get_selected_task(self):
        selected = self.task_list.curselection()
        if not selected:
            messagebox.showwarning("Sin selección", "Selecciona una tarea de la lista.")
            return None
        index = selected[0]
        return index

    def mark_done(self):
        index = self.get_selected_task()
        if index is None:
            return

        if index < 0 or index >= len(self.tasks):
            return

        self.tasks[index]["done"] = True
        self.save_tasks()
        self.refresh_tasks()

    def delete_task(self):
        index = self.get_selected_task()
        if index is None:
            return

        deleted = self.tasks.pop(index)
        self.save_tasks()
        self.refresh_tasks()
        messagebox.showinfo("Tarea eliminada", f"Se eliminó: {deleted['title']}")


if __name__ == "__main__":
    app = TaskApp()
    app.mainloop()
