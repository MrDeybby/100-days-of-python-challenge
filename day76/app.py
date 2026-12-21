import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
BOOKS_FILE = BASE_DIR / "books.csv"
RATINGS_FILE = BASE_DIR / "ratings.csv"


class BookRecommender:
    def __init__(self):
        self.books = pd.read_csv(BOOKS_FILE)
        self.ratings = pd.read_csv(RATINGS_FILE)

        self.matrix = self.ratings.pivot_table(
            index="user_id",
            columns="book_id",
            values="rating",
            fill_value=0,
        )

    def collaborative_scores(self, user_id):
        if user_id not in self.matrix.index:
            return pd.Series(dtype=float)

        target = self.matrix.loc[user_id].to_numpy()
        scores = {}

        for other_id in self.matrix.index:
            if other_id == user_id:
                continue

            other = self.matrix.loc[other_id].to_numpy()
            dot = float(np.dot(target, other))
            denominator = float(np.linalg.norm(target) * np.linalg.norm(other))
            similarity = dot / denominator if denominator else 0.0

            if similarity <= 0:
                continue

            for book_id in self.matrix.columns:
                rating = float(self.matrix.loc[other_id, book_id])
                if rating > 0:
                    scores[book_id] = scores.get(book_id, 0.0) + similarity * rating

        rated_ids = set(self.ratings.loc[self.ratings["user_id"] == user_id, "book_id"])
        return pd.Series(scores).drop(index=list(rated_ids), errors="ignore")

    def category_scores(self, user_id):
        user_ratings = self.ratings[self.ratings["user_id"] == user_id]
        if user_ratings.empty:
            return pd.Series(dtype=float)

        category_weights = {}
        for row in user_ratings.itertuples():
            book = self.books[self.books["id"] == row.book_id]
            if book.empty:
                continue

            categories = [item.strip().lower() for item in book.iloc[0]["categories"].split(",")]
            for category in categories:
                category_weights[category] = category_weights.get(category, 0.0) + float(row.rating)

        scores = {}
        rated_ids = set(user_ratings["book_id"])

        for book in self.books.itertuples():
            if book.id in rated_ids:
                continue

            categories = [item.strip().lower() for item in book.categories.split(",")]
            score = sum(category_weights.get(category, 0.0) for category in categories)
            if score:
                scores[book.id] = score

        return pd.Series(scores)

    def behavior_scores(self, user_id):
        user_ratings = self.ratings[self.ratings["user_id"] == user_id]
        if user_ratings.empty:
            return pd.Series(dtype=float)

        scores = {}
        rated_ids = set(user_ratings["book_id"])

        for book in self.books.itertuples():
            if book.id in rated_ids:
                continue

            behavioral_score = 0.0
            current_categories = set(item.strip().lower() for item in book.categories.split(","))

            for rated in user_ratings.itertuples():
                rated_book = self.books[self.books["id"] == rated.book_id]
                if rated_book.empty:
                    continue

                rated_categories = set(
                    item.strip().lower()
                    for item in rated_book.iloc[0]["categories"].split(",")
                )
                common_categories = len(current_categories & rated_categories)
                behavioral_score += (float(rated.rating) - 3.0) * common_categories

            scores[book.id] = behavioral_score

        return pd.Series(scores)

    def recommendations(self, user_id, limit=8):
        collaborative = self.collaborative_scores(user_id)
        categories = self.category_scores(user_id)
        behavior = self.behavior_scores(user_id)

        ids = set(collaborative.index) | set(categories.index) | set(behavior.index)
        combined = {}

        for book_id in ids:
            collaborative_normalized = float(collaborative.get(book_id, 0.0))
            category_normalized = float(categories.get(book_id, 0.0))
            behavior_normalized = float(behavior.get(book_id, 0.0))

            combined[book_id] = (
                0.45 * collaborative_normalized
                + 0.35 * category_normalized
                + 0.20 * behavior_normalized
            )

        ranked = sorted(combined.items(), key=lambda item: item[1], reverse=True)
        ranked = ranked[:limit]
        return [(book_id, score) for book_id, score in ranked]


class BookRecommendationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de recomendación de libros")
        self.geometry("980x680")
        self.minsize(820, 560)
        self.configure(bg="#eef2ff")

        self.recommender = BookRecommender()
        self.user_ratings = {}
        self.build_ui()

    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1e293b", background="#eef2ff")
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"), foreground="#334155", background="#ffffff")

        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Recomendador de libros", style="Title.TLabel").pack(anchor="w")

        top = ttk.Frame(container, style="Card.TFrame", padding=12)
        top.pack(fill="x", pady=(12, 12))

        ttk.Label(top, text="Usuario", style="Header.TLabel").pack(side="left")
        users = sorted(self.recommender.ratings["user_id"].unique())
        self.user_var = tk.StringVar(value=str(users[0]))
        user_combo = ttk.Combobox(top, textvariable=self.user_var, values=[str(value) for value in users], state="readonly", width=8)
        user_combo.pack(side="left", padx=(8, 16))
        user_combo.bind("<<ComboboxSelected>>", lambda event: self.load_user_ratings())

        ttk.Button(top, text="Recomendar", command=self.show_recommendations).pack(side="left")

        content = ttk.Frame(container)
        content.pack(fill="both", expand=True)

        left = ttk.Frame(content, style="Card.TFrame", padding=12)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))

        ttk.Label(left, text="Catálogo y calificación", style="Header.TLabel").pack(anchor="w")

        search = ttk.Frame(left, style="Card.TFrame")
        search.pack(fill="x", pady=(8, 8))
        ttk.Label(search, text="Buscar", background="#ffffff").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))
        search_entry.bind("<KeyRelease>", lambda event: self.refresh_catalog())

        self.catalog = tk.Listbox(left, height=18, font=("Segoe UI", 10), relief="flat", exportselection=False)
        self.catalog.pack(fill="both", expand=True)

        rating_frame = ttk.Frame(left, style="Card.TFrame")
        rating_frame.pack(fill="x", pady=(8, 0))
        ttk.Label(rating_frame, text="Calificación", style="Header.TLabel").pack(side="left")
        self.rating_var = tk.IntVar(value=5)
        ttk.Radiobutton(rating_frame, text="1", variable=self.rating_var, value=1).pack(side="left", padx=4)
        ttk.Radiobutton(rating_frame, text="2", variable=self.rating_var, value=2).pack(side="left", padx=4)
        ttk.Radiobutton(rating_frame, text="3", variable=self.rating_var, value=3).pack(side="left", padx=4)
        ttk.Radiobutton(rating_frame, text="4", variable=self.rating_var, value=4).pack(side="left", padx=4)
        ttk.Radiobutton(rating_frame, text="5", variable=self.rating_var, value=5).pack(side="left", padx=4)
        ttk.Button(rating_frame, text="Guardar", command=self.save_rating).pack(side="right")

        right = ttk.Frame(content, style="Card.TFrame", padding=12)
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(right, text="Libros recomendados", style="Header.TLabel").pack(anchor="w")

        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill="both", expand=True, pady=(8, 0))

        self.hybrid_tree = self.create_tree("Recomendación híbrida")
        self.category_tree = self.create_tree("Por categorías")
        self.behavior_tree = self.create_tree("Por comportamiento")

        self.load_user_ratings()

    def create_tree(self, tab_name):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=tab_name)

        tree = ttk.Treeview(frame, columns=("title", "author", "categories", "score"), show="headings")
        tree.heading("title", text="Título")
        tree.heading("author", text="Autor")
        tree.heading("categories", text="Categorías")
        tree.heading("score", text="Puntuación")
        tree.column("title", width=220)
        tree.column("author", width=130)
        tree.column("categories", width=180)
        tree.column("score", width=85, anchor="center")
        tree.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        return tree

    def refresh_catalog(self):
        search = self.search_var.get().strip().lower()
        self.catalog.delete(0, "end")

        for book in self.recommender.books.itertuples():
            text = f"{book.id}. {book.title} - {book.author}"
            if not search or search in text.lower() or search in str(book.categories).lower():
                self.catalog.insert("end", text)

    def load_user_ratings(self):
        user_id = int(self.user_var.get())
        rows = self.recommender.ratings[self.recommender.ratings["user_id"] == user_id]
        self.user_ratings = dict(zip(rows["book_id"], rows["rating"]))
        self.refresh_catalog()
        self.show_recommendations()

    def save_rating(self):
        selection = self.catalog.curselection()
        if not selection:
            messagebox.showwarning("Selección requerida", "Selecciona un libro del catálogo.")
            return

        text = self.catalog.get(selection[0])
        book_id = int(text.split(".", 1)[0])
        user_id = int(self.user_var.get())
        rating = self.rating_var.get()

        matches = (
            (self.recommender.ratings["user_id"] == user_id)
            & (self.recommender.ratings["book_id"] == book_id)
        )

        if matches.any():
            self.recommender.ratings.loc[matches, "rating"] = rating
        else:
            self.recommender.ratings = pd.concat([
                self.recommender.ratings,
                pd.DataFrame([{"user_id": user_id, "book_id": book_id, "rating": rating}]),
            ], ignore_index=True)

        self.recommender.matrix = self.recommender.ratings.pivot_table(
            index="user_id",
            columns="book_id",
            values="rating",
            fill_value=0,
        )

        self.load_user_ratings()

    def fill_tree(self, tree, recommendations):
        for item in tree.get_children():
            tree.delete(item)

        for book_id, score in recommendations:
            book = self.recommender.books[self.recommender.books["id"] == book_id]
            if book.empty:
                continue

            row = book.iloc[0]
            tree.insert("", "end", values=(
                row["title"],
                row["author"],
                row["categories"],
                f"{score:.2f}",
            ))

    def show_recommendations(self):
        user_id = int(self.user_var.get())
        hybrid = self.recommender.recommendations(user_id)

        category_scores = self.recommender.category_scores(user_id).sort_values(ascending=False)
        category = list(category_scores.items())[:8]

        behavior_scores = self.recommender.behavior_scores(user_id).sort_values(ascending=False)
        behavior = list(behavior_scores.items())[:8]

        self.fill_tree(self.hybrid_tree, hybrid)
        self.fill_tree(self.category_tree, category)
        self.fill_tree(self.behavior_tree, behavior)


if __name__ == "__main__":
    app = BookRecommendationApp()
    app.mainloop()
