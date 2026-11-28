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
"""


def generar(lectura, men, cartas, precio_carta, wip, pred, rend, totales, ruta_salida):
    hallazgos = Counter(h.tipo for h in lectura.hallazgos)
    meses_llenos = men[men["dias_operativos"] >= 15]
    primero, ultimo = meses_llenos.iloc[0], meses_llenos.iloc[-1]
    valor_total = men["valor_despacho"].sum()
    kg_valorados = lectura.diario.loc[lectura.diario["valor_despacho"] > 0, "despacho_kg"].sum()
    precio_prom = valor_total / kg_valorados if kg_valorados else None

    kpis = [
        (_fmt(ultimo["kg_recuperado_por_dia"]), f"kg recuperados por día operativo ({ultimo.name})",),
        (_fmt(primero["kg_recuperado_por_dia"]), f"kg recuperados por día operativo ({primero.name})"),
        ("$" + _fmt(precio_prom), "precio promedio por kg despachado (meses con valor)"),
        ("$" + _fmt(valor_total / 1e6, 1) + " M", "valor despachado registrado en el periodo"),
    ]
    if rend:
        kpis.append((_fmt(rend["kg_recuperado_por_tonelada"], 1),
                     f"kg recuperados por tonelada de tierra ({rend['desde']} a {rend['hasta']})"))
    kpis.append((str(sum(hallazgos.values())), "problemas de captura de datos detectados"))
    kpi_html = "".join(f'<div class="kpi"><b>{v}</b><span>{html.escape(t)}</span></div>' for v, t in kpis)

    etapas = {h.tipo: h.detalle for h in lectura.hallazgos if h.tipo.startswith("etapa")}
    lista_hallazgos = "".join(
        f"<li><b>{html.escape(t)}</b>: {html.escape(etapas[t]) if t in etapas else n}</li>"
        for t, n in hallazgos.most_common())
    detalle = "".join(
        f"<li>{html.escape(h.hoja.strip())}{' fila ' + str(h.fila) if h.fila else ''}: "
        f"{html.escape(h.tipo)} — {html.escape(h.detalle)}</li>" for h in lectura.hallazgos[:40])

    tot_html = _tabla(totales.set_index("mes"), {c: _fmt for c in totales.columns if c != "mes"}) \
        if len(totales) else "<p>Sin totales en la hoja.</p>"

    men_vista = men[["dias_operativos", "recuperado_kg", "clasificado_kg", "despacho_kg",
                     "kg_recuperado_por_dia", "precio_promedio_kg", "valor_despacho"]].copy()
    men_vista.columns = ["días op.", "recuperado kg", "clasificado kg", "despachado kg",
                         "kg rec./día", "$ por kg", "valor despachado $"]
    men_html = _tabla(men_vista, {c: _fmt for c in men_vista.columns})

    errores = pred["error_medio_kg"]
    mejor = min(errores, key=errores.get)
    err_html = "".join(f"<tr><td>{html.escape(k)}</td><td>{_fmt(v)} kg</td>"
                       f"<td>{_fmt(100 * v / pred['promedio_real_prueba'])} %</td></tr>"
                       for k, v in errores.items())
    if mejor.startswith("Ingenuo"):
        conclusion_pred = (f"Con {pred['dias_entrenamiento']} días de historia, la producción diaria depende de cosas que la "
                           "base no registra (personas que asistieron, máquina parada, calidad del material), así que ningún "
                           "modelo más complejo supera a la regla simple. La red neuronal no se pone en uso hasta que lo haga: "
                           "el paso para mejorarla es capturar esas variables, no un algoritmo más sofisticado.")
    else:
        ahorro = 100 * (1 - errores[mejor] / errores["Ingenuo (promedio 5 días)"])
        conclusion_pred = (f"Reduce el error {_fmt(ahorro)} % frente a la regla simple. Úselo para planear turnos y despachos, "
                           "y vuelva a evaluarlo cada mes con los datos nuevos.")
    dias_html = ", ".join(f"{d}: {'+' if v >= 0 else ''}{_fmt(v)} kg" for d, v in pred["efecto_dia_semana_kg"].items())

    cartas_html = ""
    for carta, titulo in cartas:
        sen = carta.senales
        r2 = sen["regla"].str.contains("R2").sum() if len(sen) else 0
        r1 = sen["regla"].str.contains("R1").sum() if len(sen) else 0
        lectura_txt = []
        if r1:
            lectura_txt.append(f"{r1} día(s) fuera de límites: pregunte qué pasó esos días.")
        if r2:
            lectura_txt.append(f"{r2} puntos en racha de un mismo lado: el proceso cambió de nivel "
                               "(para bien o para mal); los límites deben recalcularse desde el cambio.")
        if not lectura_txt:
            lectura_txt.append("Sin señales: la variación es la normal del proceso. No reaccione a días sueltos.")
        cartas_html += f'<img alt="{html.escape(titulo)}" src="{grafica_carta(carta, titulo)}">' \
                       f'<p class="nota">{" ".join(lectura_txt)}</p>'
    if precio_carta is not None:
        cartas_html += f'<img alt="precio" src="{grafica_carta(precio_carta, "Precio promedio por kg en cada despacho", "$/kg")}">'

    rend_html = ""
    if rend:
        rend_html = (f"<p>Entre {rend['desde']} y {rend['hasta']} entraron <b>{_fmt(rend['viajes'])} viajes</b> "
                     f"({_fmt(rend['toneladas_tierra'], 1)} t de tierra, densidad media {_fmt(rend['densidad_media'])} kg/m³) "
                     f"y se recuperaron {_fmt(rend['kg_recuperado'])} kg: <b>{_fmt(rend['kg_recuperado_por_tonelada'], 1)} kg "
                     f"por tonelada</b>. Es el indicador más importante del negocio y hoy solo se puede calcular para "
                     f"esas fechas, porque la hoja MATERIA PRIMA no se llenó el resto del periodo.</p>")

    desde = lectura.diario["fecha"].min().date().isoformat()
    hasta = lectura.diario["fecha"].max().date().isoformat()
    doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Cerebro Biosfera</title>
<style>{CSS}</style></head><body><main>
<h1>Cerebro de Biosfera — planta Acopi</h1>
<p class="sub">Generado con la base de datos de planta, registros del {desde} al {hasta}. Uso interno.</p>
<div class="kpis">{kpi_html}</div>

<h2>1. Sentidos: ¿podemos confiar en los datos?</h2>
<p>Antes de mirar resultados, el cerebro revisa cómo se capturaron los datos.</p>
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

<h2>3. Corteza: cartas de control (Shewhart, I-MR)</h2>
<p>Cada punto es un día operativo. Las líneas rojas marcan hasta dónde llega la variación normal del proceso.
Un punto por fuera, o una racha larga a un solo lado, es una <b>señal</b> que merece una pregunta.
Todo lo demás es ruido: reaccionar a él empeora el proceso.</p>
{cartas_html}

<h2>4. Material en proceso</h2>
<p>Si esta curva sube, la planta recupera más rápido de lo que clasifica: se acumula material en el medio
(capital quieto y riesgo de pérdida). Si baja, la mesa está alcanzando lo recuperado.
Ojo: parte de la subida puede ser material clasificado que no se anotó (ver días sin registrar arriba).
Contraste esta curva con un conteo físico del material en bodega.</p>
<img alt="Material en proceso" src="{grafica_wip(wip)}">

<h2>5. Predicción: ¿cuánto recuperamos mañana?</h2>
<p>Se probaron tres modelos en los últimos {pred['dias_prueba']} días operativos, que ninguno vio al aprender
(aprendieron con {pred['dias_entrenamiento']} días).</p>
<table><thead><tr><th>Modelo</th><th>Error medio</th><th>% del promedio</th></tr></thead><tbody>{err_html}</tbody></table>
<img alt="Predicción" src="{grafica_prediccion(pred)}">
<div class="nota">Ganó: <b>{html.escape(mejor)}</b>. {conclusion_pred}</div>
<p>Efecto del día de la semana frente al lunes (modelo lineal): {dias_html}.</p>

<h2>6. Qué hacer esta semana</h2>
<ol>
<li>Corregir en la base los números y fechas guardados como texto, y los años mal digitados.</li>
<li>Llenar todos los días las tres etapas (recuperado, limpio, clasificado), aunque sea cero.</li>
<li>Registrar cada viaje de tierra en MATERIA PRIMA con su peso: sin eso no se puede medir el rendimiento por tonelada.</li>
<li>Agregar a la hoja diaria: personas en mesa, horas de Eddy y trommel funcionando y un campo de novedades.</li>
<li>Revisar las fechas que marcan las cartas de control y anotar la causa de cada señal.</li>
</ol>
</main></body></html>"""
    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write(doc)
    return ruta_salida
