"""
VENTAS POR MATERIAL — lo que el comprador recibió, pesó y pagó.

Fuente: las "Entradas de almacén" que C.I. Metales La Unión envía en PDF al
correo de gerencia con cada "SOLICITUD FACTURACIÓN". Se transcriben a
datos/privado/entradas_cimetales.csv (una fila por línea de la entrada).
Cada entrada se valida: neto × precio = subtotal y suma de subtotales =
valor total de la entrada.

Preguntas que responde:
  1. ¿Cuánto vale cada familia de material y cómo se mueve su precio?
  2. La caída del precio promedio por kg, ¿es por precio o por mezcla?
  3. ¿Los kilos que Biosfera despacha coinciden con los que el comprador factura?
"""
from __future__ import annotations

import pandas as pd

FAMILIAS = [
    ("Cobre", ("COBRE",)),
    ("Bronce", ("BRONCE",)),
    ("Radiador", ("RADIADOR",)),
    ("Aluminio", ("ALUMINIO", "ALAMBRON")),
    ("Zinc", ("CINC", "ZINC")),
    ("Plomo", ("PLOMO",)),
    ("Acero inox", ("INOX TRITURADO", "RESISTENCIA")),
    ("Acero cocina", ("COCINA",)),
    ("Hierro", ("HIERRO",)),
]


def familia(producto: str) -> str:
    p = producto.upper()
    for nombre, claves in FAMILIAS:
        if any(k in p for k in claves):
            return nombre
    return "Otros"


def leer_entradas(ruta_csv: str) -> pd.DataFrame:
    d = pd.read_csv(ruta_csv, parse_dates=["fecha_entrada"])
    d["familia"] = d["producto"].map(familia)
    d["mes"] = d["fecha_entrada"].dt.to_period("M").astype(str)
    return d


def validar(d: pd.DataFrame) -> dict:
    lineas_malas = int(((d["neto_kg"] * d["precio_kg"] - d["subtotal"]).abs() > 2).sum())
    t = d.groupby(["entrada", "valor_total_entrada"])["subtotal"].sum().reset_index()
    entradas_malas = int(((t["subtotal"] - t["valor_total_entrada"]).abs() > 2).sum())
    return {"entradas": int(t.shape[0]), "lineas": int(len(d)),
            "lineas_que_no_cuadran": lineas_malas, "entradas_que_no_cuadran": entradas_malas}


def mensual_por_familia(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    kg = d.pivot_table(index="mes", columns="familia", values="neto_kg", aggfunc="sum", fill_value=0)
    valor = d.pivot_table(index="mes", columns="familia", values="subtotal", aggfunc="sum", fill_value=0)
    precio = (valor / kg.where(kg > 0))
    return kg, valor, precio


def descomposicion_precio(d: pd.DataFrame, base: list[str], actual: list[str]) -> dict:
    """
    Separa el cambio del precio promedio por kg entre dos periodos en:
      - efecto precio: cambio de precio de cada familia con la mezcla del periodo base
      - efecto mezcla: lo demás (vender más de lo barato y menos de lo caro)
    """
    def resumen(meses):
        x = d[d["mes"].isin(meses)]
        g = x.groupby("familia").agg(kg=("neto_kg", "sum"), valor=("subtotal", "sum"))
        g["precio"] = g["valor"] / g["kg"]
        g["peso"] = g["kg"] / g["kg"].sum()
        return g, x["subtotal"].sum() / x["neto_kg"].sum()

    gb, pb = resumen(base)
    ga, pa = resumen(actual)
    comunes = gb.index.intersection(ga.index)
    # Precio de hoy con la mezcla de antes (solo familias vendidas en ambos periodos).
    w = gb.loc[comunes, "peso"] / gb.loc[comunes, "peso"].sum()
    p_base_comun = float((w * gb.loc[comunes, "precio"]).sum())
    p_hoy_mezcla_base = float((w * ga.loc[comunes, "precio"]).sum())
    efecto_precio = p_hoy_mezcla_base - p_base_comun
    total = pa - pb
    return {
        "meses_base": list(base), "meses_actual": list(actual),
        "precio_base": pb, "precio_actual": pa, "cambio_total": total,
        "efecto_precio": efecto_precio, "efecto_mezcla": total - efecto_precio,
        "peso_aluminio_base": float(gb["peso"].get("Aluminio", 0)),
        "peso_aluminio_actual": float(ga["peso"].get("Aluminio", 0)),
        "cambio_precio_por_familia": {f: float(ga.loc[f, "precio"] / gb.loc[f, "precio"] - 1) for f in comunes},
    }


def conciliar_con_base(d: pd.DataFrame, diario: pd.DataFrame, tolerancia_dias: int = 4) -> pd.DataFrame:
    """
    Empareja cada despacho registrado en la base de planta (kg despachados ese día)
    con las entradas del comprador de los días siguientes, y compara kilos.
    """
    ent = d.groupby(["fecha_entrada", "entrada"]).agg(kg=("neto_kg", "sum"), valor=("subtotal", "sum"),
                                                     kg_aluminio=("neto_kg", lambda s: s[d.loc[s.index, "familia"] == "Aluminio"].sum()))
    ent = ent.reset_index().groupby("fecha_entrada").agg(kg_facturado=("kg", "sum"), valor=("valor", "sum"),
                                                         kg_aluminio=("kg_aluminio", "sum"),
                                                         entradas=("entrada", ", ".join)).reset_index()
    desp = diario[diario["despacho_kg"] > 0][["fecha", "despacho_kg"]].sort_values("fecha")
    filas = []
    usadas = set()
    for _, e in ent.iterrows():
        cand = desp[(desp["fecha"] >= e["fecha_entrada"] - pd.Timedelta(days=tolerancia_dias)) &
                    (desp["fecha"] <= e["fecha_entrada"] + pd.Timedelta(days=1)) &
                    (~desp["fecha"].isin(usadas))]
        if cand.empty:
            continue
        m = cand.iloc[(cand["fecha"] - e["fecha_entrada"]).abs().argsort().iloc[0]]
        usadas.add(m["fecha"])
        filas.append({"fecha_despacho": m["fecha"], "fecha_entrada": e["fecha_entrada"], "entradas": e["entradas"],
                      "kg_despachados_planta": m["despacho_kg"], "kg_facturados_comprador": e["kg_facturado"],
                      "kg_aluminio_facturado": e["kg_aluminio"], "valor_facturado": e["valor"]})
    c = pd.DataFrame(filas)
    if len(c):
        c["diferencia_kg"] = c["kg_despachados_planta"] - c["kg_facturados_comprador"]
        c["diferencia_pct"] = c["diferencia_kg"] / c["kg_despachados_planta"]
    return c


def alerta_aluminio(d: pd.DataFrame, conc: pd.DataFrame) -> dict | None:
    """Detecta si el aluminio (grueso, lámina) dejó de aparecer en lo facturado."""
    alu = d[d["familia"] == "Aluminio"].groupby("fecha_entrada")["neto_kg"].sum()
    fechas = sorted(d["fecha_entrada"].unique())
    ultima_con_alu = alu[alu > 200].index.max() if (alu > 200).any() else None
    sin = [f for f in fechas if ultima_con_alu is not None and f > ultima_con_alu]
    if len(sin) < 3:
        return None
    antes = conc[conc["fecha_entrada"] <= ultima_con_alu]
    despues = conc[conc["fecha_entrada"] > ultima_con_alu]
    precio_alu = d[(d["familia"] == "Aluminio") & (d["fecha_entrada"] > ultima_con_alu - pd.Timedelta(days=45))]
    p = precio_alu["subtotal"].sum() / precio_alu["neto_kg"].sum() if len(precio_alu) else float("nan")
    faltante = float(despues["diferencia_kg"].clip(lower=0).sum()) if len(despues) else 0.0
    return {
        "ultima_entrada_con_aluminio": pd.Timestamp(ultima_con_alu).date().isoformat(),
        "entradas_sin_aluminio": len(sin),
        "dif_pct_antes": float(antes["diferencia_pct"].median()) if len(antes) else float("nan"),
        "dif_pct_despues": float(despues["diferencia_pct"].median()) if len(despues) else float("nan"),
        "kg_no_facturados_despues": faltante,
        "precio_aluminio_reciente": p,
        "valor_estimado": faltante * p,
    }
