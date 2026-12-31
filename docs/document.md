# Document parse

The classes read a text through a document of [anySeg](https://sergeyshk.github.io/anySeg/document/): its tokens, the words of the tokens, the sentences and the paragraphs. `parse_document` gives the words of a document their morphology and syntax, `lemmatize` gives the lemma of a word apart from a text.

## Parsing a document { #parse_document }

``` {.python .signature}
parse_document(source)
```

The document of a text with the parts of speech, the features and the lemmas of [esMorph](https://github.com/SergeyShk/esMorph) in the context of the sentence and the dependency tree of [esSyntax](https://github.com/SergeyShk/esSyntax), in the annotation of [Universal Dependencies](https://universaldependencies.org/). A contraction and a verb with its enclitic pronouns are one token of several words (`del` - `de`, `el`, `dámelo` - `da`, `me`, `lo`), and every word has an analysis of its own.

A `Document` with a dependency parse in this annotation, such as one read from CoNLL-U by `anyseg.read_conllu`, is returned as it is. One without it is parsed as a copy with the same tokens and sentences, whose lemmas, parts of speech and features are those of esMorph too; the copy of the last such `Document` is kept, so that the classes and the highlighting of one document parse it once.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` | - | Data source |

Raises:

- `SourceTypeError` - a source that is neither a string nor a `Document`.

=== "Code"

    ``` python
    from ests import parse_document

    document = parse_document("Salió del cine.")
    [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
    [token.text for token in document.tokens]
    ```

=== "Result"

    ```
    [('Salió', 'salir', 'VERB', 0, 'root'),
     ('de', 'de', 'ADP', 4, 'case'),
     ('el', 'el', 'DET', 4, 'det'),
     ('cine', 'cine', 'NOUN', 1, 'obl'),
     ('.', '.', 'PUNCT', 1, 'punct')]
    ['Salió', 'del', 'cine', '.']
    ```

## Dependency tree { #get_tree }

``` {.python .signature}
get_tree(document)
```

The dependency tree of a parsed document, such as one of `parse_document`: its words, linked by their heads, and its sentences, a `Tree` of the [anyTS core](https://sergeyshk.github.io/anyTS/document/#get_tree). An empty document has an empty tree. The function is imported from `ests.utils`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `document` | `Document` | - | Document with a dependency parse |

Raises:

- `SourceTypeError` - a value that is not a `Document`;
- `SourceError` - a document with words but without a dependency parse.

=== "Code"

    ``` python
    from ests.utils import get_tree

    tree = get_tree(document)
    [(word.form, word.head and word.head.form, len(word.children)) for word in tree.words]
    ```

=== "Result"

    ```
    [('Salió', None, 2),
     ('de', 'cine', 0),
     ('el', 'cine', 0),
     ('cine', 'Salió', 2),
     ('.', 'Salió', 0)]
    ```

## Lemma of a word { #lemmatize }

``` {.python .signature}
lemmatize(word, *, pos='')
```

The lemma of a word taken apart from its sentence, by the first analysis of esMorph with the given part of speech, or by the first one of all without the part of speech or such an analysis. A contraction and a verb with enclitic pronouns have the lemma of their first word: `del` - `de`, `cantándole` - `cantar`. A word without analyses is its own lemma. The function is imported from `ests.utils`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word form |
| `pos` | `str` | `""` | Part of speech of Universal Dependencies |

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ests.utils import lemmatize

    lemmatize("niños"), lemmatize("cantándole"), lemmatize("Madrid")
    lemmatize("vino"), lemmatize("vino", pos="VERB")
    ```

=== "Result"

    ```
    ('niño', 'cantar', 'Madrid')
    ('vino', 'venir')
    ```
