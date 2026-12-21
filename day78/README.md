# Day 78 - Detector de objetos con YOLO

Aplicación gráfica para detectar objetos en:

- Imágenes estáticas seleccionadas desde el equipo.
- Video en tiempo real desde la cámara web.

Utiliza el modelo pre-entrenado YOLOv8 Nano (`yolov8n.pt`) y OpenCV.

## Instalación

```bash
python -m pip install -r day78/requirements.txt
```

## Ejecutar

```bash
python day78/app.py
```

La primera ejecución descarga automáticamente el modelo YOLOv8 Nano.
