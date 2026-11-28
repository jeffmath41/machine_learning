"""
Experimento 3 — La capa oculta de carne y hueso: la red informal.

Escena de negocio (Capítulo 3):
  El organigrama dice quién manda. La red informal dice a quién se le
  pregunta. Krackhardt y Hanson (HBR, 1993) propusieron mapearla con
  preguntas sencillas: "¿a quién acude cuando necesita un consejo?".

Este script toma una encuesta de ese tipo (DATOS FICTICIOS de ejemplo:
personas y cargos inventados) y calcula, sin librerías externas:
  - Cuántas personas acuden a cada quien (popularidad como consejero).
  - "Intermediación": cuántas rutas de consejo pasan por esa persona.
    Si esa persona se va, la información deja de llegar.

Para usarlo en su empresa: cambie el diccionario CONSULTA_A por las
respuestas reales de su equipo (con su permiso y de forma anónima si es
posible).

Ejecutar:  python 03_red_informal.py
"""
from collections import deque
from itertools import permutations

ORGANIGRAMA = {
    "Gerente": "Gerencia",
    "Jefe de planta": "Operaciones",
    "Operaria A": "Operaciones",
    "Operario B": "Operaciones",
    "Conductor": "Logística",
    "Auxiliar logística": "Logística",
    "Contadora": "Finanzas",
    "Comercial": "Comercial",
}

# "¿A quién acude cuando tiene una duda de trabajo?" (ficticio)
CONSULTA_A = {
    "Gerente": ["Contadora", "Operaria A"],
    "Jefe de planta": ["Operaria A"],
    "Operaria A": ["Conductor"],
    "Operario B": ["Operaria A"],
    "Conductor": ["Operaria A", "Auxiliar logística"],
    "Auxiliar logística": ["Conductor"],
    "Contadora": ["Gerente"],
    "Comercial": ["Operaria A", "Gerente"],
}


def rutas_mas_cortas(origen, destino, grafo):
    """Todas las rutas más cortas de origen a destino (búsqueda en anchura)."""
    rutas, cola, mejor = [], deque([[origen]]), None
    while cola:
        ruta = cola.popleft()
        if mejor is not None and len(ruta) > mejor:
            break
        nodo = ruta[-1]
        if nodo == destino:
            mejor = len(ruta)
            rutas.append(ruta)
            continue
        for vecino in grafo.get(nodo, []):
            if vecino not in ruta:
                cola.append(ruta + [vecino])
    return rutas


def intermediacion(grafo):
    """Versión simple de la 'centralidad de intermediación' (betweenness)."""
    puntaje = {p: 0.0 for p in grafo}
    for a, b in permutations(grafo, 2):
        rutas = rutas_mas_cortas(a, b, grafo)
        for ruta in rutas:
            for intermedio in ruta[1:-1]:
                puntaje[intermedio] += 1 / len(rutas)
    return puntaje


if __name__ == "__main__":
    recibe = {p: 0 for p in CONSULTA_A}
    for persona, consulta in CONSULTA_A.items():
        for c in consulta:
            recibe[c] += 1

    inter = intermediacion(CONSULTA_A)
    print(f"{'Persona':20s} {'Área':12s} {'Le consultan':>12s} {'Intermediación':>15s}")
    for p in sorted(CONSULTA_A, key=lambda p: -inter[p]):
        print(f"{p:20s} {ORGANIGRAMA[p]:12s} {recibe[p]:12d} {inter[p]:15.1f}")

    clave = max(inter, key=inter.get)
    print(f"\nLectura: en el organigrama, '{clave}' es una persona más de {ORGANIGRAMA[clave]}.")
    print("En la red real, por ella pasa buena parte de lo que la empresa 'sabe'.")
    print("Es una neurona oculta: si se va sin que nadie lo haya notado, la empresa olvida.")
