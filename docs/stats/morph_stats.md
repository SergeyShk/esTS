# Morphological statistics

``` {.python .signature}
MorphStats(source)
```

--8<-- "stats/morph_stats.md:MorphStats"

The class extends the `MorphStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/morph_stats/) core with the Spanish layer and the [markers of Spanish](#markers); the statistics are computed when the object is created. A text gets the analyses of [esMorph](https://github.com/SergeyShk/esMorph) in the context of its sentences, the same as [`parse_document`](syntax_stats.md#parse_document) gives, and a `Document` must carry the parts of speech and the lemmas: one without the lemmas raises `SourceError`. A verb with clitics gives words of its own, as a contraction does (`dámelo` - `da` + `me` + `lo`). The `print_stats` and `print_markers` tables take the descriptions of `MORPHOLOGY_STATS_DESC` and `MORPHOLOGY_MARKERS_DESC` of `ests.constants`.

=== "Code"

    ``` python
    from ests import MorphStats

    text = "Si tuviera tiempo, leería el libro que me recomendaste ayer"
    ms = MorphStats(text)
    ms.print_stats("pos", "mood")
    ```

=== "Result"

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

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` | - | Data source |

## Attributes

--8<-- "stats/morph_stats.md:MorphStats-attributes"

In esTS the statistics are `case`, ..., `verb_form` of the [table below](#statistics); `animacy`, `aspect` and `voice` of the core are not among them. esTS also has the attribute `lemmas` (`tuple[str]`) - the lemmas of the words, of esMorph for a text and of its annotation for a `Document`.

=== "Code"

    ``` python
    ms.lemmas[:4]
    ms.tags[1]
    ```

=== "Result"

    ```
    ('si', 'tener', 'tiempo', 'leer')
    'Mood=Sub|Number=Sing|Person=3|Tense=Imp|VerbForm=Fin'
    ```

## Statistics { #statistics }

The statistics are the part of speech and the fifteen features of `MORPHOLOGY_FEATURES`; the value `Unknown` in the printed tables means that the analysis gave the word no value of the feature. The other features of the annotation (`Abbr`, `ExtPos`, `Foreign`, `NumForm`, `Number[psor]`, `PrepCase`, `Typo`) are not counted but stay in `tags`.

| Statistic | Feature | Values |
| :-------- | :------ | :----- |
| `pos` | Part of speech | `NOUN`, `PROPN`, `ADJ`, `ADV`, `VERB`, `AUX`, `PRON`, `DET`, `NUM`, `ADP`, `CCONJ`, `SCONJ`, `PART`, `INTJ`, `SYM`, `X` |
| `case` | Case | `Nom`, `Acc`, `Dat`, `Com` |
| `definite` | Definiteness | `Def`, `Ind` |
| `degree` | Degree | `Cmp`, `Sup`, `Abs` |
| `gender` | Gender | `Masc`, `Fem` |
| `mood` | Mood | `Ind`, `Sub`, `Imp`, `Cnd` |
| `num_type` | Numeral type | `Card`, `Ord`, `Frac` |
| `number` | Number | `Sing`, `Plur` |
| `person` | Person | `1`, `2`, `3` |
| `polarity` | Polarity | `Neg` |
| `polite` | Politeness | `Form` |
| `poss` | Possessive | `Yes` |
| `pron_type` | Pronoun type | `Art`, `Prs`, `Dem`, `Ind`, `Int`, `Rel`, `Neg`, `Tot`, `Exc` |
| `reflex` | Reflexive | `Yes` |
| `tense` | Tense | `Pres`, `Past`, `Imp`, `Fut` |
| `verb_form` | Verb form | `Fin`, `Inf`, `Part`, `Ger` |

A feature with several values keeps the form of CoNLL-U: `usted` has `case` equal to `Acc,Nom`, "Accusative / Nominative" in `print_stats`.

!!! warning "Warning"
    The statistics are as good as the annotation. esMorph analyzes a verb with clitics as the verb and its pronouns (`dámelo` - the imperative of `dar` with `me` and `lo`), but reads the imperative of `tú` that has the form of the indicative (`Abre la ventana`) as indicative: on the test set of [AnCora](https://github.com/UniversalDependencies/UD_Spanish-AnCora) it finds 8 of its 26 imperatives, so `p_imperative` under-reports and `p_indicative` absorbs the orders.

<div class="metric-card" markdown>

### Markers of Spanish { #markers }

`get_markers()` · `print_markers()`
{ .metric-meta }

The shares of the forms that mark the register of a Spanish text, each of its own base (`MORPHOLOGY_MARKERS_DESC`), so the markers of texts of different lengths can be compared directly; a marker whose base is empty - a text without verbs, without a copula, without adverbs - is `nan`. The subjunctive marks hypothesis and subordination, `estar` a state against the property of `ser`, the adverbs in `-mente` a formal, written register, and the diminutives the spoken and affective one.

| Marker | Share | Base |
| :----- | :---- | :--- |
| `p_indicative`, `p_subjunctive`, `p_conditional`, `p_imperative` | of the indicative, subjunctive, conditional and imperative mood | finite forms (`finite_forms`) |
| `p_infinitive`, `p_gerund`, `p_participle` | of infinitives, gerunds and participles | verb forms (`verb_forms`) |
| `p_enclitics`, `p_proclitics` | of the forms with enclitic pronouns and of those after proclitic ones | verb forms (`verb_forms`) |
| `p_ser` | of `ser` | copulas `ser` and `estar` (`copulas`) |
| `p_mente_adverbs` | of the adverbs in `-mente` | adverbs (`adverbs`) |
| `p_diminutives` | of the diminutives | nouns, adjectives and adverbs (`nouns_adjectives_adverbs`) |

The key of the base of every marker is in `MORPHOLOGY_MARKERS_BASE` of `ests.constants`.

The first four markers share the base of the finite forms and sum to one unless the annotation leaves a finite form without a mood or gives it several. The next three share the base of all the verb forms of verbs and auxiliaries: a participle that the annotation tags as an adjective (`la casa pintada`) is out of the base, the ones of the compound tenses and the passive (`he leído`, `fue escrito`) are in.

The clitic pronouns (`ENCLITICS`) go after the infinitive, the gerund and the imperative (`dámelo`, `escribirle`, `diciéndole`) and before the other forms (`se lo dijo`, `me ha visto`), and the old literary language puts them after a finite form too (`pasábanse`, `díjole`), so `p_enclitics` measures that register and the orders of a dialogue. A form has enclitics when its token holds the verb and its pronouns (`dale`, `pasábanse`; `ests.morph_stats.has_enclitics`), and comes after proclitics when the word before it is a clitic pronoun of a token of its own (`ests.morph_stats.has_proclitics`), so in a compound tense the pronouns count for the auxiliary (`se ha ido`). In the corpus of literature the medians of `p_enclitics` are 8.9% of the verb forms in prose, 9.2% in drama, 7.8% in journalism and 4.3% in verse, those of `p_proclitics` 18.7%, 20.5%, 13.6% and 13.1%.

The base of `p_ser` is the copular uses alone: `ser` before a participle and `estar` before a gerund are the auxiliaries of the passive and of the progressive (`fue escrito`, `es financiado`, `está cantando`) and are left out, while `es alta`, `está cansada` and `lo importante es que vengas` count.

A diminutive is a noun, an adjective or an adverb that esMorph marks as the diminutive of another word (`gatito` - `gato`, `poquito` - `poco`, `ahorita` - `ahora`; `ests.morph_stats.is_diminutive`), a mark it takes from Wiktionary. A form that the dictionary gives as a word of its own is none (`bolsillo`, `cigarrillo`, `tomillo`, `granito`), and neither is a diminutive missing from it (`pajarito`); of 100 words it marks as diminutives in the corpus of literature about 96 are, the errors being forms with a meaning of their own (`patillas`, `trompetilla`, `en puntillos`). The marker is rare: by the median, 0.34% of the nouns, adjectives and adverbs in prose and 0.11% in verse, none in drama and journalism.

=== "Code"

    ``` python
    ms.get_markers()
    ```

=== "Result"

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

## Methods

--8<-- "stats/morph_stats.md:MorphStats-get_stats"

--8<-- "stats/morph_stats.md:MorphStats-explain_text"

--8<-- "stats/morph_stats.md:MorphStats-print_stats"

`to_dataframe`, [`by_parts`](basic_stats.md#by_parts) and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; the morphological statistics have no scales, so `describe` gives `None`.

=== "Code"

    ``` python
    ms.get_stats("pos", "mood", "tense", filter_none=True)
    ms.explain_text("pos", "mood", "tense", filter_none=True)
    ```

=== "Result"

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

--8<-- "stats/morph_stats.md:MorphStats-markers"

In esTS the markers are the [markers of Spanish](#markers).

=== "Code"

    ``` python
    ms.print_markers()
    ```

=== "Result"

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

--8<-- "stats/morph_stats.md:MorphWord"

In esTS `MorphWord` is imported from `ests.morph_stats` too.
