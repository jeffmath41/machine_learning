"""
PREDICCIÓN — ¿cuánto material recuperará la planta mañana?

Compara, con honestidad, tres "cerebros" de complejidad creciente,
siempre evaluados en días que NO vieron al aprender (los últimos días):

  1. Ingenuo:   mañana será igual al promedio de los últimos 5 días operativos.
  2. Lineal:    regresión con el día de la semana y los últimos días.
  3. Red:       red con una capa oculta (la del Capítulo 3 del libro).

Si la red no le gana al ingenuo, se dice. Un modelo que no supera la regla
simple no se pone en producción: esa es la disciplina.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _sigmoide(z):
    return 1 / (1 + np.exp(-z))


def _matriz(ops: pd.DataFrame, objetivo: str, rezagos: int = 3):
    s = ops[objetivo].astype(float)
    X = pd.DataFrame(index=ops.index)
    # Variables que se conocen en la mañana: quién llegó y cuánta tierra entró los días previos.
    for extra in ("personas", "tierra_t_3d"):
        if extra in ops and ops[extra].notna().mean() > 0.6:
            X[extra] = ops[extra]
    for k in range(1, rezagos + 1):
        X[f"lag{k}"] = s.shift(k)
    X["media5"] = s.shift(1).rolling(5).mean()
    for dia in range(1, 6):  # martes..sábado; el lunes es la referencia
        X[f"dow{dia}"] = (ops.index.dayofweek == dia).astype(float)
    df = pd.concat([X, s.rename("y")], axis=1).dropna()
    return df.drop(columns="y"), df["y"]


def agregar_contexto(ops: pd.DataFrame, asistencia: pd.DataFrame | None, mp: pd.DataFrame | None,
                     desde=None) -> pd.DataFrame:
    """Une al día operativo las personas presentes y la tierra ingresada en los 3 días anteriores."""
    ops = ops.copy()
    if asistencia is not None and len(asistencia):
        ops["personas"] = asistencia.set_index("fecha")["personas"].reindex(ops.index)
    if mp is not None and len(mp):
        t = mp.groupby("fecha")["kg"].sum() / 1000
        t = t.reindex(pd.date_range(t.index.min(), ops.index.max()), fill_value=0)
        ops["tierra_t_3d"] = t.shift(1).rolling(3, min_periods=1).sum().reindex(ops.index)
    if desde is not None:
        ops = ops[ops.index >= desde]
    return ops


def _mae(a, b):
    return float(np.mean(np.abs(np.asarray(a) - np.asarray(b))))


def _red(Xtr, ytr, Xte, ocultas=4, epocas=4000, tasa=0.05, l2=1e-3, semilla=0):
    rng = np.random.default_rng(semilla)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    ym, ys = ytr.mean(), ytr.std() + 1e-9
    A, B = (Xtr - mu) / sd, (ytr - ym) / ys
    W1 = rng.normal(0, 0.3, (A.shape[1], ocultas)); b1 = np.zeros(ocultas)
    W2 = rng.normal(0, 0.3, ocultas); b2 = 0.0
    n = len(B)
    for _ in range(epocas):
        H = _sigmoide(A @ W1 + b1)
        p = H @ W2 + b2
        d = (p - B) / n
        gW2 = H.T @ d + l2 * W2; gb2 = d.sum()
        dH = np.outer(d, W2) * H * (1 - H)
        gW1 = A.T @ dH + l2 * W1; gb1 = dH.sum(0)
        W1 -= tasa * gW1 * 10; b1 -= tasa * gb1 * 10; W2 -= tasa * gW2 * 10; b2 -= tasa * gb2 * 10
    H = _sigmoide(((Xte - mu) / sd) @ W1 + b1)
    return (H @ W2 + b2) * ys + ym


def evaluar(ops: pd.DataFrame, objetivo: str = "recuperado_kg", dias_prueba: int = 30) -> dict:
    X, y = _matriz(ops, objetivo)
    if len(y) < dias_prueba + 30:
        dias_prueba = max(10, len(y) // 4)
    Xtr, Xte = X.iloc[:-dias_prueba].to_numpy(), X.iloc[-dias_prueba:].to_numpy()
    ytr, yte = y.iloc[:-dias_prueba].to_numpy(), y.iloc[-dias_prueba:].to_numpy()

    ingenuo = X.iloc[-dias_prueba:]["media5"].to_numpy()

    A = np.column_stack([np.ones(len(Xtr)), Xtr])
    coef, *_ = np.linalg.lstsq(A, ytr, rcond=None)
    lineal = np.column_stack([np.ones(len(Xte)), Xte]) @ coef

    red = np.mean([_red(Xtr, ytr, Xte, semilla=s) for s in range(5)], axis=0)

    res = {
        "objetivo": objetivo,
        "variables": [c for c in X.columns if not c.startswith(("lag", "dow", "media"))],
        "dias_entrenamiento": int(len(ytr)),
        "dias_prueba": int(len(yte)),
        "error_medio_kg": {
            "Ingenuo (promedio 5 días)": _mae(yte, ingenuo),
            "Lineal (día de semana + rezagos)": _mae(yte, lineal),
            "Red con capa oculta": _mae(yte, red),
        },
        "promedio_real_prueba": float(yte.mean()),
        "serie_prueba": pd.DataFrame(
            {"real": yte, "ingenuo": ingenuo, "lineal": lineal, "red": red},
            index=y.index[-dias_prueba:]),
    }
    # kg de más (o de menos) frente a un lunes, con lo demás igual.
    nombres = ["intercepto"] + list(X.columns)
    c = dict(zip(nombres, coef))
    res["efecto_dia_semana_kg"] = {d: round(c.get(f"dow{i}", 0)) for i, d in
                                   zip(range(1, 6), ["mar", "mié", "jue", "vie", "sáb"])}
    res["coeficientes"] = {k: float(v) for k, v in c.items() if k in ("personas", "tierra_t_3d")}
    return res
