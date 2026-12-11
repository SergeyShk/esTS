# Examples

Notebooks with examples of the library at work. The outputs of the cells are kept, so the notebooks read without running; the button opens a notebook in Google Colab, where the notebook installs the library - esTS 1.0 or newer.

| Notebook | What it shows | Colab |
|---|---|---|
| [01_text_walkthrough.ipynb](01_text_walkthrough.ipynb) | A short story by Horacio Quiroga, *El almohadón de pluma*, through the tools of the library - extraction, syllables, the statistics classes, the highlighting, the plots and the corpus measures - and the same classes over the 18 stories of the book in one table | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/01_text_walkthrough.ipynb) |
| [02_prose_authors.ipynb](02_prose_authors.ipynb) | Ten prose writers of `SpanishLiterature`: Burrows's and Cosine Delta between their works, the attribution of held-out works, Zeta and the chi-square of Kilgarriff for Galdós and Pardo Bazán, the comparison of Galdós and Blasco Ibáñez feature by feature and the Mendenhall curves | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/02_prose_authors.ipynb) |
| [03_sonnets.ipynb](03_sonnets.ipynb) | Meter, types of the endecasílabo, rhyme schemes and sound of the 4,259 sonnets of `SpanishSonnets` from the 15th century to the 20th, checked against the annotation of DISCO, with the seseo of the American poets | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/03_sonnets.ipynb) |
| [04_corpus_measures.ipynb](04_corpus_measures.ipynb) | The prose of Spain and of Spanish America about 1900: keywords against each other and against the frequency dictionary, the dispersion of regional words, collocations, a concordance of voseo, the laws of Zipf and Heaps and the comparison of the corpora | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/esTS/blob/master/examples/04_corpus_measures.ipynb) |

Locally: `uv sync --group examples`, then `uv run jupyter lab examples/`.
