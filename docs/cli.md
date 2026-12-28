# Command line

The command `ests` counts the statistics of texts without Python code: it prints them as a table, JSON or CSV, for the whole text or its parts, writes an HTML report and downloads the frequency dictionary. It is installed with the library; `python -m ests` is the same.

``` bash
ests download
ests stats texto.txt
ests stats -f json capitulo1.txt capitulo2.txt
ests stats -s basic,readability -p sentences -f csv -o oraciones.csv texto.txt
cat texto.txt | ests stats -f json
ests report texto.txt -t "Mi texto" -o informe.html
```

![The ests command in a terminal](img/cli.gif)

## Command { #Command }

--8<-- "cli.md:Command"

In esTS a text is split into sentences and tokens by anySeg once for all the classes, analyzed by esMorph when `style`, `morph` or `lexical` is among them and parsed by esSyntax when `syntax` or `cohesion` is ([`parse_document`](stats/syntax_stats.md#parse_document)), the longest step of the count; `ests report` always parses it, for the highlighted text. The classes of `-s` are:

| Name | Class |
| :--- | :---- |
| `basic` | [`BasicStats`](stats/basic_stats.md) |
| `readability` | [`ReadabilityStats`](stats/readability_stats.md) |
| `unadapted_readability` | [`UnadaptedReadabilityStats`](stats/unadapted_readability_stats.md) |
| `diversity` | [`DiversityStats`](stats/diversity_stats.md) |
| `morph` | [`MorphStats`](stats/morph_stats.md) |
| `lexical` | [`LexicalStats`](stats/lexical_stats.md) |
| `style` | [`StyleStats`](stats/style_stats.md) |
| `phon` | [`PhonStats`](stats/phon_stats.md) |
| `cohesion` | [`CohesionStats`](stats/cohesion_stats.md) |
| `syntax` | [`SyntaxStats`](stats/syntax_stats.md) |
| `verse` | [`VerseStats`](stats/verse_stats.md), only by its name in `-s` |

`ests download` downloads the [frequency dictionary](datasets/freqdict.md) `freq_dict` for `lexical`; without it the class is not counted, and its error names this command.

## Report { #Report }

--8<-- "report.md:Report"

In esTS `Report` is in `ests.report`: its classes are `STATS_CLASSES` of the same module, the classes of the command but `verse`; the columns of the sentences are the characters, the words, the syllables, the Flesch reading ease and the water; the highlighting is [`HighlightedText`](visualizers/highlight.md) with its default layers. The texts of the report are in English, as those of `print_stats`, and the readings keep the names of the bands of their scales (`bastante fácil`).

=== "Code"

    ``` python
    from ests.report import Report

    report = Report(
        "El gato duerme en la ventana. El perro ladra en el patio.",
        title="Dos oraciones",
        skip_errors=True,
    )
    report.save("informe.html")
    report.stats["basic"].n_words, len(report.document.sentences)
    ```

=== "Result"

    ```
    (12, 2)
    ```
