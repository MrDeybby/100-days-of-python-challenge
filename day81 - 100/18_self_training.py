# Import necessary libraries
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import numpy as np

# Datos iniciales etiquetados: características 1 y 2, con 0 y 1 como clases
X_labeled = np.array([[1, 2], [2, 3], [3, 3], [6, 7], [7, 8], [8, 8]])
y_labeled = np.array([0, 0, 0, 1, 1, 1])

# Datos sin etiquetar
X_unlabeled = np.array([[1.5, 2.5], [2.5, 3.5], [5.5, 6.5],
                        [6.5, 7.5], [7.5, 7.5], [9.0, 9.0]])

# Inicializar y entrenar el modelo con datos etiquetados
model = RandomForestClassifier(random_state=42)
model.fit(X_labeled, y_labeled)

# Realizar self-training: repetir 5 veces
for _ in range(5):
    if len(X_unlabeled) == 0:
        break

    # Predecir probabilidades sobre los datos sin etiquetar
    probs = model.predict_proba(X_unlabeled)

    # Seleccionar predicciones con confianza mayor a 90%
    high_confidence_idx = np.where(np.max(probs, axis=1) > 0.90)[0]

    if len(high_confidence_idx) == 0:
        break

    # Agregar datos de alta confianza al conjunto etiquetado
    X_labeled = np.vstack((X_labeled, X_unlabeled[high_confidence_idx]))
    y_labeled = np.hstack((
        y_labeled,
        model.predict(X_unlabeled[high_confidence_idx]),
    ))

    # Eliminar los datos ya usados
    X_unlabeled = np.delete(X_unlabeled, high_confidence_idx, axis=0)

    # Reentrenar el modelo
    model.fit(X_labeled, y_labeled)

# Evaluación final sobre el conjunto ampliado
X_train, X_test, y_train, y_test = train_test_split(
    X_labeled,
    y_labeled,
    test_size=0.3,
    random_state=42,
)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("Accuracy:", accuracy)
