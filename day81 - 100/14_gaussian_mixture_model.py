# Import necessary libraries
from sklearn.mixture import GaussianMixture
import numpy as np

# Sample data: points in 2D space
X = np.array([[1, 2], [2, 2], [2, 3], [8, 7], [8, 8], [25, 80]])

# Initialize and fit the model
gmm = GaussianMixture(n_components=2, random_state=42)
gmm.fit(X)

# Get the cluster labels and probabilities
labels = gmm.predict(X)
probs = gmm.predict_proba(X)

print("Cluster Labels:", labels)
print("Cluster Probabilities:\n", probs)

# Predict the probability for a new point
nuevo_punto = np.array([[8, 8]])
nuevo_cluster = gmm.predict(nuevo_punto)
nueva_probabilidad = gmm.predict_proba(nuevo_punto)
print("Nuevo cluster:", nuevo_cluster[0])
print("Probabilidad del nuevo punto:\n", nueva_probabilidad)
