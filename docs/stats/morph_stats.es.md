# Estadísticas morfológicas

``` {.python .signature}
MorphStats(source)
```

<!-- core: stats/morph_stats.md:MorphStats b75981e -->
Las estadísticas morfológicas de un texto: la categoría gramatical y los rasgos de [Universal Dependencies](https://universaldependencies.org/u/feat/) de cada palabra, contados por valor o dados palabra por palabra. La fuente de datos es un texto o un `Document` de [anySeg](https://github.com/SergeyShk/anySeg); las palabras son las palabras de Universal Dependencies de su [documento](https://sergeyshk.github.io/anyTS/document/) con una letra o una cifra (el español `del` da `de` y `el`), y sus categorías gramaticales y sus rasgos son sus columnas `upos` y `feats`. Una biblioteca de un idioma anota una cadena en su `parse`, o lee los rasgos en su propio `analyze`.

Excepciones:

- `SourceTypeError` - una fuente que no es ni una cadena ni un `Document`, un `parse` que no devuelve un `Document`, un `analyze` que no da objetos `MorphWord`;
- `SourceError` - palabras sin categorías gramaticales, una fuente sin palabras.

La clase extiende el `MorphStats` del núcleo [anyTS](https://sergeyshk.github.io/anyTS/stats/morph_stats/) con la capa del español y los [marcadores del español](#markers); las estadísticas se calculan al crear el objeto. Un texto recibe los análisis de [esMorph](https://github.com/SergeyShk/esMorph) en el contexto de sus oraciones, los mismos que da [`parse_document`](syntax_stats.md#parse_document), y un `Document` debe llevar las categorías gramaticales y los lemas: uno sin los lemas lanza `SourceError`. Un verbo con clíticos da palabras aparte, como una contracción (`dámelo` - `da` + `me` + `lo`). Las tablas de `print_stats` y `print_markers` toman las descripciones de `MORPHOLOGY_STATS_DESC` y `MORPHOLOGY_MARKERS_DESC` de `ests.constants`.

=== "Código"

    ``` python
    from ests import MorphStats

    text = "Si tuviera tiempo, leería el libro que me recomendaste ayer"
    ms = MorphStats(text)
    ms.print_stats("pos", "mood")
    ```

=== "Resultado"

    ```
    -------------Part of speech-------------
    Verb                          |    3
    Noun                          |    2
    Pronoun                       |    2
    Subordinating conjunction     |    1
    Determiner                    |    1
    Adverb                        |    1

    ------------------Mood------------------
    Unknown                       |    7
    Subjunctive                   |    1
    Conditional                   |    1
    Indicative                    |    1
    ```

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `source` | `str` / `Document` | - | Fuente de datos |

## Atributos

<!-- core: stats/morph_stats.md:MorphStats-attributes 0edcb8a -->
| Atributo | Tipo | Descripción |
| :------- | :--- | :---------- |
| `words` | `tuple[str]` | Palabras del texto |
| `tags` | `tuple[str]` | Rasgos de cada palabra en el formato CoNLL-U (`Case=Nom|Number=Plur`), `_` para una palabra sin ellos |
| `pos` | `tuple[str / None]` | Categoría gramatical de cada palabra |
| `animacy`, `aspect`, ..., `voice` | `tuple[str / None]` | Valor de una estadística para cada palabra, `None` para una palabra sin el rasgo |

En esTS las estadísticas son `case`, ..., `verb_form` de la [tabla de abajo](#statistics); `animacy`, `aspect` y `voice` del núcleo no están entre ellas. esTS tiene además el atributo `lemmas` (`tuple[str]`): los lemas de las palabras, de esMorph para un texto y de su anotación para un `Document`.

=== "Código"

    ``` python
    ms.lemmas[:4]
    ms.tags[1]
    ```

=== "Resultado"

    ```
    ('si', 'tener', 'tiempo', 'leer')
    'Mood=Sub|Number=Sing|Person=3|Tense=Imp|VerbForm=Fin'
    ```

## Estadísticas { #statistics }

Las estadísticas son la categoría gramatical y los quince rasgos de `MORPHOLOGY_FEATURES`; el valor `Unknown` de las tablas impresas significa que el análisis no dio a la palabra ningún valor del rasgo. Los demás rasgos de la anotación (`Abbr`, `ExtPos`, `Foreign`, `NumForm`, `Number[psor]`, `PrepCase`, `Typo`) no se cuentan, pero quedan en `tags`.

| Estadística | Rasgo | Valores |
| :---------- | :---- | :------ |
| `pos` | Categoría gramatical | `NOUN`, `PROPN`, `ADJ`, `ADV`, `VERB`, `AUX`, `PRON`, `DET`, `NUM`, `ADP`, `CCONJ`, `SCONJ`, `PART`, `INTJ`, `SYM`, `X` |
| `case` | Caso | `Nom`, `Acc`, `Dat`, `Com` |
| `definite` | Definitud | `Def`, `Ind` |
| `degree` | Grado | `Cmp`, `Sup`, `Abs` |
| `gender` | Género | `Masc`, `Fem` |
| `mood` | Modo | `Ind`, `Sub`, `Imp`, `Cnd` |
| `num_type` | Tipo de numeral | `Card`, `Ord`, `Frac` |
| `number` | Número | `Sing`, `Plur` |
| `person` | Persona | `1`, `2`, `3` |
| `polarity` | Polaridad | `Neg` |
| `polite` | Cortesía | `Form` |
| `poss` | Posesivo | `Yes` |
| `pron_type` | Tipo de pronombre | `Art`, `Prs`, `Dem`, `Ind`, `Int`, `Rel`, `Neg`, `Tot`, `Exc` |
| `reflex` | Reflexivo | `Yes` |
| `tense` | Tiempo verbal | `Pres`, `Past`, `Imp`, `Fut` |
| `verb_form` | Forma verbal | `Fin`, `Inf`, `Part`, `Ger` |

Un rasgo con varios valores conserva la forma de CoNLL-U: `usted` tiene `case` igual a `Acc,Nom`, «Accusative / Nominative» en `print_stats`.

!!! warning "Aviso"
    Las estadísticas valen lo que vale la anotación. esMorph analiza un verbo con clíticos como el verbo y sus pronombres (`dámelo` - el imperativo de `dar` con `me` y `lo`), pero lee como indicativo el imperativo de `tú` que tiene la forma del indicativo (`Abre la ventana`): en el conjunto de prueba de [AnCora](https://github.com/UniversalDependencies/UD_Spanish-AnCora) encuentra 8 de sus 26 imperativos, de modo que `p_imperative` se queda corto y `p_indicative` absorbe las órdenes.

<div class="metric-card" markdown>

### Marcadores del español { #markers }

`get_markers()` · `print_markers()`
{ .metric-meta }

Las proporciones de las formas que marcan el registro de un texto español, cada una sobre su propia base (`MORPHOLOGY_MARKERS_DESC`), de modo que los marcadores de textos de distinta longitud pueden compararse directamente; un marcador cuya base está vacía - un texto sin verbos, sin cópula, sin adverbios - es `nan`. El subjuntivo marca la hipótesis y la subordinación, `estar` un estado frente a la propiedad de `ser`, los adverbios en `-mente` un registro formal y escrito, y los diminutivos el registro hablado y afectivo.

| Marcador | Proporción | Base |
| :------- | :--------- | :--- |
| `p_indicative`, `p_subjunctive`, `p_conditional`, `p_imperative` | del modo indicativo, subjuntivo, condicional e imperativo | formas personales (`finite_forms`) |
| `p_infinitive`, `p_gerund`, `p_participle` | de los infinitivos, gerundios y participios | formas verbales (`verb_forms`) |
| `p_enclitics`, `p_proclitics` | de las formas con pronombres enclíticos y de las que siguen a proclíticos | formas verbales (`verb_forms`) |
| `p_ser` | de `ser` | cópulas `ser` y `estar` (`copulas`) |
| `p_mente_adverbs` | de los adverbios en `-mente` | adverbios (`adverbs`) |
| `p_diminutives` | de los diminutivos | sustantivos, adjetivos y adverbios (`nouns_adjectives_adverbs`) |

La clave de la base de cada marcador está en `MORPHOLOGY_MARKERS_BASE` de `ests.constants`.

Los cuatro primeros marcadores comparten la base de las formas personales y suman uno salvo que la anotación deje alguna forma personal sin modo o le dé varios. Los tres siguientes comparten la base de todas las formas verbales de verbos y auxiliares: un participio que la anotación etiqueta como adjetivo (`la casa pintada`) queda fuera de la base, los de los tiempos compuestos y la pasiva (`he leído`, `fue escrito`) quedan dentro.

Los pronombres clíticos (`ENCLITICS`) van tras el infinitivo, el gerundio y el imperativo (`dámelo`, `escribirle`, `diciéndole`) y ante las otras formas (`se lo dijo`, `me ha visto`), y la lengua literaria antigua los pone también tras una forma personal (`pasábanse`, `díjole`), así que `p_enclitics` mide ese registro y las órdenes de un diálogo. Una forma tiene enclíticos cuando su token reúne el verbo y sus pronombres (`dale`, `pasábanse`; `ests.morph_stats.has_enclitics`), y sigue a proclíticos cuando la palabra anterior es un pronombre clítico que es un token propio (`ests.morph_stats.has_proclitics`), así que en un tiempo compuesto los pronombres cuentan para el auxiliar (`se ha ido`). En el corpus de literatura las medianas de `p_enclitics` son el 8,9 % de las formas verbales en prosa, el 9,2 % en teatro, el 7,8 % en periodismo y el 4,3 % en verso, las de `p_proclitics` el 18,7 %, 20,5 %, 13,6 % y 13,1 %.

La base de `p_ser` son solo los usos copulativos: `ser` ante un participio y `estar` ante un gerundio son los auxiliares de la pasiva y de la perífrasis progresiva (`fue escrito`, `es financiado`, `está cantando`) y quedan fuera, mientras que `es alta`, `está cansada` y `lo importante es que vengas` cuentan.

Un diminutivo es un sustantivo, un adjetivo o un adverbio que esMorph marca como diminutivo de otra palabra (`gatito` - `gato`, `poquito` - `poco`, `ahorita` - `ahora`; `ests.morph_stats.is_diminutive`), una marca que toma del Wikcionario. Una forma que el diccionario da como palabra propia no lo es (`bolsillo`, `cigarrillo`, `tomillo`, `granito`), ni tampoco un diminutivo que le falta (`pajarito`); de 100 palabras que marca como diminutivos en el corpus de literatura, unas 96 lo son, y los errores son formas con significado propio (`patillas`, `trompetilla`, `en puntillos`). El marcador es raro: según la mediana, el 0,34 % de los sustantivos, adjetivos y adverbios en prosa y el 0,11 % en verso, ninguno en teatro y periodismo.

=== "Código"

    ``` python
    ms.get_markers()
    ```

=== "Resultado"

    ```
    {'p_indicative': 0.3333333333333333,
     'p_subjunctive': 0.3333333333333333,
     'p_conditional': 0.3333333333333333,
     'p_imperative': 0.0,
     'p_infinitive': 0.0,
     'p_gerund': 0.0,
     'p_participle': 0.0,
     'p_enclitics': 0.0,
     'p_proclitics': 0.3333333333333333,
     'p_ser': nan,
     'p_mente_adverbs': 0.0,
     'p_diminutives': 0.0}
    ```

</div>

## Métodos

<!-- core: stats/morph_stats.md:MorphStats-get_stats 748058e -->
`get_stats(*stats, filter_none=False, flat=False)` da el número de las palabras por valor de cada estadística elegida, todas por defecto, en el orden de las primeras apariciones; `None` cuenta las palabras sin el rasgo, y `filter_none` las deja fuera. Con `flat` las claves son `statistic_value` (la estadística y el valor), como `pos_NOUN`, sin las palabras que carecen del rasgo, como en `to_dataframe`. Una estadística desconocida lanza `UnknownStatError`, y un `filter_none` o un `flat` que no es un `bool`, `ParameterError`.

<!-- core: stats/morph_stats.md:MorphStats-explain_text 037565e -->
`explain_text(*stats, filter_none=False)` da cada palabra con los valores de las estadísticas elegidas; `filter_none` deja fuera los que le faltan a una palabra. Una estadística desconocida lanza `UnknownStatError`.

<!-- core: stats/morph_stats.md:MorphStats-print_stats a935578 -->
`print_stats(*stats, filter_none=False)` muestra una tabla para cada estadística elegida: las descripciones de sus valores desde el más frecuente, con el número de las palabras. Un valor de varios une las descripciones de sus partes con una barra. Una estadística desconocida lanza `UnknownStatError`.

`to_dataframe`, [`by_parts`](basic_stats.md#by_parts) y `describe` son los de la [interfaz de las estadísticas](https://sergeyshk.github.io/anyTS/stats/stats/) del núcleo anyTS; las estadísticas morfológicas no tienen escalas, así que `describe` da `None`.

=== "Código"

    ``` python
    ms.get_stats("pos", "mood", "tense", filter_none=True)
    ms.explain_text("pos", "mood", "tense", filter_none=True)
    ```

=== "Resultado"

    ```
    {'pos': {'SCONJ': 1, 'VERB': 3, 'NOUN': 2, 'DET': 1, 'PRON': 2, 'ADV': 1},
     'mood': {'Sub': 1, 'Cnd': 1, 'Ind': 1},
     'tense': {'Imp': 1, 'Past': 1}}
    (('Si', {'pos': 'SCONJ'}),
     ('tuviera', {'pos': 'VERB', 'mood': 'Sub', 'tense': 'Imp'}),
     ('tiempo', {'pos': 'NOUN'}),
     ('leería', {'pos': 'VERB', 'mood': 'Cnd'}),
     ('el', {'pos': 'DET'}),
     ('libro', {'pos': 'NOUN'}),
     ('que', {'pos': 'PRON'}),
     ('me', {'pos': 'PRON'}),
     ('recomendaste', {'pos': 'VERB', 'mood': 'Ind', 'tense': 'Past'}),
     ('ayer', {'pos': 'ADV'}))
    ```

<!-- core: stats/morph_stats.md:MorphStats-markers a7e33d7 -->
`get_markers()` da los marcadores de un idioma calculados a partir de los rasgos - proporciones de formas gramaticales, cada una de su propia base - por los nombres de `markers_desc`, y `print_markers()` los muestra con sus descripciones. Los calcula una biblioteca; por defecto no hay ninguno.

En esTS los marcadores son los [marcadores del español](#markers).

=== "Código"

    ``` python
    ms.print_markers()
    ```

=== "Resultado"

    ```
                           Marker                       |  Value
    ---------------------------------------------------------------
    Indicative among the finite forms                   |   0.33
    Subjunctive among the finite forms                  |   0.33
    Conditional among the finite forms                  |   0.33
    Imperative among the finite forms                   |   0.00
    Infinitive among the verb forms                     |   0.00
    Gerund among the verb forms                         |   0.00
    Participle among the verb forms                     |   0.00
    Forms with enclitics among the verb forms           |   0.00
    Forms after proclitics among the verb forms         |   0.33
    ser among the copulas ser and estar                 |   nan
    Adverbs in -mente among the adverbs                 |   0.00
    Diminutives among the nouns, adjectives and adverbs |   0.00
    ```

<!-- core: stats/morph_stats.md:MorphWord 7a841ee -->
`MorphWord` es una palabra de `analyze`: su texto `word`, su categoría gramatical `pos` (`None` cuando no se conoce) y sus rasgos `features` - los valores de los rasgos de Universal Dependencies por sus nombres (`{"Case": "Nom"}`), un valor de varios unidos por comas.

En esTS `MorphWord` se importa también de `ests.morph_stats`.
