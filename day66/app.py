from __future__ import annotations

import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "cards.json"


def ensure_data_file() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text("[]", encoding="utf-8")


def load_cards() -> list[dict]:
    ensure_data_file()
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            cards = json.load(file)
        if isinstance(cards, list):
            return cards
    except (json.JSONDecodeError, OSError):
        pass
    return []


def save_cards(cards: list[dict]) -> None:
    ensure_data_file()
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(cards, file, ensure_ascii=False, indent=2)


def add_card() -> None:
    question = input("Pregunta: ").strip()
    if not question:
        print("La pregunta no puede estar vacía.")
        return

    answer = input("Respuesta: ").strip()
    if not answer:
        print("La respuesta no puede estar vacía.")
        return

    cards = load_cards()
    cards.append({"question": question, "answer": answer, "learned": False})
    save_cards(cards)
    print("Tarjeta agregada correctamente.")


def list_cards() -> None:
    cards = load_cards()
    if not cards:
        print("No hay tarjetas guardadas todavía.")
        return

    print("\nTarjetas actuales:")
    for index, card in enumerate(cards, start=1):
        status = "Aprendida" if card.get("learned") else "Pendiente"
        print(f"{index}. {card['question']}  [{status}]")


def review_cards() -> None:
    cards = load_cards()
    pending_cards = [card for card in cards if not card.get("learned")]

    if not pending_cards:
        print("¡Felicidades! Ya revisaste todas las tarjetas aprendidas.")
        return

    print("\nRevisión de tarjetas")
    for card in pending_cards:
        print(f"\nPregunta: {card['question']}")
        input("Presiona Enter para mostrar la respuesta...")
        print(f"Respuesta: {card['answer']}")

        option = input("¿La tarjeta fue aprendida? (s/n): ").strip().lower()
        if option in {"s", "si", "y", "yes"}:
            for item in cards:
                if item == card:
                    item["learned"] = True
                    break
            save_cards(cards)
            print("Tarjeta marcada como aprendida.")
        else:
            print("La tarjeta se queda pendiente.")


    print("\nRevisión finalizada.")


def show_summary() -> None:
    cards = load_cards()
    total = len(cards)
    learned = sum(1 for card in cards if card.get("learned"))
    pending = total - learned

    print(f"\nResumen:")
    print(f"Total de tarjetas: {total}")
    print(f"Aprendidas: {learned}")
    print(f"Pendientes: {pending}")


def main() -> None:
    while True:
        print("\n=== Menú de tarjetas de memoria ===")
        print("1. Agregar tarjeta")
        print("2. Ver tarjetas")
        print("3. Revisar tarjetas")
        print("4. Ver resumen")
        print("5. Salir")

        option = input("Selecciona una opción: ").strip()

        if option == "1":
            add_card()
        elif option == "2":
            list_cards()
        elif option == "3":
            review_cards()
        elif option == "4":
            show_summary()
        elif option == "5":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida. Intenta nuevamente.")


if __name__ == "__main__":
    main()
