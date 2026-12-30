# Extracción de palabras

``` {.python .signature}
WordsExtractor(*, tokenizer=None, filter_punct=True, filter_nums=False, use_lexemes=False, stopwords=None, lowercase=False, ngram_range=(1, 1), min_len=0, max_len=0)
```

<!-- core: extractors/words.md:WordsExtractor ee077d8 -->
Clase para extraer palabras de un texto.

Excepciones:

- `ParameterError` - un `ngram_range` que no es un par de enteros o cuyo límite inferior es menor que uno o mayor que el superior, un límite de longitud que no es un entero, un límite negativo, un mínimo mayor que el máximo, un interruptor que no es un `bool`;
- `SourceTypeError` - palabras vacías que no son una colección de cadenas.

La clase extiende el `WordsExtractor` del núcleo [anyTS](https://sergeyshk.github.io/anyTS/extractors/words/) con los ganchos del español:

| Gancho | Español |
| :----- | :------ |
| `tokenize(text)` | los tokens del segmentador [anySeg](https://github.com/SergeyShk/anySeg), `ests.utils.iter_tokens` |
| `lemmatize(word)` | los lemas de esMorph, [`ests.utils.lemmatize`](../document.md#lemmatize) |
| `number_pattern` | números con signo, rangos, fracciones, fechas, horas, porcentajes y ordinales: `-5`, `+7`, `1990-1995`, `1.500,50`, `12/03/2020`, `3:30`, `10%`, `3.º`, `1.ª`, `2do` |

!!! note "Nota"
    Los tokens siguen las convenciones de UD para el español (AnCora): los signos de puntuación, incluidos `¿` y `¡`, los números como `1.500,50` y `3.º`, las contracciones `del` y `al` y las abreviaturas como `Sr.` son tokens únicos, las palabras con pronombres enclíticos (`dámelo`) no se separan, y las rayas de un diálogo pegadas a las palabras se separan (`--No`, `sí--dijo`). Un documento de [`parse_document`](../document.md#parse_document) tiene los mismos tokens.

!!! note "Nota"
    El extractor toma cada palabra por separado, sin su oración, y le da el lema de su primer análisis según [esMorph](https://github.com/SergeyShk/esMorph): `Tienes` - `tener`, `NIÑOS` - `niño`, un verbo con clíticos es el verbo (`dámelo` - `dar`), y un nombre propio conserva su forma (`Madrid`).

=== "Código"

    ``` python
    from ests import WordsExtractor

    text = "No tengas 100 euros, ten 100 amigos"

    we = WordsExtractor(use_lexemes=True, stopwords=["no"], filter_nums=True, ngram_range=(1, 2))
    we.extract(text)
    ```

=== "Resultado"

    ```
    ('tener', 'euro', 'tener', 'amigo', 'tener_euro', 'euro_tener', 'tener_amigo')
    ```

## Parámetros

<!-- core: extractors/words.md:WordsExtractor-parameters 234b185 -->
| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :------ | :---------- |
| `tokenizer` | `Pattern` / `Callable` | `None` | Tokenizador o expresión regular; por defecto, el método `tokenize` |
| `filter_punct` | `bool` | `True` | Filtrar los signos de puntuación |
| `filter_nums` | `bool` | `False` | Filtrar los números que reconoce `number_pattern` |
| `use_lexemes` | `bool` | `False` | Usar los lemas de las palabras del método `lemmatize` |
| `stopwords` | `Collection[str]` | `None` | Palabras vacías, comparadas sin distinguir mayúsculas |
| `lowercase` | `bool` | `False` | Convertir las palabras a minúsculas |
| `ngram_range` | `tuple[int, int]` | `(1, 1)` | Límite inferior y superior del tamaño de los N-gramas |
| `min_len` | `int` | `0` | Longitud mínima de la palabra extraída en caracteres, `0` sin límite |
| `max_len` | `int` | `0` | Longitud máxima de la palabra extraída en caracteres, `0` sin límite |

!!! note "Nota"
    Una expresión regular como tokenizador es un separador para `re.split`. Los filtros se aplican en este orden: puntuación, números, lematización, minúsculas, palabras vacías, longitud de la palabra. Un signo de puntuación es un token solo de signos y símbolos, también de varios caracteres: `?!`, `--`, `…`, `€` (`anyts.utils.is_punctuation`). Los tokens vacíos y de espacios se descartan antes de los filtros. Los N-gramas unen las palabras con `_`.

!!! note "Nota"
    Una lista de palabras vacías ya hecha es `ests.constants.STOPWORDS`, las formas sin contenido que las [métricas de estilo](../stats/style_stats.md) cuentan como agua: las clases cerradas de la gramática y los adverbios que señalan, preguntan, niegan, afirman o focalizan.

## Métodos

<!-- core: extractors/words.md:WordsExtractor-extract 383f135 -->
`extract(text)` extrae las palabras de un texto.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Cadena de texto |

Un texto que no es una cadena y un tokenizador que no es invocable o no devuelve cadenas lanzan `SourceTypeError`.

<!-- core: extractors/words.md:WordsExtractor-get_most_common 3c53226 -->
`get_most_common(*, top_n=10)` devuelve las palabras más frecuentes del texto como una lista de pares (palabra, frecuencia), la más frecuente primero.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :------ | :---------- |
| `top_n` | `int` | `10` | Número de palabras más frecuentes |

Un número que no es un entero de al menos uno lanza `ParameterError`.

!!! warning "Aviso"
    El método debe llamarse después de extraer las palabras con `extract`.

=== "Código"

    ``` python
    we.get_most_common(top_n=3)
    ```

=== "Resultado"

    ```
    [('tener', 2), ('euro', 1), ('amigo', 1)]
    ```
