"""
HEMISFERIO FINANCIERO — flujo de caja de la cuenta bancaria.

Lee "FLUJO DE CAJA BIOSFERA 2026.xlsx" (hoja "FLUJO DE CAJA BIOSFERA 2026"):
columnas FECHA, PROVEEDOR / BENEFICIARIO, CONCEPTO, INGRESO, EGRESO.

Clasifica cada movimiento con reglas sencillas por palabras clave. Lo que
no encaja queda como "otros": si "otros" es grande, la acción es pedirle al
equipo que llene una columna de categoría, no adivinar mejor.

Privacidad: los nombres de beneficiarios no salen de este módulo; solo
totales por categoría.
"""
from __future__ import annotations

import datetime as dt

import pandas as pd

COMPRADORES = ("UNION", "UNIÓN", "CORPORACION INTERNACIONAL", "C.I ")

CATEGORIAS_EGRESO = [
    ("Retiros de efectivo", ("RETIRO",)),
    ("Compra de material para procesar", ("MANIZAL", "COMPRA MATERIAL", "MATERIAL ")),
    ("Tierra (materia prima)", ("SIDOC", "TIERRA")),
    ("Volquetas y fletes", ("VOLQU", "FLETE", "DISPOSI", "ACARREO", "TRANSPORTE")),
    ("Nómina y seguridad social", ("NOMINA", "NÓMINA", "QUINCENA", "PLANILLA", "APORTES", "LIQUIDACI", "PRIMA")),
    ("Alquiler de maquinaria", ("TRAKKOR", "RETROEX", "RETRO ", "MINICARGADOR", "MINI ", "MINI CARGADOR", "MONTACARG",
                                "MONTACRAG", "PAJARITA", "ALQUILER MAQ")),
    ("Arriendo y servicios", ("ARRIEND", "ARRIEDO", "ALQUILER", "CANON", "BODEGA", "LOTE", "EMCALI", "ENERGIA", "ENERGÍA",
                              "AGUA", "CELSIA", "INTERNET", "SERVICIOS PUBLICOS")),
    ("Mantenimiento y repuestos", ("MECÁNI", "MECANI", "REPUEST", "SOLDAD", "TORNO", "RODAMIENTO", "PIÑON", "PIÑÓN",
                                   "TALLER", "VARIADOR", "TOLVA", "BASCULA", "BÁSCULA", "MANTENIMIENTO", "FERRETER", "BANDA")),
    ("Honorarios, asesorías y trámites", ("HONORARIO", "ASESOR", "SERVICIOS PROFESIONALES", "LICENCIA", "LICNECIA",
                                          "CAMARA DE COMERCIO", "CÁMARA DE COMERCIO", "CUENTA DE COBRO")),
    ("Dotación, SST y bienestar", ("DOTACI", "CAFETER", "EPP", "BOTIQU", "EXAMEN", "PSICOSENSO", "REFRIGERIO", "ALMUERZO")),
    ("Viajes y viáticos", ("VIAJE", "VIATICO", "VIÁTICO", "PEAJE", "PASAJE", "VUELO", "HOTEL")),
    ("Préstamos e intereses", ("PRESTAM", "PRÉSTAM", "CREDITO", "CRÉDITO", "INTERES")),
    ("Combustible (ACPM)", ("ACPM", "GASOLINA", "COMBUSTIBLE", "DIESEL", "TERPEL")),
    ("Impuestos y contabilidad", ("DIAN", "RETENCI", "RETNCI", "IVA", "ICA", "CONTAB", "4X1000", "GMF", "RENTA", "EXOGENA")),
    ("Abonos y saldos a terceros (sin detalle)", ("ABONO", "SALDO", "FACTURA", "FACT-", "FACT ")),
]


def _categoria(texto: str) -> str:
    t = texto.upper()
    for nombre, claves in CATEGORIAS_EGRESO:
        if any(k in t for k in claves):
            return nombre
    return "Otros (sin clasificar)"


def leer_flujo(ruta_xlsx: str) -> pd.DataFrame:
    import openpyxl
    wb = openpyxl.load_workbook(ruta_xlsx, data_only=True)
    hoja = next((h for h in wb.sheetnames if h.strip().upper() == "FLUJO DE CAJA BIOSFERA 2026"),
                next((h for h in wb.sheetnames if "FLUJO" in h.upper() and "CORPORA" not in h.upper()), None))
    if hoja is None:
        return pd.DataFrame()
    filas = []
    for r in wb[hoja].iter_rows(values_only=True):
        if len(r) < 5 or not isinstance(r[0], (dt.datetime, dt.date)):
            continue
        quien = str(r[1] or "").strip()
        concepto = str(r[2] or "").strip()
        ingreso = r[3] if isinstance(r[3], (int, float)) else 0.0
        egreso = r[4] if isinstance(r[4], (int, float)) else 0.0
        if not ingreso and not egreso:
            continue
        texto = f"{quien} {concepto}"
        filas.append({
            "fecha": pd.Timestamp(r[0]),
            "ingreso": float(ingreso), "egreso": float(egreso),
            "tipo_ingreso": ("Ventas a compradores" if any(c in texto.upper() for c in COMPRADORES)
                             else "Otros ingresos (aportes, préstamos, devoluciones)") if ingreso else None,
            "categoria": _categoria(texto) if egreso else None,
        })
    return pd.DataFrame(filas)


def resumen_mensual(flujo: pd.DataFrame) -> pd.DataFrame:
    if flujo.empty:
        return pd.DataFrame()
    f = flujo.copy()
    f["mes"] = f["fecha"].dt.to_period("M").astype(str)
    g = f.groupby("mes").agg(ingresos=("ingreso", "sum"), egresos=("egreso", "sum"))
    ventas = f[f["tipo_ingreso"] == "Ventas a compradores"].groupby("mes")["ingreso"].sum()
    g["ventas"] = ventas.reindex(g.index).fillna(0)
    g["otros_ingresos"] = g["ingresos"] - g["ventas"]
    g["neto"] = g["ingresos"] - g["egresos"]
    return g


def egresos_por_categoria(flujo: pd.DataFrame) -> pd.DataFrame:
    if flujo.empty:
        return pd.DataFrame()
    f = flujo[flujo["egreso"] > 0].copy()
    f["mes"] = f["fecha"].dt.to_period("M").astype(str)
    return f.pivot_table(index="mes", columns="categoria", values="egreso", aggfunc="sum", fill_value=0)
