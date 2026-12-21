# Day 74 - Asistente virtual en español

Asistente interactivo con interfaz gráfica que puede:

- Decir la hora y la fecha.
- Consultar el clima mediante Open-Meteo.
- Buscar resúmenes en Wikipedia.
- Responder saludos y pequeñas preguntas básicas.
- Hablar las respuestas con voz sintética.
- Capturar voz por microfono cuando PyAudio está disponible.

## Instalación

```bash
python -m pip install -r day74/requirements.txt
```

En Windows, PyAudio puede requerir una rueda compatible con tu versión de Python. El asistente seguirá funcionando por texto si no está instalado.

## Ejecutar

```bash
python day74/app.py
```

Escribe un mensaje o usa el botón **Hablar**. Los comandos admitidos incluyen: "qué hora es", "qué clima hace en Madrid", "busca Barcelona en Wikipedia".
