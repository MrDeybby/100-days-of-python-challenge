# Importar las bibliotecas necesarias
from sklearn.manifold import TSNE
import numpy as np

# Datos de ejemplo: puntos en espacio de alta dimensión
X = np.array([[1, 2, 3], [2, 3, 4], [3, 4, 5], [5, 6, 7],
              [5, 7, 8], [8, 9, 10]])

# Inicializar y ajustar el modelo
# Reducción a 2 dimensiones
try:
    tsne = TSNE(n_components=2, perplexity=2, random_state=42)
except ValueError:
    tsne = TSNE(n_components=2, perplexity=1, random_state=42)

X_reduced = tsne.fit_transform(X)

print("Reduced Data:\n", X_reduced)
