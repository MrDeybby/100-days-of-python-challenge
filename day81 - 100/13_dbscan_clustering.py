# Importar las bibliotecas necesarias
from sklearn.cluster import DBSCAN
import numpy as np

# Datos de ejemplo: puntos en espacio 2D
X = np.array([[1, 2], [2, 2], [2, 3], [8, 7], [8, 8], [25, 80]])

# Inicializar y entrenar el modelo
DBS = DBSCAN(eps=3, min_samples=2)
DBS.fit(X)

# Obtener las etiquetas (-1 indica ruido)
labels = DBS.labels_

print("Etiquetas:", labels)

# Mostrar los puntos nuevos y sus etiquetas previstas
puntos_nuevos = np.array([[2, 2], [8, 8], [20, 75]])
clusters = DBS.fit_predict(puntos_nuevos)
print("Clusters nuevos:", clusters)
