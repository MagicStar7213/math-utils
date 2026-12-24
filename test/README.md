# Tests de Math Utils

Tests de la aplicación usando `pytest`.

## Instalación

Desde la raíz del proyecto:

```bash
python -m pip install -r test/requirements.txt
```

## Ejecución

Todos los tests:

```bash
python -m pytest test -v
```

Un grupo concreto:

```bash
python -m pytest test/test_03_matrix_algebra.py -v
```

Un test concreto:

```bash
python -m pytest "test/test_01_parser.py::TestArithmetic::test_arithmetic_and_precedence" -v
```

Filtrar por nombre:

```bash
python -m pytest test -k "codec or vector" -v
```

## Organización

Los tests están agrupados por área:

- `test_01_parser.py`: evaluador seguro y sintaxis.
- `test_02_matrix_parsing.py`: construcción y parseo de matrices.
- `test_03_matrix_algebra.py`: operaciones básicas con matrices.
- `test_04_matrix_features.py`: determinantes, adjuntas, trazas, LU y rango.
- `test_05_rank.py`: rango numérico y simbólico.
- `test_06_systems.py`: sistemas de ecuaciones.
- `test_07_codec.py`: codificación y decodificación de mensajes.
- `test_08_vectors.py`: operaciones con vectores.
- `test_09_geometry_definitions.py`: definición de puntos, rectas y planos.
- `test_10_geometry_relations.py`: posiciones relativas.
- `test_11_geometry_metrics.py`: distancias, ángulos y puntos simétricos.
- `test_12_cli_integration.py`: flujos completos de la consola.

Las rutas que pueden quedarse esperando entrada, entrar en un bucle o llamar a
`exit()` se prueban en un subproceso con timeout para que pytest no se bloquee.
