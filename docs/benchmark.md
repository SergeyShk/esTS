# Comparison with textstat and textacy

The Spanish readability formulas of esTS, [textstat](https://github.com/textstat/textstat) 0.7.13 (`set_lang("es")`) and [textacy](https://textacy.readthedocs.io/) 0.13 (spaCy model `es_core_news_sm` 3.8) on the same texts: 856 windows of 500 words, up to 8 from each of the 107 prose works of [`SpanishLiterature`](datasets/spanishliterature.md). The three libraries take the same coefficients, so the comparison checks how they count sentences, words and syllables.

## Agreement

Spearman's ρ is the agreement with esTS in the order of the texts, the difference is the median of the value of the library minus that of esTS.

| Formula | Library | Spearman's ρ with esTS | Median difference from esTS |
| :------ | :------ | :--------------------- | :-------------------------- |
| Szigriszt-Pazos | textstat | 0.96 | +6.9 |
| Szigriszt-Pazos | textacy | 0.92 | +4.6 |
| Fernández Huerta | textstat | 0.96 | +6.6 |
| Fernández Huerta | textacy | 0.92 | +4.3 |
| Gutiérrez de Polini | textstat | 0.97 | -0.4 |
| Crawford | textstat | 0.97 | -0.6 |
| Legibilidad µ | textacy | 0.80 | -0.7 |

textstat and textacy count syllables with the hyphenation dictionary [pyphen](https://pyphen.org/), which finds fewer of them (below), so by their reading ease a text is 4-7 points easier and by the formula of Crawford half a grade lower. The index of Gutiérrez de Polini counts letters instead of syllables, and its row differs only by the counts of words and sentences. textacy counts the dash of a dialogue glued to a word (`--No`) and the period of an abbreviation (`Sr.`) in the length of the word and takes numbers for words, which changes the spread of word lengths that Legibilidad µ rests on.

## Syllables

esTS and pyphen divide 12% of the 427 thousand words of the windows differently (8836 of the 39700 distinct words). In 100 of these words, drawn with their frequency as the weight, esTS is right on all 97 real words; the other three are the letters `l` and `v` and the Roman numeral `viii`. pyphen breaks words at line ends, not into syllables: it does not split off a single letter (`a-bue-lo` - `abue-lo`, `u-na` - `una`), does not split a hiatus (`dí-a`, `te-ní-a`, `to-re-ar`) and misses some breaks inside a word (`ve-ne-no` - `ve-neno`).

## Speed

One pass over the 856 windows (2.5 million characters) on an Apple M3 Pro with Python 3.11; for textacy it includes the spaCy parse, without which its formulas are not computed. The table gives the median of three runs, which differ by up to 25%.

| Library | Time, s | Thousand characters per second |
| :------ | :------ | :----------------------------- |
| esTS | 1.1 | 2229 |
| textstat | 1.1 | 2318 |
| textacy | 35.6 | 70 |

## Reproduction

The script [`scripts/benchmark.py`](https://github.com/SergeyShk/esTS/blob/master/scripts/benchmark.py) runs in a clone of the repository, on the first run downloads the dataset `SpanishLiterature` (19 MB) into the given folder and also prints the sample of words with the syllables of esTS and pyphen:

``` bash
uv run --with textstat==0.7.13 --with textacy==0.13.0 \
    --with "es_core_news_sm @ https://github.com/explosion/spacy-models/releases/download/es_core_news_sm-3.8.0/es_core_news_sm-3.8.0-py3-none-any.whl" \
    python scripts/benchmark.py benchmark_data
```
