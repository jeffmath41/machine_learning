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


def mensual(diario: pd.DataFrame, mp: pd.DataFrame | None = None,
            asistencia: pd.DataFrame | None = None) -> pd.DataFrame:
    d = diario.copy()
    if "valor_sin_kg" not in d:
        d["valor_sin_kg"] = None
    con_precio = (d["despacho_kg"] > 0) & (d["valor_despacho"] > 0)
    d["kg_con_valor"] = d["despacho_kg"].where(con_precio)
    d["mes"] = d["fecha"].dt.to_period("M").astype(str)
    g = d.groupby("mes").agg(
        dias_operativos=("opera", "sum"),
        recuperado_kg=("recuperado_kg", "sum"),
        limpio_kg=("limpio_kg", "sum"),
        clasificado_kg=("clasificado_kg", "sum"),
        chatarra_kg=("chatarra_kg", "sum"),
        despacho_kg=("despacho_kg", "sum"),
        valor_despacho=("valor_despacho", "sum"),
        valor_sin_kg=("valor_sin_kg", "sum"),
        kg_con_valor=("kg_con_valor", "sum"),
    )
    g["kg_recuperado_por_dia"] = g["recuperado_kg"] / g["dias_operativos"].where(g["dias_operativos"] > 0)
    # Precio solo con despachos que tienen kilos Y valor.
    g["precio_promedio_kg"] = (g["valor_despacho"] / g["kg_con_valor"]).where(g["kg_con_valor"] > 0)
    if mp is not None and len(mp):
        t = mp.groupby(mp["fecha"].dt.to_period("M").astype(str))["kg"].sum() / 1000
        g["tierra_t"] = t.reindex(g.index)
        completos = meses_tierra_completos(mp)
        g["kg_recuperado_por_t"] = (g["recuperado_kg"] / g["tierra_t"]).where(g.index.isin(completos))
    if asistencia is not None and len(asistencia):
        a = asistencia.merge(d[d["opera"]][["fecha", "recuperado_kg"]], on="fecha")
        a["mes"] = a["fecha"].dt.to_period("M").astype(str)
        p = a.groupby("mes").agg(personas_prom=("personas", "mean"),
                                 rec=("recuperado_kg", "sum"), pd_=("personas", "sum"))
        g["personas_prom"] = p["personas_prom"].reindex(g.index)
        g["kg_por_persona_dia"] = (p["rec"] / p["pd_"]).reindex(g.index)
    g["clasificado_sobre_recuperado"] = g["clasificado_kg"] / g["recuperado_kg"]
    return g


def precio_por_despacho(diario: pd.DataFrame) -> pd.Series:
    d = diario[(diario["despacho_kg"] > 0) & (diario["valor_despacho"] > 0)].set_index("fecha")
    return (d["valor_despacho"] / d["despacho_kg"]).rename("precio_kg")


def inventario_en_proceso(diario: pd.DataFrame) -> pd.Series:
    """Recuperado acumulado menos clasificado acumulado: lo que está 'en el medio'."""
    d = diario.set_index("fecha")
    return (d["recuperado_kg"].fillna(0).cumsum() - d["clasificado_kg"].fillna(0).cumsum()).rename("wip_kg")


def meses_tierra_completos(mp: pd.DataFrame) -> list[str]:
    """Meses en que el registro de viajes cubre todo el mes (primer viaje antes del día 6)."""
    m = mp.assign(mes=mp["fecha"].dt.to_period("M").astype(str))
    rango = m.groupby("mes")["fecha"].agg(["min", "max"])
    return [i for i, r in rango.iterrows() if r["min"].day <= 5 and (r["max"].day >= 25 or i == rango.index[-1])]


def rendimiento_tierra(diario: pd.DataFrame, mp: pd.DataFrame) -> dict | None:
    """kg recuperados por tonelada de tierra que entró, solo en meses con registro completo."""
    if mp is None or mp.empty:
        return None
    meses = meses_tierra_completos(mp)
    if not meses:
        meses = sorted(mp["fecha"].dt.to_period("M").astype(str).unique())
    mp = mp[mp["fecha"].dt.to_period("M").astype(str).isin(meses)]
    ini, fin = mp["fecha"].min(), mp["fecha"].max()
    d = diario[diario["fecha"].dt.to_period("M").astype(str).isin(meses) & (diario["fecha"] <= fin)]
    kg_tierra = mp["kg"].sum()
    kg_rec = d["recuperado_kg"].sum()
    return {
        "desde": ini.date().isoformat(), "hasta": fin.date().isoformat(),
        "viajes": float(mp["viajes"].sum()), "toneladas_tierra": kg_tierra / 1000,
        "kg_recuperado": kg_rec,
        "kg_recuperado_por_tonelada": kg_rec / (kg_tierra / 1000) if kg_tierra else float("nan"),
        "densidad_media": float(mp["densidad_kg_m3"].mean()),
    }
