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
| Predicción | `cerebro/prediccion.py` | Compara regla ingenua, regresión lineal y red con capa oculta, evaluadas en días que no vieron |
| Decisión | `cerebro/tablero.py` | Tablero HTML autocontenido con hallazgos y acciones de la semana |

Relación con los 5 hemisferios del mapa "Cerebro Central de Biosfera":

| Hemisferio | Fase 1 (este código) | Fase siguiente |
|---|---|---|
| Logística de entrada | Viajes, toneladas y densidad (hoja MATERIA PRIMA) | Registro de todos los viajes; carta de densidad por proveedor |
| Planta y procesamiento | Recuperado, limpio, clasificado, chatarra, material en proceso | Horas de Eddy/trommel, paros, kg por máquina |
| Finanzas y costos | Valor y precio por kg despachado | Costo por kg (tierra, acarreo, arriendo, nómina) y margen por material |
| Talento humano | — | Rendimiento por clasificadora (kg limpios/hora) con cartas p/u, sin ranking punitivo |
| Legal y ambiental | — | Alertas de vencimientos (licencia CVC, PSB 01-PL-25) |

## Uso

```bash
pip install -r ../requirements.txt
python ejecutar.py "ruta/BASE DE DATOS BIOSFERA.xlsx"   # datos reales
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
