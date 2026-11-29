"""
ALERTAS — lo que el cerebro le diría al gerente si pudiera hablar.

Reglas simples y explicables sobre los indicadores mensuales. Cada alerta
trae el dato que la dispara y una pregunta para investigar; nunca una
conclusión que los datos no sostienen.
"""
from __future__ import annotations

import pandas as pd


def _fmt(x, dec=0):
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def generar(men: pd.DataFrame, fin: pd.DataFrame | None = None, alu: dict | None = None,
            dec: dict | None = None, esc: dict | None = None, cat: pd.DataFrame | None = None) -> list[dict]:
    alertas = []
    if cat is not None and len(cat):
        tot = cat.values.sum()
        sin_soporte = [c for c in ("Retiros de efectivo", "Abonos y saldos a terceros (sin detalle)", "Otros (sin clasificar)") if c in cat]
        monto = float(cat[sin_soporte].values.sum()) if sin_soporte else 0.0
        if tot and monto / tot > 0.15:
            ret = float(cat["Retiros de efectivo"].sum()) if "Retiros de efectivo" in cat else 0.0
            alertas.append({
                "nivel": "alta",
                "titulo": f"{_fmt(100 * monto / tot)} % de los egresos bancarios no tiene soporte de destino",
                "dato": f"Retiros de efectivo ${_fmt(ret / 1e6, 1)} M, abonos sin detalle y egresos sin categoría: ${_fmt(monto / 1e6, 1)} M "
                        f"de ${_fmt(tot / 1e6, 1)} M en {cat.index[0]} a {cat.index[-1]}.",
                "pregunta": "¿En qué se gastó el efectivo retirado? Cada retiro debería cruzarse con la caja menor y sus facturas; "
                            "los pagos a personas, por transferencia con soporte."})
    if esc:
        con, sin = list(esc.values())[:2]
        if sin["equilibrio_kg_dia"] > 5000:
            alertas.append({
                "nivel": "alta",
                "titulo": f"Sin el ingreso del aluminio el equilibrio sube a {_fmt(sin['equilibrio_kg_dia'])} kg/día",
                "dato": f"Con la mezcla de {', '.join(con['meses'])} el equilibrio es {_fmt(con['equilibrio_kg_dia'])} kg/día "
                        f"(producción real {_fmt(con['real_kg_dia'])}). Con el precio sin aluminio, ni a 5 t/día se cubren los costos "
                        f"({'−' if sin['resultado_mes_a_5t_dia'] < 0 else '+'}${_fmt(abs(sin['resultado_mes_a_5t_dia']) / 1e6, 1)} M al mes).",
                "pregunta": "Antes de aumentar producción, asegurar que el material de mayor valor se venda a nombre de Biosfera "
                            "y clasificar los egresos para saber el costo fijo real."})
    if alu:
        alertas.append({
            "nivel": "alta",
            "titulo": (f"Aluminio limpio clasificado desde el {alu['medido']['desde']} que no aparece en las entradas de Biosfera: "
                       f"{_fmt((alu['medido']['kg_grueso'] + alu['medido']['kg_lamina']) / 1000, 1)} t, cerca de ${_fmt(alu['medido']['valor'] / 1e6)} M"
                       if alu.get("medido") else
                       f"Aluminio que no aparece en las entradas de Biosfera después del {alu['ultima_entrada_con_aluminio']}: cerca de ${_fmt(alu['valor_estimado'] / 1e6)} M"),
            "dato": f"{alu['entradas_sin_aluminio']} entradas del comprador seguidas sin aluminio grueso ni lámina, aunque sus observaciones "
                    f"registran tulas de ese material. La planta despachó unos {_fmt(alu['kg_no_facturados_despues'])} kg más de los que "
                    f"el comprador facturó (antes la diferencia era {_fmt(100 * alu['dif_pct_antes'], 1)} %).",
            "pregunta": alu.get("nota") or "Verificar con el comprador y con las demás empresas del grupo dónde se liquidó ese material antes de reclamar. Estimación sujeta a confirmar."})
    m = men[men["dias_operativos"] >= 10]

    # 1. Precio por kg: últimos 2 meses vs. los 6 anteriores.
    p = m["precio_promedio_kg"].dropna()
    if len(p) >= 5:
        reciente, base = p.iloc[-2:].mean(), p.iloc[-8:-2].mean()
        cambio = reciente / base - 1
        if cambio < -0.15:
            causa = ""
            if dec:
                causa = (f" Con las entradas del comprador: ${_fmt(-dec['efecto_precio'])}/kg por menor precio de cada material y "
                         f"${_fmt(-dec['efecto_mezcla'])}/kg por cambio de mezcla (salida del aluminio).")
            alertas.append({
                "nivel": "alta", "titulo": f"El precio por kg despachado cayó {_fmt(-100 * cambio)} %",
                "dato": f"Promedio de {', '.join(p.index[-2:])}: ${_fmt(reciente)}/kg frente a ${_fmt(base)}/kg en los seis meses anteriores." + causa,
                "pregunta": "¿Bajó el precio del comprador, cambió la mezcla (más acero y chatarra, menos cobre y aluminio) "
                            "o los despachos se están registrando con otro valor (neto de descuentos o abonos)?"})

    # 2. Productividad por persona.
    if "kg_por_persona_dia" in m:
        k = m["kg_por_persona_dia"].dropna()
        if len(k) >= 4:
            pico_mes = k.idxmax()
            if k.iloc[-1] < 0.75 * k.max():
                per = m.loc[[pico_mes, k.index[-1]], "personas_prom"]
                alertas.append({
                    "nivel": "alta",
                    "titulo": f"Cada persona recupera {_fmt(100 * (1 - k.iloc[-1] / k.max()))} % menos que en {pico_mes}",
                    "dato": f"{_fmt(k.max())} kg por persona-día en {pico_mes} ({_fmt(per.iloc[0], 1)} personas en promedio) "
                            f"frente a {_fmt(k.iloc[-1])} en {k.index[-1]} ({_fmt(per.iloc[-1], 1)} personas).",
                    "pregunta": "Más gente no produjo más material. ¿El cuello de botella es la tierra que entra, "
                                "la máquina (trommel, Eddy) o la organización de la mesa?"})

    # 3. Rendimiento de la tierra.
    if "kg_recuperado_por_t" in m:
        r = m["kg_recuperado_por_t"].dropna()
        if len(r) >= 3:
            alertas.append({
                "nivel": "info",
                "titulo": f"Rendimiento de la tierra: entre {_fmt(r.min())} y {_fmt(r.max())} kg recuperados por tonelada",
                "dato": ", ".join(f"{i}: {_fmt(v)}" for i, v in r.items()) + " kg/t.",
                "pregunta": "Es el indicador que define si comprar tierra es negocio. ¿Qué tuvo distinto la tierra de los "
                            "meses buenos (proveedor, humedad, origen)? Pesar y anotar el origen de cada viaje."})

    # 4. Caja.
    if fin is not None and len(fin):
        neg = fin[fin["neto"] < 0]
        if len(neg) >= 2:
            alertas.append({
                "nivel": "alta",
                "titulo": f"La cuenta bancaria cerró en negativo {len(neg)} de {len(fin)} meses",
                "dato": "; ".join(f"{i}: {'+' if v >= 0 else '−'}${_fmt(abs(v) / 1e6, 1)} M" for i, v in fin["neto"].items()) + ".",
                "pregunta": "¿Con qué se cubrió la diferencia (efectivo, préstamos, aportes de socios)? "
                            "El cerebro solo ve la cuenta bancaria; falta la caja en efectivo."})
        v = fin["ventas"]
        if len(v) >= 4 and v.iloc[-2] < 0.6 * v.iloc[:-2].max():
            alertas.append({
                "nivel": "alta",
                "titulo": "Las ventas que entran al banco vienen bajando",
                "dato": ", ".join(f"{i}: ${_fmt(x / 1e6, 1)} M" for i, x in v.items())
                        + " (el último mes puede estar incompleto).",
                "pregunta": "¿Bajaron los kilos despachados, el precio, o los compradores están pagando por otro medio?"})
    return alertas
