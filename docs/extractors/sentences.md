# Sentence extraction

``` {.python .signature}
SentsExtractor(*, tokenizer=None, min_len=0, max_len=0)
```

--8<-- "extractors/sentences.md:SentsExtractor"

The class extends the `SentsExtractor` of the [anyTS](https://sergeyshk.github.io/anyTS/extractors/sentences/) core with the hook of Spanish: its default tokenizer, the method `sentenize(text)`, is the segmenter [anySeg](https://github.com/SergeyShk/anySeg) (`ests.utils.iter_text_sents`). It knows the inverted marks, the dialogue dash and the abbreviations of Spanish: a dash before a lower-case word opens a remark of the narrator, so `¿Vienes? —preguntó él.` is one sentence and `¿Vienes? —Sí.` two. A line without a final mark before a line that starts with an upper-case word (a heading, an item of a list) ends a sentence, a line break before a lower-case word does not.

=== "Code"

    ``` python
    from ests import SentsExtractor

    text = "¿No tienes cien euros? ¡Ten cien amigos! El Sr. García lo dijo... Y se fue."
    SentsExtractor().extract(text)
    ```

=== "Result"

    ```
    ('¿No tienes cien euros?', '¡Ten cien amigos!', 'El Sr. García lo dijo...', 'Y se fue.')
    ```

## Parameters

--8<-- "extractors/sentences.md:SentsExtractor-parameters"

## Methods

--8<-- "extractors/sentences.md:SentsExtractor-extract"

=== "Code"

    ``` python
    import re

    SentsExtractor().extract("Novedades\n\nImportación más\nrápida. Menos errores\n\n¡Gracias!")
    SentsExtractor(tokenizer=re.compile(r", ")).extract("No tengas 100 euros, ten 100 amigos")
    ```

=== "Result"

    ```
    ('Novedades', 'Importación más\nrápida.', 'Menos errores', '¡Gracias!')
    ('No tengas 100 euros', 'ten 100 amigos')
    ```

## Paragraphs { #split_paragraphs }

--8<-- "extractors/sentences.md:split_paragraphs"

In esTS the function is imported from `ests.extractors`.

=== "Code"

    ``` python
    from ests.extractors import split_paragraphs

    split_paragraphs("Capítulo I\n\nEra una noche oscura.\nLlovía.\n\n* * *\n\nAmaneció.")
    ```

=== "Result"

    ```
    ['Capítulo I', 'Era una noche oscura.\nLlovía.', '* * *', 'Amaneció.']
    ```
