"""
Cerebro de Biosfera — ejecución completa.

Uso:
    python ejecutar.py "BASE DE DATOS BIOSFERA.xlsx" \
        --volquetas "Relación Volquetas.xlsx" --flujo "FLUJO DE CAJA BIOSFERA 2026.xlsx"
    python ejecutar.py --ejemplo          # con datos simulados

Solo la base es obligatoria; volquetas y flujo de caja agregan rendimiento
de la tierra y finanzas. Genera salidas/tablero_biosfera.html y
salidas/diario_limpio.csv
"""
import argparse
import os
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore", module="openpyxl")

from cerebro import alertas as al  # noqa: E402
from cerebro import finanzas  # noqa: E402
from cerebro import indicadores as ind  # noqa: E402
from cerebro import economia, ingesta, legal, prediccion, presupuesto, spc, tablero, ventas  # noqa: E402


def mejor_prediccion(ops, lectura):
    """Prueba la predicción con y sin las variables de contexto y se queda con la que más mejora a la regla simple."""
    variantes = [("base", None, None, None)]
    if len(lectura.asistencia):
        variantes.append(("personas", lectura.asistencia, None, lectura.asistencia["fecha"].min()))
    if len(lectura.materia_prima):
        desde = lectura.materia_prima["fecha"].sort_values().iloc[min(30, len(lectura.materia_prima) - 1)]
        variantes.append(("tierra", None, lectura.materia_prima, desde))
    mejor, mejor_ganancia = None, -1e9
    for nombre, asis, mp, desde in variantes:
        o = prediccion.agregar_contexto(ops, asis, mp, desde)
        if len(o) < 60:
            continue
        r = prediccion.evaluar(o)
        e = r["error_medio_kg"]
        ganancia = 1 - min(e.values()) / e["Ingenuo (promedio 5 días)"]
        if ganancia > mejor_ganancia:
            mejor, mejor_ganancia = r, ganancia
    return mejor


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xlsx", nargs="?", help="Base de datos de la planta (.xlsx)")
    ap.add_argument("--volquetas", help="Relación de volquetas (.xlsx, hoja 'Ingreso Tierra')")
    ap.add_argument("--flujo", help="Flujo de caja (.xlsx)")
    ap.add_argument("--entradas", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "privado", "entradas_cimetales.csv"),
                    help="Entradas de almacén del comprador (.csv, ver cerebro/ventas.py)")
    ap.add_argument("--ejemplo", action="store_true", help="Usar datos simulados")
    ap.add_argument("--salida", default="salidas")
    args = ap.parse_args()

    os.makedirs(args.salida, exist_ok=True)
    if args.ejemplo:
        from generar_ejemplo import generar
        args.xlsx = generar(os.path.join(args.salida, "ejemplo_base.xlsx"))
    if not args.xlsx:
        ap.error("indique la ruta del .xlsx o use --ejemplo")

    lectura = ingesta.leer_libro(args.xlsx, args.volquetas)
    lectura.diario.to_csv(os.path.join(args.salida, "diario_limpio.csv"), index=False)

    men = ind.mensual(lectura.diario, lectura.materia_prima, lectura.asistencia)
    ops = ind.diarios_operativos(lectura.diario)
    cartas = [
        (spc.carta_imr(ops["recuperado_kg"].where(ops["recuperado_kg"] > 0), "recuperado"),
         "Material recuperado por día (kg)"),
        (spc.carta_imr(ops["clasificado_kg"].where(ops["clasificado_kg"] > 0), "clasificado"),
         "Material clasificado por día (kg)"),
    ]
    precio = ind.precio_por_despacho(lectura.diario)
    precio_carta = spc.carta_imr(precio, "precio", base=min(30, len(precio))) if len(precio) >= 8 else None
    wip = ind.inventario_en_proceso(lectura.diario)
    pred = mejor_prediccion(ops[ops["recuperado_kg"] > 0], lectura)
    rend = ind.rendimiento_tierra(lectura.diario, lectura.materia_prima)
    totales = ingesta.comparar_totales(lectura)

    fin = cat = None
    if args.flujo:
        flujo = finanzas.leer_flujo(args.flujo)
        fin, cat = finanzas.resumen_mensual(flujo), finanzas.egresos_por_categoria(flujo)
    alu = dec = None
    ventas_html = ""
    if args.entradas and os.path.exists(args.entradas) and not args.ejemplo:
        ent = ventas.leer_entradas(args.entradas)
        kg, val, precio_fam = ventas.mensual_por_familia(ent)
        meses = list(kg.index)
        dec = ventas.descomposicion_precio(ent, meses[1:3], meses[-2:])
        conc = ventas.conciliar_con_base(ent, lectura.diario)
        alu = ventas.alerta_aluminio(ent, conc)
        nota = os.path.join(os.path.dirname(args.entradas), "nota_aluminio.txt")
        if alu and os.path.exists(nota):
            alu["nota"] = open(nota, encoding="utf-8").read().strip()
        medido = os.path.join(os.path.dirname(args.entradas), "aluminio_medido.json")
        if alu and os.path.exists(medido):
            import json
            alu["medido"] = json.load(open(medido, encoding="utf-8"))
        ventas_html = tablero.seccion_ventas(val, precio_fam, kg, dec, conc, alu, ventas.validar(ent))
        conc.to_csv(os.path.join(args.salida, "conciliacion_despachos.csv"), index=False)
    economia_html, esc = "", None
    if fin is not None and len(fin) >= 4 and dec:
        t_eco = economia.tabla_mensual(men, fin, cat)
        ref = [m for m in t_eco.index if t_eco.loc[m, "dias_operativos"] >= 15][:4]
        esc = economia.escenarios(t_eco, ref, dec["precio_actual"] / dec["precio_base"])
        economia_html = tablero.seccion_economia(t_eco, esc)
    presupuesto_html = ""
    ruta_plan = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "privado", "presupuesto_ordinario.json")
    if fin is not None and len(fin) >= 4 and os.path.exists(ruta_plan) and not args.ejemplo:
        meses_plan = [m for m in fin.index if men.loc[m, "dias_operativos"] >= 15][:4]
        comp = presupuesto.comparar(presupuesto.leer(ruta_plan), men, fin, cat, meses_plan)
        presupuesto_html = tablero.seccion_presupuesto(comp)
    alertas = al.generar(men, fin, alu, dec, esc, cat)
    ruta_legal = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "privado", "pendientes_legales.csv")
    legal_html = legal.seccion_html(legal.leer(ruta_legal)) if os.path.exists(ruta_legal) and not args.ejemplo else ""

    ruta = tablero.generar(lectura, men, cartas, precio_carta, wip, pred, rend, totales,
                           os.path.join(args.salida, "tablero_biosfera.html"),
                           alertas=alertas, fin=fin, cat=cat, ventas_html=ventas_html, legal_html=legal_html, economia_html=economia_html, presupuesto_html=presupuesto_html)

    print(f"Días leídos: {len(lectura.diario)}  |  problemas de datos: {len(lectura.hallazgos)}")
    for a in alertas:
        print(f"  [{a['nivel']}] {a['titulo']}")
    print("Predicción con:", pred.get("variables") or "solo historia",
          {k: round(v) for k, v in pred["error_medio_kg"].items()})
    if rend:
        print(f"Rendimiento: {rend['kg_recuperado_por_tonelada']:.1f} kg recuperados por tonelada de tierra")
    print("Tablero:", ruta)


if __name__ == "__main__":
    main()
