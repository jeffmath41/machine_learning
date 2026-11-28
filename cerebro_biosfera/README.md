# Cerebro de Biosfera — planta Acopi (fase 1)

Aplicación práctica de *El Cerebro de la Empresa*: un sistema que **observa** la planta,
**recuerda** su historia, **distingue señales de ruido**, **intenta predecir** y
**propone decisiones**. Lee la base de datos que el equipo ya lleva en Excel, sin
cambiarle el formato.

## Arquitectura

| Capa del cerebro | Módulo | Qué hace |
|---|---|---|
| Sentidos | `cerebro/ingesta.py` | Lee "DATOS DIARIOS" y "MATERIA PRIMA", limpia, y lista cada problema de captura (números o fechas como texto, años mal digitados, etapas sin registrar, totales que no cuadran) |
| Memoria | `cerebro/indicadores.py` | Kg por día, mensual, precio por kg despachado, material en proceso, kg recuperados por tonelada de tierra |
| Corteza | `cerebro/spc.py` | Cartas de control I-MR de Shewhart con reglas Western Electric; capacidad (Cpk) frente a metas |
| Finanzas | `cerebro/finanzas.py` | Flujo de caja bancario: ventas, otros ingresos, egresos por categoría, egreso y venta por kg recuperado |
| Alertas | `cerebro/alertas.py` | Reglas explicables: caída de precio, productividad por persona, rendimiento de la tierra, caja negativa, ventas en baja |
| Predicción | `cerebro/prediccion.py` | Compara regla ingenua, regresión lineal y red con capa oculta, evaluadas en días que no vieron |
| Decisión | `cerebro/tablero.py` | Tablero HTML autocontenido con hallazgos y acciones de la semana |

Relación con los 5 hemisferios del mapa "Cerebro Central de Biosfera":

| Hemisferio | Fase 1 (este código) | Fase siguiente |
|---|---|---|
| Logística de entrada | Viajes y toneladas (MATERIA PRIMA + relación de volquetas); kg recuperados por tonelada | Origen y humedad de cada viaje; carta de densidad por proveedor |
| Planta y procesamiento | Recuperado, limpio, clasificado, chatarra, material en proceso, novedades (columna A) | Horas de Eddy/trommel, paros, kg por máquina |
| Finanzas y costos | Precio por kg despachado; flujo de caja bancario por categoría | Caja en efectivo; margen por material |
| Talento humano | Personas presentes por día y kg por persona-día (sin nombres) | Rendimiento por puesto, sin ranking punitivo |
| Legal y ambiental | — | Alertas de vencimientos (licencia CVC, PSB 01-PL-25) |

## Uso

```bash
pip install -r ../requirements.txt
python ejecutar.py "BASE DE DATOS BIOSFERA - turnos y asistencias.xlsx" \
    --volquetas "2026_05_01 al 2026_11_26 Relación Volquetas .xlsx" \
    --flujo "FLUJO DE CAJA BIOSFERA 2026.xlsx"            # datos reales (Drive administrativo)
python ejecutar.py --ejemplo                             # datos simulados
```

Salidas en `salidas/` (excluida de git): `tablero_biosfera.html` y `diario_limpio.csv`.

## Privacidad

- Los datos reales y las salidas **no se suben** al repositorio (`.gitignore`).
- La ingesta descarta nombres de conductores y placas.
- `generar_ejemplo.py` crea un Excel simulado con la misma estructura para pruebas.

## Principio de diseño

Un modelo complejo solo entra en uso si le gana, en datos nuevos, a la regla simple.
Hoy (fase 1) no le gana: la producción depende de variables que la base no registra.
Por eso la prioridad es mejorar los **sentidos** (captura de datos), no el algoritmo.

## Fuentes conectadas

| Fuente | Dónde está | Qué aporta | Cómo se actualiza |
|---|---|---|---|
| Base de datos de planta | Drive de administrativo@ — "BASE DE DATOS BIOSFERA / turnos y asistencias.xlsx" | Producción diaria, despachos, novedades, asistencia | Descargar y pasar como primer argumento |
| Relación de volquetas | Drive de administrativo@ — "2026_05_01 al 2026_11_26 Relación Volquetas .xlsx" | Toneladas de tierra por viaje | `--volquetas` |
| Flujo de caja | Drive de administrativo@ — "FLUJO DE CAJA BIOSFERA 2026.xlsx" | Ingresos y egresos bancarios | `--flujo` |
| Entradas del comprador | Correo de gerencia@ — "SOLICITUD FACTURACIÓN" de tesoreria@cimetales.com.co (PDF escaneado) | kg, precio y valor por material de cada entrega | Transcribir a `datos/privado/entradas_cimetales.csv` (formato en `cerebro/ventas.py`); cada entrada se valida contra su valor total |

Las entradas del comprador son PDF escaneados de impresora de matriz: el OCR automático no es confiable,
por eso se transcriben y se validan línea por línea (neto × precio = subtotal) y por total.

Módulo `cerebro/ventas.py`: precio por material y mes, descomposición de la caída del precio promedio en
efecto precio y efecto mezcla, y conciliación de los kg despachados por la planta contra los facturados por el comprador.
