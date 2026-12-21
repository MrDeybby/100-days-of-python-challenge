# Importar las bibliotecas necesarias
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import numpy as np

# Datos de ejemplo: horas de estudio y calificaciones
X = np.array([[2], [4], [5], [7], [9], [11], [13], [15], [17], [18]])
y = np.array([55, 62, 68, 74, 79, 84, 88, 91, 95, 97])

# Dividir los datos en conjuntos de entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
)

# Inicializar y entrenar el modelo
model = LinearRegression()
model.fit(X_train, y_train)

# Realizar predicciones
y_pred = model.predict(X_test)

# Evaluar el modelo
mse = mean_squared_error(y_test, y_pred)
print("Error cuadrático medio:", mse)
print("Valores predichos:", y_pred)

# Mostrar una predicción nueva
horas_estudio = np.array([[12]])
prediccion = model.predict(horas_estudio)
print("Calificación estimada para 12 horas:", prediccion[0])
