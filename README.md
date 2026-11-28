# El Cerebro de la Empresa — código, capítulos y aplicación

Repositorio de trabajo del libro **El Cerebro de la Empresa: De las redes neuronales a las organizaciones que aprenden** (Jeff y Manuel López Sheriff) y de su aplicación real en el grupo Biosfera.

| Carpeta | Contenido |
|---|---|
| `libro/` | Capítulos en Markdown y Word (.docx) |
| `capitulo_03_capas_ocultas/` | Perceptrón vs. capa oculta (XOR), zona óptima de un proceso, mapa de la red informal |
| `cerebro_biosfera/` | Cerebro de la planta Acopi: ingesta y calidad de datos, cartas de control, predicción y tablero |

```bash
pip install -r requirements.txt
cd capitulo_03_capas_ocultas && python 01_xor_perceptron_vs_capa_oculta.py
cd ../cerebro_biosfera && python ejecutar.py --ejemplo
```

Los datos de los ejemplos del libro son simulados. Los datos reales de la planta no se versionan.
