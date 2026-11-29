"""
Genera el grafo y las secciones automáticas de SINTESIS.md a partir de grafo.json.
Implementa los requisitos RF1-RF8 de SPEC.md.

Uso:  python sintesis/generar.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TIPOS_REL = {
    "causa": ({"mejorable"}, {"mejorable"}),
    "impide": ({"mejorable"}, {"mejorable", "accion"}),
    "mitiga": ({"fortaleza"}, {"mejorable"}),
    "habilita": ({"fortaleza"}, {"accion"}),
    "resuelve": ({"accion"}, {"mejorable"}),
}
# RF8: nombres de personas que no pueden aparecer (lista privada, fuera de git).
_RUTA_NOMBRES = AQUI.parent / "datos" / "privado" / "nombres_prohibidos.txt"
NOMBRES_PROHIBIDOS = ([x.strip() for x in _RUTA_NOMBRES.read_text(encoding="utf-8").splitlines() if x.strip()]
                      if _RUTA_NOMBRES.exists() else [])


class ErrorSpec(Exception):
    pass


def cargar():
    return json.loads((AQUI / "grafo.json").read_text(encoding="utf-8"))


def validar(g):
    errores = []
    nodos = {n["id"]: n for n in g["nodos"]}
    hemis = {i for i, n in nodos.items() if n["tipo"] == "hemisferio"}
    for n in g["nodos"]:
        t = n["tipo"]
        if t == "hemisferio":
            continue
        if n.get("hemisferio") not in hemis:
            errores.append(f"{n['id']}: hemisferio inválido")
        if len(n["titulo"]) > 60:
            errores.append(f"{n['id']}: título de más de 60 caracteres")
        if not n.get("fuentes"):
            errores.append(f"{n['id']}: sin fuentes (CA2)")
        if t in ("fortaleza", "mejorable"):
            if not n.get("evidencia") or not re.search(r"\d", n["evidencia"]):
                errores.append(f"{n['id']}: evidencia sin cifra (CA2)")
            if n.get("certeza") not in ("confirmado", "estimado", "por verificar"):
                errores.append(f"{n['id']}: certeza inválida")
        if t == "mejorable" and n.get("severidad") not in (1, 2, 3, 4, 5):
            errores.append(f"{n['id']}: severidad 1-5 requerida")
        if t == "accion" and n.get("prioridad") not in (1, 2, 3):
            errores.append(f"{n['id']}: prioridad 1-3 requerida")
        texto = json.dumps(n, ensure_ascii=False)
        for nombre in NOMBRES_PROHIBIDOS:
            if re.search(rf"\b{re.escape(nombre)}\b", texto):
                errores.append(f"{n['id']}: contiene un nombre de persona ({nombre}) (RF8)")
    for a in g["aristas"]:
        if a["de"] not in nodos or a["a"] not in nodos:
            errores.append(f"arista {a}: nodo inexistente (RF3)")
            continue
        origen, destino = TIPOS_REL.get(a["rel"], (set(), set()))
        if nodos[a["de"]]["tipo"] not in origen or nodos[a["a"]]["tipo"] not in destino:
            errores.append(f"arista {a['de']}-{a['rel']}->{a['a']}: tipos no permitidos (RF3)")
    resueltos = {a["a"] for a in g["aristas"] if a["rel"] == "resuelve"}
    for n in g["nodos"]:
        if n["tipo"] == "mejorable" and n["severidad"] >= 4 and n["id"] not in resueltos:
            errores.append(f"{n['id']}: severidad {n['severidad']} sin acción que lo resuelva (RF2)")
    if errores:
        raise ErrorSpec("\n".join(errores))
    return nodos


def ruta_critica(g, nodos):
    """RF7: cadena de 'causa' más larga que termina en el mejorable financiero más severo."""
    causa = {}
    for a in g["aristas"]:
        if a["rel"] in ("causa", "impide") and nodos[a["a"]]["tipo"] == "mejorable":
            causa.setdefault(a["a"], []).append(a["de"])
    fin = max((n for n in nodos.values() if n["tipo"] == "mejorable" and n["hemisferio"] == "H5"),
              key=lambda n: (n["severidad"], n.get("impacto_cop") or 0))["id"]

    def mas_larga(nodo, visitados):
        mejores = [nodo]
        for p in causa.get(nodo, []):
            if p not in visitados:
                c = mas_larga(p, visitados | {p}) + [nodo]
                if len(c) > len(mejores) or (len(c) == len(mejores) and
                                             (nodos[c[0]].get("impacto_cop") or 0) > (nodos[mejores[0]].get("impacto_cop") or 0)):
                    mejores = c
        return mejores

    camino = mas_larga(fin, {fin})
    return camino, {(camino[i], camino[i + 1]) for i in range(len(camino) - 1)}


def _color(n):
    if n["tipo"] == "fortaleza":
        return "#2d6a4f", "#d8f3dc"
    if n["tipo"] == "accion":
        return "#1d4e89", "#dbe9f6"
    if n["tipo"] == "mejorable":
        return ("#9d0208", "#ffccd5") if n["severidad"] >= 4 else ("#bc6c25", "#fde4cf")
    return "#495057", "#f1f3f5"


def _etq(n):
    pesos = f"\\n≈ ${n['impacto_cop'] / 1e6:,.0f} M".replace(",", ".") if n.get("impacto_cop") else ""
    marca = " (est.)" if n.get("certeza") == "estimado" else (" (por verificar)" if n.get("certeza") == "por verificar" else "")
    return f"{n['id']}. {n['titulo']}{pesos}{marca}".replace('"', "'")


def dot(g, nodos, camino, aristas_criticas):
    estilos = {"causa": 'color="#9d0208"', "impide": 'color="#9d0208", style=dashed',
               "mitiga": 'color="#2d6a4f", style=dotted', "habilita": 'color="#2d6a4f", style=dashed',
               "resuelve": 'color="#1d4e89"'}
    lineas = ['digraph Biosfera {', '  graph [rankdir=LR, newrank=true, fontname="Helvetica", fontsize=11, nodesep=0.25, ranksep=0.9, '
              'label="Biosfera - fortalezas (verde), puntos mejorables (rojo/naranja) y acciones (azul). '
              f'Corte {cargar()["meta"]["fecha_corte"]}", labelloc=t];',
              '  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=10];',
              '  edge [fontname="Helvetica", fontsize=8, arrowsize=0.7];']
    for h in [n for n in nodos.values() if n["tipo"] == "hemisferio"]:
        miembros = [n for n in nodos.values() if n.get("hemisferio") == h["id"]]
        if not miembros:
            continue
        lineas.append(f'  subgraph cluster_{h["id"]} {{ label="{h["id"]}. {h["titulo"]}"; style="rounded"; color="#adb5bd"; fontsize=11;')
        for n in miembros:
            borde, fondo = _color(n)
            grosor = 3 if n["id"] in camino else 1
            lineas.append(f'    {n["id"]} [label="{_etq(n)}", color="{borde}", fillcolor="{fondo}", penwidth={grosor}];')
        lineas.append("  }")
    for a in g["aristas"]:
        extra = ", penwidth=3" if (a["de"], a["a"]) in aristas_criticas else ""
        lineas.append(f'  {a["de"]} -> {a["a"]} [label="{a["rel"]}", {estilos[a["rel"]]}{extra}];')
    lineas.append("}")
    return "\n".join(lineas)


def mermaid(g, nodos, camino):
    flechas = {"causa": "-->", "impide": "-.->", "mitiga": "-.->", "habilita": "-.->", "resuelve": "==>"}
    m = ["```mermaid", "flowchart LR"]
    for h in [n for n in nodos.values() if n["tipo"] == "hemisferio"]:
        miembros = [n for n in nodos.values() if n.get("hemisferio") == h["id"]]
        if not miembros:
            continue
        m.append(f'  subgraph {h["id"]}["{h["titulo"]}"]')
        for n in miembros:
            m.append(f'    {n["id"]}["{_etq(n).replace(chr(92) + "n", "<br/>")}"]')
        m.append("  end")
    for a in g["aristas"]:
        m.append(f'  {a["de"]} {flechas[a["rel"]]}|{a["rel"]}| {a["a"]}')
    m += ["  classDef fortaleza fill:#d8f3dc,stroke:#2d6a4f,color:#1b4332;",
          "  classDef grave fill:#ffccd5,stroke:#9d0208,color:#590d22;",
          "  classDef medio fill:#fde4cf,stroke:#bc6c25,color:#5c3a1e;",
          "  classDef accion fill:#dbe9f6,stroke:#1d4e89,color:#0b2545;",
          "  classDef critico stroke-width:4px;"]
    for clase, filtro in [("fortaleza", lambda n: n["tipo"] == "fortaleza"),
                          ("grave", lambda n: n["tipo"] == "mejorable" and n["severidad"] >= 4),
                          ("medio", lambda n: n["tipo"] == "mejorable" and n["severidad"] < 4),
                          ("accion", lambda n: n["tipo"] == "accion")]:
        ids = [n["id"] for n in nodos.values() if filtro(n)]
        if ids:
            m.append(f"  class {','.join(ids)} {clase};")
    m.append(f"  class {','.join(camino)} critico;")
    m.append("```")
    return "\n".join(m)


def tabla_acciones(g, nodos):
    resuelve = {}
    for a in g["aristas"]:
        if a["rel"] == "resuelve":
            resuelve.setdefault(a["de"], []).append(nodos[a["a"]])
    filas = []
    for n in nodos.values():
        if n["tipo"] != "accion":
            continue
        probs = resuelve.get(n["id"], [])
        pesos = sum(p.get("impacto_cop") or 0 for p in probs)
        sev = max((p["severidad"] for p in probs), default=0)
        filas.append((n["prioridad"], -sev, -pesos, n, probs, pesos))
    filas.sort(key=lambda f: f[:3])
    out = ["| Prioridad | Acción | Resuelve | Severidad máx. | Pesos en juego | Responsable |",
           "|:---:|---|---|:---:|---:|---|"]
    for prio, _, _, n, probs, pesos in filas:
        p = f"≈ ${pesos / 1e6:,.0f} M".replace(",", ".") if pesos else "—"
        out.append(f"| {prio} | **{n['id']}.** {n['titulo']} — {n['detalle']} | "
                   f"{', '.join(x['id'] for x in probs)} | {max((x['severidad'] for x in probs), default='—')} | "
                   f"{p} | {n.get('responsable') or 'por asignar'} |")
    return "\n".join(out)


def reemplazar(texto, marca, contenido):
    patron = re.compile(rf"(<!-- {marca}:INICIO -->)(.*?)(<!-- {marca}:FIN -->)", re.S)
    if not patron.search(texto):
        raise ErrorSpec(f"SINTESIS.md no tiene los marcadores {marca} (RF5/RF6)")
    return patron.sub(lambda m: f"{m.group(1)}\n{contenido}\n{m.group(3)}", texto)


def main():
    g = cargar()
    try:
        nodos = validar(g)
    except ErrorSpec as e:
        print("La spec no se cumple:\n" + str(e))
        sys.exit(1)
    camino, criticas = ruta_critica(g, nodos)

    d = dot(g, nodos, camino, criticas)
    (AQUI / "grafo_biosfera.dot").write_text(d, encoding="utf-8")
    for fmt in ("svg", "png"):
        args = ["dot", f"-T{fmt}", str(AQUI / "grafo_biosfera.dot"), "-o", str(AQUI / f"grafo_biosfera.{fmt}")]
        if fmt == "png":
            args.insert(2, "-Gdpi=130")
        subprocess.run(args, check=True)

    sintesis = AQUI / "SINTESIS.md"
    texto = sintesis.read_text(encoding="utf-8")
    texto = reemplazar(texto, "GRAFO", mermaid(g, nodos, camino))
    texto = reemplazar(texto, "TABLA", tabla_acciones(g, nodos))
    texto = reemplazar(texto, "RUTA", "**Ruta crítica (borde grueso en el grafo):** " + " → ".join(
        f"{i} ({nodos[i]['titulo']})" for i in camino))
    sintesis.write_text(texto, encoding="utf-8")

    conteo = {t: sum(1 for n in nodos.values() if n["tipo"] == t) for t in ("fortaleza", "mejorable", "accion")}
    print(f"OK: {conteo['fortaleza']} fortalezas, {conteo['mejorable']} mejorables, {conteo['accion']} acciones, "
          f"{len(g['aristas'])} aristas. Ruta crítica: {' -> '.join(camino)}")


if __name__ == "__main__":
    main()
