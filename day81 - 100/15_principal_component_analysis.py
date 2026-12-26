# Importar las bibliotecas necesarias
from sklearn.decomposition import PCA
import numpy as np

# Datos de ejemplo: puntos en espacio 3D
X = np.array([[1, 2, 3], [2, 3, 4], [3, 4, 5],
              [5, 6, 7], [5, 7, 8], [8, 9, 10]])

# Inicializar y ajustar el modelo
pca = PCA(n_components=2)
X_reduced = pca.fit_transform(X)

print("Reduced Data:\n", X_reduced)
print("Explained Variance Ratio:", pca.explained_variance_ratio_)

# Transformar un nuevo punto
nuevo_punto = np.array([[6, 7, 9]])
punto_reducido = pca.transform(nuevo_punto)
print("Nuevo punto reducido:", punto_reducido)
