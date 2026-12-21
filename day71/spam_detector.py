from __future__ import annotations

import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "spam.csv"
MODEL_PATH = BASE_DIR / "spam_model.pkl"


def load_dataset(path: Path) -> pd.DataFrame:
    df = pd.read_csv(
        path,
        encoding="latin-1",
        usecols=[0, 1],
        names=["label", "message"],
        skiprows=1,
        engine="python",
    )

    df = df.dropna(subset=["label", "message"]).copy()
    df["label"] = df["label"].astype(str).str.strip().str.lower()
    df = df[df["label"].isin(["ham", "spam"])].copy()
    df["label"] = df["label"].map({"ham": 0, "spam": 1})
    return df.reset_index(drop=True)


def build_model() -> Pipeline:
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    stop_words="english",
                    ngram_range=(1, 2),
                    min_df=2,
                ),
            ),
            ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced")),
        ]
    )


def train_model() -> Pipeline:
    df = load_dataset(DATA_PATH)
    X = df["message"]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    model = build_model()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    print(f"Exactitud del modelo: {accuracy:.4f}")
    print(classification_report(y_test, predictions, target_names=["Ham", "Spam"]))

    joblib.dump(model, MODEL_PATH)
    print(f"Modelo guardado en: {MODEL_PATH}")
    return model


def predict_message(message: str) -> str:
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Aún no existe un modelo entrenado. Ejecuta el entrenamiento primero.")

    model = joblib.load(MODEL_PATH)
    prediction = model.predict([message])[0]
    return "SPAM" if prediction == 1 else "HAM"


def main() -> None:
    if not DATA_PATH.exists():
        print(f"No se encontró el archivo: {DATA_PATH}")
        return

    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
        print(f"Texto de entrada: {message}")
        print(f"Resultado: {predict_message(message)}")
        return

    print("Entrenando modelo...")
    train_model()

    print("\nPuedes probar el clasificador escribiendo un correo o escribe 'salir'.")
    while True:
        user_input = input("Correo: ").strip()
        if user_input.lower() in {"salir", "exit", "quit", "q"}:
            print("Saliendo del detector de spam.")
            break

        if not user_input:
            print("Debes ingresar un texto para clasificar.")
            continue

        print(f"Resultado: {predict_message(user_input)}")


if __name__ == "__main__":
    main()
