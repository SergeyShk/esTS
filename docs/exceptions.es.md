# Excepciones y registro

## Excepciones

Todas las excepciones de la biblioteca heredan de la clase base `EstsError` y de una clase integrada de Python, así que pueden capturarse por cualquiera de las dos, por ejemplo con `except ValueError`.

| Excepción | Clase integrada | Cuándo se lanza |
| :-------- | :-------------- | :-------------- |
| `EstsError` | `Exception` | Clase base, nunca se lanza directamente |
| `SourceTypeError` | `TypeError` | Datos o una función de un tipo erróneo: la fuente no es una cadena ni un `Document`, se pasa una cadena donde se espera una lista de palabras (`stopwords="de"`), las frecuencias de `zipf` no son un `Counter`, el tokenizador no es invocable, etc. |
| `SourceError` | `ValueError` | La fuente no tiene palabras, oraciones, textos ni colocaciones, le falta la anotación que una estadística necesita (categorías gramaticales, lemas, análisis de dependencias), tiene menos textos de los que la medida necesita o no queda nada tras el filtrado |
| `ParameterError` | `ValueError` | Una opción o un número que se pasa a una función (un recuento de una fórmula, por ejemplo) es de un tipo erróneo o está fuera de rango (`top_n="5"`, `mattr_window_len=2.5`); un preajuste, una escala, una métrica, una medida, una variante o una capa del resaltado desconocidos, etc. |
| `UnknownStatError` | `ParameterError`, `KeyError` | Se pide por nombre una estadística desconocida, como en `DiversityStats.windowed` |
| `DatasetNotFoundError` | `OSError` | Un conjunto de datos no está descargado; el mensaje da el comando que lo resuelve |
| `DataFileError` | `ValueError` | El archivo de un conjunto de datos no se puede extraer o no es seguro, o una línea de un fichero de un conjunto de datos no se puede leer |
| `DownloadError` | `RuntimeError` | El archivo no se pudo descargar o no se pudo crear su directorio, o no superó dos veces la suma de verificación |
| `MissingDependencyError` | `ImportError` | Un gráfico necesita matplotlib o graphviz del extra `viz`, que no está instalado |

Las clases están disponibles desde `ests` y desde `ests.exceptions`. Son las clases del núcleo [anyTS](https://sergeyshk.github.io/anyTS/exceptions/) con los mismos nombres, y `EstsError` es su `anyts.exceptions.AnyTSError`: alias, no subclases, así que `except EstsError` captura también los errores que lanza el código del núcleo, y una traza muestra `anyts.exceptions.SourceTypeError`.

=== "Código"

    ``` python
    from ests import EstsError, ParameterError, WordsExtractor

    try:
        WordsExtractor(ngram_range=(2, 1))
    except ParameterError as e:
        print(e)

    try:
        WordsExtractor(tokenizer=42).extract("El gato duerme.")
    except EstsError as e:
        print(type(e).__name__)
    ```

=== "Resultado"

    ```
    The lower N-gram bound is greater than the upper
    SourceTypeError
    ```

## Registro

La biblioteca no imprime nada por su cuenta: el núcleo anyTS envía los mensajes sobre la descarga y la extracción de los conjuntos de datos (los métodos `download()`) al logger `anyts` con el nivel `INFO`. Por defecto los mensajes quedan en silencio; para verlos, configure el registro en su aplicación:

=== "Código"

    ``` python
    import logging

    from ests.datasets import SpanishSonnets

    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    SpanishSonnets(data_dir="/tmp/ests_data").download()
    ```

=== "Resultado"

    ```
    anyts.datasets: Downloading the file https://github.com/SergeyShk/esTS/raw/641a12fe7fe3d518252edfa3b28c24b350f8755d/ests/datasets/data/spanish_sonnets_v1.tar.xz
    anyts.datasets: The file is downloaded: /tmp/ests_data/spanish_sonnets_v1.tar.xz
    anyts.datasets: Extracting the archive /tmp/ests_data/spanish_sonnets_v1.tar.xz
    ```

Los métodos `print_stats()` de las clases de estadísticas, `MorphStats.print_markers()` y `print_kwic()` escriben en la salida estándar; el registro no les afecta.
