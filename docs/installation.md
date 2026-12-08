# Installation

## Requirements

*   `python` 3.11 or newer
*   [`anyts`](https://sergeyshk.github.io/anyTS/) 1.0.0.dev15 or newer within 1.0, the language-independent core: the extractors, the basic statistics and the common readability formulas, the lexical diversity metrics, the corpus measures, the plots and the machinery of the highlighting come from it with the hooks of Spanish: the tokens and sentences of anySeg, the lemmas of esMorph, the syllables of esTS
*   [`anyseg`](https://github.com/SergeyShk/anySeg) 0.6.0.dev7 or newer within 0.6, the segmenter into tokens and sentences
*   [`esmorph`](https://github.com/SergeyShk/esMorph) 0.7 or newer within 0.7, the morphological analyzer: the lemmas, the parts of speech and the features of a text; its dictionary, built from the English and the Spanish Wiktionary with the context model of the UD treebanks AnCora and GSD, is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   [`essyntax`](https://github.com/SergeyShk/esSyntax) 0.3.0.dev3 or newer within 0.3, the dependency parser of the syntactic and the cohesion statistics; its model, trained on the UD treebanks AnCora and GSD, is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   `numpy`, `scipy`, `pandas`
*   `matplotlib` and `graphviz` for the [plots](visualizers/zipf.md), the extra `viz`

The dependencies are installed with the package, those of the plots with the extra `viz`. anySeg, esMorph and esSyntax are written in Rust and come as wheels for Linux, macOS and Windows on x86-64 and arm64; elsewhere pip builds them from the source, which needs [Rust](https://rustup.rs/). No trained model is downloaded apart: the morphology and the dependency parse come with esMorph and esSyntax. Without `viz` the statistics, the corpus functions, the highlighting and the command `ests` work, the report has no plots, and a plot raises `MissingDependencyError`. `import ests` does not load pandas: the corpus functions load it on first use.

!!! warning "Graphviz"
    The `graphviz` package of the extra `viz` is only a wrapper: rendering the [word tree](visualizers/word_tree.md) and the [network of collocations](visualizers/corpus.md#collocation_network) requires the executables of [Graphviz](https://graphviz.org/download/), installed separately (`brew install graphviz`, `apt install graphviz`, `conda install graphviz`), otherwise `render()` and displaying the graph in Jupyter fail with `ExecutableNotFound`. Nothing else needs them. The network of collocations uses the layout engine `neato`, which newer Ubuntu ships apart (`apt install libgvplugin-neato-layout8`).

## From PyPI

The distribution on PyPI is `pyests`, the package it installs is `ests`:

``` bash
pip install pyests
pip install "pyests[viz]"  # with the plots
```

## From the repository

``` bash
git clone https://github.com/SergeyShk/esTS.git
cd esTS
uv sync --all-groups
```

## Datasets { #datasets }

The [corpus of literature](datasets/spanishliterature.md), the [sonnets](datasets/spanishsonnets.md) and the [frequency dictionary](datasets/freqdict.md) are downloaded once by their `download()` method; the statistics of [`LexicalStats`](stats/lexical_stats.md) by the dictionary and [`keyness`](corpus/keyness.md) against it need `FreqDict().download()` or the command [`ests download`](cli.md). The archives go to the directory `ests_data` next to the installed package (`ests.constants.DEFAULT_DATA_DIR`), `dicts` for the dictionary and `texts` for the corpus and the sonnets. Where that directory cannot be written, pass another one in `data_dir` (`FreqDict(data_dir="...")`) or set the environment variable `ESTS_DATA_DIR` before the package is imported:

``` bash
export ESTS_DATA_DIR=~/ests_data
```
