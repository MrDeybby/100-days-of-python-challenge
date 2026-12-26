# Import necessary libraries
from sklearn.ensemble import IsolationForest
import numpy as np

# Datos normales agrupados alrededor de 0
X = 0.3 * np.random.randn(100, 2)
X_train = np.r_[X + 2, X - 2]

# Datos de prueba incluyendo algunos valores atípicos
X_test = np.r_[X + 2, X - 2, np.random.uniform(low=-6, high=6, size=(20, 2))]

# Inicializar y entrenar el modelo
model = IsolationForest(contamination=0.1, random_state=42)
model.fit(X_train)

# Predecir: -1 indica anomalía, 1 indica normal
predictions = model.predict(X_test)

print("Predictions:", predictions)
