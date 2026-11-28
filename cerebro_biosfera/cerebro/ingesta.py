"""
SENTIDOS — lectura y limpieza de la base de datos de la planta de Acopi.

Lee el libro "BASE DE DATOS BIOSFERA.xlsx" tal como lo lleva hoy el equipo
administrativo y devuelve tablas limpias. Al mismo tiempo anota cada
problema de captura que encuentra (fechas escritas como texto, números con
comas, fechas imposibles, etapas sin registrar). Esos problemas son la
"miopía" del cerebro: si no se corrigen, todo lo que viene después
(cartas de control, predicción, tablero) razona sobre datos equivocados.

Fuentes usadas:
  - "DATOS DIARIOS "       : kg recuperado, limpio, clasificado, chatarra, despachos, valor,
                             y la columna A, donde el equipo anota novedades ("SIN TIERRA", "DAÑO PIÑON").
  - "MATERIA PRIMA"        : viajes de tierra que entran (kg, m3, densidad), enero.
  - "ASISTENCIA PERSONAL " : personas presentes por día (solo el conteo, no los nombres).
  - Relación de volquetas  : archivo aparte, hoja "Ingreso Tierra" (kg por viaje desde mayo).

Privacidad: los nombres de conductores y las placas NO salen de este módulo.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field

import pandas as pd

COLUMNAS_DIARIAS = [
    "recuperado_kg", "limpio_kg", "clasificado_kg", "chatarra_kg",
    "despacho_kg", "valor_despacho",
]


@dataclass
class Hallazgo:
    hoja: str
    fila: int
    tipo: str
    detalle: str


@dataclass
class Lectura:
    diario: pd.DataFrame
    materia_prima: pd.DataFrame
    asistencia: pd.DataFrame = field(default_factory=pd.DataFrame)
    hallazgos: list[Hallazgo] = field(default_factory=list)
    totales_hoja: list[dict] = field(default_factory=list)


def _a_numero(valor, hoja, fila, hallazgos):
    """Convierte lo que haya en la celda a número y anota si venía como texto."""
    if valor is None or valor == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip().replace("$", "").replace(" ", "")
    # "2,864.70" (coma de miles) -> 2864.70 ; "2864,7" (coma decimal) -> 2864.7
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", texto):
        texto = texto.replace(",", "")
    elif re.fullmatch(r"-?\d+,\d+", texto):
        texto = texto.replace(",", ".")
    try:
        numero = float(texto)
    except ValueError:
        hallazgos.append(Hallazgo(hoja, fila, "texto en celda numérica", repr(valor)))
        return None
    hallazgos.append(Hallazgo(hoja, fila, "número guardado como texto",
                              f"{valor!r}: Excel NO lo suma en los totales"))
    return numero


def _a_fecha(valor, hoja, fila, hallazgos):
    if isinstance(valor, dt.datetime):
        fecha = valor.date()
    elif isinstance(valor, dt.date):
        fecha = valor
    elif isinstance(valor, str) and re.fullmatch(r"\s*\d{1,2}/\d{1,2}/\d{4}\s*", valor):
        fecha = dt.datetime.strptime(valor.strip(), "%d/%m/%Y").date()
        hallazgos.append(Hallazgo(hoja, fila, "fecha guardada como texto", repr(valor)))
    else:
        return None
    if not (2024 <= fecha.year <= 2030):
        hallazgos.append(Hallazgo(hoja, fila, "fecha imposible",
                                  f"{fecha.isoformat()} (¿error de digitación en el año?)"))
        try:
            fecha = fecha.replace(year=2026 if fecha.month <= 6 else 2025)
        except ValueError:
            return None
    return fecha


def leer_diario(wb, hallazgos) -> tuple[pd.DataFrame, list[dict]]:
    hoja = "DATOS DIARIOS "
    ws = wb[hoja]
    registros, totales = [], []
    ultima = None
    for i, fila in enumerate(ws.iter_rows(values_only=True), start=1):
        if len(fila) < 8:
            continue
        fecha = _a_fecha(fila[1], hoja, i, hallazgos)
        valores = fila[2:8]
        if fecha is None:
            # Filas de total que el equipo escribe al final de cada mes.
            nums = [v for v in valores[:4] if isinstance(v, (int, float))]
            if ultima and len(nums) >= 3 and nums[0] > 10000:
                totales.append({"fila": i, "mes": str(pd.Period(ultima, "M")),
                                "recuperado_total_hoja": float(valores[0] or 0)})
            continue
        ultima = fecha
        nums = [_a_numero(v, hoja, i, hallazgos) for v in valores]
        novedad = fila[0].strip() if isinstance(fila[0], str) and fila[0].strip() else None
        registros.append({"fecha": fecha, **dict(zip(COLUMNAS_DIARIAS, nums)), "novedad": novedad})
    df = pd.DataFrame(registros)
    df["fecha"] = pd.to_datetime(df["fecha"])
    df = df.sort_values("fecha")
    dup = df[df.duplicated("fecha", keep=False)]
    for f in sorted(dup["fecha"].dt.date.unique()):
        hallazgos.append(Hallazgo(hoja, 0, "fecha repetida", f.isoformat()))
    nov = df.dropna(subset=["novedad"]).groupby("fecha")["novedad"].agg(" / ".join)
    df = df.drop(columns="novedad").groupby("fecha", as_index=False).sum(min_count=1)
    df["novedad"] = df["fecha"].map(nov)
    # Valor registrado sin kg despachados (abonos, préstamos, pagos parciales).
    sin_kg = df["valor_despacho"].notna() & (df["despacho_kg"].isna() | (df["despacho_kg"] == 0)) \
        & (df["valor_despacho"] >= 1000)
    if sin_kg.any():
        hallazgos.append(Hallazgo(
            hoja, 0, "valor de despacho sin kg",
            f"{int(sin_kg.sum())} días con valor en pesos pero sin kilos despachados "
            "(no sirven para calcular precio por kg; ¿despacho sin pesar, abono o préstamo?): "
            + ", ".join(f"{f:%d/%m} ${v:,.0f}" for f, v in
                        zip(df.loc[sin_kg, "fecha"], df.loc[sin_kg, "valor_despacho"]))[:400]))
    df["valor_sin_kg"] = df["valor_despacho"].where(sin_kg)
    df.loc[sin_kg, "valor_despacho"] = None
    # Valores de despacho que no pueden ser pesos colombianos (p. ej. "1").
    malos = df["valor_despacho"].notna() & (df["valor_despacho"] < 1000)
    for f in df.loc[malos, "fecha"]:
        hallazgos.append(Hallazgo(hoja, 0, "valor de despacho no válido",
                                  f"{f.date().isoformat()}: se registró un valor menor a $1.000"))
    df.loc[malos, "valor_despacho"] = None
    # Fechas aisladas: más de 14 días después del registro anterior.
    saltos = df["fecha"].diff().dt.days
    for f, s in zip(df.loc[saltos > 14, "fecha"], saltos[saltos > 14]):
        hallazgos.append(Hallazgo(hoja, 0, "fecha fuera de secuencia",
                                  f"{f.date().isoformat()} aparece {int(s)} días después del registro anterior; "
                                  "se excluye del análisis hasta confirmar la fecha"))
    df = df[~(saltos > 14)].reset_index(drop=True)
    df["opera"] = df["recuperado_kg"].fillna(0) + df["clasificado_kg"].fillna(0) > 0
    # Etapas sin registrar en días en que la planta sí trabajó.
    for col in ["recuperado_kg", "limpio_kg", "clasificado_kg"]:
        faltan = df[df["opera"] & (df[col].isna() | (df[col] == 0))]
        if len(faltan):
            hallazgos.append(Hallazgo(
                hoja, 0, f"etapa sin registrar ({col.replace('_kg', '')})",
                f"{len(faltan)} días operativos: {', '.join(faltan['fecha'].dt.strftime('%d/%m').tolist()[:12])}"
                + (" ..." if len(faltan) > 12 else "")))
    return df, totales


def leer_materia_prima(wb, hallazgos) -> pd.DataFrame:
    hoja = "MATERIA PRIMA"
    if hoja not in wb.sheetnames:
        return pd.DataFrame()
    ws = wb[hoja]
    registros = []
    for i, fila in enumerate(ws.iter_rows(values_only=True), start=1):
        if len(fila) < 9:
            continue
        fecha = _a_fecha(fila[1], hoja, i, hallazgos)
        if fecha is None:
            continue
        kg = _a_numero(fila[4], hoja, i, hallazgos)
        m3 = _a_numero(fila[5], hoja, i, hallazgos)
        viajes = _a_numero(fila[8], hoja, i, hallazgos) or 1
        registros.append({
            "fecha": pd.Timestamp(fecha), "proveedor": fila[2], "kg": kg,
            "m3": (m3 or 0) * viajes, "viajes": viajes,
            # Conductor y placa se descartan a propósito (datos personales).
        })
    df = pd.DataFrame(registros)
    if len(df):
        df["densidad_kg_m3"] = df["kg"] / df["m3"].where(df["m3"] > 0)
    return df


PRESENTE = re.compile(r"^(x+|.*\d+(,\d+)?\s*(hed|ehd|h)\b.*|sal(io|ida).*)$")


def leer_asistencia(wb, hallazgos) -> pd.DataFrame:
    """
    Cuenta personas presentes por día. Lee los bloques quincenales cuyo
    encabezado trae fechas reales (desde febrero de 2026). Cuenta como
    presente: "x", horas extra ("1hed", "6hed") o salida anticipada.
    """
    hoja = "ASISTENCIA PERSONAL "
    if hoja not in wb.sheetnames:
        return pd.DataFrame()
    filas = list(wb[hoja].iter_rows(values_only=True))
    conteo: dict = {}
    columnas = None
    ultima = None
    corregidas = set()
    for fila in filas:
        fechas = {j: v for j, v in enumerate(fila) if isinstance(v, dt.datetime)}
        if len(fechas) >= 5:
            columnas = {}
            for j, f in fechas.items():
                d = f.date()
                # Bloques de junio en adelante digitados con año 2025.
                if ultima and d < ultima - dt.timedelta(days=60):
                    corregidas.add(d.isoformat())
                    d = d.replace(year=d.year + 1)
                columnas[j] = d
            ultima = max(columnas.values())
            bloque: dict = {d: 0 for d in columnas.values()}
            conteo.setdefault(id(bloque), bloque)
            continue
        if columnas is None or not isinstance(fila[1], str) or fila[1].strip().lower().startswith(("nombre", "total")):
            continue
        for j, d in columnas.items():
            v = fila[j] if j < len(fila) else None
            if isinstance(v, str) and PRESENTE.match(v.strip().lower()):
                bloque[d] += 1
    if corregidas:
        hallazgos.append(Hallazgo(hoja, 0, "fecha imposible",
                                  f"{len(corregidas)} fechas de asistencia escritas con año 2025 en bloques de 2026 "
                                  f"(desde {min(corregidas)}); se corrigieron a 2026"))
    # Algunas quincenas aparecen en dos tablas (p. ej. horas extra): se toma el mayor conteo del día.
    por_dia: dict = {}
    for bloque in conteo.values():
        for d, n in bloque.items():
            por_dia[d] = max(por_dia.get(d, 0), n)
    df = pd.DataFrame(sorted(por_dia.items()), columns=["fecha", "personas"])
    df["fecha"] = pd.to_datetime(df["fecha"])
    return df[df["personas"] > 0]


def leer_volquetas(ruta_xlsx: str, hallazgos) -> pd.DataFrame:
    """Hoja "Ingreso Tierra" del archivo de relación de volquetas."""
    import openpyxl
    wb = openpyxl.load_workbook(ruta_xlsx, data_only=True)
    hoja = next((h for h in wb.sheetnames if "ingreso" in h.lower()), None)
    if hoja is None:
        return pd.DataFrame()
    registros = []
    for i, fila in enumerate(wb[hoja].iter_rows(values_only=True), start=1):
        if len(fila) < 8:
            continue
        fecha = _a_fecha(fila[0], hoja, i, hallazgos)
        if fecha is None:
            continue
        kg = _a_numero(fila[3], hoja, i, hallazgos)
        m3 = _a_numero(fila[4], hoja, i, hallazgos)
        viajes = _a_numero(fila[7], hoja, i, hallazgos) or 1
        if not kg:
            hallazgos.append(Hallazgo(hoja, i, "viaje sin peso", fecha.isoformat()))
            continue
        registros.append({"fecha": pd.Timestamp(fecha), "proveedor": fila[1], "kg": kg,
                          "m3": (m3 or 0) * viajes, "viajes": viajes})
    df = pd.DataFrame(registros)
    if len(df):
        df["densidad_kg_m3"] = df["kg"] / df["m3"].where(df["m3"] > 0)
    return df


def leer_libro(ruta_xlsx: str, ruta_volquetas: str | None = None) -> Lectura:
    import openpyxl  # import aquí para que el resto funcione sin openpyxl
    wb = openpyxl.load_workbook(ruta_xlsx, data_only=True)
    hallazgos: list[Hallazgo] = []
    diario, totales = leer_diario(wb, hallazgos)
    mp = leer_materia_prima(wb, hallazgos)
    if ruta_volquetas:
        vq = leer_volquetas(ruta_volquetas, hallazgos)
        mp = pd.concat([mp, vq], ignore_index=True) if len(mp) else vq
        mp = mp.drop_duplicates(subset=["fecha", "kg", "m3"])
    asistencia = leer_asistencia(wb, hallazgos)
    return Lectura(diario=diario, materia_prima=mp, asistencia=asistencia,
                   hallazgos=hallazgos, totales_hoja=totales)


def comparar_totales(lectura: Lectura) -> pd.DataFrame:
    """Compara el total que el equipo escribió en la hoja con la suma real de los días del mes."""
    d = lectura.diario.copy()
    d["mes"] = d["fecha"].dt.to_period("M")
    suma = d.groupby(d["mes"].astype(str))["recuperado_kg"].sum()
    filas = []
    for t in lectura.totales_hoja:
        if t["mes"] not in suma.index:
            continue
        real = float(suma[t["mes"]])
        filas.append({"mes": t["mes"], "total_en_hoja": t["recuperado_total_hoja"],
                      "suma_real": round(real, 1),
                      "diferencia": round(real - t["recuperado_total_hoja"], 1)})
    return pd.DataFrame(filas).drop_duplicates("mes", keep="last") if filas else pd.DataFrame()
