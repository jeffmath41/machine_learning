# El Cerebro de la Empresa — código y capítulos

Repositorio de trabajo del libro **El Cerebro de la Empresa: De las redes neuronales a las organizaciones que aprenden** (Jeff y Manuel López Sheriff).

Cada capítulo técnico trae ejemplos de Python escritos desde cero con NumPy, para que cualquier gerente pueda leerlos línea por línea.

## Estructura

| Carpeta | Contenido |
|---|---|
| `libro/` | Capítulos en Markdown y Word (.docx) |
| `capitulo_03_capas_ocultas/` | Perceptrón vs. capa oculta (XOR), zona óptima de un proceso, mapa de la red informal |

## Cómo correr los ejemplos

```bash
pip install -r requirements.txt
cd capitulo_03_capas_ocultas
python 01_xor_perceptron_vs_capa_oculta.py
python 02_zona_optima_proceso.py      # genera zona_optima.png
python 03_red_informal.py
```

Todos los datos de los ejemplos son **simulados o ficticios** con fines didácticos.
