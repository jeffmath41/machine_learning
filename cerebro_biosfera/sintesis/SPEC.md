# SPEC — Síntesis de la operación de Biosfera y grafo de fortalezas y mejoras

> Spec-driven development: este documento define **qué** se construye, **con qué datos** y **cómo se acepta**.
> La implementación (`grafo.json`, `generar.py`, `SINTESIS.md`, `grafo_biosfera.svg`) debe cumplirlo.
> Si cambia el negocio, se cambia primero la spec, luego los datos y por último se regenera.

| Campo | Valor |
|---|---|
| Versión | 1.20 (fuentes S1–S24: planta, app, banco, comprador, chats, correo y Drive de administración) |
| Fecha | 2026-11-29 |
| Alcance | Biosfera S.A.S. E.S.P., planta de Acopi (Yumbo) |
| Periodo de datos | Diciembre 2025 – noviembre 2026 |
| Dueño | Gerencia |
| Estado | Implementado y en actualización semanal |

---

## 1. Objetivo

Dar a la gerencia y a los socios **una sola vista** de cómo está el negocio:

1. Un documento Markdown (`SINTESIS.md`) que se lea en 10 minutos y diga qué funciona, qué no, cuánto pesa cada cosa y qué hacer.
2. Un grafo (`grafo_biosfera.svg` + diagrama Mermaid dentro del MD) que muestre **cómo se conectan** fortalezas, puntos mejorables y acciones: qué problema causa cuál, qué fortaleza mitiga qué, qué acción resuelve qué.

**Pregunta que debe responder:** *¿Dónde está el dinero que se está perdiendo y qué palanca lo recupera primero?*

## 2. Fuera de alcance

- CITS, Ser Ecológicos, SavIA y la planta BSF (fase 2: mismo modelo, nuevos nodos).
- Datos personales: ningún nombre de trabajador, cédula ni salario individual aparece en la síntesis ni en el grafo.
- Recomendaciones legales o tributarias definitivas (se señalan pendientes, no se dictaminan).

## 3. Fuentes de datos (trazabilidad obligatoria)

Cada afirmación cuantitativa de la síntesis debe citar una de estas fuentes por su código.

| Código | Fuente | Ubicación |
|---|---|---|
| S1 | Base de datos de planta (DATOS DIARIOS, ASISTENCIA, MATERIA PRIMA) | Drive administrativo@ |
| S2 | Relación de volquetas (ingreso de tierra) | Drive administrativo@ |
| S3 | Flujo de caja bancario 2026 | Drive administrativo@ |
| S4 | Entradas de almacén de C.I. Metales La Unión (37 entradas, 234 líneas validadas) | Correo gerencia@ → `datos/privado/entradas_cimetales.csv` |
| S5 | Tablero del cerebro (cartas de control, conciliación, predicción) | `cerebro_biosfera/salidas/` |
| S6 | Acta IVC Secretaría de Salud de Yumbo (5-may-2026) | Archivo cargado |
| S7 | Correos y cartas de entidades (DIAN, Nueva EPS, MinTrabajo) | Correo gerencia@ / archivos |
| S8 | Relación de cuentas por pagar y caja menor | Archivos cargados (corte aprox. abr–oct 2026) |
| S9 | Licencia ambiental CVC y Plan de Saneamiento 01-PL-25 | Drive gerencia@ |
| S10 | Costos de importación del separador Eddy current | Drive gerencia@ |
| S12 | Análisis de costos Biosfera (presupuesto de la operación ordinaria) | Archivo cargado → `datos/privado/presupuesto_ordinario.json` |
| S24 | Notificaciones del banco (Banco Caja Social, cuenta *5034, 31-ago a 27-nov-2026) | Mensajes enviados por gerencia → `datos/privado/banco_5034_movimientos.csv` |
| S23 | Correo de administrativo@ (sep–nov 2026): DIAN, seguridad social, MinTrabajo, CAM, Sidoc, cotizaciones | Correo administrativo@; solo hechos de negocio |
| S22 | Tiquetes de báscula de Sidoc enviados por correo (ingreso de tierra) | Correo gerencia@ |
| S21 | App de captura de planta (AppSheet «BIOSFERA 2026»: clasificación por material, producción, maquinaria, tierra) y contratos de clasificación | Drive administrativo@ |
| S20 | Facturas de compra causadas en el software contable (carpeta de Drive de administrativo@) | Drive administrativo@ |
| S19 | Chat de WhatsApp del grupo de operación del CAM (may–nov 2026) | Archivo cargado; solo hechos de operación, sin nombres ni datos personales |
| S18 | Chat de WhatsApp del grupo del equipo de planta (may–nov 2026) | Archivo cargado; solo hechos de operación, sin nombres, teléfonos ni documentos |
| S17 | Chat de WhatsApp con la administración de Biosfera (may–nov 2026) | Archivo cargado; solo hechos de negocio |
| S16 | Chat de WhatsApp del grupo "Gerencia corporaciones" (mar–nov 2026) | Archivo cargado; solo hechos de negocio |
| S15 | Información directa de gerencia en la conversación (29-nov-2026) | Conversación; cifras en datos privados |
| S14 | Chats de WhatsApp del director técnico y de contabilidad Corporación/CITS (ago–nov 2026) | Archivos cargados; solo hechos de negocio |
| S13 | Chat de WhatsApp del grupo "Contabilidad Biosfera" y soportes de pago adjuntos (may-2026) | Archivo cargado; solo montos y conceptos |
| S11 | Chat de WhatsApp del grupo "Gerencia Biosfera" (may–nov 2026) | Archivo cargado; solo hechos de negocio, sin nombres de personas |

## 4. Modelo de datos del grafo

Fuente única de verdad: `grafo.json`. Nada del grafo se escribe a mano en el MD ni en el SVG.

### 4.1 Nodos

| Campo | Tipo | Regla |
|---|---|---|
| `id` | texto | `F#` fortaleza, `M#` mejorable, `A#` acción, `H#` hemisferio |
| `tipo` | enum | `hemisferio` \| `fortaleza` \| `mejorable` \| `accion` |
| `hemisferio` | id `H#` | Obligatorio para F, M y A |
| `titulo` | texto ≤ 60 car. | Lo que se lee en el grafo |
| `detalle` | texto | Una o dos frases |
| `evidencia` | texto | Dato concreto con cifra |
| `fuentes` | lista de `S#` | Mínimo una |
| `severidad` | 1–5 | Solo M: 5 = pérdida de dinero o riesgo legal inmediato |
| `impacto_cop` | número o null | Pesos en juego, si se puede estimar |
| `certeza` | `confirmado` \| `estimado` \| `por verificar` | Obligatorio para F y M |
| `prioridad` | 1–3 | Solo A: 1 = esta semana |
| `responsable` | texto | Solo A; vacío = "por asignar" |

Hemisferios (del mapa "Cerebro Central de Biosfera"): H1 Legal y ambiental, H2 Logística de entrada, H3 Planta y procesamiento, H4 Comercial y ventas, H5 Finanzas, H6 Talento humano, H7 Datos y sistemas.

### 4.2 Aristas

| Relación | De → A | Significado |
|---|---|---|
| `causa` | M → M | Un problema produce o agrava otro |
| `impide` | M → M/A | Un problema impide verificar o ejecutar algo |
| `mitiga` | F → M | Una fortaleza reduce un problema |
| `habilita` | F → A | Una fortaleza hace posible una acción |
| `resuelve` | A → M | Una acción ataca un problema |
| `pertenece` | F/M/A → H | Implícita por el campo `hemisferio` |

## 5. Requisitos funcionales

| ID | Requisito |
|---|---|
| RF1 | `generar.py` valida `grafo.json` contra las reglas de §4 y falla con mensaje claro si algo no cumple. |
| RF2 | Todo `M` con severidad ≥ 4 tiene al menos una acción (`A`) que lo `resuelve`. |
| RF3 | Toda arista apunta a nodos existentes y respeta los tipos de §4.2. |
| RF4 | `generar.py` produce `grafo_biosfera.dot`, `grafo_biosfera.svg` y `grafo_biosfera.png` (Graphviz) con colores por tipo: verde fortaleza, rojo/naranja mejorable según severidad, azul acción. |
| RF5 | `generar.py` produce un bloque Mermaid y lo inserta en `SINTESIS.md` entre los marcadores `<!-- GRAFO:INICIO -->` y `<!-- GRAFO:FIN -->`. |
| RF6 | `generar.py` produce la tabla de priorización (acciones ordenadas por prioridad y por pesos en juego de los problemas que resuelven) entre `<!-- TABLA:INICIO -->` y `<!-- TABLA:FIN -->`. |
| RF7 | La "ruta crítica" del grafo (cadena de `causa` que termina en el problema financiero de mayor severidad) se resalta con borde grueso. |
| RF8 | Ningún nodo contiene nombres de personas naturales ni datos personales. |

## 6. Requisitos del documento `SINTESIS.md`

1. **Resumen ejecutivo** de máximo 8 líneas con la respuesta a la pregunta del §1.
2. **Cifras clave** en una tabla (producción, rendimiento, precio, ventas, caja, deuda), cada una con su fuente.
3. **Fortalezas** y **puntos mejorables**, agrupados por hemisferio, con evidencia y certeza.
4. **Grafo** (Mermaid generado) + enlace al SVG.
5. **Cadenas causales**: 2 a 4 historias que expliquen cómo un problema lleva a otro.
6. **Plan de acción priorizado** (tabla generada).
7. **Qué datos faltan** para pasar de "estimado" a "confirmado".
8. **Cómo se actualiza** (referencia a esta spec y a `generar.py`).

## 7. Criterios de aceptación

- [ ] CA1 `python sintesis/generar.py` termina sin errores y regenera MD, DOT, SVG y PNG.
- [ ] CA2 El 100 % de F y M tiene `evidencia` con cifra y al menos una `fuente`.
- [ ] CA3 El 100 % de M con severidad ≥ 4 tiene acción que lo resuelve (RF2).
- [ ] CA4 Las cifras del MD coinciden con el tablero del cerebro (S5) a la fecha de corte.
- [ ] CA5 Ninguna cifra estimada se presenta como confirmada.
- [ ] CA6 `grep` de nombres de trabajadores sobre los entregables devuelve cero coincidencias.
- [ ] CA7 El MD se lee en GitHub con el diagrama Mermaid renderizado.

## 8. Plan de implementación

| Paso | Entregable | Estado |
|---|---|---|
| 1 | `SPEC.md` (este documento) | Hecho |
| 2 | `grafo.json` con hemisferios, fortalezas, mejorables, acciones y aristas | Hecho |
| 3 | `generar.py`: validación (RF1–RF3, RF8), DOT/SVG/PNG (RF4, RF7), Mermaid y tabla (RF5, RF6) | Hecho |
| 4 | `SINTESIS.md` con texto y marcadores | Hecho |
| 5 | Revisión de aceptación (§7) | Hecho en cada versión (generar.py valida RF1–RF8) |
| 6 | Fase 2: nodos del grupo (CITS, Ser Ecológicos, SavIA, BSF) | Pendiente |

## 9. Regeneración

```bash
cd cerebro_biosfera
python sintesis/generar.py        # valida, dibuja y actualiza SINTESIS.md
```

Cuando el cerebro semanal cambie una cifra, se actualiza `evidencia`/`impacto_cop`/`certeza` en `grafo.json` y se regenera.
