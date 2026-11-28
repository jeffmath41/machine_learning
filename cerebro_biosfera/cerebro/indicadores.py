"""
MEMORIA — indicadores derivados de los datos diarios.

Convierte los kg crudos de cada etapa en preguntas de gerencia:
  - ¿Cuánto produjo la planta cada día que trabajó?
  - ¿Qué fracción de lo recuperado termina clasificado? (rendimiento de mesa)
  - ¿Cuánto vale, en promedio, un kg despachado?
  - ¿Cuánto se acumula en proceso (recuperado que aún no se clasifica)?
"""
from __future__ import annotations

import pandas as pd


def diarios_operativos(diario: pd.DataFrame) -> pd.DataFrame:
    d = diario[diario["opera"]].copy().set_index("fecha")
    d["dia_semana"] = d.index.dayofweek
    return d


def mensual(diario: pd.DataFrame) -> pd.DataFrame:
    d = diario.copy()
    d["mes"] = d["fecha"].dt.to_period("M").astype(str)
    g = d.groupby("mes").agg(
        dias_operativos=("opera", "sum"),
        recuperado_kg=("recuperado_kg", "sum"),
        limpio_kg=("limpio_kg", "sum"),
        clasificado_kg=("clasificado_kg", "sum"),
        chatarra_kg=("chatarra_kg", "sum"),
        despacho_kg=("despacho_kg", "sum"),
        valor_despacho=("valor_despacho", "sum"),
    )
    g["kg_recuperado_por_dia"] = g["recuperado_kg"] / g["dias_operativos"].where(g["dias_operativos"] > 0)
    g["precio_promedio_kg"] = (g["valor_despacho"] / g["despacho_kg"]).where(g["valor_despacho"] > 0)
    g["clasificado_sobre_recuperado"] = g["clasificado_kg"] / g["recuperado_kg"]
    return g


def precio_por_despacho(diario: pd.DataFrame) -> pd.Series:
    d = diario[(diario["despacho_kg"] > 0) & (diario["valor_despacho"] > 0)].set_index("fecha")
    return (d["valor_despacho"] / d["despacho_kg"]).rename("precio_kg")


def inventario_en_proceso(diario: pd.DataFrame) -> pd.Series:
    """Recuperado acumulado menos clasificado acumulado: lo que está 'en el medio'."""
    d = diario.set_index("fecha")
    return (d["recuperado_kg"].fillna(0).cumsum() - d["clasificado_kg"].fillna(0).cumsum()).rename("wip_kg")


def rendimiento_tierra(diario: pd.DataFrame, mp: pd.DataFrame) -> dict | None:
    """kg recuperados por tonelada de tierra que entró, en el periodo en que hay ambos registros."""
    if mp is None or mp.empty:
        return None
    ini, fin = mp["fecha"].min(), mp["fecha"].max()
    d = diario[(diario["fecha"] >= ini) & (diario["fecha"] <= fin)]
    kg_tierra = mp["kg"].sum()
    kg_rec = d["recuperado_kg"].sum()
    return {
        "desde": ini.date().isoformat(), "hasta": fin.date().isoformat(),
        "viajes": float(mp["viajes"].sum()), "toneladas_tierra": kg_tierra / 1000,
        "kg_recuperado": kg_rec,
        "kg_recuperado_por_tonelada": kg_rec / (kg_tierra / 1000) if kg_tierra else float("nan"),
        "densidad_media": float(mp["densidad_kg_m3"].mean()),
    }
