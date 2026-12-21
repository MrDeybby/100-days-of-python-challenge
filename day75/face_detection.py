"""
Day 75 - Detector de rostros en tiempo real con OpenCV.

Utiliza el clasificador Haar Cascade pre-entrenado incluido con OpenCV
para detectar rostros desde la cámara web y dibuja un cuadro verde.
"""

from __future__ import annotations

import sys

try:
    import cv2
except ImportError:
    print("Falta OpenCV. Instálalo con:")
    print("  pip install -r day75/requirements.txt")
    sys.exit(1)


WINDOW_NAME = "Detector de rostros - Day 75"


def open_camera(camera_index: int = 0):
    """Abre la cámara web. En Windows usa DirectShow primero."""
    camera = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

    if not camera.isOpened():
        camera.release()
        camera = cv2.VideoCapture(camera_index)

    return camera


def load_face_classifier():
    """Carga el clasificador Haar Cascade frontal pre-entrenado."""
    classifier_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    classifier = cv2.CascadeClassifier(classifier_path)

    if classifier.empty():
        raise RuntimeError("No se pudo cargar el modelo Haar Cascade.")

    return classifier


def main() -> None:
    try:
        face_classifier = load_face_classifier()
    except RuntimeError as error:
        print(error)
        return

    camera = open_camera()
    if not camera.isOpened():
        print("No se pudo abrir la cámara web.")
        print("Comprueba que esté conectada y que ningún otro programa la esté usando.")
        return

    print("Cámara iniciada. Presiona Q o ESC para salir.")

    while True:
        captured, frame = camera.read()
        if not captured:
            print("No se pudo leer un cuadro de la cámara.")
            break

        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)

        faces = face_classifier.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(35, 35),
            flags=cv2.CASCADE_SCALE_IMAGE,
        )

        for (x, y, width, height) in faces:
            cv2.rectangle(
                frame,
                (x, y),
                (x + width, y + height),
                (0, 255, 0),
                3,
            )

        cv2.putText(
            frame,
            f"Rostros detectados: {len(faces)}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

        cv2.imshow(WINDOW_NAME, frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 27 or key in (ord("q"), ord("Q")):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
