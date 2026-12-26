# Importar las bibliotecas necesarias
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix
import numpy as np

# Datos de ejemplo: horas estudiadas y calificaciones previas versus aprobar o reprobar
X = np.array([[1, 50], [2, 60], [3, 55], [4, 65], [5, 70], [6, 75], [7, 80], [8, 85]])
y = np.array([0, 0, 0, 0, 1, 1, 1, 1])

# Dividir los datos en conjuntos de entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
)

# Inicializar y entrenar el modelo
model = GradientBoostingClassifier(
    n_estimators=100,
    learning_rate=0.1,
    random_state=42,
)
model.fit(X_train, y_train)

# Realizar predicciones
y_pred = model.predict(X_test)

# Evaluar el modelo
accuracy = accuracy_score(y_test, y_pred)
conf_matrix = confusion_matrix(y_test, y_pred)
print("Accuracy:", accuracy)
print("Confusion Matrix:\n", conf_matrix)

# Predicción para un estudiante nuevo
estudiante_nuevo = np.array([[7.5, 82]])
resultado = model.predict(estudiante_nuevo)
print("Resultado:", "Aprueba" if resultado[0] == 1 else "No aprueba")
