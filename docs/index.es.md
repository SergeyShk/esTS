# Spanish Texts Statistics (esTS)

![esTS](img/ests.svg)

*¿Cómo esTáS, texto?*

**esTS** calcula estadísticas de textos en español: estadísticas básicas, legibilidad, diversidad léxica, complejidad léxica, estilo, fonoestadística, morfología, sintaxis y cohesión, con fórmulas publicadas y con los coeficientes y las escalas de sus autores, y con las categorías, los rasgos y las dependencias de Universal Dependencies.

La fuente es una cadena o un documento de [anySeg](https://github.com/SergeyShk/anySeg); la morfología la da el analizador [esMorph](https://github.com/SergeyShk/esMorph), y el árbol de dependencias, el analizador sintáctico [esSyntax](https://github.com/SergeyShk/esSyntax).

![Cómo calcula esTS las estadísticas](img/pipeline.es.svg)

Se puede probar sin instalar en la [demo en Hugging Face Spaces](https://huggingface.co/spaces/SergeyShk/esTS): pegue un texto y obtenga su legibilidad, las métricas, los gráficos y el resaltado de sus fragmentos.

## Funcionalidad

<div class="grid cards" markdown>

-   :material-scissors-cutting:{ .lg .middle } __Extracción__

    ---

    Tokenizadores de [oraciones](extractors/sentences.md), [palabras](extractors/words.md) y [N-gramas de caracteres](extractors/char_ngrams.md) que conocen los signos de apertura, la raya de diálogo y las abreviaturas del español, y los [párrafos](extractors/sentences.md#split_paragraphs) de un texto

    [:octicons-arrow-right-24: Extracción](extractors/sentences.md)

-   :material-file-tree:{ .lg .middle } __Análisis del documento__

    ---

    Los lemas, las categorías gramaticales y los rasgos de las palabras en el contexto de la oración y el árbol de dependencias, con la anotación de Universal Dependencies

    [:octicons-arrow-right-24: Análisis del documento](document.md)

-   :material-format-letter-case:{ .lg .middle } __Sílabas y acento__

    ---

    División de una palabra en sílabas y su acento por las reglas ortográficas, sin diccionario

    [:octicons-arrow-right-24: Sílabas y acento](syllables.md)

-   :material-counter:{ .lg .middle } __Estadísticas básicas__

    ---

    Número de oraciones, palabras, letras, sílabas y signos de puntuación por tipo, sus distribuciones y las entropías de las longitudes de las palabras

    [:octicons-arrow-right-24: Estadísticas básicas](stats/basic_stats.md)

-   :material-book-open-variant:{ .lg .middle } __Legibilidad__

    ---

    Fernández Huerta, Szigriszt-Pazos con la escala INFLESZ, Gutiérrez de Polini, Crawford, Legibilidad µ, SOL, LIX y RIX con grado de consenso, etapas escolares de España y tiempo de lectura, y fórmulas de otros idiomas con sus propios coeficientes

    [:octicons-arrow-right-24: Métricas de legibilidad](stats/readability_stats.md)

-   :material-chart-bell-curve:{ .lg .middle } __Diversidad léxica__

    ---

    Type-Token Ratio y sus variantes, MATTR, MSTTR, Measure of Textual Lexical Diversity y su media móvil, HD-D, los índices de Simpson y de Yule, la entropía, la Z de Orlov, las ráfagas de los lexemas, las leyes de Zipf y de Heaps, sobre todo el texto o por ventanas con intervalos de confianza

    [:octicons-arrow-right-24: Métricas de diversidad léxica](stats/diversity_stats.md)

-   :material-alphabetical-variant:{ .lg .middle } __Morfología__

    ---

    Categorías gramaticales y quince rasgos morfológicos de Universal Dependencies con los marcadores del español: los modos, las formas no personales, los pronombres clíticos, las cópulas `ser` y `estar`, los adverbios en `-mente`, los diminutivos

    [:octicons-arrow-right-24: Estadísticas morfológicas](stats/morph_stats.md)

-   :material-file-tree:{ .lg .middle } __Sintaxis__

    ---

    Estadísticas del árbol de dependencias (distancias, profundidad, cláusulas, coordinación, las unidades de producción de L2SCA, las cadenas preposicionales, el orden del sujeto y del objeto, la semejanza de las oraciones contiguas) con las construcciones del estilo administrativo: la pasiva con `ser` y con `se`, las cláusulas de participio y de gerundio, las cadenas de `de`, los predicados escindidos

    [:octicons-arrow-right-24: Estadísticas sintácticas](stats/syntax_stats.md)

-   :material-link-variant:{ .lg .middle } __Cohesión__

    ---

    Repetición de sustantivos, argumentos y palabras con contenido entre oraciones a la manera de Coh-Metrix y en las oraciones siguientes y los párrafos a la manera de TAACO, información dada, cohesión temporal y la densidad de 273 marcadores del discurso del español por clase y por lugar, entre oraciones y dentro de ellas

    [:octicons-arrow-right-24: Estadísticas de cohesión](stats/cohesion_stats.md)

-   :material-school:{ .lg .middle } __Complejidad léxica__

    ---

    Cuán raras son las palabras de un texto, a la manera de TAALES: frecuencia, rango, dispersión y sorpresa según un [diccionario de frecuencias](datasets/freqdict.md) de Google Books Ngram, las bandas de frecuencia del top-1000 al 10000, la densidad léxica, las proporciones de los nombres propios y de las abreviaturas

    [:octicons-arrow-right-24: Estadísticas de complejidad léxica](stats/lexical_stats.md)

-   :material-feather:{ .lg .middle } __Estilo__

    ---

    Indicadores SEO de Advego y Text.ru (náusea, contenido de agua, índice de spam, naturalidad según Zipf, densidad de palabras clave) y los marcadores del estilo burocrático según las guías de lenguaje claro en español: sustantivos deverbales, locuciones prepositivas, expresiones parentéticas y clichés

    [:octicons-arrow-right-24: Métricas de estilo](stats/style_stats.md)

-   :material-waveform:{ .lg .middle } __Fonética__

    ---

    Proporciones de las clases de sonidos de una transcripción por reglas, grupos consonánticos, hiatos, sílabas abiertas, dureza e índices de aliteración y de asonancia

    [:octicons-arrow-right-24: Fonoestadística](stats/phon_stats.md)

-   :material-music-note:{ .lg .middle } __Verso__

    ---

    Las sílabas métricas y el metro de un poema, el perfil acentual y los tipos del endecasílabo, la rima consonante y asonante con su esquema, las estrofas y la forma de un poema

    [:octicons-arrow-right-24: Estadísticas del verso](stats/verse_stats.md)

-   :material-bookshelf:{ .lg .middle } __Medidas de corpus__

    ---

    [Palabras clave](corpus/keyness.md) frente a un corpus de referencia o al diccionario de frecuencias, [colocaciones](corpus/collocations.md), la [dispersión](corpus/dispersion.md) de una palabra por las partes de un texto, una [concordancia KWIC](corpus/kwic.md), la autoría por [estilometría](corpus/stylometry.md) (la Delta de Burrows y la Delta móvil, Zeta y sus marcadores en segmentos, la curva de Mendenhall, las palabras funcionales) y la [comparación de corpus](corpus/compare.md) por 199 rasgos de un texto

    [:octicons-arrow-right-24: Medidas de corpus](corpus/keyness.md)

-   :material-database:{ .lg .middle } __Conjuntos de datos__

    ---

    Un [corpus de literatura en español](datasets/spanishliterature.md) de dominio público (150 obras de 33 autores en cuatro géneros), una [colección de sonetos](datasets/spanishsonnets.md) de los siglos XV-XX con el patrón métrico y la rima de cada verso y un [diccionario de frecuencias](datasets/freqdict.md) de 86 091 lemas según Google Books Ngram

    [:octicons-arrow-right-24: Conjuntos de datos](datasets/spanishliterature.md)

-   :material-chart-scatter-plot:{ .lg .middle } __Visualización__

    ---

    [Ley de Zipf](visualizers/zipf.md), [huella literaria](visualizers/fingerprinting.md), [árbol de palabras](visualizers/word_tree.md), gráficos [de corpus](visualizers/corpus.md) y [estilométricos](visualizers/stylometry.md), [crecimiento del vocabulario y espectro de frecuencias](visualizers/vocabulary.md), [longitudes de las oraciones](visualizers/sentences.md), el [ritmo de los versos](visualizers/verse.md) de un poema y el [resaltado del texto](visualizers/highlight.md) por los fragmentos que cuentan las estadísticas

    [:octicons-arrow-right-24: Visualizaciones](visualizers/zipf.md)

-   :material-console:{ .lg .middle } __Línea de comandos__

    ---

    Estadísticas de ficheros como tabla, JSON o CSV, por partes de un texto, y un informe HTML con el comando `ests`

    [:octicons-arrow-right-24: Línea de comandos](cli.md)

-   :material-alert-circle-outline:{ .lg .middle } __Excepciones__

    ---

    Errores de una sola jerarquía cuyas clases son también excepciones integradas de Python

    [:octicons-arrow-right-24: Excepciones y registro](exceptions.md)

</div>

## Instalación

Se requiere Python 3.11 o superior.

``` bash
pip install pyests
```

La distribución en PyPI se llama `pyests` y el paquete que instala es `ests`. Las dependencias y los conjuntos de datos están en la página de [Instalación](installation.md).

## Primeros pasos

=== "Código"

    ``` python
    from ests import BasicStats, DiversityStats, ReadabilityStats

    text = "Hay tres clases de mentiras: mentiras, malditas mentiras y estadísticas"

    bs = BasicStats(text)
    bs.n_words, bs.n_syllables, bs.n_complex_words
    ReadabilityStats(text).flesch_reading_ease
    DiversityStats(text).ttr
    ```

=== "Resultado"

    ```
    (10, 23, 5)
    53.545000000000016
    0.8
    ```

Las estadísticas de cada oración, línea o párrafo se obtienen como una tabla con `BasicStats.by_parts(text, kind="sentences")`, y todas las estadísticas de una clase, como un diccionario con `get_stats()` y como una tabla impresa con `print_stats()`:

=== "Código"

    ``` python
    BasicStats(text).print_stats()
    ```

=== "Resultado"

    ```
                       Statistic                    |  Value
    -----------------------------------------------------------
    Sentences                                       |    1
    Words                                           |    10
    Unique words                                    |    8
    Long words                                      |    5
    Complex words                                   |    5
    Simple words                                    |    5
    Monosyllabic words                              |    4
    Polysyllabic words                              |    6
    Characters                                      |    71
    Letters                                         |    60
    Spaces                                          |    9
    Syllables                                       |    23
    Punctuation marks                               |    2
    Entropy of the word lengths in letters (bits)   |   2.52
    Entropy of the word lengths in syllables (bits) |   1.72
    ```

Un cuento analizado con las herramientas de la biblioteca está en el cuaderno [examples/01_text_walkthrough.ipynb](https://github.com/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb), que se abre en [Colab](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb); los cuadernos sobre los prosistas, los sonetos y las medidas de corpus están en la página de [ejemplos](examples.md).
