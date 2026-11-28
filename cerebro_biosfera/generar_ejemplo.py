"""
Genera un libro Excel SIMULADO con la misma estructura que la base real de
la planta, para que cualquiera pueda correr el cerebro sin datos privados.
Los valores son inventados; solo imitan el orden de magnitud.
"""
import datetime as dt
import os

import numpy as np


def generar(ruta="salidas/ejemplo_base.xlsx", semilla=7):
    import openpyxl

    rng = np.random.default_rng(semilla)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "DATOS DIARIOS "
    ws.append([None, "*+/"])
    ws.append([None, "FECHA ", "MATERIAL RECUPERADO KG", "MATERIAL LIMPIO KG,",
               "MATERIAL CLASIFICADO KG", "CHATARRA KG ", "DESPACHOS", "VALOR DESPACHO"])
    dia = dt.datetime(2026, 1, 5)
    nivel = 2200.0
    mes = dia.month
    suma = [0.0, 0.0, 0.0, 0.0]
    while dia < dt.datetime(2026, 5, 30):
        if dia.month != mes:
            ws.append([None, None, *[round(x, 1) for x in suma], None, None])
            suma, mes = [0.0, 0.0, 0.0, 0.0], dia.month
        if dia.weekday() == 6:
            ws.append([None, dia, 0, 0, 0, 0, None, None])
        else:
            nivel += 6  # la planta mejora poco a poco
            factor = 0.55 if dia.weekday() == 5 else 1.0
            rec = max(0, rng.normal(nivel, 500) * factor)
            lim = max(0, rec * rng.uniform(0.8, 1.05))
            cla = max(0, lim * rng.uniform(0.85, 1.0))
            cha = max(0, rec * rng.uniform(0.15, 0.25))
            desp, valor = None, None
            if dia.weekday() in (1, 4):
                desp = round(rng.uniform(4000, 7000), 1)
                valor = round(desp * rng.normal(6000, 600), 0)
            ws.append([None, dia, round(rec, 1), round(lim, 1), round(cla, 1), round(cha, 1), desp, valor])
            suma = [s + v for s, v in zip(suma, [rec, lim, cla, cha])]
        dia += dt.timedelta(days=1)

    mp = wb.create_sheet("MATERIA PRIMA")
    mp.append([None, "FECHA ", "RAZON SOCIAL ", "REMSION", "KILOS ", "BOLQ/VOL", "CONDUCTOR ", "PLACA ", "CANTIDAD ", "DENSIDAD"])
    for d in range(5, 17):
        fecha = dt.datetime(2026, 1, d)
        if fecha.weekday() == 6:
            continue
        for _ in range(rng.integers(2, 5)):
            kg = rng.uniform(9000, 14000)
            mp.append([None, fecha, "PROVEEDOR", 0, round(kg), 17, "-", "-", 1, kg / 17])

    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    wb.save(ruta)
    return ruta


if __name__ == "__main__":
    print(generar())
