from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, jsonify, render_template, request, url_for

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = "portfolio-day65-secret-key"

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
FEEDBACK_FILE = DATA_DIR / "feedback.json"


def ensure_feedback_file() -> None:
    DATA_DIR.mkdir(exist_ok=True, parents=True)
    if not FEEDBACK_FILE.exists():
        FEEDBACK_FILE.write("[]", encoding="utf-8")


def load_feedback() -> list[dict]:
    ensure_feedback_file()
    try:
        with FEEDBACK_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def save_feedback(entry: dict) -> None:
    entries = load_feedback()
    entries.append(entry)
    with FEEDBACK_FILE.open("w", encoding="utf-8") as file:
        json.dump(entries, file, ensure_ascii=False, indent=2)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Completa todos los campos para enviar tu retroalimentación.", "error")
            return render_template("contact.html")

        entry = {
            "name": name,
            "email": email,
            "message": message,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        save_feedback(entry)
        flash("Gracias por tu retroalimentación. La hemos guardado localmente.", "success")
        return render_template("contact.html", submitted=True)

    return render_template("contact.html")


@app.route("/api/feedback")
def api_feedback():
    return jsonify(load_feedback())


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
