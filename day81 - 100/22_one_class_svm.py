# Importar las bibliotecas necesarias
from sklearn.svm import OneClassSVM
import numpy as np

# Datos de ejemplo: puntos normales alrededor de 0
X = 0.3 * np.random.randn(100, 2)
X_train = np.r_[X + 2, X - 2]

# Datos de prueba incluyendo algunos valores atípicos
X_test = np.r_[X + 2, X - 2, np.random.uniform(low=-6, high=6, size=(20, 2))]

# Inicializar y entrenar el modelo
model = OneClassSVM(gamma="auto", nu=0.1)
model.fit(X_train)

# Predecir: -1 indica anomalía, 1 indica normal
predictions = model.predict(X_test)

print("Predictions:", predictions)
