"""
PLAN VS REAL — compara la estructura de costos presupuestada con lo que muestra
el banco y la planta.

El presupuesto se lee de un JSON privado (datos/privado/presupuesto_ordinario.json)
con: kg_mes, precio_kg, base_kg ("clasificado" o "recuperado"), costos_mes por
categoría (mismas categorías que cerebro/finanzas.py) y la lista de variables.
"""
from __future__ import annotations

import json

import pandas as pd


def leer(ruta: str) -> dict:
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def comparar(plan: dict, men: pd.DataFrame, fin: pd.DataFrame, cat: pd.DataFrame, meses: list[str]) -> dict:
    meses = [m for m in meses if m in cat.index and m in men.index and m in fin.index]
    n = len(meses)
    real_cat = cat.loc[meses].sum() / n
    filas = []
    categorias = list(dict.fromkeys(list(plan["costos_mes"]) + list(real_cat.index)))
    for c in categorias:
        p = plan["costos_mes"].get(c, 0.0)
        r = float(real_cat.get(c, 0.0))
        if c == "Imprevistos":
            r = float(real_cat.get("Otros (sin clasificar)", 0.0))
            c = "Imprevistos / otros sin clasificar"
        elif c == "Otros (sin clasificar)":
            continue
        filas.append({"categoria": c, "plan_mes": p, "real_mes": r, "diferencia": r - p})
    tabla = pd.DataFrame(filas).set_index("categoria")
    tabla.loc["TOTAL"] = tabla.sum()

    col_kg = "clasificado_kg" if plan.get("base_kg") == "clasificado" else "recuperado_kg"
    kg_real = float(men.loc[meses, col_kg].sum() / n)
    ventas_real = float(fin.loc[meses, "ventas"].sum() / n)
    var_plan = sum(plan["costos_mes"][v] for v in plan["variables"]) / plan["kg_mes"] + sum(plan.get("variable_por_kg_extra", {}).values())
    fijo_plan = sum(plan["costos_mes"].values()) - var_plan * plan["kg_mes"]
    eq_plan = fijo_plan / (plan["precio_kg"] - var_plan)
    resumen = {
        "meses": meses, "base_kg": col_kg.replace("_kg", ""),
        "kg_plan": plan["kg_mes"], "kg_real": kg_real,
        "precio_plan": plan["precio_kg"], "precio_real": ventas_real / kg_real if kg_real else float("nan"),
        "ingreso_plan": plan["kg_mes"] * plan["precio_kg"], "ingreso_real": ventas_real,
        "costo_plan": float(tabla.loc["TOTAL", "plan_mes"]), "costo_real": float(tabla.loc["TOTAL", "real_mes"]),
        "fijo_plan": fijo_plan, "equilibrio_plan_kg_dia": eq_plan / plan.get("dias_mes", 21),
    }
    resumen["margen_plan"] = 1 - resumen["costo_plan"] / resumen["ingreso_plan"]
    resumen["margen_real"] = 1 - resumen["costo_real"] / resumen["ingreso_real"]
    return {"tabla": tabla, "resumen": resumen, "errores": plan.get("errores_detectados", [])}
