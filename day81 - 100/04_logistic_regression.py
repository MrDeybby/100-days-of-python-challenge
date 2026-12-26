# Importar las bibliotecas necesarias
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix
import numpy as np

# Datos de ejemplo: horas estudiadas versus aprobar o no aprobar
X = np.array([[1], [2], [3], [4], [5], [6], [7], [8], [9], [10]])
y = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1, 1])

# Dividir los datos en conjuntos de entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
)

# Inicializar y entrenar el modelo
model = LogisticRegression()
model.fit(X_train, y_train)

# Realizar predicciones
y_pred = model.predict(X_test)

# Evaluar el modelo
accuracy = accuracy_score(y_test, y_pred)
conf_matrix = confusion_matrix(y_test, y_pred)
print("Accuracy:", accuracy)
print("Confusion Matrix:\n", conf_matrix)

# Predicción para una cantidad nueva de horas estudiadas
horas_nuevas = np.array([[7.5]])
resultado = model.predict(horas_nuevas)
probabilidad = model.predict_proba(horas_nuevas)[0]
print("Resultado:", "Aprueba" if resultado[0] == 1 else "No aprueba")
print("Probabilidades:", probabilidad)
