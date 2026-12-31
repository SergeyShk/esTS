# Análisis del documento

Las clases leen un texto a través de un documento de [anySeg](https://sergeyshk.github.io/anySeg/document/): sus tokens, las palabras de los tokens, las oraciones y los párrafos. `parse_document` da a las palabras de un documento su morfología y su sintaxis, y `lemmatize` da el lema de una palabra fuera de un texto.

## Análisis de un documento { #parse_document }

``` {.python .signature}
parse_document(source)
```

El documento de un texto con las categorías gramaticales, los rasgos y los lemas de [esMorph](https://github.com/SergeyShk/esMorph) en el contexto de la oración y el árbol de dependencias de [esSyntax](https://github.com/SergeyShk/esSyntax), con la anotación de [Universal Dependencies](https://universaldependencies.org/). Una contracción y un verbo con sus pronombres enclíticos son un token de varias palabras (`del` - `de`, `el`, `dámelo` - `da`, `me`, `lo`), y cada palabra tiene su propio análisis.

Un `Document` con análisis de dependencias en esta anotación, como el que `anyseg.read_conllu` lee de CoNLL-U, se devuelve tal cual. Uno sin él se analiza como una copia con los mismos tokens y oraciones, cuyos lemas, categorías gramaticales y rasgos son también los de esMorph; la copia del último `Document` así se guarda, de modo que las clases y el resaltado de un mismo documento lo analizan una sola vez.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `source` | `str` / `Document` | - | Fuente de datos |

Excepciones:

- `SourceTypeError` - una fuente que no es ni una cadena ni un `Document`.

=== "Código"

    ``` python
    from ests import parse_document

    document = parse_document("Salió del cine.")
    [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
    [token.text for token in document.tokens]
    ```

=== "Resultado"

    ```
    [('Salió', 'salir', 'VERB', 0, 'root'),
     ('de', 'de', 'ADP', 4, 'case'),
     ('el', 'el', 'DET', 4, 'det'),
     ('cine', 'cine', 'NOUN', 1, 'obl'),
     ('.', '.', 'PUNCT', 1, 'punct')]
    ['Salió', 'del', 'cine', '.']
    ```

## Árbol de dependencias { #get_tree }

``` {.python .signature}
get_tree(document)
```

El árbol de dependencias de un documento analizado, como el de `parse_document`: sus palabras, unidas por sus núcleos, y sus oraciones, un `Tree` del [núcleo anyTS](https://sergeyshk.github.io/anyTS/document/#get_tree). Un documento vacío tiene un árbol vacío. La función se importa de `ests.utils`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `document` | `Document` | - | Documento con análisis de dependencias |

Excepciones:

- `SourceTypeError` - un valor que no es un `Document`;
- `SourceError` - un documento con palabras pero sin análisis de dependencias.

=== "Código"

    ``` python
    from ests.utils import get_tree

    tree = get_tree(document)
    [(word.form, word.head and word.head.form, len(word.children)) for word in tree.words]
    ```

=== "Resultado"

    ```
    [('Salió', None, 2),
     ('de', 'cine', 0),
     ('el', 'cine', 0),
     ('cine', 'Salió', 2),
     ('.', 'Salió', 0)]
    ```

## Lema de una palabra { #lemmatize }

``` {.python .signature}
lemmatize(word, *, pos='')
```

El lema de una palabra fuera de su oración: el del primer análisis de esMorph con la categoría gramatical dada, o el del primero de todos sin categoría o sin tal análisis. Una contracción y un verbo con pronombres enclíticos tienen el lema de su primera palabra: `del` - `de`, `cantándole` - `cantar`. Una palabra sin análisis es su propio lema. La función se importa de `ests.utils`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `str` | - | Forma de la palabra |
| `pos` | `str` | `""` | Categoría gramatical de Universal Dependencies |

Excepciones:

- `SourceTypeError` - una palabra que no es una cadena.

=== "Código"

    ``` python
    from ests.utils import lemmatize

    lemmatize("niños"), lemmatize("cantándole"), lemmatize("Madrid")
    lemmatize("vino"), lemmatize("vino", pos="VERB")
    ```

=== "Resultado"

    ```
    ('niño', 'cantar', 'Madrid')
    ('vino', 'venir')
    ```
