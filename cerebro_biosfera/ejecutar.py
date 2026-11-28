"""
Cerebro de Biosfera — ejecución completa.

Uso:
    python ejecutar.py "ruta/BASE DE DATOS BIOSFERA.xlsx"
    python ejecutar.py --ejemplo          # con datos simulados

Genera salidas/tablero_biosfera.html y salidas/diario_limpio.csv
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cerebro import indicadores as ind  # noqa: E402
from cerebro import ingesta, prediccion, spc, tablero  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx", nargs="?", help="Base de datos de la planta (.xlsx)")
    ap.add_argument("--ejemplo", action="store_true", help="Usar datos simulados")
    ap.add_argument("--salida", default="salidas")
    args = ap.parse_args()

    if args.ejemplo:
        from generar_ejemplo import generar
        args.xlsx = generar(os.path.join(args.salida, "ejemplo_base.xlsx"))
    if not args.xlsx:
        ap.error("indique la ruta del .xlsx o use --ejemplo")
    os.makedirs(args.salida, exist_ok=True)

    lectura = ingesta.leer_libro(args.xlsx)
    lectura.diario.to_csv(os.path.join(args.salida, "diario_limpio.csv"), index=False)

    men = ind.mensual(lectura.diario)
    ops = ind.diarios_operativos(lectura.diario)
    cartas = [
        (spc.carta_imr(ops["recuperado_kg"].where(ops["recuperado_kg"] > 0), "recuperado"),
         "Material recuperado por día (kg)"),
        (spc.carta_imr(ops["clasificado_kg"].where(ops["clasificado_kg"] > 0), "clasificado"),
         "Material clasificado por día (kg)"),
    ]
    precio = ind.precio_por_despacho(lectura.diario)
    precio_carta = spc.carta_imr(precio, "precio") if len(precio) >= 8 else None
    wip = ind.inventario_en_proceso(lectura.diario)
    pred = prediccion.evaluar(ops[ops["recuperado_kg"] > 0])
    rend = ind.rendimiento_tierra(lectura.diario, lectura.materia_prima)
    totales = ingesta.comparar_totales(lectura)

    ruta = tablero.generar(lectura, men, cartas, precio_carta, wip, pred, rend, totales,
                           os.path.join(args.salida, "tablero_biosfera.html"))

    print(f"Días leídos: {len(lectura.diario)}  |  problemas de datos: {len(lectura.hallazgos)}")
    for c, _ in cartas:
        print("  ", c.resumen)
    print("Error de predicción (kg):", {k: round(v) for k, v in pred["error_medio_kg"].items()})
    if rend:
        print(f"Rendimiento: {rend['kg_recuperado_por_tonelada']:.1f} kg recuperados por tonelada de tierra")
    print("Tablero:", ruta)


if __name__ == "__main__":
    main()
