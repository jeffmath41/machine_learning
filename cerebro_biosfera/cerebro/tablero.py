"""
DECISIÓN — tablero HTML autocontenido para la gerencia.

Un solo archivo .html (gráficas incrustadas) que se puede abrir en el
navegador, enviar por correo o imprimir. No necesita internet.
"""
from __future__ import annotations

import base64
import html
import io
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

VERDE, GRIS, ROJO, AZUL = "#2d6a4f", "#8d99ae", "#c0392b", "#1d4e89"


def _png(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _fmt(x, dec=0):
    if x is None or pd.isna(x):
        return "—"
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def grafica_carta(carta, titulo, unidad="kg") -> str:
    s = carta.serie
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.plot(s.index, s.values, "-o", ms=3, lw=1, color=AZUL)
    ax.axhline(carta.centro, color=VERDE, lw=1.2, label=f"promedio {_fmt(carta.centro)}")
    ax.axhline(carta.lcs, color=ROJO, ls="--", lw=1, label=f"límite superior {_fmt(carta.lcs)}")
    if carta.lci > 0:
        ax.axhline(carta.lci, color=ROJO, ls="--", lw=1, label=f"límite inferior {_fmt(carta.lci)}")
    if len(carta.senales):
        ax.scatter(carta.senales["fecha"], carta.senales["valor"], s=40, facecolors="none",
                   edgecolors=ROJO, lw=1.5, zorder=5, label="señal")
    ax.set_title(titulo, loc="left", fontsize=11)
    ax.set_ylabel(unidad)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.legend(fontsize=7, loc="upper left", ncol=4, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)


def grafica_mensual(men: pd.DataFrame) -> str:
    m = men[men["dias_operativos"] >= 10]
    fig, ax = plt.subplots(figsize=(10, 3.2))
    x = range(len(m))
    ax.bar([i - 0.2 for i in x], m["recuperado_kg"] / 1000, 0.4, color=AZUL, label="recuperado (t)")
    ax.bar([i + 0.2 for i in x], m["clasificado_kg"] / 1000, 0.4, color=VERDE, label="clasificado (t)")
    ax.set_xticks(list(x), m.index)
    ax.set_ylabel("toneladas")
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)


def grafica_wip(wip: pd.Series) -> str:
    fig, ax = plt.subplots(figsize=(10, 2.8))
    ax.fill_between(wip.index, wip.values / 1000, color=GRIS, alpha=0.5)
    ax.plot(wip.index, wip.values / 1000, color="#495057", lw=1)
    ax.set_ylabel("toneladas")
    ax.set_title("Recuperado acumulado menos clasificado acumulado", loc="left", fontsize=10)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)


def grafica_prediccion(pred: dict) -> str:
    sp = pred["serie_prueba"]
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(sp.index, sp["real"], "-o", ms=3, color="black", label="real")
    ax.plot(sp.index, sp["ingenuo"], color=GRIS, label="ingenuo")
    ax.plot(sp.index, sp["lineal"], color=AZUL, label="lineal")
    ax.plot(sp.index, sp["red"], color=VERDE, label="red")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.legend(frameon=False, fontsize=8, ncol=4)
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)


def _tabla(df: pd.DataFrame, formatos: dict | None = None) -> str:
    formatos = formatos or {}
    cab = "".join(f"<th>{html.escape(str(c))}</th>" for c in [df.index.name or ""] + list(df.columns))
    filas = []
    for idx, fila in df.iterrows():
        celdas = [f"<td>{html.escape(str(idx))}</td>"]
        for c in df.columns:
            v = fila[c]
            f = formatos.get(c)
            celdas.append(f"<td>{f(v) if f else html.escape(str(v))}</td>")
        filas.append("<tr>" + "".join(celdas) + "</tr>")
    return f"<table><thead><tr>{cab}</tr></thead><tbody>{''.join(filas)}</tbody></table>"


CSS = """
:root{--fondo:#fbfaf7;--texto:#1f2421;--suave:#5c6670;--borde:#e3e0d8;--tarjeta:#fff;--acento:#2d6a4f;--alerta:#c0392b}
@media (prefers-color-scheme:dark){:root{--fondo:#16181a;--texto:#e8e6e1;--suave:#a3aab1;--borde:#33373b;--tarjeta:#1f2225;--acento:#74c69d;--alerta:#ff7b6b}
img{background:#fff;border-radius:6px}}
*{box-sizing:border-box}body{margin:0;background:var(--fondo);color:var(--texto);font:15px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:1080px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:1.7rem;margin:.2em 0}h2{font-size:1.2rem;margin:2.2em 0 .6em;border-bottom:1px solid var(--borde);padding-bottom:.3em}
.sub{color:var(--suave);margin:0 0 1.2em}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.kpi{background:var(--tarjeta);border:1px solid var(--borde);border-radius:10px;padding:14px}
.kpi b{display:block;font-size:1.5rem;font-variant-numeric:tabular-nums}.kpi span{color:var(--suave);font-size:.85rem}
img{max-width:100%;height:auto;display:block;margin:8px 0}
table{border-collapse:collapse;width:100%;font-size:.88rem;font-variant-numeric:tabular-nums;display:block;overflow-x:auto}
th,td{padding:6px 10px;border-bottom:1px solid var(--borde);text-align:right;white-space:nowrap}th:first-child,td:first-child{text-align:left}
.alerta{border-left:4px solid var(--alerta);background:var(--tarjeta);padding:10px 14px;margin:10px 0;border-radius:4px}
.nota{border-left:4px solid var(--acento);background:var(--tarjeta);padding:10px 14px;margin:10px 0;border-radius:4px}
li{margin:.3em 0}
.alertas{display:grid;gap:10px;margin-top:14px}
.al{background:var(--tarjeta);border:1px solid var(--borde);border-left:5px solid var(--alerta);border-radius:8px;padding:12px 14px}
.al.info{border-left-color:var(--acento)}.al h3{margin:0 0 4px;font-size:1rem}.al p{margin:4px 0}.al .q{color:var(--suave);font-style:italic}
details summary{cursor:pointer;color:var(--suave)}
"""




def grafica_finanzas(fin: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(10, 3.2))
    x = range(len(fin))
    ax.bar([i - 0.2 for i in x], fin["ventas"] / 1e6, 0.4, color=VERDE, label="ventas que entraron al banco")
    ax.bar([i - 0.2 for i in x], fin["otros_ingresos"] / 1e6, 0.4, bottom=fin["ventas"] / 1e6,
           color="#95d5b2", label="otros ingresos")
    ax.bar([i + 0.2 for i in x], fin["egresos"] / 1e6, 0.4, color=ROJO, alpha=0.8, label="egresos")
    ax.set_xticks(list(x), fin.index)
    ax.set_ylabel("millones $")
    ax.legend(frameon=False, fontsize=8, ncol=3)
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)


def grafica_productividad(men: pd.DataFrame) -> str:
    m = men.dropna(subset=["kg_por_persona_dia"])
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(m.index, m["kg_por_persona_dia"], "-o", color=AZUL, label="kg recuperados por persona-día")
    ax.set_ylabel("kg por persona-día", color=AZUL)
    ax2 = ax.twinx()
    ax2.bar(m.index, m["personas_prom"], color=GRIS, alpha=0.35, label="personas promedio")
    ax2.set_ylabel("personas", color="#495057")
    ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)
    ax.spines[["top"]].set_visible(False); ax2.spines[["top"]].set_visible(False)
    return _png(fig)


def generar(lectura, men, cartas, precio_carta, wip, pred, rend, totales, ruta_salida,
            alertas=None, fin=None, cat=None, ventas_html="", legal_html="", economia_html="", presupuesto_html=""):
    alertas = alertas or []
    hallazgos = Counter(h.tipo for h in lectura.hallazgos)
    meses_llenos = men[men["dias_operativos"] >= 15]
    primero, ultimo = meses_llenos.iloc[0], meses_llenos.iloc[-1]
    pico = meses_llenos["kg_recuperado_por_dia"].idxmax()

    kpis = [
        (_fmt(ultimo["kg_recuperado_por_dia"]), f"kg recuperados por día operativo en {ultimo.name} (pico: {_fmt(meses_llenos.loc[pico, 'kg_recuperado_por_dia'])} en {pico})"),
    ]
    p = men["precio_promedio_kg"].dropna()
    if len(p):
        kpis.append(("$" + _fmt(p.iloc[-1]), f"precio por kg despachado en {p.index[-1]} (máximo ${_fmt(p.max())})"))
    if rend:
        kpis.append((_fmt(rend["kg_recuperado_por_tonelada"], 1),
                     f"kg recuperados por tonelada de tierra ({rend['desde']} a {rend['hasta']}, {_fmt(rend['toneladas_tierra'])} t)"))
    if "kg_por_persona_dia" in men and men["kg_por_persona_dia"].notna().any():
        k = men["kg_por_persona_dia"].dropna()
        kpis.append((_fmt(k.iloc[-1]), f"kg recuperados por persona-día en {k.index[-1]} (máximo {_fmt(k.max())})"))
    if fin is not None and len(fin):
        neto = fin["neto"].sum()
        kpis.append((("−" if neto < 0 else "") + "$" + _fmt(abs(neto) / 1e6, 1) + " M",
                     f"resultado de caja bancaria {fin.index[0]} a {fin.index[-1]}"))
    kpis.append((str(sum(hallazgos.values())), "problemas de captura de datos detectados"))
    kpi_html = "".join(f'<div class="kpi"><b>{v}</b><span>{html.escape(t)}</span></div>' for v, t in kpis)

    alertas_html = "".join(
        f'<div class="al {"info" if a["nivel"] == "info" else ""}"><h3>{html.escape(a["titulo"])}</h3>'
        f'<p>{html.escape(a["dato"])}</p><p class="q">{html.escape(a["pregunta"])}</p></div>' for a in alertas)

    etapas = {h.tipo: h.detalle for h in lectura.hallazgos if h.tipo.startswith(("etapa", "valor de despacho sin"))}
    lista_hallazgos = "".join(
        f"<li><b>{html.escape(t)}</b>: {html.escape(etapas[t]) if t in etapas else n}</li>"
        for t, n in hallazgos.most_common())
    detalle = "".join(
        f"<li>{html.escape(h.hoja.strip())}{' fila ' + str(h.fila) if h.fila else ''}: "
        f"{html.escape(h.tipo)} — {html.escape(h.detalle)}</li>" for h in lectura.hallazgos[:60])
    tot_html = _tabla(totales.set_index("mes"), {c: _fmt for c in totales.columns if c != "mes"}) \
        if len(totales) else "<p>Sin totales en la hoja.</p>"

    cols = {"dias_operativos": "días op.", "recuperado_kg": "recuperado kg", "clasificado_kg": "clasificado kg",
            "despacho_kg": "despachado kg", "kg_recuperado_por_dia": "kg rec./día",
            "precio_promedio_kg": "$ por kg", "tierra_t": "tierra t", "kg_recuperado_por_t": "kg rec./t tierra",
            "personas_prom": "personas", "kg_por_persona_dia": "kg/persona-día"}
    men_vista = men[[c for c in cols if c in men]].rename(columns=cols)
    fmts = {c: _fmt for c in men_vista.columns}
    fmts["personas"] = lambda v: _fmt(v, 1)
    men_html = _tabla(men_vista, fmts)

    nov = lectura.diario.dropna(subset=["novedad"])
    nov = nov[~nov["novedad"].astype(str).str.strip().str.upper().str.match(r"^(DOMING|FESTIV|SABADO|SÁBADO)")]
    nov_html = ""
    if len(nov):
        filas = "".join(f"<tr><td>{f:%d/%m/%Y}</td><td>{html.escape(n)}</td><td>{_fmt(r) if pd.notna(r) else '—'}</td></tr>"
                        for f, n, r in zip(nov["fecha"], nov["novedad"], nov["recuperado_kg"]))
        nov_html = ("<p>El equipo ya anota novedades en la columna A de DATOS DIARIOS. Son oro: explican las señales "
                    "de las cartas de control. Hoy se anotan pocas; la meta es anotar una cada día que algo salga distinto.</p>"
                    f"<table><thead><tr><th>Fecha</th><th>Novedad</th><th>Recuperado kg</th></tr></thead><tbody>{filas}</tbody></table>")

    cartas_html = ""
    for carta, titulo in cartas:
        sen = carta.senales
        r2 = sen["regla"].str.contains("R2").sum() if len(sen) else 0
        r1 = sen["regla"].str.contains("R1").sum() if len(sen) else 0
        txt = []
        if r1:
            txt.append(f"{r1} día(s) fuera de límites: pregunte qué pasó esos días.")
        if r2:
            txt.append(f"{r2} puntos en racha de un mismo lado: el proceso cambió de nivel; "
                       "los límites deben recalcularse desde el cambio.")
        if not txt:
            txt.append("Sin señales: la variación es la normal del proceso. No reaccione a días sueltos.")
        cartas_html += f'<img alt="{html.escape(titulo)}" src="{grafica_carta(carta, titulo)}"><p class="nota">{" ".join(txt)}</p>'
    if precio_carta is not None:
        cartas_html += f'<img alt="precio" src="{grafica_carta(precio_carta, "Precio por kg en cada despacho", "$/kg")}">'
        if len(precio_carta.senales):
            cartas_html += '<p class="nota">El precio por kg salió de su comportamiento normal. Ver alertas arriba.</p>'

    prod_html = ""
    if "kg_por_persona_dia" in men and men["kg_por_persona_dia"].notna().sum() >= 3:
        prod_html = (f'<h2>3. Talento humano: productividad por persona</h2>'
                     f'<p>Personas presentes por día (hoja ASISTENCIA PERSONAL) frente a kg recuperados. '
                     f'Solo se cuenta cuántas personas vinieron; el tablero no muestra nombres.</p>'
                     f'<img alt="Productividad" src="{grafica_productividad(men)}">')

    fin_html = ""
    if fin is not None and len(fin):
        fv = fin.copy()
        rec = men["recuperado_kg"].reindex(fv.index)
        fv["egreso por kg recuperado"] = fv["egresos"] / rec
        fv["venta por kg recuperado"] = fv["ventas"] / rec
        fv = fv[["ventas", "otros_ingresos", "egresos", "neto", "egreso por kg recuperado", "venta por kg recuperado"]]
        fv.columns = ["ventas $", "otros ingresos $", "egresos $", "neto $", "egreso/kg rec. $", "venta/kg rec. $"]
        cat_html = ""
        if cat is not None and len(cat):
            c = cat.copy()
            c = c[c.sum().sort_values(ascending=False).index]
            otros = c.get("Otros (sin clasificar)", pd.Series(0, index=c.index)).sum() / c.values.sum()
            cat_html = (f"<p><b>Egresos por categoría</b> (clasificados por palabras clave; "
                        f"{_fmt(100 * otros)} % quedó sin clasificar):</p>"
                        + _tabla((c / 1e6).round(1), {k: lambda v: _fmt(v, 1) for k in c.columns}))
        fin_html = (f'<h2>5. Finanzas: caja bancaria</h2>'
                    f'<p>Fuente: flujo de caja de la cuenta corriente. No incluye movimientos en efectivo.</p>'
                    f'<img alt="Finanzas" src="{grafica_finanzas(fin)}">'
                    + _tabla(fv, {k: _fmt for k in fv.columns}) + cat_html)

    errores = pred["error_medio_kg"]
    mejor = min(errores, key=errores.get)
    err_html = "".join(f"<tr><td>{html.escape(k)}</td><td>{_fmt(v)} kg</td>"
                       f"<td>{_fmt(100 * v / pred['promedio_real_prueba'])} %</td></tr>" for k, v in errores.items())
    if mejor.startswith("Ingenuo"):
        concl = ("Ningún modelo más complejo supera a la regla simple: la producción depende de cosas que la base "
                 "aún no registra bien. La red neuronal no se usa hasta que gane.")
    else:
        ahorro = 100 * (1 - errores[mejor] / errores["Ingenuo (promedio 5 días)"])
        concl = (f"Reduce el error {_fmt(ahorro)} % frente a la regla simple. Sirve para planear turnos y despachos; "
                 "se reevalúa cada mes.")
    var = pred.get("variables") or []
    var_txt = (" Usa además: " + ", ".join({"personas": "personas presentes", "tierra_t_3d": "toneladas de tierra de los 3 días previos"}.get(v, v) for v in var) + ".") if var else ""
    coef = pred.get("coeficientes", {})
    coef_txt = ""
    if "personas" in coef:
        coef_txt += f" Cada persona adicional se asocia con {_fmt(coef['personas'])} kg más al día."
    if "tierra_t_3d" in coef:
        coef_txt += f" Cada tonelada de tierra recibida en los 3 días previos se asocia con {_fmt(coef['tierra_t_3d'], 1)} kg más."
    dias_html = ", ".join(f"{d}: {'+' if v >= 0 else ''}{_fmt(v)} kg" for d, v in pred["efecto_dia_semana_kg"].items())

    rend_html = ""
    if rend:
        rend_html = (f"<p>Entre {rend['desde']} y {rend['hasta']} entraron <b>{_fmt(rend['viajes'])} viajes</b> "
                     f"({_fmt(rend['toneladas_tierra'])} t, densidad media {_fmt(rend['densidad_media'])} kg/m³) y se recuperaron "
                     f"{_fmt(rend['kg_recuperado'])} kg: <b>{_fmt(rend['kg_recuperado_por_tonelada'], 1)} kg por tonelada</b>. "
                     f"Solo se calcula en meses con registro completo de viajes.</p>")

    desde = lectura.diario["fecha"].min().date().isoformat()
    hasta = lectura.diario.loc[lectura.diario["opera"], "fecha"].max().date().isoformat()
    n = 6 if fin_html else 5
    doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Cerebro Biosfera</title>
<style>{CSS}</style></head><body><main>
<h1>Cerebro de Biosfera — planta Acopi</h1>
<p class="sub">Registros de planta del {desde} al {hasta}. Uso interno.</p>
<div class="kpis">{kpi_html}</div>
<div class="alertas">{alertas_html}</div>

<h2>1. Sentidos: ¿podemos confiar en los datos?</h2>
<ul>{lista_hallazgos}</ul>
<p><b>Totales escritos en la hoja vs. suma real de los días</b> (kg recuperados):</p>
{tot_html}
<div class="alerta">Cuando un número se escribe como texto (por ejemplo "2,864.70"), Excel lo muestra pero
<b>no lo suma</b>. Así se pierden kilos en los totales sin que nadie lo note.</div>
<details><summary>Ver detalle de los problemas</summary><ul>{detalle}</ul></details>

<h2>2. Memoria: cómo va la planta mes a mes</h2>
<img alt="Producción mensual" src="{grafica_mensual(men)}">
{men_html}
{rend_html}
{prod_html}

<h2>4. Corteza: cartas de control (Shewhart, I-MR)</h2>
<p>Cada punto es un día operativo. Las líneas rojas marcan hasta dónde llega la variación normal.
Un punto por fuera, o una racha larga a un solo lado, es una <b>señal</b> que merece una pregunta. Lo demás es ruido.</p>
{cartas_html}
{nov_html}
<p><b>Material en proceso</b> (recuperado acumulado menos clasificado acumulado). Los días en que no se anotó
el clasificado inflan esta curva: contrástela con un conteo físico de bodega antes de sacar conclusiones.</p>
<img alt="Material en proceso" src="{grafica_wip(wip)}">
{ventas_html}
{economia_html}
{presupuesto_html}
{legal_html}
{fin_html}

<h2>{n}. Predicción: ¿cuánto recuperamos mañana?</h2>
<p>Tres modelos evaluados en los últimos {pred['dias_prueba']} días operativos, que ninguno vio al aprender
({pred['dias_entrenamiento']} días de entrenamiento).{var_txt}</p>
<table><thead><tr><th>Modelo</th><th>Error medio</th><th>% del promedio</th></tr></thead><tbody>{err_html}</tbody></table>
<img alt="Predicción" src="{grafica_prediccion(pred)}">
<div class="nota">Ganó: <b>{html.escape(mejor)}</b>. {concl}{coef_txt}</div>
<p>Efecto del día de la semana frente al lunes: {dias_html}.</p>

<h2>{n + 1}. Qué hacer esta semana</h2>
<ol>
<li>Conciliar el material despachado que no aparece en las entradas recibidas (ver alerta de ventas).</li>
<li>Reunión con el comprador sobre precios: revisar la caída por material y comparar con otro comprador.</li>
<li>Revisar la organización de la mesa: con más personas se recupera menos por persona.</li>
<li>Corregir en la base números y fechas guardados como texto, años mal digitados y la asistencia fechada en 2025.</li>
<li>Volver a registrar clasificado y limpio todos los días, y separar en otra columna los abonos o pagos sin kilos.</li>
<li>Anotar en la columna A la novedad de cada día anormal (sin tierra, daño, lluvia, faltó personal).</li>
<li>Agregar una columna de categoría al flujo de caja y registrar también el efectivo.</li>
</ol>
</main></body></html>"""
    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write(doc)
    return ruta_salida


FAM_COLORES = {"Aluminio": "#1d4e89", "Acero inox": "#8d99ae", "Acero cocina": "#c9ced6", "Zinc": "#6a994e",
               "Bronce": "#bc6c25", "Cobre": "#9c2f2f", "Radiador": "#7b2cbf", "Plomo": "#495057", "Hierro": "#adb5bd"}


def grafica_ventas_familia(valor: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(10, 3.4))
    bottom = None
    orden = valor.sum().sort_values(ascending=False).index
    for f in orden:
        v = valor[f] / 1e6
        ax.bar(valor.index, v, bottom=bottom, color=FAM_COLORES.get(f, "#999"), label=f)
        bottom = v if bottom is None else bottom + v
    ax.set_ylabel("millones $ facturados")
    ax.legend(frameon=False, fontsize=7, ncol=5)
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)


def grafica_conciliacion(c: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.bar(c["fecha_entrada"], c["kg_despachados_planta"], width=2.5, color=GRIS, label="kg despachados (base de planta)")
    ax.bar(c["fecha_entrada"], c["kg_facturados_comprador"], width=1.4, color=VERDE, label="kg facturados por el comprador")
    ax.bar(c["fecha_entrada"], c["kg_aluminio_facturado"], width=1.4, color=AZUL, label="de ellos, aluminio")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.legend(frameon=False, fontsize=8, ncol=3)
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)


def seccion_ventas(val, precio, kg, dec, conc, alu, validacion) -> str:
    pv = precio.copy()
    cols = [c for c in ["Aluminio", "Cobre", "Bronce", "Zinc", "Acero inox", "Acero cocina"] if c in pv]
    pv = pv[cols]
    tabla_precios = _tabla(pv, {c: _fmt for c in cols})
    prom = (val.sum(axis=1) / kg.sum(axis=1)).rename("$/kg promedio")
    tot = pd.DataFrame({"kg facturados": kg.sum(axis=1), "valor facturado $": val.sum(axis=1), "$/kg promedio": prom})
    tabla_tot = _tabla(tot, {c: _fmt for c in tot.columns})
    cambios = ", ".join(f"{f} {'+' if v >= 0 else ''}{_fmt(100 * v)} %" for f, v in dec["cambio_precio_por_familia"].items())
    alu_html = ""
    if alu:
        alu_html = (f'<div class="alerta"><b>Después del {alu["ultima_entrada_con_aluminio"]} el comprador no ha liquidado a Biosfera aluminio '
                    f'grueso ni lámina</b> ({alu["entradas_sin_aluminio"]} entradas seguidas), aunque las observaciones de esas mismas '
                    f'entradas siguen registrando tulas de "GRUESO FRAG" y "LAMINA FRAG". Hasta septiembre, los kg que despacha la planta y '
                    f'los que factura el comprador coincidían (diferencia mediana {_fmt(100 * alu["dif_pct_antes"], 1)} %); desde entonces '
                    f'la diferencia mediana es {_fmt(100 * alu["dif_pct_despues"])} %: unos <b>{_fmt(alu["kg_no_facturados_despues"])} kg</b> '
                    f'despachados que no aparecen en las entradas recibidas. Si fueran aluminio al precio reciente '
                    f'(${_fmt(alu["precio_aluminio_reciente"])}/kg), equivaldrían a cerca de <b>${_fmt(alu["valor_estimado"] / 1e6)} M</b>. '
                    f'<br><i>Es una estimación. {html.escape(alu.get("nota") or "Verificar dónde se liquidó ese material antes de reclamar al comprador.")}</i></div>')
    return f"""
<h2>Ventas por material (entradas del comprador, desde el correo)</h2>
<p>{validacion['entradas']} entradas de almacén de C.I. Metales La Unión ({validacion['lineas']} líneas), transcritas de los PDF que
llegan con cada "Solicitud de facturación". Todas cuadran: neto × precio = subtotal y la suma = valor total.
De septiembre a noviembre están todas las entradas recibidas; de abril a agosto es una muestra de cerca de la mitad,
así que los totales de esos meses son parciales (los precios por kg sí son representativos).</p>
{alu_html}
<img alt="Ventas por familia" src="{grafica_ventas_familia(val)}">
<img alt="Conciliación de kilos" src="{grafica_conciliacion(conc)}">
<p><b>¿Por qué cayó el precio promedio por kg?</b> Entre {', '.join(dec['meses_base'])} y {', '.join(dec['meses_actual'])} bajó de
${_fmt(dec['precio_base'])} a ${_fmt(dec['precio_actual'])} por kg (−${_fmt(-dec['cambio_total'])}). De eso,
<b>${_fmt(-dec['efecto_precio'])}</b> se explica porque el comprador paga menos por cada material ({cambios}) y
<b>${_fmt(-dec['efecto_mezcla'])}</b> porque cambió la mezcla: el aluminio pasó de ser {_fmt(100 * dec['peso_aluminio_base'])} % de los kilos
a {_fmt(100 * dec['peso_aluminio_actual'], 1)} %.</p>
<p><b>Precio pagado por kg, por material y mes:</b></p>{tabla_precios}
<p><b>Totales facturados por el comprador:</b></p>{tabla_tot}
"""


def seccion_economia(t: pd.DataFrame, esc: dict) -> str:
    vista = t[["kg_recuperado", "ventas", "costo_variable", "costo_fijo", "venta_por_kg", "egreso_por_kg", "margen_por_kg"]].copy()
    vista.columns = ["kg recuperados", "ventas al banco $", "costo variable $", "costo fijo $", "venta/kg $", "egreso/kg $", "margen/kg $"]
    filas = "".join(
        f"<tr><td>{html.escape(k)}</td><td>${_fmt(v['venta_por_kg'])}</td><td>${_fmt(v['contribucion_por_kg'])}</td>"
        f"<td>{_fmt(v['equilibrio_kg_dia'])} kg</td><td>{_fmt(v['real_kg_dia'])} kg</td>"
        f"<td>{'−' if v['resultado_mes_real'] < 0 else '+'}${_fmt(abs(v['resultado_mes_real']) / 1e6, 1)} M</td>"
        f"<td>{'−' if v['resultado_mes_a_5t_dia'] < 0 else '+'}${_fmt(abs(v['resultado_mes_a_5t_dia']) / 1e6, 1)} M</td></tr>"
        for k, v in esc.items())
    ref = next(iter(esc.values()))
    return f"""
<h2>Economía unitaria: ¿cuántos kg hacen falta para no perder plata?</h2>
<p>Costo variable = tierra + volquetas y fletes (≈ ${_fmt(ref['costo_var_por_kg'])} por kg recuperado). Costo fijo = el resto de egresos
bancarios (≈ ${_fmt(ref['costo_fijo_mes'] / 1e6)} M al mes en {', '.join(ref['meses'])}). La venta por kg recuperado sale del dinero que
entró al banco; el escenario sin aluminio ajusta ese valor con la caída del precio promedio medida en las entradas del comprador.</p>
<table><thead><tr><th>Escenario</th><th>Venta/kg</th><th>Contribución/kg</th><th>Equilibrio</th><th>Producción real</th>
<th>Resultado mensual real</th><th>Resultado a 5 t/día</th></tr></thead><tbody>{filas}</tbody></table>
<div class="nota">Con aluminio, la planta está cerca del equilibrio y a 5 t/día dejaría utilidad. <b>Sin el ingreso del aluminio,
no alcanza el equilibrio ni a 5 t/día.</b> Producir más no resuelve el problema si el material de mayor valor no se vende a nombre
de Biosfera. Los costos fijos incluyen egresos sin clasificar que pueden no ser de la planta: el equilibrio real puede ser menor.</div>
<details><summary>Ver tabla mensual</summary>{_tabla(vista, {c: _fmt for c in vista.columns})}</details>
"""


def seccion_presupuesto(comp: dict) -> str:
    t = comp["tabla"].copy()
    t.columns = ["plan / mes $", "real / mes $", "diferencia $"]
    r = comp["resumen"]
    errores = "".join(f"<li>{html.escape(e)}</li>" for e in comp["errores"])
    return f"""
<h2>Plan vs real: estructura de costos</h2>
<p>Presupuesto de la operación ordinaria frente al promedio real de {', '.join(r['meses'])} (banco y planta).</p>
<table><thead><tr><th></th><th>Plan</th><th>Real</th></tr></thead><tbody>
<tr><td>kg {html.escape(r['base_kg'])}s al mes</td><td>{_fmt(r['kg_plan'])}</td><td>{_fmt(r['kg_real'])}</td></tr>
<tr><td>Precio por kg</td><td>${_fmt(r['precio_plan'])}</td><td>${_fmt(r['precio_real'])}</td></tr>
<tr><td>Ingreso al mes</td><td>${_fmt(r['ingreso_plan'] / 1e6, 1)} M</td><td>${_fmt(r['ingreso_real'] / 1e6, 1)} M</td></tr>
<tr><td>Costo al mes</td><td>${_fmt(r['costo_plan'] / 1e6, 1)} M</td><td>${_fmt(r['costo_real'] / 1e6, 1)} M</td></tr>
<tr><td>Margen operacional</td><td>{_fmt(100 * r['margen_plan'])} %</td><td>{_fmt(100 * r['margen_real'])} %</td></tr>
<tr><td>Costo fijo implícito</td><td>${_fmt(r['fijo_plan'] / 1e6, 1)} M</td><td>ver economía unitaria</td></tr>
<tr><td>Equilibrio</td><td>{_fmt(r['equilibrio_plan_kg_dia'])} kg/día</td><td>ver economía unitaria</td></tr>
</tbody></table>
<p><b>Por categoría (promedio mensual):</b></p>
{_tabla(t, {c: _fmt for c in t.columns})}
<div class="nota">El precio se cumplió; lo que no se cumplió es el volumen y la estructura de costos. Las partidas sin presupuesto
(impuestos y contabilidad, egresos sin clasificar) y la nómina por encima del plan explican la diferencia.</div>
<details><summary>Errores encontrados en el archivo de presupuesto</summary><ul>{errores}</ul></details>
"""
