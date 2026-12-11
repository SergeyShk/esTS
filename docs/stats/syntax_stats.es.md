# Estadísticas sintácticas

``` {.python .signature}
SyntaxStats(source)
```

Las estadísticas sintácticas de un texto por su árbol de dependencias ([Ivanov, Solnyshkina y Solovyev 2018](https://dialogue-conf.org/media/4302/ivanovvv.pdf)): las medidas del árbol y de las construcciones sintácticas. La fuente de datos es un texto o un `Document` de [anySeg](https://github.com/SergeyShk/anySeg): una cadena y un `Document` sin análisis de dependencias los analiza [`parse_document`](#parse_document) - las categorías gramaticales, los rasgos y los lemas de [esMorph](https://github.com/SergeyShk/esMorph) en el contexto de la oración y las relaciones del analizador sintáctico [esSyntax](https://github.com/SergeyShk/esSyntax) -, y un `Document` con análisis se lee tal cual y debe llevar las categorías gramaticales y los lemas. Los signos de puntuación, los símbolos (`%`, `€`, `+`) y los espacios no son nodos del árbol, y las distancias se cuentan en posiciones de palabras.

Excepciones:

- `SourceTypeError` - una fuente que no es ni una cadena ni un `Document`;
- `SourceError` - una fuente sin palabras; un `Document` con análisis de dependencias pero sin las categorías gramaticales o los lemas.

La clase extiende el `SyntaxStats` del núcleo [anyTS](https://sergeyshk.github.io/anyTS/stats/syntax_stats/) con la capa del español. Las relaciones son las de la anotación de [Universal Dependencies](https://universaldependencies.org/u/dep/) de los treebanks AnCora y GSD, con los que se entrena esSyntax, y las estadísticas valen lo que vale el análisis sintáctico: sobre los árboles de referencia del conjunto de prueba de [AnCora](https://github.com/UniversalDependencies/UD_Spanish-AnCora) (UD 2.19), con los tokens de la referencia, las estadísticas del corpus se desvían menos de un 5 %, salvo la pasiva (`se_passives_per_sent` +11 %, `p_passive` +9 %) y el `se` impersonal (−69 %), que esSyntax [confunde](#se), así como los raros complementos directos antepuestos al verbo (`p_preverbal_objects` 0,85 % frente a 0,22 %), la longitud de las cláusulas de participio (+8 %), la dispersión de las distancias de dependencia (`std_dependency_distance` −6 %), las cadenas de `de` (+7 %) y las cadenas más largas. Las cláusulas, la pasiva, las negaciones y los predicados escindidos siguen las reglas del español descritas en las tarjetas de las métricas, y esTS añade sus propias métricas de las cadenas de `de`, las cláusulas de gerundio y las oraciones con `se`. Las construcciones del estilo administrativo - la pasiva con `ser` y con `se`, las cláusulas de participio y de gerundio, las cadenas de `de`, los predicados escindidos - son aquellas contra las que advierten las guías de lenguaje claro en español. La tabla de `print_stats` toma las descripciones de `SYNTAX_STATS_DESC` de `ests.constants`.

=== "Código"

    ``` python
    from ests import SyntaxStats

    text = (
        "La revisión de las cuentas del organismo fue realizada por el comité. "
        "Se llevó a cabo la reforma, aprobada en 1998, sin que nadie hiciera "
        "mención de los problemas."
    )
    ss = SyntaxStats(text)
    ss.print_stats()
    ```

=== "Resultado"

    ```
                             Statistic                         |  Value
    ----------------------------------------------------------------------
    Mean dependency distance                                   |   2.32
    Standard deviation of the dependency distance              |   2.20
    Mean of the longest dependencies of the sentences          |   9.50
    Share of adjacent dependencies                             |   0.46
    Depth of the dependency tree                               |   4.00
    Leaves per sentence                                        |   8.50
    Subtrees per sentence                                      |   6.50
    Mean of the nodes per leaf of the sentences                |   1.76
    Mean number of words before the root of a sentence         |   5.00
    Valency of the finite verbs                                |   4.00
    Coordination chains per sentence                           |   0.00
    Mean length of a coordination chain                        |   nan
    Clauses per sentence                                       |   1.50
    Mean length of a clause (words)                            |  10.00
    Subordinate clauses per sentence                           |   0.50
    Share of sentences with a subordinate clause               |   0.50
    Infinitive clauses per sentence                            |   0.00
    T-units per sentence                                       |   1.00
    Mean length of a T-unit (words)                            |  15.00
    Clauses per T-unit                                         |   1.50
    Share of T-units with a subordinate clause                 |   0.50
    Verb phrases per T-unit                                    |   1.50
    Coordinate phrases per clause                              |   0.00
    Complex nominals per clause                                |   1.33
    Modifiers per noun phrase                                  |   1.25
    Prepositional chains per sentence                          |   0.50
    Maximum length of a prepositional chain                    |    2
    Chains of de per sentence                                  |   0.50
    Maximum length of a chain of de                            |    2
    Participial clauses per sentence                           |   0.50
    Mean length of a participial clause (words)                |   3.00
    Gerund clauses per sentence                                |   0.00
    Mean length of a gerund clause (words)                     |   nan
    Share of passive forms among the verbs                     |   0.67
    Share of agentless forms among the passive ones            |   0.50
    Passives with se per sentence                              |   0.50
    Impersonal sentences with se per sentence                  |   0.00
    Infinitives per sentence                                   |   0.00
    Words of negation per sentence                             |   0.50
    Split predicates per sentence                              |   1.00
    Share of nominal subjects before their head                |   0.50
    Share of nominal objects before their head                 |   0.00
    Edit distance of the parts of speech of adjacent sentences |   0.53
    Syntactic similarity of adjacent sentences                 |   0.30
    Ratio of nouns to verbs                                    |   2.67
    ```

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `source` | `str` / `Document` | - | Fuente de datos: un texto, o un `Document` con análisis de dependencias o sin él |

## Atributos

<!-- core: stats/syntax_stats.md:SyntaxStats-attributes 08df3d6 -->
| Atributo | Tipo | Descripción |
| :------- | :--- | :---------- |
| `sents` | `tuple[tuple[TreeWord]]` | Palabras del árbol de cada oración con palabras |
| `n_sents`, `n_words` | `int` | Números de las oraciones con palabras y de las palabras |
| `n_leaves`, `n_subtrees` | `int` | Números de las palabras sin dependientes y con ellas |
| `n_coordination_chains` | `int` | Número de las cadenas de coordinación |
| `n_clauses`, `n_subordinate_clauses`, `n_complex_sents` | `int` | Números de las cláusulas, de las cláusulas subordinadas y de las oraciones con alguna |
| `n_infinitive_clauses` | `int` | Número de las cláusulas de infinitivo |
| `n_t_units`, `n_complex_t_units` | `int` | Números de las unidades T y de las que tienen una cláusula subordinada |
| `n_l2sca_clauses` | `int` | Número de las cláusulas de L2SCA, sin los predicados que comparten sujeto ni las cláusulas de infinitivo |
| `n_verb_phrases`, `n_coordinate_phrases`, `n_complex_nominals` | `int` | Números de los sintagmas verbales, de los sintagmas coordinados y de los nominales complejos |
| `n_nouns`, `n_verbs` | `int` | Números de los sustantivos (`NOUN`, `PROPN`) y de las formas verbales (`VERB`) |
| `n_prep_chains` | `int` | Número de las cadenas preposicionales |
| `n_participle_clauses` | `int` | Número de las cláusulas de participio |
| `n_passive`, `n_agentless_passive` | `int` | Números de las formas pasivas y de las que no tienen agente |
| `n_infinitives`, `n_negations` | `int` | Números de los infinitivos y de las palabras de negación |
| `n_split_predicates`, `split_predicates` | `int`, `tuple[str]` | Número de los predicados escindidos y los predicados, el verbo y el sustantivo |
| `n_nominal_subjects`, `n_preverbal_subjects` | `int` | Números de los sujetos nominales y de los que preceden a su núcleo |
| `n_nominal_objects`, `n_preverbal_objects` | `int` | Números de los objetos directos nominales y de los que preceden a su núcleo |
| `c_children` | `dict[int, int]` | Número de las palabras por número de dependientes |
| `c_deps` | `dict[str, int]` | Número de las palabras por relación |

Los atributos de las construcciones de esTS son `n_de_chains`, `n_gerund_clauses`, `n_se_passives` y `n_impersonal_se` (`int`): los números de las cadenas de `de`, de las cláusulas de gerundio, de las pasivas con `se` y de las oraciones impersonales con `se`.

=== "Código"

    ``` python
    ss.n_clauses, ss.n_nouns, ss.n_verbs
    ss.n_de_chains, ss.n_se_passives, ss.split_predicates
    ss.c_children
    ss.c_deps
    [word.form for word in ss.sents[0]]
    ```

=== "Resultado"

    ```
    (3, 8, 3)
    (1, 1, ('llevó cabo', 'hiciera mención'))
    {0: 17, 1: 4, 2: 5, 3: 2, 4: 2}
    {'advcl': 1,
     'amod': 1,
     'aux:pass': 1,
     'case': 6,
     'compound': 1,
     'det': 6,
     'expl:pass': 1,
     'mark': 2,
     'nmod': 3,
     'nsubj': 2,
     'nsubj:pass': 1,
     'obj': 1,
     'obl': 1,
     'obl:agent': 1,
     'root': 2}
    ['La',
     'revisión',
     'de',
     'las',
     'cuentas',
     'de',
     'el',
     'organismo',
     'fue',
     'realizada',
     'por',
     'el',
     'comité']
    ```

## Métricas

Cada métrica es un atributo del objeto, calculado al crearlo, y `get_stats` da las métricas de la tabla. Las medidas de una oración (la dependencia más larga, la profundidad, los nodos por hoja) se promedian sobre las oraciones; las construcciones se dan por oración.

| Métrica | Qué mide | Rango | Un valor mayor indica |
| :------ | :------- | :---- | :-------------------- |
| [`mean_dependency_distance`](#dependency_distances) | Distancia media entre una palabra y su núcleo | 1 o más, `nan` sin dependencias | Más difícil de procesar |
| [`std_dependency_distance`](#dependency_distances) | Desviación típica de la distancia de dependencia | 0 o más, `nan` sin dependencias | Distancias menos parejas |
| [`max_dependency_distance`](#dependency_distances) | Media de las dependencias más largas de las oraciones que tienen dependencias | 1 o más, `nan` sin dependencias | Dependencias más largas |
| [`p_adjacent_dependencies`](#dependency_distances) | Proporción de las dependencias de longitud 1 | 0-1, `nan` sin dependencias | Más enlaces entre vecinas |
| [`tree_depth`](#tree_depth) | Profundidad media del árbol de una oración | 0 o más | Más incrustación |
| [`leaves_per_sent`](#leaves) | Hojas por oración | 0 o más | Oraciones más largas o más planas |
| [`subtrees_per_sent`](#leaves) | Subárboles por oración | 0 o más | Más sintagmas en una oración |
| [`nodes_per_leaf`](#leaves) | Media por oración de las palabras por hoja | 1 o más, `nan` para una oración sin hojas | Ramas más largas |
| [`words_before_root`](#words_before_root) | Número medio de las palabras antes de la raíz de una oración | 0 o más, `nan` sin una raíz entre las palabras | Un predicado principal más tardío |
| [`verb_valency`](#valency) | Número medio de dependientes de un verbo en forma personal | 0 o más, `nan` sin verbos en forma personal | Más dependientes de un verbo |
| [`coordination_chains_per_sent`](#coordination_chains) | Cadenas de coordinación por oración | 0 o más | Más coordinación |
| [`mean_coordination_chain_len`](#coordination_chains) | Longitud media de una cadena de coordinación en palabras | 2 o más, `nan` sin cadenas | Enumeraciones más largas |
| [`clauses_per_sent`](#clauses) | Cláusulas por oración | 0 o más | Más cláusulas en una oración |
| [`mean_clause_len`](#clauses) | Longitud media de una cláusula en palabras | 1 o más, `nan` sin cláusulas | Cláusulas más largas |
| [`subordinate_clauses_per_sent`](#subordinate_clauses) | Cláusulas subordinadas por oración | 0 o más | Más subordinación |
| [`p_complex_sents`](#subordinate_clauses) | Proporción de las oraciones con subordinada | 0-1 | Más oraciones complejas |
| [`infinitive_clauses_per_sent`](#infinitive_clauses) | Cláusulas de infinitivo por oración | 0 o más | Más cláusulas de infinitivo |
| [`t_units_per_sent`](#l2sca) | Unidades T por oración (T/S) | 0 o más | Más cláusulas principales en una oración |
| [`mean_t_unit_len`](#l2sca) | Longitud media de una unidad T en palabras (MLT) | 1 o más, `nan` sin unidades T | Unidades T más largas |
| [`clauses_per_t_unit`](#l2sca) | Cláusulas por unidad T (C/T) | 1 o más, `nan` sin unidades T | Más subordinación |
| [`p_complex_t_units`](#l2sca) | Proporción de las unidades T con una cláusula subordinada (CT/T) | 0-1, `nan` sin unidades T | Unidades T más complejas |
| [`verb_phrases_per_t_unit`](#l2sca) | Sintagmas verbales por unidad T (VP/T) | 0 o más, `nan` sin unidades T | Más sintagmas verbales |
| [`coordinate_phrases_per_clause`](#l2sca) | Sintagmas coordinados por cláusula (CP/C) | 0 o más, `nan` sin cláusulas | Más coordinación de sintagmas |
| [`complex_nominals_per_clause`](#l2sca) | Nominales complejos por cláusula (CN/C) | 0 o más, `nan` sin cláusulas | Sintagmas nominales más densos |
| [`modifiers_per_noun`](#noun_modifiers) | Número medio de modificadores de un sustantivo | 0 o más, `nan` sin sustantivos | Sintagmas nominales más pesados |
| [`prep_chains_per_sent`](#prep_chains) | Cadenas de complementos encajados con preposición por oración | 0 o más | Más complementos encajados |
| [`max_prep_chain_len`](#prep_chains) | Longitud de la cadena preposicional más larga | 0, o 2 o más | Cadenas más largas |
| [`de_chains_per_sent`](#de_chains) | Cadenas de `de` por oración | 0 o más | Más cadenas |
| [`max_de_chain_len`](#de_chains) | Cadena de `de` más larga del texto | 0 sin cadenas, si no 2 o más | Una cadena más larga |
| [`participle_clauses_per_sent`](#participle_clauses) | Cláusulas de participio por oración | 0 o más | Más cláusulas de participio |
| [`mean_participle_clause_len`](#participle_clauses) | Longitud media de una cláusula de participio en palabras | 2 o más, `nan` sin cláusulas de participio | Cláusulas de participio más largas |
| [`gerund_clauses_per_sent`](#gerund_clauses) | Cláusulas de gerundio por oración | 0 o más | Más cláusulas de gerundio |
| [`mean_gerund_clause_len`](#gerund_clauses) | Longitud media de una cláusula de gerundio en palabras | 2 o más, `nan` sin cláusulas de gerundio | Cláusulas de gerundio más largas |
| [`p_passive`](#passive) | Proporción de las formas pasivas entre las formas verbales | 0-1, `nan` sin formas verbales | Más pasiva |
| [`p_agentless_passive`](#passive) | Proporción de las formas sin agente entre las pasivas | 0-1, `nan` sin formas pasivas | Más pasiva sin agente |
| [`se_passives_per_sent`](#se) | Pasivas con `se` por oración | 0 o más | Más pasivas con `se` |
| [`impersonal_se_per_sent`](#se) | Oraciones impersonales con `se` por oración | 0 o más | Más oraciones impersonales |
| [`infinitives_per_sent`](#constructions) | Infinitivos por oración | 0 o más | Más infinitivos |
| [`negations_per_sent`](#constructions) | Palabras de negación por oración | 0 o más | Más negación |
| [`split_predicates_per_sent`](#constructions) | Predicados escindidos por oración | 0 o más | Más predicados escindidos |
| [`p_preverbal_subjects`](#word_order) | Proporción de los sujetos nominales antes de su núcleo | 0-1, `nan` sin sujetos nominales | Menos sujetos invertidos |
| [`p_preverbal_objects`](#word_order) | Proporción de los objetos directos nominales antes de su núcleo | 0-1, `nan` sin objetos nominales | Más objetos antepuestos |
| [`pos_edit_distance`](#similarity) | Distancia de edición media de las categorías gramaticales de las oraciones contiguas entre la más larga | 0-1, `nan` con una sola oración | Oraciones menos parecidas |
| [`syntax_similarity`](#similarity) | Semejanza media de las ternas de dependencias de las oraciones contiguas | 0-1, `nan` con una sola oración | Oraciones más parecidas |
| [`noun_verb_ratio`](#noun_verb_ratio) | Razón entre los sustantivos y las formas verbales | 0 o más, `nan` sin formas verbales | Un estilo más nominal |

Las funciones de las tarjetas se importan de `ests.syntax_stats`; las de las medidas del árbol que esTS no reexporta están en la [página de anyTS](https://sergeyshk.github.io/anyTS/stats/syntax_stats/).

<div class="metric-card" markdown>

### Distancia de dependencia { #dependency_distances }

`mean_dependency_distance` · `std_dependency_distance` · `max_dependency_distance` · `p_adjacent_dependencies`
{ .metric-meta }

La distancia de dependencia (Liu 2008) es la distancia entre una palabra y su núcleo en posiciones de palabras, sin la puntuación; el núcleo de una oración no tiene ninguna. `mean_dependency_distance` y `std_dependency_distance` son la media y la desviación típica de las distancias del texto, `max_dependency_distance` la media de la distancia más larga de cada oración que tiene alguna, y `p_adjacent_dependencies` la proporción de las distancias de 1. Las oraciones de una palabra no entran en ninguna de las métricas. Las distancias son las de `calc_dependency_distances` de `anyts.syntax_stats`.

</div>

<div class="metric-card" markdown>

### Profundidad del árbol { #tree_depth }

`tree_depth`
{ .metric-meta }

La profundidad del árbol de dependencias de una oración es el camino más largo de su núcleo a una hoja, en relaciones entre palabras, 0 para una oración de una palabra; la métrica es su media sobre las oraciones. La profundidad es la de `calc_tree_depth` de `anyts.syntax_stats`.

</div>

<div class="metric-card" markdown>

### Hojas y subárboles { #leaves }

`leaves_per_sent` · `subtrees_per_sent` · `nodes_per_leaf`
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-leaves 0162a04 -->
Una hoja es una palabra sin dependientes (`count_children`), un subárbol una palabra con ellas. Los nodos por hoja son las palabras de una oración entre sus hojas, promediados sobre las $S$ oraciones.

$$
\frac{1}{S} \sum_{s=1}^{S} \frac{\textrm{Número de palabras de } s}{\textrm{Número de hojas de } s}
$$

La distribución de las palabras por número de dependientes es el atributo `c_children`.

</div>

<div class="metric-card" markdown>

### Palabras antes de la raíz { #words_before_root }

`words_before_root` · [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664)
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-words_before_root 9bff332 -->
La incrustación a la izquierda de Coh-Metrix (SYNLE): el número de las palabras de una oración antes de su raíz, el predicado principal, promediado sobre las oraciones cuya raíz es una palabra. La raíz de una oración con cópula es su parte nominal (*she **is** a **doctor***), como la da Universal Dependencies. En una lengua de orden de palabras libre la medida lee tanto el orden como la complejidad.

</div>

<div class="metric-card" markdown>

### Valencia de los verbos en forma personal { #valency }

`verb_valency`
{ .metric-meta }

<!-- core: stats/syntax_stats.md:calc_valency 662b8a4 -->
``` {.python .signature}
calc_valency(word, *, messages=None)
```

La valencia de una palabra: el número de sus palabras dependientes (`get_children`), sin las relaciones `cc`, `conj`, `parataxis` y `punct` ni sus subtipos (`parataxis:discourse`) (`anyts.constants.VALENCY_IGNORED_DEPS`).

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

Un verbo en forma personal es una palabra etiquetada `VERB` con `VerbForm=Fin` (`is_finite_verb` de `anyts.utils`). esMorph etiqueta el participio de un tiempo compuesto o de la pasiva con `ser` (`ha llegado`, `fue construida`) como el verbo y su auxiliar como `AUX`, así que esos predicados quedan fuera.

</div>

<div class="metric-card" markdown>

### Cadenas de coordinación { #coordination_chains }

`coordination_chains_per_sent` · `mean_coordination_chain_len`
{ .metric-meta }

Una cadena de coordinación es un grupo de palabras unidas por `conj`: `manzanas, peras y ciruelas` es una cadena de tres. Una coordinación anidada y una enumeración repartida entre varios núcleos también son una sola cadena; la longitud de una cadena es el número de sus palabras. Las cadenas son las de `calc_coordination_chains` de `anyts.syntax_stats`.

</div>

<div class="metric-card" markdown>

### Cláusulas { #clauses }

`clauses_per_sent` · `mean_clause_len`
{ .metric-meta }

``` {.python .signature}
is_clause_head(word)
```

Comprueba si una palabra encabeza una cláusula: el núcleo de la oración o, según la forma de su predicado ([`predicate_form`](#verb-forms)), una palabra con `ccomp`, `advcl`, `acl` (incluida una oración de relativo), `csubj` o `parataxis` (`anyts.constants.CLAUSE_DEPS`). Un predicado en forma personal encabeza su cláusula (`dijo que había llegado`, `estaba cantando`, `los regalos que te van a dar`, `sé que os habéis posado`), también bajo `xcomp`, que un analizador puede dar a algunos complementos en forma personal; un predicado en forma de participio o de gerundio no encabeza una cláusula de esa clase - esos predicados se cuentan aparte (`llegando tarde`, `habiendo llegado tarde`) -, ni tampoco uno en forma de infinitivo bajo `acl`, no `acl:relcl` (`el deseo de irse`, `el miedo de ser robado`). Bajo `xcomp` un infinitivo encabeza una cláusula según `is_infinitive_clause`, y un adjetivo predicativo (`parece cansado`) no encabeza ninguna. Un inciso (`parataxis`) y un predicado coordinado (`conj` del núcleo de una cláusula) cuentan solo cuando pueden ser un predicado ([`is_predicate`](#is_predicate)), de modo que incisos como `por ejemplo` no son cláusulas; un infinitivo que un analizador cuelga como `conj` o `csubj` del verbo de su perífrasis (`hay que salir`, `llega a convertirse`) forma un solo predicado con él (`is_infinitive_periphrasis`). Es el [`is_clause_head`](https://sergeyshk.github.io/anyTS/stats/syntax_stats/#clauses) del núcleo anyTS con las reglas españolas de `is_infinitive_periphrasis` y `predicate_form`.

``` {.python .signature}
is_infinitive_clause(word)
```

Comprueba si un infinitivo bajo `xcomp` encabeza una cláusula propia: un predicado en forma de infinitivo que completa a su núcleo (`quiere salir`, `le hizo reír`, `quiere ser médico`, `quiere ser elegido`, `cree haber ganado`), salvo que los dos formen un solo predicado (`is_infinitive_periphrasis`: `puede salir`, `parece dormir`) o que la palabra que completa no encabece ninguna cláusula (`is_clause_head`): un infinitivo en una construcción de gerundio o de participio pertenece a ella (`intentando salir`, `destinada a disculpar`).

``` {.python .signature}
is_infinitive_periphrasis(word)
```

Comprueba si un infinitivo forma un solo predicado con su núcleo: un infinitivo bajo `xcomp` de un verbo de `RAISING_VERBS`, `parecer` (`parece dormir`), o bajo `csubj` tras él cuando el verbo no tiene un `xcomp` propio (`parece dormir` leído como sujeto, mientras que `desnudar parecía tolerable` y `parecía fácil fabricar bombas` tienen su predicado), o una perífrasis. En una perífrasis el núcleo es un verbo de `INFINITIVE_PERIPHRASES` (NGLE, cap. 28) y el infinitivo se une a él por uno de los nexos de ese verbo - un `mark`, `case` o `cc` antes del infinitivo, o la palabra justo anterior. Los verbos son `poder`, `soler` y `deber` sin nexo (`puede salir`, `suele salir`), `deber de`, `tener que`, `haber que`, `haber de`, `ir a`, `venir a`, `pasar a`, `volver a`, `tornar a`, `empezar a` y `por`, `comenzar a` y `por`, `principiar a`, `poner a`, `echar a`, `romper a`, `llegar a`, `alcanzar a`, `acabar de` y `por`, `terminar de` y `por`, `dejar de`, `cesar de`, `parar de`, `estar para` y `por`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

La longitud media de una cláusula es el número de las palabras entre el número de las cláusulas.

</div>

<div class="metric-card" markdown>

### Cláusulas subordinadas { #subordinate_clauses }

`subordinate_clauses_per_sent` · `p_complex_sents`
{ .metric-meta }

``` {.python .signature}
is_subordinate_clause_head(word)
```

Comprueba si una palabra encabeza una cláusula subordinada: un núcleo de cláusula (`is_clause_head`) cuyo predicado no es un infinitivo, con `ccomp`, `advcl`, `acl` o `csubj` (`anyts.constants.SUBORDINATE_CLAUSE_DEPS`) o bajo `xcomp`, o un predicado coordinado de una cláusula subordinada, por la relación de la primera palabra de su cadena de conjuntos hacia arriba. También es subordinada una cláusula bajo `conj` o `parataxis` con una conjunción subordinante (`is_subordinating_mark`), con sus conjuntos que tienen sujeto propio: un analizador puede unir una cláusula tras `y`, `pero` o `sino` como conjunto de la cláusula anterior (`sino porque le había cobrado afición`, `quiero salir y que vengas`). Una cláusula de infinitivo (`quiere salir`, `salió para ayudar`) se cuenta aparte, entre las [cláusulas de infinitivo](#infinitive_clauses).

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

`p_complex_sents` es la proporción de las oraciones con al menos una cláusula subordinada.

``` {.python .signature}
is_subordinating_mark(word)
```

Comprueba si una palabra con la relación `mark` es una conjunción subordinante: una de `SUBORDINATING_MARKS` con las palabras de su expresión fija (`que`, `si`, `como`, `cuando`, `porque`, `aunque`, `ya que`, `puesto que`), pero no `que` tras `sino`, que coordina (`no lo dijo, sino que lo calló`). esSyntax analiza `para que`, `sin que` y `hasta que` con una marca `que` propia. Las preposiciones quedan fuera: `a` y `de` ante un infinitivo forman sobre todo una perífrasis (`iba a preparar`, `ha de vivir`). Es el gancho `is_subordinating_mark` del `SyntaxStats` del núcleo anyTS.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import is_clause_head, is_subordinate_clause_head
    from ests.utils import get_tree

    doc = parse_document("Él quiere salir, pero tiene que quedarse porque parece cansado.")
    words = get_tree(doc).words
    [word.form for word in words if is_clause_head(word)]
    [word.form for word in words if is_subordinate_clause_head(word)]
    doc = parse_document(
        "Se sentaba a sus pies, no por servicio, sino porque le había cobrado afición."
    )
    words = get_tree(doc).words
    [word.form for word in words if is_subordinate_clause_head(word)]
    ```

=== "Resultado"

    ```
    ['quiere', 'salir', 'tiene', 'parece']
    ['parece']
    ['cobrado']
    ```

</div>

<div class="metric-card" markdown>

### Cláusulas de infinitivo { #infinitive_clauses }

`infinitive_clauses_per_sent`
{ .metric-meta }

``` {.python .signature}
is_infinitive_clause_head(word)
```

Comprueba si una palabra encabeza una cláusula de infinitivo: un núcleo de cláusula (`is_clause_head`) cuyo propio predicado es un infinitivo bajo `xcomp`, `ccomp`, `advcl` o `csubj` (`quiere salir`, `le pidió salir`, `salió para ayudar`, `es difícil decirlo`), un infinitivo bajo `conj` o `parataxis` con una conjunción subordinante, o un conjunto en infinitivo de uno; un conjunto en forma personal de un infinitivo (`quiero salir y que vengas`) no lo es. Estas cláusulas se cuentan entre las cláusulas, pero no entre las subordinadas: las gramáticas toman un complemento de infinitivo por parte de una oración simple, y las correlaciones publicadas de la subordinación se obtuvieron para las subordinadas en forma personal. Es el [`is_infinitive_clause_head`](https://sergeyshk.github.io/anyTS/stats/syntax_stats/#infinitive_clauses) del núcleo anyTS sobre `is_clause_head`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import is_clause_head, is_infinitive_clause_head
    from ests.utils import get_tree

    doc = parse_document("Quiere salir y volver, pero intentando salir se cayó.")
    words = get_tree(doc).words
    [word.form for word in words if is_clause_head(word)]
    [word.form for word in words if is_infinitive_clause_head(word)]
    ```

=== "Resultado"

    ```
    ['Quiere', 'salir', 'volver', 'cayó']
    ['salir', 'volver']
    ```

</div>

<div class="metric-card" markdown>

### Unidades de producción de L2SCA { #l2sca }

`t_units_per_sent` · `mean_t_unit_len` · `clauses_per_t_unit` · `p_complex_t_units` · `verb_phrases_per_t_unit` · `coordinate_phrases_per_clause` · `complex_nominals_per_clause` · [Lu 2010](https://doi.org/10.1075/ijcl.15.4.02lu)
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-l2sca 3f2fd4a -->
Los índices del L2 Syntactic Complexity Analyzer (L2SCA) que no dan las demás métricas, sobre Universal Dependencies. MLC y C/S son `mean_clause_len` y `clauses_per_sent`; MLS y DC/C salen de los recuentos, `n_words / n_sents` y `n_subordinate_clauses / n_clauses`.

- Una unidad T es una cláusula principal con las cláusulas que dependen de ella: el núcleo de una oración y cada núcleo de cláusula unido a él por `conj` o `parataxis` (`anyts.constants.MAIN_CLAUSE_DEPS`), así que *I came, and he left* tiene dos; un conjunto de una cláusula subordinada no lo es. Un conjunto sin sujeto propio (*I came and left*) es un predicado que comparte la unidad T de la cláusula con la que se coordina, como en L2SCA, salvo que su persona, número o género - los de su auxiliar o su cópula, los suyos propios sin ellos - difieran de los de esa cláusula: en una lengua que omite sus sujetos la terminación nombra otro sujeto (*llegamos al puerto y nos esperabas*). Un *there* existencial (`expl` de ClearNLP) es un sujeto. Un conjunto o una parataxis con una marca subordinante (`is_subordinating_mark`) encabeza una cláusula subordinada o de infinitivo, que no es una unidad T, ni lo es una cláusula bajo ella. Un conjunto en forma personal y con sujeto propio de una cláusula de infinitivo, un predicado que un modelo cuelga del infinitivo, se une a la cláusula de la primera palabra por encima de los infinitivos que no es un infinitivo (*he came to help and she stayed*: dos unidades T); uno de una cláusula marcada sin conjunción coordinante propia se une a la cláusula de la que cuelga la marcada (*he left, for he was tired, she slept*: dos unidades T), y uno con sujeto propio sobre el infinitivo de una perífrasis se une a la cláusula de la perífrasis (*he must leave and she stayed*: dos unidades T). Una unidad T es compleja con una cláusula subordinada (`is_subordinate_clause_head`) cuya unidad T más cercana por encima es ella.
- Un sintagma verbal es un predicado (`is_predicate`) que no es auxiliar ni cópula: un verbo, un auxiliar usado como predicado (*there **is** trouble*), una palabra con sujeto o con cópula; un infinitivo que forma un solo predicado con su núcleo (`is_infinitive_periphrasis`), y su conjunto en infinitivo, forman parte del sintagma verbal del núcleo. Un participio u otra forma no personal bajo `amod` o `acl`, o coordinada con una, sin auxiliar, cópula ni sujeto propio es un modificador de su sustantivo (*the house built by workers*), como en L2SCA, no un sintagma verbal.
- Un sintagma coordinado es una coordinación con un conjunto que no es núcleo de cláusula (*the man and the woman*, *is big and nice*) o un predicado sin sujeto propio (*came and left*), contada una vez por su primer conjunto; una coordinación de cláusulas con sus propios sujetos cuenta como cláusulas. Un infinitivo que forma un solo predicado con su núcleo (`is_infinitive_periphrasis`) no es un conjunto cuando un modelo lo cuelga como `conj` (*he must leave*).
- Las cláusulas de C/T, CP/C y CN/C son las de L2SCA (`n_l2sca_clauses`): las cláusulas de `is_clause_head` sin los predicados que comparten sujeto (*came and left*) ni las cláusulas de infinitivo, ya que L2SCA cuenta las cláusulas en forma personal con sujeto; un conjunto o una parataxis con una marca subordinante propia es una cláusula subordinada, y cuenta con sujeto o sin él. El núcleo de una oración encabeza una cláusula y una unidad T sea cual sea su relación e incluso sin predicado (*Sí.*, un título, el nombre de quien habla), como un fragmento en L2SCA. C/S y MLC conservan las cláusulas de las demás métricas, así que C/S sale más alto y MLC más bajo que en L2SCA.
- Un nominal complejo es un sustantivo con un modificador de `anyts.constants.COMPLEX_NOMINAL_DEPS` (un adjetivo, un complemento, una cláusula de relativo o de participio, una aposición, un posesivo), o una cláusula nominal, un núcleo de cláusula de `anyts.constants.NOMINAL_CLAUSE_DEPS`, un conjunto de uno o un conjunto que se une a uno, como para las unidades T.

$$
\textrm{MLT} = \frac{\textrm{Palabras}}{\textrm{Unidades T}}, \quad
\textrm{C/T} = \frac{\textrm{Cláusulas de L2SCA}}{\textrm{Unidades T}}, \quad
\textrm{CT/T} = \frac{\textrm{Unidades T complejas}}{\textrm{Unidades T}}, \quad
\textrm{CN/C} = \frac{\textrm{Nominales complejos}}{\textrm{Cláusulas de L2SCA}}
$$

Las cláusulas y las cláusulas subordinadas son las de las reglas españolas de las tarjetas de arriba, y una perífrasis es un solo sintagma verbal (`puede venir`, `tiene que venir`).

</div>

<div class="metric-card" markdown>

### Modificadores de un sustantivo { #noun_modifiers }

`modifiers_per_noun`
{ .metric-meta }

<!-- core: stats/syntax_stats.md:count_noun_modifiers 37090e1 -->
``` {.python .signature}
count_noun_modifiers(word, *, messages=None)
```

Cuenta los modificadores de un sintagma nominal: las palabras dependientes (`get_children`) con las relaciones `amod`, `det`, `nmod`, `nummod`, `acl` y sus subtipos (`anyts.constants.NOUN_MODIFIER_DEPS`); `conj` y `appos` no son modificadores.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

Los sustantivos son las palabras etiquetadas `NOUN` o `PROPN`: `la nueva casa de mi padre` da a `casa` tres modificadores, `la`, `nueva` y `padre`.

</div>

<div class="metric-card" markdown>

### Cadenas preposicionales { #prep_chains }

`prep_chains_per_sent` · `max_prep_chain_len` · [Profiling-UD](https://aclanthology.org/2020.lrec-1.883/)
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-prep_chains 1c1340a -->
Una cadena preposicional son dos o más complementos con preposición encajados, cada uno colgado del anterior: *on the mat of the house of the mayor* (longitud 3). Los enlaces son las palabras del gancho `is_prep_complement`, y las cadenas y sus longitudes son las de `calc_modifier_chains`; una cadena puede empezar en un complemento de un verbo (`obl`) o en un predicado preposicional con cópula (*was in the house of the mayor*), pero no en un conjunto de un complemento (*in Madrid and in the centre of the city*), y el predicado de una oración de relativo (*the house that was by the river*) no es un enlace de la cadena de su sustantivo. Las cadenas leen solo Universal Dependencies: ClearNLP encabeza un sintagma por su preposición (`prep`, `pobj`), así que sus análisis no dan cadenas.

Las cadenas de `de` de esTS ([`de_chains_per_sent`](#de_chains)) se cuentan aparte: sus enlaces son solo complementos con `de` (`la revisión de las cuentas del organismo`), el marcador del estilo nominal del español, y los de una cadena preposicional, complementos con cualquier preposición (`sobre la mesa en la sala`).

</div>

<div class="metric-card" markdown>

### Cadenas de de { #de_chains }

`de_chains_per_sent` · `max_de_chain_len`
{ .metric-meta }

``` {.python .signature}
calc_de_chains(words)
```

Las longitudes de las cadenas de `de` en el orden de las palabras: las cadenas de [`calc_modifier_chains`](#calc_modifier_chains) cuyos modificadores son complementos con `de`; `el aumento de la eficiencia del uso de los recursos` es una cadena de longitud 3, y un complemento suelto (`el uso del agua`) no es una cadena.

``` {.python .signature}
is_de_modifier(word)
```

Comprueba si una palabra es un complemento introducido por `de`: una palabra con la relación `nmod` cuya preposición (`case`) es `de` o su contracción `del` (`DE_PREPOSITIONS`): `el uso del agua`, pero no `la vuelta al campo`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `words` | `list[TreeWord]` | - | Palabras del árbol (`calc_de_chains`) |
| `word` | `TreeWord` | - | Palabra del árbol (`is_de_modifier`) |

`max_de_chain_len` es la cadena más larga del texto, 0 sin cadenas.

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import calc_de_chains
    from ests.utils import get_tree

    calc_de_chains(
        get_tree(
            parse_document("El aumento de la eficiencia del uso de los recursos fue notable.")
        ).words
    )
    ```

=== "Resultado"

    ```
    [3]
    ```

</div>

<div class="metric-card" markdown>

### Cláusulas de participio { #participle_clauses }

`participle_clauses_per_sent` · `mean_participle_clause_len`
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-participle_clauses 7e84531 -->
Las cláusulas que encabezan las palabras del gancho `is_participle_clause`; la longitud de una cláusula es el número de las palabras del sintagma de su núcleo (`phrase_len`), así que cada una de las cláusulas coordinadas cuenta por separado.

``` {.python .signature}
is_participle_clause(word)
```

Comprueba si una palabra encabeza una cláusula de participio: un participio ([`is_participle`](#verb-forms)) que no es el núcleo de la oración, no lleva auxiliar ni cópula ([`has_auxiliary`](#verb-forms)) y tiene alguna dependiente con una relación distinta de `cc`, `conj`, `parataxis` y `punct` ([`calc_valency`](#valency)) que no sea la preposición ni el determinante de un participio usado como sustantivo (`al herido`). `la casa, construida por los obreros, se vendió` tiene una, mientras que `ha pintado` y `fue construida` son predicados.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import is_participle_clause, phrase_len
    from ests.utils import get_tree

    doc = parse_document("La casa, construida por los obreros en 1900, fue vendida.")
    words = get_tree(doc).words
    [(word.form, phrase_len(word)) for word in words if is_participle_clause(word)]
    ```

=== "Resultado"

    ```
    [('construida', 6)]
    ```

</div>

<div class="metric-card" markdown>

### Cláusulas de gerundio { #gerund_clauses }

`gerund_clauses_per_sent` · `mean_gerund_clause_len`
{ .metric-meta }

``` {.python .signature}
is_gerund_clause(word)
```

Comprueba si una palabra encabeza una cláusula de gerundio: un predicado en forma de gerundio ([`predicate_form`](#verb-forms)), simple o compuesta (`llegando tarde`, `habiendo llegado tarde`, `siendo elegido presidente`), que no es el núcleo de la oración y tiene al menos una dependiente además de sus auxiliares y cópulas ([`calc_valency`](#valency)). Las perífrasis quedan fuera: una con un auxiliar en forma personal (`está cantando`) es un predicado en forma personal, y un gerundio colgado como `xcomp` o `advcl` de un verbo de `GERUND_PERIPHRASIS_VERBS` - `quedar`, `llevar`, `seguir`, `venir`, `ir`, `andar`, `continuar`, `acabar` - tras él, sin puntuación entre ambos, no encabeza ninguna cláusula (`sigue trabajando`, `acabó reconociendo`), mientras que uno delante de él o tras una coma sí (`Llegando tarde, se fue`, `Se fue, dejando la puerta abierta`). La longitud de una cláusula es el número de las palabras del sintagma del gerundio ([`phrase_len`](#get_children)), así que cada una de las cláusulas coordinadas cuenta por separado.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import is_gerund_clause
    from ests.utils import get_tree

    doc = parse_document("Llegando tarde, encontró la puerta cerrada y siguió trabajando.")
    words = get_tree(doc).words
    [word.form for word in words if is_gerund_clause(word)]
    ```

=== "Resultado"

    ```
    ['Llegando']
    ```

</div>

<div class="metric-card" markdown>

### Pasiva { #passive }

`p_passive` · `p_agentless_passive`
{ .metric-meta }

``` {.python .signature}
is_passive(word)
```

Comprueba si una palabra es una forma verbal pasiva: un verbo (`VERB`) que es un participio con el auxiliar `ser` (`PASSIVE_AUX`) como `aux` o `cop` - `la casa fue construida`, también cuando un analizador lee el auxiliar como cópula, `el proyecto es financiado`, salvo que el participio lleve delante un adverbio de grado (`DEGREE_ADVERBS`: `era tan pronunciado`) o `haber` (`es haberme metido`) - o que lleva el `se` de la pasiva (`expl:pass`, `SE_PASSIVE_DEP`: `se construyó la casa`). Un participio que modifica a un sustantivo (`la casa construida por los obreros`) es en cambio una cláusula de participio.

``` {.python .signature}
is_agentless(word)
```

Comprueba si una forma pasiva no tiene agente: ninguna de sus dependientes es de `is_agent` - `la casa fue construida`, pero no `la casa fue construida por los obreros`. Una palabra que no es una forma pasiva (`is_passive`) da `False`.

``` {.python .signature}
is_agent(word)
```

Comprueba si una palabra es el agente de una pasiva: un complemento cuya preposición (`case`) es `por` (`AGENT_PREPOSITION`), sea cual sea su relación, `obl:agent` u `obl`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

Las formas verbales de `p_passive` son las palabras etiquetadas `VERB`.

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import is_agentless, is_passive
    from ests.utils import get_tree

    doc = parse_document(
        "La casa fue construida por los obreros y el proyecto es financiado por el Estado. "
        "Se construyó la casa."
    )
    words = get_tree(doc).words
    [(word.form, is_agentless(word)) for word in words if is_passive(word)]
    ```

=== "Resultado"

    ```
    [('construida', False), ('financiado', False), ('construyó', True)]
    ```

</div>

<div class="metric-card" markdown>

### Oraciones con se { #se }

`se_passives_per_sent` · `impersonal_se_per_sent`
{ .metric-meta }

`se_passives_per_sent` cuenta el `se` de la pasiva (`expl:pass`, `SE_PASSIVE_DEP`: `se construyó la casa`) por oración, `impersonal_se_per_sent` el `se` de una oración impersonal (`expl:impers`, `SE_IMPERSONAL_DEP`: `se vive bien`, `aquí se trabaja mucho`), tal como los etiqueta el analizador. Un verbo con el `se` de la pasiva es también una forma pasiva de `p_passive`.

!!! warning "Aviso"
    esSyntax apenas reconoce el `se` impersonal de un verbo intransitivo (`aquí se trabaja mucho`, `se vive bien`), que lee como pasivo o pronominal: en el treebank AnCora, del que aprende, el `se` pasivo es seis veces más frecuente que el impersonal. El `se` pasivo y el pronominal se confunden a veces (`el aumento se analizó`, `se secó el río`). Lea `se_passives_per_sent` e `impersonal_se_per_sent` juntas y no por separado.

=== "Código"

    ``` python
    ss = SyntaxStats("Se construyó la casa en un año. Aquí se trabaja mucho.")
    ss.se_passives_per_sent, ss.impersonal_se_per_sent
    ```

=== "Resultado"

    ```
    (0.5, 0.0)
    ```

</div>

<div class="metric-card" markdown>

### Infinitivos, negaciones y predicados escindidos { #constructions }

`infinitives_per_sent` · `negations_per_sent` · `split_predicates_per_sent`
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-constructions 4d8a10f -->
Los infinitivos (`is_infinitive` de `anyts.utils`), las palabras de negación del gancho `is_negation` y los predicados escindidos del gancho `find_split_predicates`, por oración.

``` {.python .signature}
is_negation(word)
```

Comprueba si una palabra es una palabra de negación: una palabra con `Polarity=Neg`, que esMorph da solo a `no`, o una de `NEGATION_WORDS` en mayúsculas o minúsculas - `no`, `nunca`, `jamás`, `nada`, `nadie`, `ninguno` con sus formas, `tampoco`; una conjunción (`ni` de `ni... ni`) no lo es. Cuenta cada una de esas palabras, así que la concordancia negativa del español, donde una negación se escribe dos veces (`no vino nadie`), da dos.

``` {.python .signature}
find_split_predicates(words)
```

``` {.python .signature}
is_light_verb(word)
```

``` {.python .signature}
is_split_predicate_noun(word, *, verb=None)
```

Los predicados escindidos, pares de un verbo y un sustantivo en el orden de las palabras, sustituyen un verbo por un verbo soporte y un sustantivo: `hacer una revisión` en lugar de `revisar`. Un verbo soporte (`is_light_verb`) es un `VERB` con un lema de `LIGHT_VERBS` - `hacer`, `dar`, `tomar`, `tener`, `poner`, `llevar`, `prestar`, `efectuar`, `realizar`, `proceder`, `proporcionar`, `ejercer`. Su parte nominal (`is_split_predicate_noun`) es un `NOUN` cuyo lema deriva de un verbo, según la regla de los [sustantivos deverbales](style_stats.md#verbal_nouns) (`revisión`, `decisión`, `uso`), o uno de los sustantivos de `SPLIT_PREDICATE_NOUNS` - `cabo`, `cargo`, `caso`, `comienzo`, `cuenta`, `efecto`, `fin`, `gala`, `hincapié`, `lugar`, `manifiesto`, `marcha`, `parte` - con un verbo `verb` de su expresión fija (`llevar a cabo`, `tomar parte`, `poner de manifiesto`, `tener lugar`), de modo que `poner en primer lugar la seguridad` no lo es. Un verbo toma como mucho una parte nominal, preferida por relación en el orden `compound`, `obj`, `nsubj` (solo con el `se` de la pasiva: `se tomó la decisión`), `iobj`, `nmod`, `obl`. Un complemento con preposición es la parte nominal solo en una expresión fija (`poner de manifiesto`) o con un verbo de `PREPOSITIONAL_LIGHT_VERBS`, `proceder` (`se procedió a la votación`); el agente de una pasiva nunca lo es. Los pares hallados están en el atributo `split_predicates`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |
| `words` | `list[TreeWord]` | - | Palabras del árbol (`find_split_predicates`) |
| `verb` | `TreeWord` | `None` | Verbo soporte (`is_split_predicate_noun`); sin él no se comprueba la expresión fija |

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import find_split_predicates, is_negation
    from ests.utils import get_tree

    doc = parse_document(
        "Se procedió a la votación y el comité tomó parte en la revisión. "
        "No vino nadie, ni Juan ni María."
    )
    words = get_tree(doc).words
    [(verb.form, noun.form) for verb, noun in find_split_predicates(words)]
    [word.form for word in words if is_negation(word)]
    ```

=== "Resultado"

    ```
    [('procedió', 'votación'), ('tomó', 'parte')]
    ['No', 'nadie']
    ```

</div>

<div class="metric-card" markdown>

### Orden de los sujetos y los objetos { #word_order }

`p_preverbal_subjects` · `p_preverbal_objects` · [Profiling-UD](https://aclanthology.org/2020.lrec-1.883/)
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-word_order efbba5d -->
El orden de los sujetos y de los objetos directos a la manera de Profiling-UD: las proporciones de los que preceden a su núcleo, el predicado. Solo cuentan los nominales (`NOUN`, `PROPN`): el lugar de un pronombre, como un objeto clítico, lo fija la gramática. Un sujeto es una palabra de `nsubj` (`anyts.constants.NOMINAL_SUBJECT_DEPS`), un objeto una de `obj` (`anyts.constants.OBJECT_DEPS`), con las relaciones de ClearNLP y los subtipos.

$$
\frac{\textrm{Sujetos nominales antes de su núcleo}}{\textrm{Sujetos nominales}}, \quad
\frac{\textrm{Objetos nominales antes de su núcleo}}{\textrm{Objetos nominales}}
$$

El español pone el sujeto tras el verbo más a menudo que el inglés (`llegó el tren`, `me gusta el café`). Un objeto antepuesto se retoma con un clítico (`el libro lo compré ayer`), y esSyntax etiqueta el sustantivo como `dislocated`, así que la proporción de los objetos nominales antes de su núcleo queda cerca de 0.

</div>

<div class="metric-card" markdown>

### Semejanza de las oraciones contiguas { #similarity }

`pos_edit_distance` · `syntax_similarity` · [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664)
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-similarity 401aba3 -->
Lo parecidas que son las estructuras de dos oraciones contiguas, promediado sobre los $S - 1$ pares. `pos_edit_distance` es la distancia de edición de las categorías gramaticales $P_s$ de las palabras de las oraciones (SYNMEDpos de Coh-Metrix) entre la longitud $n$ de la oración más larga del par, `calc_edit_distance`. `syntax_similarity` es la semejanza de los multiconjuntos de las ternas de dependencias $T$ de las dos oraciones (`dependency_triples`, `calc_multiset_similarity`), a la manera de SYNSTRUT de Coh-Metrix, que compara los nodos de los árboles de constituyentes. La distancia de edición solo lee el orden de las categorías gramaticales: una oración con el objeto delante y otra con el sujeto delante se parecen cuando ese orden es el mismo (una distancia de 0). Las ternas no leen ningún orden de las palabras: cualquier orden de las palabras de un mismo árbol da una semejanza de 1. El orden del sujeto y del objeto lo leen [`p_preverbal_subjects` y `p_preverbal_objects`](#word_order). La semejanza de las ternas crece con la longitud de las oraciones.

$$
\frac{1}{S - 1} \sum_{s=1}^{S-1} \frac{\textrm{lev}(P_s, P_{s+1})}{\max(n_s, n_{s+1})}, \quad
\frac{1}{S - 1} \sum_{s=1}^{S-1} \frac{|T_s \cap T_{s+1}|}{|T_s \cup T_{s+1}|}
$$

</div>

<div class="metric-card" markdown>

### Razón entre los sustantivos y los verbos { #noun_verb_ratio }

`noun_verb_ratio`
{ .metric-meta }

<!-- core: stats/syntax_stats.md:SyntaxStats-noun_verb_ratio e8f2957 -->
El número de los sustantivos `n_nouns` entre el número de las formas verbales `n_verbs`.

$$
\frac{\textrm{Número de sustantivos}}{\textrm{Número de formas verbales}}
$$

</div>

## Métodos

Los métodos `get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts), `print_stats` y `describe` son los de la [interfaz de estadísticas](https://sergeyshk.github.io/anyTS/stats/stats/) del núcleo anyTS; las estadísticas sintácticas no tienen escalas, así que `describe` da `None` para las estadísticas de `get_stats`.

=== "Código"

    ``` python
    ss = SyntaxStats(text)
    ss.get_stats()
    ss.describe("tree_depth"), ss.describe("de_chains_per_sent")
    ```

=== "Resultado"

    ```
    {'mean_dependency_distance': 2.3214285714285716,
     'std_dependency_distance': 2.2047606191500932,
     'max_dependency_distance': 9.5,
     'p_adjacent_dependencies': 0.4642857142857143,
     'tree_depth': 4.0,
     'leaves_per_sent': 8.5,
     'subtrees_per_sent': 6.5,
     'nodes_per_leaf': 1.7569444444444444,
     'words_before_root': 5.0,
     'verb_valency': 4.0,
     'coordination_chains_per_sent': 0.0,
     'mean_coordination_chain_len': nan,
     'clauses_per_sent': 1.5,
     'mean_clause_len': 10.0,
     'subordinate_clauses_per_sent': 0.5,
     'p_complex_sents': 0.5,
     'infinitive_clauses_per_sent': 0.0,
     't_units_per_sent': 1.0,
     'mean_t_unit_len': 15.0,
     'clauses_per_t_unit': 1.5,
     'p_complex_t_units': 0.5,
     'verb_phrases_per_t_unit': 1.5,
     'coordinate_phrases_per_clause': 0.0,
     'complex_nominals_per_clause': 1.3333333333333333,
     'modifiers_per_noun': 1.25,
     'prep_chains_per_sent': 0.5,
     'max_prep_chain_len': 2,
     'de_chains_per_sent': 0.5,
     'max_de_chain_len': 2,
     'participle_clauses_per_sent': 0.5,
     'mean_participle_clause_len': 3.0,
     'gerund_clauses_per_sent': 0.0,
     'mean_gerund_clause_len': nan,
     'p_passive': 0.6666666666666666,
     'p_agentless_passive': 0.5,
     'se_passives_per_sent': 0.5,
     'impersonal_se_per_sent': 0.0,
     'infinitives_per_sent': 0.0,
     'negations_per_sent': 0.5,
     'split_predicates_per_sent': 1.0,
     'p_preverbal_subjects': 0.5,
     'p_preverbal_objects': 0.0,
     'pos_edit_distance': 0.5294117647058824,
     'syntax_similarity': 0.30434782608695654,
     'noun_verb_ratio': 2.6666666666666665}
    (None, None)
    ```

Las funciones trabajan con las palabras del árbol de un documento (`TreeWord` del núcleo [anyTS](https://sergeyshk.github.io/anyTS/document/)): las funciones `calc_*` y `find_*` y `dependency_triples` reciben una lista de ellas, las funciones `is_*`, `has_*` y `count_*` una sola palabra, y `calc_edit_distance` y `calc_multiset_similarity` listas de los elementos de las oraciones; las palabras de una lista son las que tienen una letra o una cifra (`get_words`). Las funciones del árbol de dependencias vienen del núcleo, las de las construcciones del español son propias de esTS. Un valor que no es un `TreeWord`, como una palabra de un `Document`, o una secuencia con uno lanza `SourceTypeError` en todas ellas salvo `calc_edit_distance` y `calc_multiset_similarity`, que reciben elementos cualesquiera, y también en las funciones de una palabra de la morfología (`is_auxiliary`, `has_enclitics`, `has_proclitics`, `is_diminutive`), de la complejidad léxica (`is_abbreviation`), de la cohesión (`is_connector_blocked`, `token_info`) y del resaltado (`is_anaphoric_mismo`). Las palabras del árbol de un texto son `get_tree(parse_document(text)).words`, con `get_tree` de `ests.utils` y [`parse_document`](#parse_document) de `ests`.

## Análisis del documento { #parse_document }

``` {.python .signature}
parse_document(source)
```

El análisis que leen `SyntaxStats`, la cohesión de una cadena y las capas sintácticas del [resaltado](../visualizers/highlight.md): el documento de anySeg con las categorías gramaticales, los rasgos y los lemas de [esMorph](https://github.com/SergeyShk/esMorph) en el contexto de la oración y el árbol de dependencias de [esSyntax](https://github.com/SergeyShk/esSyntax). Un token que esMorph lee como varias palabras las recibe (`dámelo` - `da`, `me`, `lo`), igual que `del`. Un `Document` con análisis de dependencias se devuelve tal cual, y uno sin él se analiza como una copia con los mismos tokens y oraciones; la copia del último `Document` así se guarda, de modo que las clases y el resaltado de un mismo documento lo analizan una sola vez. Un análisis propio es un `Document` de anySeg leído de CoNLL-U (`anyseg.read_conllu`) con la anotación de Universal Dependencies. Una fuente que no es ni una cadena ni un `Document` lanza `SourceTypeError`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `source` | `str` / `Document` | - | Fuente de datos |

=== "Código"

    ``` python
    from ests import parse_document

    document = parse_document("Salió del cine.")
    [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
    ```

=== "Resultado"

    ```
    [('Salió', 'salir', 'VERB', 0, 'root'),
     ('de', 'de', 'ADP', 4, 'case'),
     ('el', 'el', 'DET', 4, 'det'),
     ('cine', 'cine', 'NOUN', 1, 'obl'),
     ('.', '.', 'PUNCT', 1, 'punct')]
    ```

## Palabras de una secuencia { #get_words }

<!-- core: stats/syntax_stats.md:get_words 1b25a49 -->
``` {.python .signature}
get_words(words, *, messages=None)
```

Las palabras de una secuencia de palabras del árbol en su orden: las que tienen una letra o una cifra, así que los signos de puntuación y los símbolos se descartan.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `words` | `list[TreeWord]` | - | Palabras del árbol, como las de una oración |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

## Relación base { #base_dep }

<!-- core: stats/syntax_stats.md:base_dep 9a89a2d -->
``` {.python .signature}
base_dep(word, *, messages=None)
```

La relación de una palabra sin su subtipo, que Universal Dependencies separa con dos puntos: `nsubj:pass` da `nsubj`, `expl:pass` da `expl`; una palabra sin relación da una cadena vacía.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

## Palabras dependientes { #get_children }

<!-- core: stats/syntax_stats.md:get_children 33644c9 -->
``` {.python .signature}
get_children(word, *, messages=None)
```

Las palabras dependientes de una palabra, sin los signos de puntuación ni los símbolos.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

<!-- core: stats/syntax_stats.md:subtree_len 0c1731c -->
``` {.python .signature}
subtree_len(word, *, messages=None)
```

El número de palabras del subárbol de una palabra: la propia palabra y todas sus dependientes directas e indirectas, sin la puntuación; los argumentos son los de `get_children`.

<!-- core: stats/syntax_stats.md:phrase_len 724384f -->
``` {.python .signature}
phrase_len(word, *, messages=None)
```

El número de palabras del sintagma de una palabra (`get_phrase`), sin la puntuación; los argumentos son los de `get_children`.

<!-- core: stats/syntax_stats.md:get_phrase 88cd1f5 -->
``` {.python .signature}
get_phrase(word, *, messages=None)
```

Las palabras del sintagma de una palabra en el orden del texto: su subárbol (`get_subtree`) sin sus elementos coordinados ni sus conjunciones coordinantes (`conj`, `cc`, `anyts.constants.PHRASE_SKIPPED_DEPS`) con sus subárboles, así que cada uno de los sintagmas coordinados (*alzando la espada y empezando a blandirla*) queda aparte; los argumentos son los de `get_children`.

## Formas verbales { #verb-forms }

``` {.python .signature}
predicate_form(word)
```

La forma verbal de un predicado por las formas (`VerbForm`) de sus auxiliares y cópulas (`aux`, `cop`): un auxiliar en forma personal hace el predicado personal (`había llegado`, `estaba cantando`); si no, decide el primer auxiliar (`de haber matado` es un infinitivo, `siendo elegido` un gerundio), y sin auxiliares la propia palabra. Un auxiliar en participio cuenta como forma personal: `sido` y `estado` siguen a una forma de `haber`, que un analizador puede colgar de otra palabra (`hubieras sido albañil`); un auxiliar sin forma según `verb_form` se omite. Es el `predicate_form` del núcleo anyTS con el gancho `verb_form`. La forma es `'Fin'`, `'Inf'`, `'Ger'` o `'Part'`, una cadena vacía para una palabra sin forma verbal.

``` {.python .signature}
verb_form(word)
```

La forma verbal de una palabra por la que el núcleo anyTS lee predicados, cláusulas y cláusulas de participio: el rasgo `VerbForm`. Un auxiliar o una cópula que el etiquetador deja sin él, como un infinitivo leído como sustantivo (`el ser saludado`), se lee por su terminación cuando es un verbo de `AUXILIARY_VERBS` - un infinitivo en `-r` y un gerundio en `-ndo`, con enclíticos detrás (`ENCLITICS`), una forma personal en otro caso - y queda sin forma cuando no lo es (la grafía antigua `á`). Es el gancho `verb_form` de `SyntaxStats`.

``` {.python .signature}
is_participle(word)
```

``` {.python .signature}
is_gerund(word)
```

``` {.python .signature}
has_auxiliary(word)
```

`is_participle` comprueba si una palabra es un participio (`VerbForm=Part`) sea cual sea su categoría, porque esMorph etiqueta como adjetivo un participio que modifica a un sustantivo (`la casa pintada`); `is_gerund`, si es un gerundio (`VerbForm=Ger`); `has_auxiliary`, si lleva un auxiliar o una cópula (`aux`, `cop`).

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

=== "Código"

    ``` python
    from ests import parse_document
    from ests.syntax_stats import is_participle, predicate_form
    from ests.utils import get_tree

    doc = parse_document(
        "Dijo que había llegado tarde. Lo acusan de haber matado al rey siendo elegido presidente."
    )
    words = get_tree(doc).words
    [(word.form, predicate_form(word)) for word in words if is_participle(word)]
    ```

=== "Resultado"

    ```
    [('llegado', 'Fin'), ('matado', 'Inf'), ('elegido', 'Ger')]
    ```

## Predicado de una cláusula { #is_predicate }

``` {.python .signature}
is_predicate(word)
```

Comprueba si una palabra puede ser el predicado de su cláusula: un verbo (`VERB`, un `AUX` con forma verbal según `verb_form`), una palabra con sujeto propio (`nsubj`, `csubj` y sus subtipos) o con cópula (`cop`), de modo que el predicado nominal de una cláusula sin sujeto (`es alto`) pasa y un adverbio parentético (`por ejemplo`) no. Es el [`is_predicate`](https://sergeyshk.github.io/anyTS/stats/syntax_stats/#is_predicate) del núcleo anyTS con el gancho `verb_form`.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |

## Cadenas de modificadores { #calc_modifier_chains }

<!-- core: stats/syntax_stats.md:calc_modifier_chains ed88753 -->
``` {.python .signature}
calc_modifier_chains(words, is_modifier, *, messages=None)
```

Las longitudes de las cadenas de modificadores encajados, en el orden de las palabras. Una cadena son dos o más modificadores, cada uno colgado del anterior, como los complementos de `the increase of the efficiency of the use of resources` (longitud 3); la comprobación `is_modifier` de una lengua dice qué es un modificador (un complemento con preposición, un sustantivo en genitivo). Una cadena empieza en un modificador cuyo núcleo no lo es, y su longitud es el número de modificadores de su rama más larga. Los enlaces son los de `get_children`: la puntuación no es un enlace.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `words` | `list[TreeWord]` | - | Palabras del árbol, como las de una oración |
| `is_modifier` | `Callable[[TreeWord], bool]` | - | Si una palabra es un modificador de la cadena |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

Una comprobación que no es invocable lanza `SourceTypeError`.

## Complementos con preposición { #is_prep_complement }

<!-- core: stats/syntax_stats.md:is_prep_complement fd8405c -->
``` {.python .signature}
is_prep_complement(word, *, messages=None)
```

Comprueba si una palabra es un complemento con preposición: una palabra con la relación `nmod` u `obl` o un subtipo de ellas (`anyts.constants.PREP_COMPLEMENT_DEPS`), o un predicado con cópula o con sujeto propio fuera de una oración de relativo (`acl`), como un predicado nominal de una lengua que omite la cópula en presente, que tiene una dependiente de la relación `case` que es una adposición (`ADP`) o empieza una de varias palabras (`fixed`: *in front of*). Un sustantivo en un caso sin preposición y un marcador posesivo no lo son.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `word` | `TreeWord` | - | Palabra del árbol |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

## Ternas de dependencias { #dependency_triples }

<!-- core: stats/syntax_stats.md:dependency_triples 2ba493a -->
``` {.python .signature}
dependency_triples(words, *, messages=None)
```

Las ternas de dependencias de las palabras de una oración (`get_words`), en su orden: la categoría gramatical del núcleo de una palabra - la palabra más cercana por encima de ella a través de la puntuación -, su relación sin subtipo (`base_dep`) y su propia categoría gramatical, como `("NOUN", "amod", "ADJ")` para *a red house*. El núcleo de la oración, y una palabra sin ninguna palabra por encima, dan un núcleo vacío y la relación `root`, sea cual sea su etiqueta.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `words` | `list[TreeWord]` | - | Palabras del árbol de una oración |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

Unas palabras que no son una lista de objetos `TreeWord` lanzan `SourceTypeError`.

## Distancia de edición y semejanza de multiconjuntos { #calc_edit_distance }

<!-- core: stats/syntax_stats.md:calc_edit_distance f739872 -->
``` {.python .signature}
calc_edit_distance(sents, *, messages=None)
```

La distancia de edición media de los elementos de oraciones contiguas: la distancia de Levenshtein de cada dos - el menor número de inserciones, supresiones y sustituciones que convierten una en la otra - entre el número de los elementos de la más larga, 0 para secuencias iguales y 1 para las que no tienen ningún elemento en común; `nan` con menos de dos oraciones.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `sents` | `list[list]` | - | Elementos de cada oración, como sus categorías gramaticales |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

Unas oraciones que no son una lista de listas, o unos elementos que no se pueden hashear, lanzan `SourceTypeError`.

<!-- core: stats/syntax_stats.md:calc_multiset_similarity c9fe64e -->
``` {.python .signature}
calc_multiset_similarity(sents, *, messages=None)
```

La semejanza media de los multiconjuntos de los elementos de oraciones contiguas: la semejanza de Jaccard ponderada de cada dos - los elementos que comparten, cada uno tantas veces como lo tiene la oración que menos lo tiene, entre los elementos de ambas, cada uno tantas veces como lo tiene la oración que más lo tiene -, 1 para multiconjuntos iguales y para dos vacíos, 0 para disjuntos; `nan` con menos de dos oraciones. Un mapeo se lee por sus claves, como un conjunto.

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `sents` | `list[list]` | - | Elementos de cada oración, como sus ternas de dependencias |
| `messages` | `dict[str, str]` | `None` | Mensajes de los errores por clave, en lugar de los de la biblioteca |

Unas oraciones que no son una lista de colecciones, o unos elementos que no se pueden hashear, lanzan `SourceTypeError`.
