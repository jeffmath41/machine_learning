"""
CORTEZA — Control estadístico de procesos (SPC).

Carta de individuos y rangos móviles (I-MR), la herramienta de Shewhart
adecuada cuando se tiene UN dato por día. Separa la variación normal del
proceso ("ruido común") de las señales que merecen una pregunta
("causa especial").

Reglas de señal implementadas (Western Electric, las más usadas):
  R1  un punto fuera de los límites de control (±3 sigma)
  R2  8 puntos seguidos del mismo lado de la línea central (cambio de nivel)
  R3  6 puntos seguidos subiendo o bajando (tendencia)
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

D2 = 1.128  # constante para rangos móviles de 2 puntos


@dataclass
class CartaIMR:
    nombre: str
    serie: pd.Series
    centro: float
    sigma: float
    lcs: float
    lci: float
    senales: pd.DataFrame

    @property
    def resumen(self) -> dict:
        return {
            "indicador": self.nombre,
            "promedio": round(self.centro, 2),
            "LCI": round(max(self.lci, 0), 2),
            "LCS": round(self.lcs, 2),
            "n_dias": int(self.serie.notna().sum()),
            "n_senales": int(len(self.senales)),
        }


def carta_imr(serie: pd.Series, nombre: str, base: int | None = None) -> CartaIMR:
    """
    serie: valores indexados por fecha (sin días no operativos).
    base: cuántos puntos iniciales usar para calcular los límites
          (fase I). Si es None usa todos.
    """
    s = serie.dropna()
    ref = s.iloc[:base] if base else s
    rm = ref.diff().abs().dropna()
    centro = float(ref.mean())
    sigma = float(rm.mean() / D2) if len(rm) else float("nan")
    lcs, lci = centro + 3 * sigma, centro - 3 * sigma

    senales = []
    for fecha, v in s.items():
        if v > lcs or v < lci:
            senales.append((fecha, v, "R1 fuera de límites"))
    lado = np.sign(s - centro).to_numpy()
    for i in range(7, len(s)):
        ventana = lado[i - 7:i + 1]
        if abs(ventana.sum()) == 8:
            senales.append((s.index[i], s.iloc[i], "R2 8 puntos de un lado"))
    dif = np.sign(s.diff()).to_numpy()
    for i in range(6, len(s)):
        ventana = dif[i - 5:i + 1]
        if abs(np.nansum(ventana)) == 6:
            senales.append((s.index[i], s.iloc[i], "R3 tendencia de 6"))

    df = pd.DataFrame(senales, columns=["fecha", "valor", "regla"])
    if len(df):
        # Una fila por fecha, reglas concatenadas.
        df = (df.groupby("fecha", as_index=False)
                .agg(valor=("valor", "first"), regla=("regla", " + ".join)))
    return CartaIMR(nombre, s, centro, sigma, lcs, lci, df)


def capacidad(serie: pd.Series, lie: float | None = None, lse: float | None = None) -> dict:
    """Cpk frente a una meta mínima (LIE) y/o máxima (LSE) de negocio."""
    s = serie.dropna()
    mu, sd = s.mean(), s.std(ddof=1)
    partes = []
    if lie is not None:
        partes.append((mu - lie) / (3 * sd))
    if lse is not None:
        partes.append((lse - mu) / (3 * sd))
    cpk = min(partes) if partes else float("nan")
    pct = float((s >= lie).mean()) if lie is not None else float("nan")
    return {"media": mu, "desv": sd, "cpk": cpk, "pct_dias_cumple": pct}
