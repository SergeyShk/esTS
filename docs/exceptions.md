# Exceptions and logging

## Exceptions

All library exceptions inherit the base class `EstsError` and a built-in Python class, so they can be caught by either, for example by `except ValueError`.

| Exception | Built-in class | When raised |
| :-------- | :------------- | :---------- |
| `EstsError` | `Exception` | Base class, never raised itself |
| `SourceTypeError` | `TypeError` | Data or a hook of a wrong type: the source is neither a string nor a `Document`, a string is passed where a list of words is expected (`stopwords="de"`), the frequencies of `zipf` are not a `Counter`, the tokenizer is not callable and the like |
| `SourceError` | `ValueError` | The source has no words, sentences, texts or collocations, lacks the annotation a statistic needs (parts of speech, lemmas, dependency parse), has fewer texts than the measure needs, or nothing is left after culling |
| `ParameterError` | `ValueError` | An option or a number given to a function (a count of a formula, for one) is of a wrong type or out of range (`top_n="5"`, `mattr_window_len=2.5`); an unknown preset, scale, metric, measure, variant, layer of the highlighting and the like |
| `UnknownStatError` | `ParameterError`, `KeyError` | An unknown statistic is requested by name, as in `DiversityStats.windowed` |
| `DatasetNotFoundError` | `OSError` | A dataset is not downloaded; the message gives the command that fixes it |
| `DataFileError` | `ValueError` | The archive of a dataset cannot be extracted or is unsafe, or a line of a dataset file cannot be read |
| `DownloadError` | `RuntimeError` | The file could not be downloaded or its directory created, or it failed the checksum twice |
| `MissingDependencyError` | `ImportError` | A plot needs matplotlib or graphviz of the extra `viz`, which is not installed |

The classes are available from `ests` and from `ests.exceptions`. They are the classes of the [anyTS](https://sergeyshk.github.io/anyTS/exceptions/) core under the same names, `EstsError` being its `anyts.exceptions.AnyTSError`: aliases, not subclasses, so `except EstsError` catches the errors raised by the code of the core too, and a traceback shows `anyts.exceptions.SourceTypeError`.

=== "Code"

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

=== "Result"

    ```
    The lower N-gram bound is greater than the upper
    SourceTypeError
    ```

## Logging

The library prints nothing on its own: the anyTS core sends messages about downloading and extracting datasets (the `download()` methods) to the `anyts` logger at the `INFO` level. They are silent by default; to see them, configure logging in your application:

=== "Code"

    ``` python
    import logging

    from ests.datasets import SpanishSonnets

    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    SpanishSonnets(data_dir="/tmp/ests_data").download()
    ```

=== "Result"

    ```
    anyts.datasets: Downloading the file https://github.com/SergeyShk/esTS/raw/641a12fe7fe3d518252edfa3b28c24b350f8755d/ests/datasets/data/spanish_sonnets_v1.tar.xz
    anyts.datasets: The file is downloaded: /tmp/ests_data/spanish_sonnets_v1.tar.xz
    anyts.datasets: Extracting the archive /tmp/ests_data/spanish_sonnets_v1.tar.xz
    ```

The `print_stats()` methods of the statistics classes, `MorphStats.print_markers()` and `print_kwic()` write to standard output; logging does not affect them.
