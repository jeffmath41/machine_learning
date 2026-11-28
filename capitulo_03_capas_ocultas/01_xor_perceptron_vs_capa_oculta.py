"""
Experimento 1 — El problema del "o lo uno o lo otro, pero no los dos" (XOR).

Escena de negocio (Capítulo 3):
  Un cliente renueva el contrato si recibe UNA de dos cosas:
  descuento o visita técnica. Si recibe las dos, siente que lo están
  "comprando" y desconfía; si no recibe ninguna, se va.

  descuento | visita | ¿renueva?
      0     |   0    |    0
      0     |   1    |    1
      1     |   0    |    1
      1     |   1    |    0

Un perceptrón (una sola neurona, Capítulo 2) no puede aprender esta regla:
traza una sola línea recta y estos cuatro casos no se separan con una línea.
Minsky y Papert formalizaron esta limitación en "Perceptrons" (1969).
Con UNA capa oculta de 2 neuronas, el problema se resuelve.

Ejecutar:  python 01_xor_perceptron_vs_capa_oculta.py
"""
import numpy as np
from red import Perceptron, RedConCapaOculta, exactitud

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
y = np.array([0, 1, 1, 0], dtype=float)
etiquetas = ["sin nada", "solo visita", "solo descuento", "las dos cosas"]


def mostrar(nombre, modelo):
    print(f"\n{nombre}")
    print("-" * len(nombre))
    for caso, xi, yi, p in zip(etiquetas, X, y, modelo.predecir_prob(X)):
        print(f"  {caso:15s} real={int(yi)}  probabilidad de renovar={p:.2f}")
    print(f"  Exactitud: {exactitud(modelo, X, y):.0%}")


if __name__ == "__main__":
    perceptron = Perceptron(2).entrenar(X, y)
    mostrar("Perceptrón (una neurona)", perceptron)

    red = RedConCapaOculta(n_entradas=2, n_ocultas=2, semilla=3).entrenar(X, y, epocas=20000, tasa=2.0)
    mostrar("Red con capa oculta (2 neuronas ocultas)", red)

    print("\n¿Qué 'pensó' cada neurona oculta?")
    H = red.capa_oculta(X)
    for caso, h in zip(etiquetas, H):
        print(f"  {caso:15s} oculta_1={h[0]:.2f}  oculta_2={h[1]:.2f}")
    print(
        "\nLectura (con esta semilla): una neurona oculta se enciende con 'recibió las dos cosas'\n"
        "y la otra con 'no recibió nada'. Son dos alarmas. La salida dice: 'renueva si\n"
        "ninguna alarma se enciende'. Con otra semilla la red puede inventar otros conceptos\n"
        "(por ejemplo 'al menos una' y 'las dos'), pero siempre construye algo intermedio.\n"
        "Nadie le dio esos conceptos: los inventó en la capa que nadie ve."
    )
