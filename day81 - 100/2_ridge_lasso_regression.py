# Importar las bibliotecas necesarias
import numpy as np
from sklearn.linear_model import Ridge, Lasso
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# Datos de ejemplo: tamaño de una casa en pies cuadrados y precio
X = np.array([[1400], [1600], [1700], [1875], [1100], [1550], [2350], [2450]])
y = np.array([245000, 312000, 279000, 308000, 199000, 219000, 405000, 324000])

# Dividir los datos en conjuntos de entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
)

# Ridge Regression
ridge_model = Ridge(alpha=1.0)
ridge_model.fit(X_train, y_train)
ridge_pred = ridge_model.predict(X_test)
ridge_mse = mean_squared_error(y_test, ridge_pred)

print("Ridge Mean Squared Error:", ridge_mse)
print("Ridge Predicted Values:", ridge_pred)

# Lasso Regression
lasso_model = Lasso(alpha=0.1)
lasso_model.fit(X_train, y_train)
lasso_pred = lasso_model.predict(X_test)
lasso_mse = mean_squared_error(y_test, lasso_pred)

print("Lasso Mean Squared Error:", lasso_mse)
print("Lasso Predicted Values:", lasso_pred)

# Predicciones para una casa nueva
casa_nueva = np.array([[2000]])
print("Precio estimado con Ridge:", ridge_model.predict(casa_nueva)[0])
print("Precio estimado con Lasso:", lasso_model.predict(casa_nueva)[0])
