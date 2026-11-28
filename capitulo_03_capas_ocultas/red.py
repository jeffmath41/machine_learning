"""
Red neuronal mínima, escrita desde cero con NumPy.

Acompaña el Capítulo 3 de "El Cerebro de la Empresa" (Capas ocultas).
No usa librerías de deep learning a propósito: la idea es que un gerente
curioso pueda leer cada línea y ver que no hay magia, solo sumas,
multiplicaciones y correcciones repetidas.

Dos piezas:
  - Perceptron: una sola neurona (la del Capítulo 2).
  - RedConCapaOculta: entradas -> capa oculta -> salida.
"""
import numpy as np


def sigmoide(z):
    """Convierte cualquier número en un valor entre 0 y 1 ("qué tan encendida está la neurona")."""
    return 1.0 / (1.0 + np.exp(-z))


class Perceptron:
    """Una sola neurona: suma ponderada de entradas + umbral. Solo traza UNA línea recta."""

    def __init__(self, n_entradas, semilla=0):
        rng = np.random.default_rng(semilla)
        self.w = rng.normal(0, 0.5, size=n_entradas)
        self.b = 0.0

    def predecir_prob(self, X):
        return sigmoide(X @ self.w + self.b)

    def entrenar(self, X, y, epocas=5000, tasa=0.5):
        for _ in range(epocas):
            p = self.predecir_prob(X)
            error = p - y                      # cuánto se equivocó en cada caso
            self.w -= tasa * X.T @ error / len(y)
            self.b -= tasa * error.mean()
        return self


class RedConCapaOculta:
    """
    Entradas -> capa oculta (n_ocultas neuronas) -> 1 neurona de salida.

    La capa oculta no la ve nadie: ni el que da los datos ni el que lee
    el resultado. Ahí la red inventa sus propios "conceptos intermedios".
    """

    def __init__(self, n_entradas, n_ocultas, semilla=0):
        rng = np.random.default_rng(semilla)
        self.W1 = rng.normal(0, 1.0, size=(n_entradas, n_ocultas))
        self.b1 = np.zeros(n_ocultas)
        self.W2 = rng.normal(0, 1.0, size=n_ocultas)
        self.b2 = 0.0
        self.historial_perdida = []

    def capa_oculta(self, X):
        """Lo que 'piensa' la empresa por dentro: activación de cada neurona oculta."""
        return sigmoide(X @ self.W1 + self.b1)

    def predecir_prob(self, X):
        H = self.capa_oculta(X)
        return sigmoide(H @ self.W2 + self.b2)

    def entrenar(self, X, y, epocas=10000, tasa=1.0):
        n = len(y)
        for _ in range(epocas):
            # 1) Hacia adelante: la información fluye de la entrada a la salida.
            H = self.capa_oculta(X)
            p = sigmoide(H @ self.W2 + self.b2)

            # Pérdida (entropía cruzada): qué tan sorprendida quedó la red con la realidad.
            eps = 1e-9
            perdida = -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps))
            self.historial_perdida.append(perdida)

            # 2) Hacia atrás: el error se reparte entre quienes contribuyeron a él.
            #    (Esto es backpropagation; lo veremos a fondo en el Capítulo 6.)
            d_salida = (p - y) / n
            grad_W2 = H.T @ d_salida
            grad_b2 = d_salida.sum()
            d_oculta = np.outer(d_salida, self.W2) * H * (1 - H)
            grad_W1 = X.T @ d_oculta
            grad_b1 = d_oculta.sum(axis=0)

            # 3) Ajuste de pesos: cada conexión cambia un poco según su culpa.
            self.W2 -= tasa * grad_W2
            self.b2 -= tasa * grad_b2
            self.W1 -= tasa * grad_W1
            self.b1 -= tasa * grad_b1
        return self


def exactitud(modelo, X, y):
    return float(((modelo.predecir_prob(X) > 0.5) == y).mean())
