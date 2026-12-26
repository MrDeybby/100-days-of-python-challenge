# Importar las bibliotecas necesarias
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import numpy as np

# Datos de ejemplo: experiencia y salario
X = np.array([[1], [3], [4], [5], [6], [7], [8], [9], [10], [12]])
y = np.array([35000, 42000, 47000, 52000, 60000, 70000, 82000, 95000, 110000, 145000])

# Dividir los datos en conjuntos de entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
)

# Transformar características en características polinomiales
poly = PolynomialFeatures(degree=2)
X_train_poly = poly.fit_transform(X_train)
X_test_poly = poly.transform(X_test)

# Inicializar y entrenar el modelo
model = LinearRegression()
model.fit(X_train_poly, y_train)

# Realizar predicciones
y_pred = model.predict(X_test_poly)

# Evaluar el modelo
mse = mean_squared_error(y_test, y_pred)
print("Mean Squared Error:", mse)
print("Predicted Values:", y_pred)

# Predicción para una persona con nueva experiencia
experiencia_nueva = np.array([[11]])
experiencia_nueva_poly = poly.transform(experiencia_nueva)
salario_estimado = model.predict(experiencia_nueva_poly)
print("Salario estimado para 11 años de experiencia:", salario_estimado[0])
