"""
Experimento 2 — La "zona óptima" de un proceso biológico.

Escena de negocio (Capítulo 3):
  En una planta de larva de mosca soldado negra (BSF), un lote sale "bueno"
  cuando la temperatura Y la humedad del sustrato están dentro de una
  ventana, ni muy bajas ni muy altas. Es una isla en el mapa, no un lado
  de una línea.

  IMPORTANTE: los datos de este script son SIMULADOS con fines didácticos.
  La ventana (26–34 °C, 55–78 % de humedad) es ilustrativa, no un parámetro
  de operación de ninguna planta real. Reemplácela con sus propios registros.

Compara:
  - Perceptrón: solo puede decir "más calor es mejor" o "menos calor es mejor".
  - Red con capa oculta: aprende la isla, combinando varias "fronteras"
    simples (cada neurona oculta traza una).

Genera la figura zona_optima.png.

Ejecutar:  python 02_zona_optima_proceso.py
"""
import numpy as np
from red import Perceptron, RedConCapaOculta, exactitud

rng = np.random.default_rng(42)

# --- Datos simulados: 400 lotes ------------------------------------------
N = 400
temp = rng.uniform(20, 40, N)        # °C
hum = rng.uniform(40, 90, N)         # % humedad
en_ventana = (temp > 26) & (temp < 34) & (hum > 55) & (hum < 78)
# Ruido: el mundo real no es perfecto; 5 % de lotes "contradicen" la regla.
ruido = rng.random(N) < 0.05
y = np.where(ruido, ~en_ventana, en_ventana).astype(float)

# Estandarizar (poner las variables en la misma escala) ayuda a aprender.
X_crudo = np.column_stack([temp, hum])
media, desv = X_crudo.mean(axis=0), X_crudo.std(axis=0)
X = (X_crudo - media) / desv

# Separar: con unos lotes aprende, con otros se examina (lo que no vio).
idx = rng.permutation(N)
ent, prueba = idx[:300], idx[300:]

if __name__ == "__main__":
    perceptron = Perceptron(2).entrenar(X[ent], y[ent])
    red = RedConCapaOculta(2, n_ocultas=6, semilla=1).entrenar(X[ent], y[ent], epocas=15000, tasa=1.5)

    base = 1 - y[prueba].mean()
    print(f"Lotes buenos en la muestra: {y.mean():.0%}")
    print(f"Si siempre dijera 'malo', acertaría:   {base:.0%}  (la vara mínima)")
    for nombre, m in [("Perceptrón", perceptron), ("Red con 6 neuronas ocultas", red)]:
        pred = m.predecir_prob(X[prueba]) > 0.5
        buenos = y[prueba] == 1
        detectados = (pred & buenos).sum() / buenos.sum()
        print(f"{nombre:27s} exactitud en lotes nuevos: {exactitud(m, X[prueba], y[prueba]):.0%}"
              f"   | lotes buenos que reconoce: {detectados:.0%}")
    print("\nOjo: la exactitud sola engaña cuando los lotes buenos son pocos.\n"
          "La pregunta de negocio es: ¿reconoce las condiciones que producen un lote bueno?")
    print("\nLección: si el éxito vive en una 'zona' y no en un 'más es mejor',\n"
          "una sola neurona no lo ve. Hacen falta capas intermedias.")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        tt, hh = np.meshgrid(np.linspace(20, 40, 200), np.linspace(40, 90, 200))
        malla = (np.column_stack([tt.ravel(), hh.ravel()]) - media) / desv

        fig, ejes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
        for ax, modelo, titulo in [(ejes[0], perceptron, "Perceptrón: una sola línea"),
                                   (ejes[1], red, "Red con capa oculta: encuentra la zona")]:
            zz = modelo.predecir_prob(malla).reshape(tt.shape)
            ax.contourf(tt, hh, zz, levels=[0, 0.5, 1], colors=["#eeeeee", "#b7e4c7"])
            ax.scatter(temp[y == 1], hum[y == 1], s=10, c="#2d6a4f", label="lote bueno")
            ax.scatter(temp[y == 0], hum[y == 0], s=10, c="#adb5bd", label="lote malo")
            ax.add_patch(plt.Rectangle((26, 55), 8, 23, fill=False, ls="--", ec="#1b4332"))
            ax.set_title(titulo)
            ax.set_xlabel("Temperatura (°C)")
        ejes[0].set_ylabel("Humedad del sustrato (%)")
        ejes[1].legend(loc="upper right", fontsize=8)
        fig.suptitle("Datos simulados — la línea punteada es la ventana real que la red no conocía")
        fig.tight_layout()
        fig.savefig("zona_optima.png", dpi=150)
        print("\nFigura guardada: zona_optima.png")
    except ImportError:
        print("\n(Instale matplotlib para generar la figura.)")
