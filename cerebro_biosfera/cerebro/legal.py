"""
HEMISFERIO LEGAL Y DE CUMPLIMIENTO — pendientes con semáforo.

Fuente: datos/privado/pendientes_legales.csv (una fila por pendiente), que se
alimenta de actas de inspección, cartas de entidades y correos.
Columnas: tema, fuente, fecha_origen, fecha_limite, accion, responsable, estado
(estado: abierto | por verificar | cerrado).
"""
from __future__ import annotations

import datetime as dt
import html

import pandas as pd


def leer(ruta_csv: str) -> pd.DataFrame:
    d = pd.read_csv(ruta_csv, parse_dates=["fecha_origen", "fecha_limite"]).fillna({"responsable": "", "estado": "abierto"})
    return d


def semaforo(fila, hoy: dt.date) -> tuple[str, str]:
    if str(fila["estado"]).lower() == "cerrado":
        return "verde", "Cerrado"
    lim = fila["fecha_limite"]
    if pd.notna(lim):
        dias = (lim.date() - hoy).days
        if dias < 0:
            return "rojo", f"Vencido hace {-dias} días"
        if dias <= 30:
            return "amarillo", f"Vence en {dias} días"
    antig = (hoy - fila["fecha_origen"].date()).days if pd.notna(fila["fecha_origen"]) else 0
    if antig > 90:
        return "rojo", f"Abierto hace {antig} días"
    return "amarillo", f"Abierto hace {antig} días" if antig else "Abierto"


def seccion_html(d: pd.DataFrame, hoy: dt.date | None = None) -> str:
    hoy = hoy or dt.date.today()
    colores = {"rojo": "#c0392b", "amarillo": "#d4a017", "verde": "#2d6a4f"}
    filas, cuenta = [], {"rojo": 0, "amarillo": 0, "verde": 0}
    for _, f in d.iterrows():
        c, txt = semaforo(f, hoy)
        cuenta[c] += 1
        filas.append(
            f'<tr><td><span style="display:inline-block;width:10px;height:10px;border-radius:50%;'
            f'background:{colores[c]};margin-right:6px"></span>{html.escape(txt)}</td>'
            f'<td style="text-align:left;white-space:normal">{html.escape(f["tema"])}</td>'
            f'<td style="text-align:left;white-space:normal">{html.escape(f["accion"])}</td>'
            f'<td style="text-align:left;white-space:normal">{html.escape(f["fuente"])}</td>'
            f'<td>{html.escape(f["responsable"]) or "—"}</td></tr>')
    return (f"<h2>Legal y cumplimiento</h2>"
            f"<p>{cuenta['rojo']} en rojo, {cuenta['amarillo']} en amarillo, {cuenta['verde']} cerrados. "
            f"Rojo: vencido o abierto hace más de 90 días. Se actualiza en <code>datos/privado/pendientes_legales.csv</code>; "
            f"asigne un responsable a cada fila.</p>"
            f"<table><thead><tr><th>Estado</th><th>Pendiente</th><th>Acción</th><th>Fuente</th><th>Responsable</th></tr></thead>"
            f"<tbody>{''.join(filas)}</tbody></table>")
