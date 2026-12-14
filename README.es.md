<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/ests.png" alt="esTS" width="340">
</p>

<h1 align="center">esTS</h1>

<p align="center">
  <i>¿Cómo esTáS, texto?</i>
</p>

<p align="center">
  <b>Spanish Texts Statistics</b> - biblioteca para extraer estadísticas de textos en español
</p>

<p align="center">
  <a href="https://huggingface.co/spaces/SergeyShk/esTS">Demo</a> ·
  <a href="https://sergeyshk.github.io/esTS/es/">Documentación</a> ·
  <a href="https://sergeyshk.github.io/esTS/es/examples/">Ejemplos</a> ·
  <a href="https://pypi.org/project/pyests/">PyPI</a> ·
  <a href="https://github.com/SergeyShk/esTS/blob/master/README.md">English</a>
</p>

<p align="center">
  <a href="https://pypi.org/project/pyests/"><img src="https://img.shields.io/pypi/v/pyests?logo=pypi&logoColor=FFE873" alt="Version"></a>
  <a href="https://pypi.org/project/pyests/"><img src="https://img.shields.io/pypi/pyversions/pyests.svg?logo=python&logoColor=FFE873" alt="Supported Python versions"></a>
  <a href="https://github.com/SergeyShk/esTS/actions/workflows/ci.yml"><img src="https://github.com/SergeyShk/esTS/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json" alt="Ruff"></a>
  <a href="https://github.com/SergeyShk/esTS/blob/master/LICENSE.txt"><img src="https://img.shields.io/github/license/sergeyshk/esTS.svg" alt="License"></a>
  <a href="https://huggingface.co/spaces/SergeyShk/esTS"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20Spaces-demo-blue" alt="Demo en Hugging Face Spaces"></a>
  <a href="https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Abrir en Colab"></a>
  <a href="https://doi.org/10.5281/zenodo.22924655"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.22924655.svg" alt="DOI"></a>
</p>

---

**esTS** calcula estadísticas de textos en español: estadísticas básicas, legibilidad, diversidad léxica, complejidad léxica, estilo, fonoestadística, morfología, sintaxis y cohesión, con fórmulas publicadas y con los coeficientes y las escalas de sus autores, y con las categorías y los rasgos de Universal Dependencies.

La fuente es una cadena o un documento de [anySeg](https://github.com/SergeyShk/anySeg); la morfología la da el analizador [esMorph](https://github.com/SergeyShk/esMorph), y el árbol de dependencias, el analizador sintáctico [esSyntax](https://github.com/SergeyShk/esSyntax). Se puede probar sin instalar en la [demo en Hugging Face Spaces](https://huggingface.co/spaces/SergeyShk/esTS): pegue un texto y obtenga su legibilidad, las métricas, los gráficos y el resaltado de sus fragmentos. Los [cuadernos](https://sergeyshk.github.io/esTS/es/examples/) muestran la biblioteca sobre sus conjuntos de datos - un cuento analizado con las herramientas de la biblioteca, los prosistas, los sonetos y las medidas de corpus; el primero se abre en [Colab](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb).

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/pipeline.es.svg" alt="Cómo calcula esTS las estadísticas" width="760">
</p>

* **[Extracción de objetos](https://sergeyshk.github.io/esTS/es/extractors/sentences/)** - tokenizadores configurables de oraciones, palabras y N-gramas de caracteres que conocen los signos de apertura, la raya de diálogo y las abreviaturas del español, y los párrafos de un texto
* **[Sílabas y acento](https://sergeyshk.github.io/esTS/es/syllables/)** - silabificación por reglas y sílaba tónica deducida de la escritura, sin diccionario
* **[Estadísticas básicas](https://sergeyshk.github.io/esTS/es/stats/basic_stats/)** - recuentos de oraciones, palabras, letras, sílabas y signos de puntuación por tipo, con distribuciones, proporciones normalizadas y las entropías de las longitudes de las palabras
* **[Métricas de legibilidad](https://sergeyshk.github.io/esTS/es/stats/readability_stats/)** - Fernández Huerta, Szigriszt-Pazos con la escala INFLESZ, Gutiérrez de Polini, Crawford, Legibilidad µ, SOL, LIX y RIX, con grado de consenso, etapas escolares de España y tiempo de lectura, y fórmulas de otros idiomas con sus propios coeficientes
* **[Métricas de diversidad léxica](https://sergeyshk.github.io/esTS/es/stats/diversity_stats/)** - 34 métricas: TTR y sus variantes, MATTR, MSTTR, MTLD y MAMTLD, HD-D, índices de Simpson y de Yule, entropía, la Z de Orlov, las ráfagas de los lexemas, leyes de Zipf y de Heaps
* **[Estadísticas morfológicas](https://sergeyshk.github.io/esTS/es/stats/morph_stats/)** - categorías gramaticales y quince rasgos morfológicos de Universal Dependencies, con los marcadores del español: los modos, las formas no personales, los pronombres clíticos, `ser` frente a `estar`, los adverbios en `-mente`, los diminutivos
* **[Medidas de corpus](https://sergeyshk.github.io/esTS/es/corpus/keyness/)** - palabras clave frente a un corpus de referencia o al diccionario de frecuencias, colocaciones, la dispersión de una palabra por las partes de un texto, una concordancia KWIC y la estilometría de autoría: la Delta de Burrows con sus variantes y la Delta móvil, Zeta, el ji cuadrado de Kilgarriff, la curva de Mendenhall, el perfil de las palabras funcionales; la comparación de dos corpus por 199 rasgos de un texto con tamaños del efecto
* **[Visualizaciones](https://sergeyshk.github.io/esTS/es/visualizers/zipf/)** - ley de Zipf, huella literaria, árbol de palabras, dispersión léxica y palabras clave, red de colocaciones, dendrograma, PCA y MDS por la Delta, las distancias dentro de los autores y entre ellos, la Delta móvil y Zeta, las curvas de Mendenhall, crecimiento del vocabulario y espectro de frecuencias, longitudes de las oraciones, el ritmo de los versos y el resaltado de los fragmentos que cuentan las estadísticas, como las oraciones largas y las pasivas
* **[Conjuntos de datos](https://sergeyshk.github.io/esTS/es/datasets/spanishliterature/)** - literatura en español de dominio público: 150 obras de 33 autores en cuatro géneros; 4259 sonetos de los siglos XV-XX con el patrón métrico y la rima de cada verso; un diccionario de frecuencias de 86 091 lemas según Google Books Ngram
* **[Línea de comandos](https://sergeyshk.github.io/esTS/es/cli/)** - el comando `ests`: las estadísticas de ficheros de texto como tabla, JSON o CSV, del texto entero o por oraciones, líneas y párrafos, un informe HTML de un texto en una página y la descarga del diccionario de frecuencias
* **[Estadísticas de cohesión](https://sergeyshk.github.io/esTS/es/stats/cohesion_stats/)** - la repetición de sustantivos, argumentos y palabras con contenido entre oraciones, la información dada y la cohesión temporal a la manera de Coh-Metrix, la repetición en las oraciones siguientes y entre párrafos de TAACO, con la densidad de 273 marcadores del discurso españoles por clase y por lugar
* **[Estadísticas de complejidad léxica](https://sergeyshk.github.io/esTS/es/stats/lexical_stats/)** - cuán raras son las palabras de un texto en la lengua: la frecuencia, el rango y la dispersión de los lemas según un diccionario de Google Books Ngram, las bandas de frecuencia del top-1000 al 10000, la sorpresa, la perplejidad, la densidad léxica y las proporciones de los nombres propios y de las abreviaturas
* **[Métricas de estilo](https://sergeyshk.github.io/esTS/es/stats/style_stats/)** - los indicadores SEO de Advego y Text.ru (náusea, contenido de agua, índice de spam, naturalidad según Zipf, densidad de palabras clave) y los marcadores del estilo burocrático según las guías de lenguaje claro en español: sustantivos deverbales, locuciones prepositivas, expresiones parentéticas y clichés
* **[Fonoestadística](https://sergeyshk.github.io/esTS/es/stats/phon_stats/)** - proporciones de las clases de sonidos, grupos consonánticos, hiatos, sílabas abiertas, dureza e índices de aliteración y de asonancia, sobre los sonidos de una transcripción por reglas
* **[Estadísticas del verso](https://sergeyshk.github.io/esTS/es/stats/verse_stats/)** - la escansión del verso español por su metro silábico: las sílabas métricas, el metro de un poema, el perfil acentual y los tipos del endecasílabo, la rima consonante y asonante con su esquema, las estrofas y la forma de un poema
* **[Estadísticas sintácticas](https://sergeyshk.github.io/esTS/es/stats/syntax_stats/)** - el árbol de dependencias por distancias, profundidad, cláusulas y coordinación, las unidades de producción de L2SCA, las cadenas preposicionales, el orden del sujeto y del objeto, la semejanza de las oraciones contiguas, con las construcciones del estilo administrativo: la pasiva con `ser` y con `se`, las cláusulas de participio y de gerundio, las cadenas de `de`, los predicados escindidos, el `se` impersonal, la razón entre sustantivos y verbos

## Instalación

Se requiere Python 3.11 o superior. La parte independiente del idioma - los extractores, las estadísticas básicas y las fórmulas comunes de legibilidad, las métricas de diversidad léxica, las medidas de corpus y los gráficos - viene del núcleo [anyTS](https://github.com/SergeyShk/anyTS); los tokens y las oraciones vienen del segmentador [anySeg](https://github.com/SergeyShk/anySeg), las categorías gramaticales y los lemas del analizador morfológico [esMorph](https://github.com/SergeyShk/esMorph), y el árbol de dependencias, del analizador sintáctico [esSyntax](https://github.com/SergeyShk/esSyntax). Los cuatro se instalan con el paquete.

```bash
pip install pyests
```

O con [uv](https://docs.astral.sh/uv/):

```bash
uv add pyests
```

Los gráficos necesitan matplotlib y graphviz del extra `viz`: `pip install "pyests[viz]"`. La distribución en PyPI se llama `pyests` y el paquete que instala es `ests`. No hay que descargar aparte ningún modelo entrenado: la morfología y el análisis de dependencias vienen con esMorph y esSyntax. Lo que promete una versión está en [Compatibilidad](https://sergeyshk.github.io/esTS/es/installation/#compatibility).

Las estadísticas según el diccionario de frecuencias lo necesitan descargado una vez con `ests download` o `FreqDict().download()`. Los conjuntos de datos van al directorio `ests_data` junto al paquete instalado, o al que se pasa en `data_dir` o se define en `ESTS_DATA_DIR` antes de importar el paquete.

## Primeros pasos

```python
>>> from ests import BasicStats, DiversityStats, ReadabilityStats

>>> text = "Hay tres clases de mentiras: mentiras, malditas mentiras y estadísticas"

>>> bs = BasicStats(text)
>>> bs.n_words, bs.n_syllables, bs.n_complex_words
(10, 23, 5)

>>> ReadabilityStats(text).flesch_reading_ease
53.545000000000016

>>> DiversityStats(text).ttr
0.8
```

Todas las estadísticas de una clase se obtienen como el diccionario `get_stats()` y la tabla `print_stats()`, y las de cada oración, línea o párrafo, como la tabla `BasicStats.by_parts(text, kind="sentences")` con una fila por parte; lo mismo para las demás clases.

Las mismas estadísticas sin Python - con el comando `ests` (una tabla, JSON o CSV, por partes de un texto) y un informe HTML en una página:

```bash
ests download  # el diccionario de frecuencias, una vez
ests stats -f json texto.txt
ests report texto.txt -o informe.html
```

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/cli.gif" alt="El comando ests en una terminal" width="760">
</p>

Más en la [documentación](https://sergeyshk.github.io/esTS/es/cli/).

## Comparación con textstat y textacy

En 856 ventanas de la prosa de [`SpanishLiterature`](https://sergeyshk.github.io/esTS/es/datasets/spanishliterature/) textstat y textacy calculan las fórmulas del español con los mismos coeficientes, pero cuentan las sílabas con el diccionario de guionado pyphen, que no separa una letra sola ni un hiato (`a-bue-lo`, `dí-a`), y dan un texto de 4 a 7 puntos más fácil. En una muestra de 100 palabras que esTS y pyphen dividen de otro modo, esTS acierta en las 97 palabras reales.

| Biblioteca | Szigriszt-Pazos: ρ de Spearman con esTS | Diferencia mediana con esTS | Miles de caracteres por segundo |
| :--------- | :-------------------------------------- | :-------------------------- | :------------------------------ |
| esTS | - | - | 2229 |
| textstat | 0,96 | +6,9 | 2318 |
| textacy | 0,92 | +4,6 | 70 |

Las demás fórmulas, el método y la ejecución están en la página de la [comparación](https://sergeyshk.github.io/esTS/es/benchmark/).

## Funcionalidad

### Extracción de objetos

```python
>>> from ests import CharNgramsExtractor, SentsExtractor, WordsExtractor

>>> SentsExtractor().extract("—¿Vienes? —preguntó María. ¡Claro que sí!")
('—¿Vienes? —preguntó María.', '¡Claro que sí!')

>>> we = WordsExtractor(use_lexemes=True, stopwords=["de", "y"], filter_nums=True, ngram_range=(1, 2))
>>> we.extract("Hay 3 clases de mentiras y estadísticas")
('haber', 'clase', 'mentira', 'estadística', 'haber_clase', 'clase_mentira', 'mentira_estadística')

>>> CharNgramsExtractor(n=3, lowercase=True).extract("estadísticas")[:5]
('est', 'sta', 'tad', 'adí', 'dís')
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/extractors/sentences/).

<details>
<summary><b>Sílabas y acento</b></summary>

<br>

Los adverbios en `-mente` llevan dos acentos, y los compuestos con guion uno por parte:

```python
>>> from ests.syllables import stress_type, syllabify, word_stress, word_stresses

>>> syllabify("murciélago")
['mur', 'cié', 'la', 'go']

>>> syllabify("averiguáis")
['a', 've', 'ri', 'guáis']

>>> word_stress("construir"), stress_type("construir")
(1, 'aguda')

>>> word_stresses("fácilmente")
[0, 2]
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/syllables/).

</details>

<details>
<summary><b>Estadísticas básicas</b></summary>

<br>

Una palabra compleja tiene tres o más sílabas, y una palabra larga, siete o más letras:

```python
>>> from ests import BasicStats

>>> text = "Hay tres clases de mentiras: mentiras, malditas mentiras y estadísticas"
>>> BasicStats(text).print_stats()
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

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/basic_stats/).

</details>

<details>
<summary><b>Métricas de legibilidad</b></summary>

<br>

Los coeficientes de la facilidad de lectura de Flesch se eligen con `preset`: por defecto la *fórmula de perspicuidad* de Szigriszt-Pazos con la escala INFLESZ (`general`), o Fernández Huerta con los niveles de su autor (`classic`). Las [fórmulas de otros idiomas](https://sergeyshk.github.io/esTS/es/stats/unadapted_readability_stats/) (`UnadaptedReadabilityStats`) - FORCAST, Linsear Write, Wiener Sachtextformel, Gulpease y otras - no tienen calibración para el español: sirven para comparar textos, no para un grado del español.

```python
>>> from ests import ReadabilityStats

>>> text = "Hay tres clases de mentiras: mentiras, malditas mentiras y estadísticas"
>>> rs = ReadabilityStats(text)

>>> rs.print_stats()
                Metric                |  Value
-------------------------------------------------
Flesch reading ease (Szigriszt-Pazos) |  53.55
Gutiérrez de Polini comprehensibility |  33.50
Crawford grade                        |   5.81
Legibilidad µ                         |  50.94
SOL grade (SMOG for Spanish)          |   9.26
LIX readability index                 |  60.00
RIX readability index                 |   5.00
Consensus grade                       |   9.00
Reading time (min)                    |   0.04

>>> rs.describe_level()
'algo difícil'

>>> rs.describe_grade()
'ESO (12-16 years)'

>>> rs.describe("rix")
'ESO (12-16 years)'
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/readability_stats/).

</details>

<details>
<summary><b>Métricas de diversidad léxica</b></summary>

<br>

Cualquier métrica puede calcularse por ventanas de igual longitud, para comparar textos de distinta extensión, con un intervalo de confianza de la media.

```python
>>> from ests import DiversityStats

>>> text = "Hay tres clases de mentiras: mentiras, malditas mentiras y estadísticas"
>>> ds = DiversityStats(text)

>>> ds.ttr, ds.mtld, ds.yule_k
(0.8, 14.000000000000004, 600.0)

>>> ds.frequency_spectrum
{1: 7, 3: 1}

>>> DiversityStats("La legibilidad de un texto depende de la longitud de sus oraciones y de sus "
...                "palabras. Las fórmulas clásicas miden esas dos magnitudes y las combinan en "
...                "un solo número. Ninguna de ellas mide la comprensión: miden la superficie "
...                "del texto.").windowed("ttr", window_len=10)
WindowStats(mean=0.875, std=0.1258305739211792, lower=0.6747754774664074, upper=1.0752245225335926, n_windows=4)
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/diversity_stats/).

</details>

<details>
<summary><b>Estadísticas morfológicas</b></summary>

<br>

```python
>>> from ests import MorphStats

>>> ms = MorphStats("Si tuviera tiempo, leería el libro que me recomendaste ayer")

>>> ms.get_stats("mood", "tense", filter_none=True)
{'mood': {'Sub': 1, 'Cnd': 1, 'Ind': 1}, 'tense': {'Imp': 1, 'Past': 1}}

>>> ms.tags[1]
'Mood=Sub|Number=Sing|Person=3|Tense=Imp|VerbForm=Fin'

>>> ms.explain_text("pos", "mood", filter_none=True)[1]
('tuviera', {'pos': 'VERB', 'mood': 'Sub'})

>>> MorphStats("Ella es alta pero hoy está cansada y habla lentamente").get_markers()["p_ser"]
0.5
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/morph_stats/).

</details>

<details>
<summary><b>Estadísticas sintácticas</b></summary>

<br>

```python
>>> from ests import SyntaxStats

>>> text = ("La revisión de las cuentas fue realizada por el comité. "
...         "Se llevó a cabo la reforma sin que nadie hiciera mención de los problemas.")
>>> ss = SyntaxStats(text)

>>> ss.n_sents, ss.n_words
(2, 24)

>>> ss.p_passive, ss.noun_verb_ratio
(0.6666666666666666, 2.3333333333333335)

>>> ss.split_predicates
('llevó cabo', 'hiciera mención')

>>> round(ss.mean_dependency_distance, 2)
2.23
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/syntax_stats/).

</details>

<details>
<summary><b>Estadísticas de cohesión</b></summary>

<br>

Las medidas siguen Coh-Metrix en su adaptación española Coh-Metrix-Esp, y los marcadores del discurso se reparten en siete clases, de los causales y los adversativos a los reformulativos:

```python
>>> from ests import CohesionStats

>>> text = ("El informe fue aprobado por la comisión. Sin embargo, el informe no resuelve el problema. "
...         "Por lo tanto, la comisión aplazó la decisión.")
>>> cs = CohesionStats(text)

>>> cs.n_sents, cs.n_words
(3, 23)

>>> cs.noun_overlap_adjacent, round(cs.p_given, 3)
(0.5, 0.2)

>>> cs.c_connectors
{'por lo tanto': 1, 'sin embargo': 1}

>>> round(cs.connectors, 2), round(cs.connectors_causal, 2)
(86.96, 43.48)
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/cohesion_stats/).

</details>

<details>
<summary><b>Estadísticas de complejidad léxica</b></summary>

<br>

Las estadísticas siguen TAALES:

```python
>>> from ests import LexicalStats
>>> from ests.datasets import FreqDict

>>> FreqDict().download()
>>> ls = LexicalStats("El felinólogo examinaba al minino con parsimonia")
>>> ls.coverage, ls.p_top1000, round(ls.surprisal, 2)
(0.875, 0.5, 12.21)
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/lexical_stats/).

</details>

<details>
<summary><b>Métricas de estilo</b></summary>

<br>

```python
>>> from ests import StyleStats

>>> ss = StyleStats("Se procedió a la revisión del expediente en el marco del plan a la mayor brevedad.")
>>> ss.compound_prepositions, ss.cliches, ss.verbal_nouns
(6.25, 12.5, 20.0)

>>> ss.markers()
{'verbal_nouns': ('revisión',), 'compound_prepositions': ('en el marco del',), 'parentheticals': (), 'cliches': ('procedió a', 'a la mayor brevedad')}
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/style_stats/).

</details>

<details>
<summary><b>Fonoestadística</b></summary>

<br>

Las estadísticas cuentan los sonidos y no las letras: la `h` es muda, `ll` y `rr` son un sonido.

```python
>>> from ests import PhonStats

>>> ps = PhonStats("Los suspiros se escapan de su boca de fresa")
>>> round(ps.p_voiceless, 3), round(ps.hardness, 3), ps.sounds[-1]
(0.371, 0.684, ('f', 'r', 'e', 's', 'a'))
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/phon_stats/).

</details>

<details>
<summary><b>Estadísticas del verso</b></summary>

<br>

Las sílabas métricas de un verso tienen en cuenta la sinalefa y la ley del acento final y se ajustan al metro del poema; no hacen falta ni modelo ni diccionario.

```python
>>> from ests import VerseStats

>>> text = """Cuando me paro a contemplar mi estado
... y a ver los pasos por do me han traído,
... hallo, según por do anduve perdido,
... que a mayor mal pudiera haber llegado."""
>>> vs = VerseStats(text)
>>> vs.meter, vs.patterns[0], vs.c_rhythms
('endecasílabo', '---+---+-+-', {'4-8-10': 2, '4-7-10': 1, '3-6-10': 1})
>>> vs.syllables[0]
('cuan', 'do', 'me', 'pa', 'ro‿a', 'con', 'tem', 'plar', 'mi‿es', 'ta', 'do')
>>> vs.rhyme_schemes, vs.strophes
(('ABBA',), ('cuarteto',))
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/verse_stats/).

</details>

<details>
<summary><b>Análisis del documento</b></summary>

<br>

`parse_document` da el documento que leen todas las clases, con los análisis de esMorph en el contexto de la oración y el árbol de dependencias de esSyntax; un documento analizado una vez se pasa a varias clases, que lo leen tal cual:

```python
>>> from ests import MorphStats, SyntaxStats, parse_document

>>> document = parse_document("Salió del cine.")
>>> [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
[('Salió', 'salir', 'VERB', 0, 'root'), ('de', 'de', 'ADP', 4, 'case'), ('el', 'el', 'DET', 4, 'det'), ('cine', 'cine', 'NOUN', 1, 'obl'), ('.', '.', 'PUNCT', 1, 'punct')]

>>> MorphStats(document).pos, SyntaxStats(document).tree_depth
(('VERB', 'ADP', 'DET', 'NOUN'), 2.0)
```

Más en la [documentación](https://sergeyshk.github.io/esTS/es/stats/syntax_stats/#parse_document).

</details>

<details>
<summary><b>Medidas de corpus</b></summary>

<br>

```python
>>> from ests import WordsExtractor
>>> from ests.corpus import collocations, keyness, kwic, zeta

>>> we = WordsExtractor(use_lexemes=True, lowercase=True)
>>> target = we.extract("El gato estaba en la ventana y miraba a los pájaros. Los pájaros se fueron y el gato "
...                     "se durmió en la ventana. Mañana el gato volverá a estar en la ventana y mirará a los pájaros.")
>>> reference = we.extract("El perro estaba en el suelo y dormía. Después el perro comió y volvió a dormir. "
...                        "Mañana el perro saldrá a pasear.")

>>> [(k.word, round(k.g2, 2)) for k in keyness(target, reference, top_n=2)]
[('gato', 2.8), ('pájaro', 2.8)]

>>> [(c.left, c.right, round(c.score, 1)) for c in collocations(target, window=2, top_n=2)]
[('en', 'ventana', 13.0), ('estar', 'en', 12.7)]

>>> [line.keyword for line in kwic("Los gatos juegan y el gato duerme.", "gato", by_lemma=True)]
['gatos', 'gato']

>>> scores = zeta(target, reference, segment_size=10)
>>> [z.word for z in scores[:2]], [z.word for z in scores[-2:]]
(['gato', 'ventana'], ['dormir', 'perro'])
```

Las palabras se comparan tal cual, así que las mayúsculas y minúsculas, los lemas y las palabras vacías se eligen en la extracción.

Más en la [documentación](https://sergeyshk.github.io/esTS/es/corpus/keyness/).

</details>

<details>
<summary><b>Conjuntos de datos</b></summary>

<br>

*   [spanish_literature](https://sergeyshk.github.io/esTS/es/datasets/spanishliterature/) - literatura en español de dominio público: 150 obras de 33 autores de España, Hispanoamérica y Filipinas, de Cervantes a los años veinte, en prosa, poesía, teatro y ensayo
*   [spanish_sonnets](https://sergeyshk.github.io/esTS/es/datasets/spanishsonnets/) - sonetos en español del Diachronic Spanish Sonnet Corpus (DISCO) de dominio público: 4259 sonetos de 1167 autores de los siglos XV-XX, cada verso con su patrón métrico y la etiqueta de su rima, la anotación automática de DISCO (CC BY 4.0)
*   [freq_dict](https://sergeyshk.github.io/esTS/es/datasets/freqdict/) - un diccionario de frecuencias de 86 091 lemas del español a partir de los libros de Google Books Ngram de 1980-2019: ipm, rango y D de Juilland por años, número de libros y categoría gramatical (CC BY 3.0)

Los textos se recortan al texto del autor y llevan el género, el autor, el título, los años de la primera publicación y el país; los registros se pueden filtrar por cualquiera de ellos y por la longitud del texto.

```python
>>> from ests.datasets import SpanishLiterature

>>> sl = SpanishLiterature()
>>> sl.download()
>>> for record in sl.get_records(author="galdos", year_from=1880, year_to=1884):
...     print(record["title"], record["year_from"], len(record["text"]))
La desheredada 1881 820454
El amigo Manso 1882 521156
La de Bringas 1884 413730
Tormento 1884 477286
```

El archivo (19 MB) se descarga una vez con `download()` en el directorio de datos; antes, `get_texts()` y `get_records()` lanzan `DatasetNotFoundError`.

Más en la [documentación](https://sergeyshk.github.io/esTS/es/datasets/spanishliterature/).

</details>

<details>
<summary><b>Visualizaciones</b></summary>

<br>

Los gráficos de matplotlib reciben los ejes `ax` y devuelven `Axes`; la red de colocaciones y el árbol de palabras los dibujan los ejecutables de Graphviz. La Delta coseno separa tres novelas de Galdós de tres de Unamuno:

```python
import matplotlib.pyplot as plt
from ests import WordsExtractor
from ests.corpus import delta
from ests.datasets import SpanishLiterature
from ests.visualizers import dendrogram_plot, pca_plot

# seis novelas de Galdós y de Unamuno del corpus de literatura
titles = (
    "Marianela",
    "Misericordia",
    "Torquemada en la hoguera",
    "Niebla",
    "Abel Sánchez",
    "La tía Tula",
)
sl = SpanishLiterature()
sl.download()
novels = {
    record["title"]: record["text"]
    for author in ("galdos", "unamuno")
    for record in sl.get_records(author=author)
    if record["title"] in titles
}
we = WordsExtractor(lowercase=True)
corpus = {title: we.extract(novels[title]) for title in titles}
distances = delta(corpus, n_mfw=100, variant="cosine")

fig, (left, right) = plt.subplots(1, 2, figsize=(13, 5))
dendrogram_plot(distances, ax=left)
pca_plot(corpus, n_mfw=100, ax=right)
```

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/stylometry.png" alt="Gráficos estilométricos" width="760">
</p>

Más en la [documentación](https://sergeyshk.github.io/esTS/es/visualizers/zipf/).

</details>

## Contribuir

Los informes de errores, las ideas y los pull requests son bienvenidos en las [issues](https://github.com/SergeyShk/esTS/issues). El entorno de desarrollo, las comprobaciones previas a un pull request y la organización del repositorio están en [CONTRIBUTING.md](https://github.com/SergeyShk/esTS/blob/master/CONTRIBUTING.md); las normas de convivencia, en el [código de conducta](https://github.com/SergeyShk/esTS/blob/master/CODE_OF_CONDUCT.md).

## Autores

*   Sergey Shkarin (kouki.sergey@gmail.com)

## Licencia

[MIT](https://github.com/SergeyShk/esTS/blob/master/LICENSE.txt)

## Cómo citar

Si usa **esTS** en su investigación o en su software, cítelo con la siguiente entrada BibTeX. Los mismos metadatos están en [CITATION.cff](https://github.com/SergeyShk/esTS/blob/master/CITATION.cff) («Cite this repository» en GitHub). El Concept DOI [10.5281/zenodo.22924655](https://doi.org/10.5281/zenodo.22924655) apunta a todas las versiones de la biblioteca; el DOI de una versión concreta está en la página de su publicación.

```bibtex
@software{esTS,
  author = {Sergey Shkarin},
  title = {{esTS, a library for statistics extraction from texts in Spanish}},
  year = 2026,
  doi = {10.5281/zenodo.22924655},
  url = {https://github.com/SergeyShk/esTS}
}
```
