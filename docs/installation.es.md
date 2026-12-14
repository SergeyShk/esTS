# Instalación

## Requisitos

*   `python` 3.11 o superior
*   [`anyts`](https://sergeyshk.github.io/anyTS/) 1.0.0.dev19 o superior dentro de 1.0, el núcleo independiente del idioma: los extractores, las estadísticas básicas y las fórmulas comunes de legibilidad, las métricas de diversidad léxica, las medidas de corpus, los gráficos y el mecanismo del resaltado vienen de él con los ganchos del español: los tokens y las oraciones de anySeg, los lemas de esMorph, las sílabas de esTS
*   [`anyseg`](https://github.com/SergeyShk/anySeg) 0.6.0.dev7 o superior dentro de 0.6, el segmentador en tokens y oraciones
*   [`esmorph`](https://github.com/SergeyShk/esMorph) 0.8.0.dev6 o superior dentro de 0.8, el analizador morfológico: los lemas, las categorías gramaticales y los rasgos de un texto; su diccionario, construido a partir del Wiktionary inglés y del Wikcionario español con el modelo de contexto de los treebanks de UD AnCora y GSD, se distribuye con la licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   [`essyntax`](https://github.com/SergeyShk/esSyntax) 0.3.0.dev4 o superior dentro de 0.3, el analizador de dependencias de las estadísticas sintácticas y de cohesión; su modelo, entrenado con los treebanks de UD AnCora y GSD, se distribuye con la licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   `numpy`, `scipy`, `pandas`
*   `matplotlib` y `graphviz` para los [gráficos](visualizers/zipf.md), el extra `viz`

Las dependencias se instalan con el paquete, las de los gráficos con el extra `viz`. anySeg, esMorph y esSyntax están escritos en Rust y vienen como wheels para Linux, macOS y Windows en x86-64 y arm64; en otras plataformas pip los compila desde el código fuente, para lo que hace falta [Rust](https://rustup.rs/). No hay que descargar aparte ningún modelo entrenado: la morfología y el análisis de dependencias vienen con esMorph y esSyntax. Sin `viz` funcionan las estadísticas, las funciones de corpus, el resaltado y el comando `ests`, el informe sale sin gráficos y un gráfico lanza `MissingDependencyError`.

!!! warning "Graphviz"
    El paquete `graphviz` del extra `viz` es solo un envoltorio: para dibujar el [árbol de palabras](visualizers/word_tree.md) y la [red de colocaciones](visualizers/corpus.md#collocation_network) hacen falta los ejecutables de [Graphviz](https://graphviz.org/download/), que se instalan aparte (`brew install graphviz`, `apt install graphviz`, `conda install graphviz`); sin ellos `render()` y la visualización del grafo en Jupyter fallan con `ExecutableNotFound`. Nada más los necesita. La red de colocaciones usa el motor de disposición `neato`, que las versiones nuevas de Ubuntu distribuyen aparte (`apt install libgvplugin-neato-layout8`).

## Desde PyPI

La distribución en PyPI se llama `pyests` y el paquete que instala es `ests`:

``` bash
pip install pyests
pip install "pyests[viz]"  # con los gráficos
```

## Desde el repositorio

``` bash
git clone https://github.com/SergeyShk/esTS.git
cd esTS
uv sync --all-groups
```

## Conjuntos de datos { #datasets }

El [corpus de literatura](datasets/spanishliterature.md), los [sonetos](datasets/spanishsonnets.md) y el [diccionario de frecuencias](datasets/freqdict.md) se descargan una vez con su método `download()`; las estadísticas de [`LexicalStats`](stats/lexical_stats.md) según el diccionario y [`keyness`](corpus/keyness.md) frente a él necesitan `FreqDict().download()` o el comando [`ests download`](cli.md). Los archivos van al directorio `ests_data` junto al paquete instalado (`ests.constants.DEFAULT_DATA_DIR`), `dicts` para el diccionario y `texts` para el corpus y los sonetos. Donde ese directorio no se puede escribir, pase otro en `data_dir` (`FreqDict(data_dir="...")`) o defina la variable de entorno `ESTS_DATA_DIR` antes de importar el paquete:

``` bash
export ESTS_DATA_DIR=~/ests_data
```

## Compatibilidad { #compatibility }

Las versiones de esTS siguen el [versionado semántico](https://semver.org/lang/es/) con las reglas del núcleo anyTS ([Versions and compatibility](https://sergeyshk.github.io/anyTS/versions/)). Una versión menor no rompe lo que describen las páginas de esta documentación: los nombres, los parámetros y los valores de las opciones, las claves de las estadísticas, las clases de las excepciones, los registros del comando `ests` en JSON y sus columnas en CSV. Los números de una estadística pueden moverse con una regla corregida o una nueva versión de anyTS, esMorph, esSyntax o anySeg; las notas de la versión nombran esos cambios. Los nombres que no están en las páginas y los textos de las descripciones no son API. El orden y el número de los registros de un conjunto de datos pueden cambiar, un registro del corpus y de los sonetos se identifica por su campo `id`; el directorio de datos por defecto no cambia.
