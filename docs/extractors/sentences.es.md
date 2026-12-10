# Extracción de oraciones

``` {.python .signature}
SentsExtractor(*, tokenizer=None, min_len=0, max_len=0)
```

<!-- core: extractors/sentences.md:SentsExtractor d5ffb52 -->
Clase para extraer oraciones de un texto.

Excepciones:

- `ParameterError` - un límite de longitud que no es un entero, un límite negativo, un mínimo mayor que el máximo.

La clase extiende el `SentsExtractor` del núcleo [anyTS](https://sergeyshk.github.io/anyTS/extractors/sentences/) con el gancho del español: su tokenizador por defecto, el método `sentenize(text)`, es el segmentador [anySeg](https://github.com/SergeyShk/anySeg) (`ests.utils.iter_text_sents`). Conoce los signos de apertura, la raya de diálogo y las abreviaturas del español: una raya ante una palabra en minúscula abre un inciso del narrador, así que `¿Vienes? —preguntó él.` es una oración y `¿Vienes? —Sí.` son dos. Una línea sin signo final ante una línea que empieza por mayúscula (un título, un elemento de una lista) cierra la oración, y un salto de línea ante una palabra en minúscula no.

=== "Código"

    ``` python
    from ests import SentsExtractor

    text = "¿No tienes cien euros? ¡Ten cien amigos! El Sr. García lo dijo... Y se fue."
    SentsExtractor().extract(text)
    ```

=== "Resultado"

    ```
    ('¿No tienes cien euros?', '¡Ten cien amigos!', 'El Sr. García lo dijo...', 'Y se fue.')
    ```

## Parámetros

<!-- core: extractors/sentences.md:SentsExtractor-parameters b09d3ad -->
| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :------ | :---------- |
| `tokenizer` | `Pattern` / `Callable` | `None` | Tokenizador o expresión regular; por defecto, el método `sentenize` |
| `min_len` | `int` | `0` | Longitud mínima de la oración extraída en caracteres, `0` sin límite |
| `max_len` | `int` | `0` | Longitud máxima de la oración extraída en caracteres, `0` sin límite |

!!! note "Nota"
    Una expresión regular como tokenizador es un separador para `re.split`. Una línea en blanco (`BLANK_LINE`) termina una oración con cualquier tokenizador: el texto se divide primero por las líneas en blanco y cada parte pasa al tokenizador, así que un título o un párrafo sin signo final es una oración propia, y también lo es una parte sin palabras, como una línea de asteriscos, que las estadísticas descartan. A las oraciones se les quitan los espacios, los caracteres de control y los separadores invisibles (el guion blando, los caracteres de anchura cero, la marca de orden de bytes) de los extremos antes de aplicar los límites de longitud, y las vacías se descartan.

## Métodos

<!-- core: extractors/sentences.md:SentsExtractor-extract 10444dc -->
`extract(text)` extrae las oraciones de un texto.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Cadena de texto |

Un texto que no es una cadena y un tokenizador que no es invocable o no devuelve cadenas lanzan `SourceTypeError`.

=== "Código"

    ``` python
    import re

    SentsExtractor().extract("Novedades\n\nImportación más\nrápida. Menos errores\n\n¡Gracias!")
    SentsExtractor(tokenizer=re.compile(r", ")).extract("No tengas 100 euros, ten 100 amigos")
    ```

=== "Resultado"

    ```
    ('Novedades', 'Importación más\nrápida.', 'Menos errores', '¡Gracias!')
    ('No tengas 100 euros', 'ten 100 amigos')
    ```

## Párrafos { #split_paragraphs }

<!-- core: extractors/sentences.md:split_paragraphs d941cf4 -->
``` {.python .signature}
split_paragraphs(text, *, messages=None)
```

Los párrafos de un texto: sus partes entre líneas en blanco, sin los espacios, los caracteres de control y los separadores invisibles (el guion blando, los caracteres de anchura cero, la marca de orden de bytes, las marcas de la dirección del texto) de sus extremos; una parte sin nada más no es un párrafo. Una línea en blanco (`BLANK_LINE`) son dos saltos de línea - `\n`, `\r\n`, `\r`, la tabulación vertical, el salto de página, U+0085 o U+2028 - sin nada más que esos caracteres entre ellos, o un separador de párrafo U+2029: un salto de párrafo de anySeg, así que estos son también los párrafos de un [documento](https://sergeyshk.github.io/anyTS/document/); también termina las oraciones de `SentsExtractor` y los párrafos de `CohesionStats` con `blank_lines`. Las palabras de los párrafos dan los tamaños de las partes de `dispersion` por párrafo; un párrafo sin palabras, como una separación de escenas con asteriscos, sigue siendo un párrafo. Un texto que no es una cadena lanza `SourceTypeError`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Cadena de texto |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

En esTS la función se importa de `ests.extractors`.

=== "Código"

    ``` python
    from ests.extractors import split_paragraphs

    split_paragraphs("Capítulo I\n\nEra una noche oscura.\nLlovía.\n\n* * *\n\nAmaneció.")
    ```

=== "Resultado"

    ```
    ['Capítulo I', 'Era una noche oscura.\nLlovía.', '* * *', 'Amaneció.']
    ```
