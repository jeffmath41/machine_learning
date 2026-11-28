"""
ECONOMÍA UNITARIA — cuánto cuesta y cuánto deja cada kg recuperado.

Une producción (kg recuperados), flujo de caja (ventas y egresos por categoría)
y entradas del comprador (precio por kg según la mezcla) para responder:

  1. ¿Cuánto cuesta recuperar un kg? (variable: tierra + fletes; fijo: lo demás)
  2. ¿Cuánto entra al banco por kg recuperado?
  3. ¿Cuántos kg al día hacen falta para no perder plata (punto de equilibrio)?
  4. ¿Qué pasa con y sin el aluminio, y con la meta de 5 t/día?

Advertencia: los egresos bancarios incluyen partidas sin clasificar que pueden
ser inversiones, préstamos o gastos de otras empresas del grupo. El costo fijo
puede estar sobreestimado hasta que el flujo de caja tenga categoría por movimiento.
"""
from __future__ import annotations

import pandas as pd

VARIABLES = ("Tierra (materia prima)", "Volquetas y fletes")


def tabla_mensual(men: pd.DataFrame, fin: pd.DataFrame, cat: pd.DataFrame) -> pd.DataFrame:
    t = pd.DataFrame({"kg_recuperado": men["recuperado_kg"], "dias_operativos": men["dias_operativos"]})
    t = t.join(fin[["ventas", "egresos"]], how="inner")
    var = cat[[c for c in VARIABLES if c in cat]].sum(axis=1).reindex(t.index).fillna(0)
    t["costo_variable"] = var
    t["costo_fijo"] = t["egresos"] - var
    t["venta_por_kg"] = t["ventas"] / t["kg_recuperado"]
    t["costo_var_por_kg"] = t["costo_variable"] / t["kg_recuperado"]
    t["egreso_por_kg"] = t["egresos"] / t["kg_recuperado"]
    t["margen_por_kg"] = t["venta_por_kg"] - t["egreso_por_kg"]
    return t


def punto_equilibrio(t: pd.DataFrame, meses_ref: list[str], factor_precio: float = 1.0,
                     dias_mes: float = 21.0) -> dict:
    r = t.loc[[m for m in meses_ref if m in t.index]]
    kg = r["kg_recuperado"].sum()
    venta_kg = r["ventas"].sum() / kg * factor_precio
    var_kg = r["costo_variable"].sum() / kg
    fijo_mes = r["costo_fijo"].sum() / len(r)
    contrib = venta_kg - var_kg
    eq_mes = fijo_mes / contrib if contrib > 0 else float("inf")
    real_dia = kg / len(r) / dias_mes
    return {
        "meses": list(r.index), "venta_por_kg": venta_kg, "costo_var_por_kg": var_kg,
        "contribucion_por_kg": contrib, "costo_fijo_mes": fijo_mes,
        "equilibrio_kg_mes": eq_mes, "equilibrio_kg_dia": eq_mes / dias_mes,
        "real_kg_dia": real_dia,
        "resultado_mes_a_5t_dia": 5000 * dias_mes * contrib - fijo_mes,
        "resultado_mes_real": (kg / len(r)) * contrib - fijo_mes,
    }


def escenarios(t: pd.DataFrame, meses_ref: list[str], factor_sin_aluminio: float) -> dict:
    return {
        "Con la mezcla de may–ago (con aluminio)": punto_equilibrio(t, meses_ref),
        "Con el precio de oct–nov (sin aluminio)": punto_equilibrio(t, meses_ref, factor_sin_aluminio),
    }
