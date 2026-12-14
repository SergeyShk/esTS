<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/ests.png" alt="esTS" width="340">
</p>

<h1 align="center">esTS</h1>

<p align="center">
  <i>¿Cómo esTáS, texto?</i>
</p>

<p align="center">
  <b>Spanish Texts Statistics</b> - a library for statistics extraction from texts in Spanish
</p>

<p align="center">
  <a href="https://huggingface.co/spaces/SergeyShk/esTS">Demo</a> ·
  <a href="https://sergeyshk.github.io/esTS/">Documentation</a> ·
  <a href="https://sergeyshk.github.io/esTS/examples/">Examples</a> ·
  <a href="https://pypi.org/project/pyests/">PyPI</a> ·
  <a href="https://github.com/SergeyShk/esTS/blob/master/README.es.md">Español</a>
</p>

<p align="center">
  <a href="https://pypi.org/project/pyests/"><img src="https://img.shields.io/pypi/v/pyests?logo=pypi&logoColor=FFE873" alt="Version"></a>
  <a href="https://pypi.org/project/pyests/"><img src="https://img.shields.io/pypi/pyversions/pyests.svg?logo=python&logoColor=FFE873" alt="Supported Python versions"></a>
  <a href="https://github.com/SergeyShk/esTS/actions/workflows/ci.yml"><img src="https://github.com/SergeyShk/esTS/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json" alt="Ruff"></a>
  <a href="https://github.com/SergeyShk/esTS/blob/master/LICENSE.txt"><img src="https://img.shields.io/github/license/sergeyshk/esTS.svg" alt="License"></a>
  <a href="https://huggingface.co/spaces/SergeyShk/esTS"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20Spaces-demo-blue" alt="Demo on Hugging Face Spaces"></a>
  <a href="https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open in Colab"></a>
  <a href="https://doi.org/10.5281/zenodo.22924655"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.22924655.svg" alt="DOI"></a>
</p>

---

**esTS** computes statistics of Spanish texts: basic statistics, readability, lexical diversity, lexical sophistication, style, phonostatistics, morphology, syntax and cohesion - by published formulas with the coefficients and the scales of their authors, and by the parts of speech and the features of Universal Dependencies.

The source is a string or an [anySeg](https://github.com/SergeyShk/anySeg) document; the morphology comes from the [esMorph](https://github.com/SergeyShk/esMorph) analyzer, the dependency tree from the [esSyntax](https://github.com/SergeyShk/esSyntax) parser. Try it without installing in the [demo on Hugging Face Spaces](https://huggingface.co/spaces/SergeyShk/esTS): paste a text and get its readability, the metrics, the plots and the highlighting of its fragments. The [notebooks](https://sergeyshk.github.io/esTS/examples/) show the library on its datasets - a short story through the tools of the library, prose authors, sonnets and corpus measures; the first one opens in [Colab](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb).

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/pipeline.svg" alt="How esTS computes the statistics" width="760">
</p>

* **[Object extraction](https://sergeyshk.github.io/esTS/extractors/sentences/)** - configurable sentence, word and character N-gram tokenizers that know the inverted marks, the dialogue dash and the abbreviations of Spanish, and the paragraphs of a text
* **[Syllables and stress](https://sergeyshk.github.io/esTS/syllables/)** - rule-based syllabification and the stressed syllable derived from the spelling, with no dictionary
* **[Basic statistics](https://sergeyshk.github.io/esTS/stats/basic_stats/)** - counts of sentences, words, letters, syllables and punctuation marks by type, with distributions, normalized shares and the entropies of word lengths
* **[Readability metrics](https://sergeyshk.github.io/esTS/stats/readability_stats/)** - Fernández Huerta, Szigriszt-Pazos with the INFLESZ scale, Gutiérrez de Polini, Crawford, Legibilidad µ, SOL, LIX and RIX, with a consensus grade, the school stages of Spain and reading time, and formulas of other languages with their own coefficients
* **[Lexical diversity metrics](https://sergeyshk.github.io/esTS/stats/diversity_stats/)** - 34 metrics: TTR and its variations, MATTR, MSTTR, MTLD and MAMTLD, HD-D, Simpson's and Yule's indices, entropy, Orlov's Z, the burstiness of the lexemes, Zipf's and Heaps' laws
* **[Morphological statistics](https://sergeyshk.github.io/esTS/stats/morph_stats/)** - parts of speech and fifteen grammatical features of Universal Dependencies, with the markers of Spanish: the moods, the non-finite forms, the clitic pronouns, `ser` against `estar`, the adverbs in `-mente`, the diminutives
* **[Corpus measures](https://sergeyshk.github.io/esTS/corpus/keyness/)** - keywords against a reference corpus or the frequency dictionary, collocations, the dispersion of a word over the parts of a text, a KWIC concordance and the stylometry of authorship: Burrows's Delta with its variants and rolling Delta, Zeta, Kilgarriff's chi-square, the Mendenhall curve, the profile of the function words; the comparison of two corpora by 210 features of a text with effect sizes
* **[Visualizers](https://sergeyshk.github.io/esTS/visualizers/zipf/)** - Zipf's law, literature fingerprinting, a word tree, lexical dispersion and keywords, a network of collocations, a dendrogram, PCA and MDS by Delta, the distances within and between authors, rolling Delta and Zeta, the Mendenhall curves, vocabulary growth and the frequency spectrum, sentence lengths, the rhythm of the lines of a verse, and the highlighting of the fragments the statistics count, such as long sentences and passives
* **[Datasets](https://sergeyshk.github.io/esTS/datasets/spanishliterature/)** - Spanish-language literature in the public domain: 150 works by 33 authors in four genres; 4,259 sonnets of the 15th-20th centuries with the metrical pattern and the rhyme of every line; a frequency dictionary of 86,091 lemmas by Google Books Ngram
* **[Command line](https://sergeyshk.github.io/esTS/cli/)** - the command `ests`: the statistics of text files as a table, JSON or CSV, for the whole text or by sentences, lines and paragraphs, an HTML report of a text in one page and the download of the frequency dictionary
* **[Cohesion statistics](https://sergeyshk.github.io/esTS/stats/cohesion_stats/)** - the overlap of nouns, arguments and content words between sentences, givenness and temporal cohesion in the manner of Coh-Metrix, the overlap with the next sentences and paragraphs of TAACO, with the density of 273 Spanish discourse markers by class and by place
* **[Lexical sophistication statistics](https://sergeyshk.github.io/esTS/stats/lexical_stats/)** - how rare the words of a text are in the language: the frequency, range and dispersion of the lemmas by a dictionary of Google Books Ngram, the frequency bands top-1000 to 10000, surprisal, perplexity, lexical density and the shares of the proper nouns and the abbreviations
* **[Style metrics](https://sergeyshk.github.io/esTS/stats/style_stats/)** - the SEO indicators of Advego and Text.ru (nausea, water content, spam score, naturalness by Zipf's law, keyword density) and the markers of the officialese style by the Spanish-language guides to plain language: verbal nouns, compound prepositions, parenthetical expressions and clichés
* **[Phonostatistics](https://sergeyshk.github.io/esTS/stats/phon_stats/)** - the shares of the classes of sounds, consonant clusters, hiatuses, open syllables, hardness and the indices of alliteration and assonance, over the sounds of a rule-based transcription
* **[Verse statistics](https://sergeyshk.github.io/esTS/stats/verse_stats/)** - the scansion of Spanish verse by its syllabic meter: the metrical syllables, the meter of a poem, the stress profile and the types of the endecasílabo, the rhyme in full and by assonance with its scheme, the strophes and the form of a poem
* **[Syntactic statistics](https://sergeyshk.github.io/esTS/stats/syntax_stats/)** - the dependency tree by distances, depth, clauses and coordination, the production units of L2SCA, prepositional chains, the order of the subject and the object, the similarity of adjacent sentences, with the constructions of the administrative style: the passive with `ser` and with `se`, the participial and the gerund clauses, the chains of `de`, the split predicates, the impersonal `se`, the ratio of nouns to verbs

## Installation

Requires Python 3.11 or newer. The language-independent part - the extractors, the basic statistics and the common readability formulas, the lexical diversity metrics, the corpus measures and the plots - comes from the [anyTS](https://github.com/SergeyShk/anyTS) core; the tokens and sentences come from the segmenter [anySeg](https://github.com/SergeyShk/anySeg), the parts of speech and lemmas from the morphological analyzer [esMorph](https://github.com/SergeyShk/esMorph), and the dependency tree from the parser [esSyntax](https://github.com/SergeyShk/esSyntax). All four are installed with the package.

```bash
pip install pyests
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv add pyests
```

The plots need matplotlib and graphviz of the extra `viz`: `pip install "pyests[viz]"`. The distribution on PyPI is `pyests`, the package it installs is `ests`. No trained model is downloaded apart: the morphology and the dependency parse come with esMorph and esSyntax. What a version promises is in [Compatibility](https://sergeyshk.github.io/esTS/installation/#compatibility).

The statistics by the frequency dictionary need it downloaded once with `ests download` or `FreqDict().download()`. The datasets go to the directory `ests_data` next to the installed package, or to the one passed in `data_dir` or set in `ESTS_DATA_DIR` before the package is imported.

## Quick start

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

All the statistics of a class come as the dictionary `get_stats()` and the table `print_stats()`, those of every sentence, line or paragraph as the table `BasicStats.by_parts(text, kind="sentences")` with a row per part; and so for the other classes.

The same statistics without Python - with the command `ests` (a table, JSON or CSV, by parts of a text) and an HTML report in one page:

```bash
ests download  # the frequency dictionary, once
ests stats -f json texto.txt
ests report texto.txt -o informe.html
```

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/cli.gif" alt="The ests command in a terminal" width="760">
</p>

More in the [documentation](https://sergeyshk.github.io/esTS/cli/).

## Comparison with textstat and textacy

On 856 windows of the prose of [`SpanishLiterature`](https://sergeyshk.github.io/esTS/datasets/spanishliterature/) textstat and textacy compute the Spanish formulas with the same coefficients, but count syllables with the hyphenation dictionary pyphen, which does not split off a single letter or a hiatus (`a-bue-lo`, `dí-a`), and rate a text 4-7 points easier. In a sample of 100 words that esTS and pyphen divide differently esTS is right on all 97 real words.

| Library | Szigriszt-Pazos: Spearman's ρ with esTS | Median difference from esTS | Thousand characters per second |
| :------ | :-------------------------------------- | :-------------------------- | :----------------------------- |
| esTS | - | - | 2229 |
| textstat | 0.96 | +6.9 | 2318 |
| textacy | 0.92 | +4.6 | 70 |

The other formulas, the method and the run are on the [comparison](https://sergeyshk.github.io/esTS/benchmark/) page.

## Features

### Object extraction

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

More in the [documentation](https://sergeyshk.github.io/esTS/extractors/sentences/).

<details>
<summary><b>Syllables and stress</b></summary>

<br>

Adverbs in `-mente` carry two stresses, and hyphenated compounds one per part:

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

More in the [documentation](https://sergeyshk.github.io/esTS/syllables/).

</details>

<details>
<summary><b>Basic statistics</b></summary>

<br>

A complex word has three or more syllables, a long word seven or more letters:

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

More in the [documentation](https://sergeyshk.github.io/esTS/stats/basic_stats/).

</details>

<details>
<summary><b>Readability metrics</b></summary>

<br>

The coefficients of the Flesch reading ease are selected by `preset`: by default the *fórmula de perspicuidad* of Szigriszt-Pazos with the INFLESZ scale (`general`), or Fernández Huerta with the bands of its author (`classic`). The [formulas of other languages](https://sergeyshk.github.io/esTS/stats/unadapted_readability_stats/) (`UnadaptedReadabilityStats`) - FORCAST, Linsear Write, Wiener Sachtextformel, Gulpease and others - have no calibration for Spanish: they suit comparing texts, not a Spanish grade.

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

More in the [documentation](https://sergeyshk.github.io/esTS/stats/readability_stats/).

</details>

<details>
<summary><b>Lexical diversity metrics</b></summary>

<br>

Any metric can be computed over windows of equal length, to compare texts of different lengths, with a confidence interval of the mean.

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

More in the [documentation](https://sergeyshk.github.io/esTS/stats/diversity_stats/).

</details>

<details>
<summary><b>Morphological statistics</b></summary>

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

More in the [documentation](https://sergeyshk.github.io/esTS/stats/morph_stats/).

</details>

<details>
<summary><b>Syntactic statistics</b></summary>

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

More in the [documentation](https://sergeyshk.github.io/esTS/stats/syntax_stats/).

</details>

<details>
<summary><b>Cohesion statistics</b></summary>

<br>

The measures follow Coh-Metrix in its Spanish adaptation Coh-Metrix-Esp, and the discourse markers fall into seven classes, from causal and adversative to reformulative:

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

More in the [documentation](https://sergeyshk.github.io/esTS/stats/cohesion_stats/).

</details>

<details>
<summary><b>Lexical sophistication statistics</b></summary>

<br>

The statistics follow TAALES:

```python
>>> from ests import LexicalStats
>>> from ests.datasets import FreqDict

>>> FreqDict().download()
>>> ls = LexicalStats("El felinólogo examinaba al minino con parsimonia")
>>> ls.coverage, ls.p_top1000, round(ls.surprisal, 2)
(0.875, 0.5, 12.21)
```

More in the [documentation](https://sergeyshk.github.io/esTS/stats/lexical_stats/).

</details>

<details>
<summary><b>Style metrics</b></summary>

<br>

```python
>>> from ests import StyleStats

>>> ss = StyleStats("Se procedió a la revisión del expediente en el marco del plan a la mayor brevedad.")
>>> ss.compound_prepositions, ss.cliches, ss.verbal_nouns
(6.25, 12.5, 20.0)

>>> ss.markers()
{'verbal_nouns': ('revisión',), 'compound_prepositions': ('en el marco del',), 'parentheticals': (), 'cliches': ('procedió a', 'a la mayor brevedad')}
```

More in the [documentation](https://sergeyshk.github.io/esTS/stats/style_stats/).

</details>

<details>
<summary><b>Phonostatistics</b></summary>

<br>

The statistics count the sounds, not the letters: `h` is silent, `ll` and `rr` are one sound.

```python
>>> from ests import PhonStats

>>> ps = PhonStats("Los suspiros se escapan de su boca de fresa")
>>> round(ps.p_voiceless, 3), round(ps.hardness, 3), ps.sounds[-1]
(0.371, 0.684, ('f', 'r', 'e', 's', 'a'))
```

More in the [documentation](https://sergeyshk.github.io/esTS/stats/phon_stats/).

</details>

<details>
<summary><b>Verse statistics</b></summary>

<br>

The metrical syllables of a line take the synalepha and the law of the final stress into account and are fitted to the meter of the poem; no model and no dictionary are needed.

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

More in the [documentation](https://sergeyshk.github.io/esTS/stats/verse_stats/).

</details>

<details>
<summary><b>Document parse</b></summary>

<br>

`parse_document` gives the document every class reads, with the analyses of esMorph in the context of the sentence and the dependency tree of esSyntax; a document parsed once is passed to several classes, which read it as it is:

```python
>>> from ests import MorphStats, SyntaxStats, parse_document

>>> document = parse_document("Salió del cine.")
>>> [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
[('Salió', 'salir', 'VERB', 0, 'root'), ('de', 'de', 'ADP', 4, 'case'), ('el', 'el', 'DET', 4, 'det'), ('cine', 'cine', 'NOUN', 1, 'obl'), ('.', '.', 'PUNCT', 1, 'punct')]

>>> MorphStats(document).pos, SyntaxStats(document).tree_depth
(('VERB', 'ADP', 'DET', 'NOUN'), 2.0)
```

More in the [documentation](https://sergeyshk.github.io/esTS/stats/syntax_stats/#parse_document).

</details>

<details>
<summary><b>Corpus measures</b></summary>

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

Words are compared as they are, so case, lemmas and stop words are chosen at the extraction.

More in the [documentation](https://sergeyshk.github.io/esTS/corpus/keyness/).

</details>

<details>
<summary><b>Datasets</b></summary>

<br>

*   [spanish_literature](https://sergeyshk.github.io/esTS/datasets/spanishliterature/) - Spanish-language literature in the public domain: 150 works by 33 authors from Spain, Latin America and the Philippines, from Cervantes to the 1920s, in prose, poems, drama and publicism
*   [spanish_sonnets](https://sergeyshk.github.io/esTS/datasets/spanishsonnets/) - Spanish sonnets of the Diachronic Spanish Sonnet Corpus (DISCO) in the public domain: 4,259 sonnets by 1,167 authors of the 15th-20th centuries, every line with its metrical pattern and the label of its rhyme, the automatic annotation of DISCO (CC BY 4.0)
*   [freq_dict](https://sergeyshk.github.io/esTS/datasets/freqdict/) - a frequency dictionary of 86,091 Spanish lemmas from the books of Google Books Ngram of 1980-2019: ipm, range and Juilland's D over the years, the number of books and the part of speech (CC BY 3.0)

The texts are cut to the text of the author and come with the genre, the author, the title, the years of the first publication and the country; the records can be filtered by any of them and by the length of the text.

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

The archive (19 MB) is downloaded once by `download()` into the data directory; before that `get_texts()` and `get_records()` raise `DatasetNotFoundError`.

More in the [documentation](https://sergeyshk.github.io/esTS/datasets/spanishliterature/).

</details>

<details>
<summary><b>Visualizers</b></summary>

<br>

The matplotlib plots take the axes `ax` and return `Axes`; the network of collocations and the word tree are rendered by the executables of Graphviz. Cosine Delta separates three novels by Galdós from three by Unamuno:

```python
import matplotlib.pyplot as plt
from ests import WordsExtractor
from ests.corpus import delta
from ests.datasets import SpanishLiterature
from ests.visualizers import dendrogram_plot, pca_plot

# six novels by Galdós and Unamuno from the corpus of literature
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
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS/master/docs/img/stylometry.png" alt="Stylometric plots" width="760">
</p>

More in the [documentation](https://sergeyshk.github.io/esTS/visualizers/zipf/).

</details>

## Contributing

Bug reports, ideas and pull requests are welcome in the [issues](https://github.com/SergeyShk/esTS/issues). The development environment, the checks before a pull request and the layout of the repository are in [CONTRIBUTING.md](https://github.com/SergeyShk/esTS/blob/master/CONTRIBUTING.md); the rules of conduct are in the [code of conduct](https://github.com/SergeyShk/esTS/blob/master/CODE_OF_CONDUCT.md).

## Authors

*   Sergey Shkarin (kouki.sergey@gmail.com)

## License

[MIT](https://github.com/SergeyShk/esTS/blob/master/LICENSE.txt)

## Citation

Please use the following BibTeX entry for citing **esTS** if you use it in your research or software. The same metadata is in [CITATION.cff](https://github.com/SergeyShk/esTS/blob/master/CITATION.cff) ("Cite this repository" on GitHub). The Concept DOI [10.5281/zenodo.22924655](https://doi.org/10.5281/zenodo.22924655) points at every version of the library; the DOI of a single version is on the page of its release.

```bibtex
@software{esTS,
  author = {Sergey Shkarin},
  title = {{esTS, a library for statistics extraction from texts in Spanish}},
  year = 2026,
  doi = {10.5281/zenodo.22924655},
  url = {https://github.com/SergeyShk/esTS}
}
```
