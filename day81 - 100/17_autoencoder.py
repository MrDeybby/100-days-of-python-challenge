# Importar las bibliotecas necesarias
import numpy as np
import tensorflow as tf

from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense

# Datos de ejemplo: matriz de valores numéricos
X = np.array([
    [1, 2, 3, 4],
    [2, 3, 4, 5],
    [3, 4, 5, 6],
    [5, 6, 7, 8],
    [5, 7, 8, 9],
], dtype="float32")

# Normalizar los datos
X = X / X.max()

input_dim = X.shape[1]
encoding_dim = 2

# Codificador
input_layer = Input(shape=(input_dim,))
encoded = Dense(encoding_dim, activation="relu")(input_layer)

# Decodificador
decoded = Dense(input_dim, activation="sigmoid")(encoded)

# Modelo de autoencoder
autoencoder = Model(input_layer, decoded)

# Compilar el modelo
autoencoder.compile(optimizer="adam", loss="mse")

# Entrenar el modelo
autoencoder.fit(X, X, epochs=100, batch_size=2, verbose=0)

# Obtener la representación comprimida
encoder = Model(input_layer, encoded)
X_compressed = encoder.predict(X, verbose=0)

print("Representación comprimida:\n", X_compressed)
