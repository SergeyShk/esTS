# Spanish Texts Statistics (esTS)

![esTS](img/ests.svg)

*¿Cómo esTáS, texto?*

**esTS** computes statistics of Spanish texts: basic statistics, readability, lexical diversity, lexical sophistication, style, phonostatistics, morphology, syntax and cohesion - by published formulas with the coefficients and the scales of their authors, and by the parts of speech, the features and the dependencies of Universal Dependencies.

The source is a string or an [anySeg](https://github.com/SergeyShk/anySeg) document; the morphology comes from the [esMorph](https://github.com/SergeyShk/esMorph) analyzer, the dependency tree from the [esSyntax](https://github.com/SergeyShk/esSyntax) parser.

![How esTS computes the statistics](img/pipeline.svg)

Try it without installing in the [demo on Hugging Face Spaces](https://huggingface.co/spaces/SergeyShk/esTS): paste a text and get its readability, the metrics, the plots and the highlighting of its fragments.

## Features

<div class="grid cards" markdown>

-   :material-scissors-cutting:{ .lg .middle } __Extraction__

    ---

    Tokenizers of [sentences](extractors/sentences.md), [words](extractors/words.md) and [character N-grams](extractors/char_ngrams.md) that know the inverted marks, the dialogue dash and the abbreviations of Spanish, and the [paragraphs](extractors/sentences.md#split_paragraphs) of a text

    [:octicons-arrow-right-24: Extraction](extractors/sentences.md)

-   :material-file-tree:{ .lg .middle } __Document parse__

    ---

    The lemmas, the parts of speech and the features of the words in the context of the sentence and the dependency tree, in the annotation of Universal Dependencies

    [:octicons-arrow-right-24: Document parse](document.md)

-   :material-format-letter-case:{ .lg .middle } __Syllables and stress__

    ---

    Division of a word into syllables and its stress by the orthographic rules, with no dictionary

    [:octicons-arrow-right-24: Syllables and stress](syllables.md)

-   :material-counter:{ .lg .middle } __Basic statistics__

    ---

    Numbers of sentences, words, letters, syllables and punctuation marks by type, their distributions and the entropies of word lengths

    [:octicons-arrow-right-24: Basic statistics](stats/basic_stats.md)

-   :material-book-open-variant:{ .lg .middle } __Readability__

    ---

    Fernández Huerta, Szigriszt-Pazos with the INFLESZ scale, Gutiérrez de Polini, Crawford, Legibilidad µ, SOL, LIX and RIX with a consensus grade, the school stages of Spain and reading time, and formulas of other languages with their own coefficients

    [:octicons-arrow-right-24: Readability metrics](stats/readability_stats.md)

-   :material-chart-bell-curve:{ .lg .middle } __Lexical diversity__

    ---

    Type-Token Ratio and its variations, MATTR, MSTTR, Measure of Textual Lexical Diversity and its moving average, HD-D, the indices of Simpson and Yule, entropy, Orlov's Z, the burstiness of the lexemes, the laws of Zipf and Heaps, over the whole text or over windows with confidence intervals

    [:octicons-arrow-right-24: Lexical diversity metrics](stats/diversity_stats.md)

-   :material-alphabetical-variant:{ .lg .middle } __Morphology__

    ---

    Parts of speech and fifteen grammatical features of Universal Dependencies with the markers of Spanish: the moods, the non-finite forms, the clitic pronouns, the copulas `ser` and `estar`, the adverbs in `-mente`, the diminutives

    [:octicons-arrow-right-24: Morphological statistics](stats/morph_stats.md)

-   :material-file-tree:{ .lg .middle } __Syntax__

    ---

    Statistics of the dependency tree (dependency distances, depth, clauses, coordination, the production units of L2SCA, prepositional chains, the order of the subject and the object, the similarity of adjacent sentences) with the constructions of the administrative style: the passive with `ser` and with `se`, the participial and the gerund clauses, the chains of `de`, the split predicates

    [:octicons-arrow-right-24: Syntactic statistics](stats/syntax_stats.md)

-   :material-link-variant:{ .lg .middle } __Cohesion__

    ---

    Overlap of nouns, arguments and content words between sentences in the manner of Coh-Metrix and with the next sentences and paragraphs in the manner of TAACO, givenness, temporal cohesion and the density of 273 Spanish discourse markers by class and by place, between and within sentences

    [:octicons-arrow-right-24: Cohesion statistics](stats/cohesion_stats.md)

-   :material-school:{ .lg .middle } __Lexical sophistication__

    ---

    How rare the words of a text are, in the manner of TAALES: frequency, range, dispersion and surprisal by a [frequency dictionary](datasets/freqdict.md) of Google Books Ngram, the frequency bands top-1000 to 10000, lexical density, the shares of the proper nouns and the abbreviations

    [:octicons-arrow-right-24: Lexical sophistication statistics](stats/lexical_stats.md)

-   :material-feather:{ .lg .middle } __Style__

    ---

    SEO indicators of Advego and Text.ru (nausea, water content, spam score, naturalness by Zipf's law, keyword density) and the markers of the officialese by the Spanish-language guides to plain language: verbal nouns, compound prepositions, parenthetical expressions and clichés

    [:octicons-arrow-right-24: Style metrics](stats/style_stats.md)

-   :material-waveform:{ .lg .middle } __Phonetics__

    ---

    Shares of the classes of sounds of a rule-based transcription, consonant clusters, hiatuses, open syllables, hardness and the indices of alliteration and assonance

    [:octicons-arrow-right-24: Phonostatistics](stats/phon_stats.md)

-   :material-music-note:{ .lg .middle } __Verse__

    ---

    Metrical syllables and the meter of a poem, the stress profile and the types of the endecasílabo, the rhyme in full and by assonance with its scheme, the strophes and the form of a poem

    [:octicons-arrow-right-24: Verse statistics](stats/verse_stats.md)

-   :material-bookshelf:{ .lg .middle } __Corpus measures__

    ---

    [Keywords](corpus/keyness.md) against a reference corpus or the frequency dictionary, [collocations](corpus/collocations.md), the [dispersion](corpus/dispersion.md) of a word over the parts of a text, a [KWIC concordance](corpus/kwic.md), authorship by [stylometry](corpus/stylometry.md) (Burrows's Delta and rolling Delta, Zeta and its markers in segments, the Mendenhall curve, the function words) and the [comparison of corpora](corpus/compare.md) over 199 features of a text

    [:octicons-arrow-right-24: Corpus measures](corpus/keyness.md)

-   :material-database:{ .lg .middle } __Datasets__

    ---

    A [corpus of Spanish-language literature](datasets/spanishliterature.md) in the public domain (150 works by 33 authors in four genres), a [collection of sonnets](datasets/spanishsonnets.md) of the 15th-20th centuries with the metrical pattern and the rhyme of every line and a [frequency dictionary](datasets/freqdict.md) of 86,091 lemmas by Google Books Ngram

    [:octicons-arrow-right-24: Datasets](datasets/spanishliterature.md)

-   :material-chart-scatter-plot:{ .lg .middle } __Visualization__

    ---

    [Zipf's law](visualizers/zipf.md), [literature fingerprinting](visualizers/fingerprinting.md), [word tree](visualizers/word_tree.md), [corpus](visualizers/corpus.md) and [stylometric](visualizers/stylometry.md) plots, [vocabulary growth and frequency spectrum](visualizers/vocabulary.md), [sentence lengths](visualizers/sentences.md), the [rhythm of the lines](visualizers/verse.md) of a verse and the [highlighting of a text](visualizers/highlight.md) by the fragments the statistics count

    [:octicons-arrow-right-24: Visualizers](visualizers/zipf.md)

-   :material-console:{ .lg .middle } __Command line__

    ---

    Statistics of files as a table, JSON or CSV, by parts of a text, and an HTML report with the command `ests`

    [:octicons-arrow-right-24: Command line](cli.md)

-   :material-alert-circle-outline:{ .lg .middle } __Exceptions__

    ---

    Errors of one hierarchy whose classes are also built-in Python exceptions

    [:octicons-arrow-right-24: Exceptions and logging](exceptions.md)

</div>

## Installation

Requires Python 3.11 or newer.

``` bash
pip install pyests
```

The distribution on PyPI is `pyests`, the package it installs is `ests`. The dependencies and the datasets are on the [Installation](installation.md) page.

## Quick start

=== "Code"

    ``` python
    from ests import BasicStats, DiversityStats, ReadabilityStats

    text = "Hay tres clases de mentiras: mentiras, malditas mentiras y estadísticas"

    bs = BasicStats(text)
    bs.n_words, bs.n_syllables, bs.n_complex_words
    ReadabilityStats(text).flesch_reading_ease
    DiversityStats(text).ttr
    ```

=== "Result"

    ```
    (10, 23, 5)
    53.545000000000016
    0.8
    ```

The statistics of every sentence, line or paragraph come as a table from `BasicStats.by_parts(text, kind="sentences")`, and all the statistics of a class as a dictionary from `get_stats()` and as a printed table from `print_stats()`:

=== "Code"

    ``` python
    BasicStats(text).print_stats()
    ```

=== "Result"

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

A walkthrough of one short story with the tools of the library is in the notebook [examples/01_text_walkthrough.ipynb](https://github.com/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb), which opens in [Colab](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb); the notebooks on prose authors, sonnets and corpus measures are on the [examples](examples.md) page.
