import pickle
import unicodedata
from math import isnan

import pytest
from anyseg import Document
from anyts.document import get_tree
from anyts.syntax_stats import (
    base_dep,
    calc_coordination_chains,
    calc_dependency_distances,
    calc_tree_depth,
    calc_valency,
    count_children,
    get_words,
    is_root,
    subtree_len,
)
from anyts.utils import has_feature, is_finite_verb, is_infinitive

from ests import BasicStats, SyntaxStats
from ests.constants import SYNTAX_STATS_DESC
from ests.exceptions import SourceError, SourceTypeError
from ests.syntax_stats import (
    calc_de_chains,
    count_noun_modifiers,
    find_split_predicates,
    has_auxiliary,
    is_agent,
    is_agentless,
    is_clause_head,
    is_de_modifier,
    is_gerund,
    is_gerund_clause,
    is_infinitive_clause,
    is_infinitive_clause_head,
    is_light_verb,
    is_negation,
    is_participle,
    is_participle_clause,
    is_passive,
    is_predicate,
    is_prep_complement,
    is_split_predicate_noun,
    is_subordinate_clause_head,
    is_subordinating_mark,
    predicate_form,
)
from ests.utils import get_document, parse_document

TEXT = (
    "La casa, construida por los obreros en 1900, fue vendida. "
    "Dijo que no vendría y se fue dando un portazo."
)


@pytest.fixture(scope="module")
def ss():
    return SyntaxStats(TEXT)


def tree(source):
    """The words of the tree of a source, punctuation included"""
    return get_tree(get_document(source)).words


def words(text):
    return get_words(tree(parse_document(text)))


def parsed(words, heads, deps, pos=None, lemmas=None, morphs=None, text=None):
    """A Document of one sentence of the words, the words joined by spaces without text, with a
    parse given by the index of the head of every word, a root its own head"""
    text = " ".join(words) if text is None else text
    starts, position = [], 0
    for word in words:
        position = text.index(word, position)
        starts.append(position)
        position += len(word)
    document = Document.from_tokens(
        text, starts, [start + len(word) for start, word in zip(starts, words, strict=True)]
    )
    none = [None] * len(words)
    document.set_columns(
        head=[0 if head == index else head + 1 for index, head in enumerate(heads)],
        deprel=["root" if dep == "ROOT" else dep for dep in deps],
        upos=pos or none,
        lemma=lemmas or none,
        feats=[morph or None for morph in morphs] if morphs else none,
    )
    return document


def test_counts(ss):
    assert (ss.n_sents, ss.n_words) == (2, 20)
    assert ss.n_leaves + ss.n_subtrees == ss.n_words
    assert sum(ss.c_deps.values()) == ss.n_words
    assert sum(ss.c_children.values()) == ss.n_words


def test_get_stats(ss):
    assert tuple(ss.get_stats()) == tuple(SYNTAX_STATS_DESC)


def test_get_stats_values(ss):
    stats = ss.get_stats()
    assert stats["mean_dependency_distance"] == pytest.approx(39 / 18)
    assert stats["tree_depth"] == 4.5
    assert stats["clauses_per_sent"] == 2
    assert stats["p_complex_sents"] == 0.5
    assert stats["noun_verb_ratio"] == 0.6


def test_print_stats(ss, capsys):
    ss.print_stats()
    out = capsys.readouterr().out.splitlines()
    assert [cell.strip() for cell in out[0].split("|")] == ["Statistic", "Value"]
    assert set(out[1]) == {"-"}
    assert len(out) == len(SYNTAX_STATS_DESC) + 2
    assert [cell.strip() for cell in out[2].split("|")] == ["Mean dependency distance", "2.17"]


def test_document_source(ss):
    assert SyntaxStats(parse_document(TEXT)).get_stats() == ss.get_stats()
    assert SyntaxStats(get_document(TEXT)).get_stats() == ss.get_stats()


@pytest.mark.parametrize("source", [1, ["La", "casa"], None])
def test_source_type_error(source):
    with pytest.raises(SourceTypeError):
        SyntaxStats(source)


def test_parses_after_and_pickles():
    ss = SyntaxStats("La casa fue vendida.")
    assert ss.parse("Otra frase.").text == "Otra frase."
    restored = pickle.loads(pickle.dumps(ss))
    assert repr(restored.get_stats()) == repr(ss.get_stats())
    assert [token.form for token in restored.sents[0]] == ["La", "casa", "fue", "vendida"]


def test_source_without_the_parts_of_speech():
    """A Document with a parse is read as it is"""
    document = parsed(["La", "casa"], [1, 1], ["det", "ROOT"])
    with pytest.raises(SourceError, match="no parts of speech"):
        SyntaxStats(document)


@pytest.mark.parametrize("source", ["", "   ", "¡¿...!"])
def test_source_without_words(source):
    with pytest.raises(SourceError, match="no words"):
        SyntaxStats(source)


def test_symbols_are_not_words():
    doc = parse_document("El 5 % de la gente paga 10 € o 3 $ + 2. Es así.")
    assert SyntaxStats(doc).n_words == BasicStats(doc).n_words
    assert "%" not in [token.form for token in get_words(tree(doc))]


def test_is_root():
    assert [
        token.form for token in tree(parse_document("La casa es blanca")) if is_root(token)
    ] == ["blanca"]


def test_base_dep():
    assert next(base_dep(token) for token in words("Se construyó la casa")) == "expl"


def test_count_children_and_subtree():
    tokens = words("La casa blanca es bonita")
    casa = tokens[1]
    assert count_children(casa) == 2
    assert subtree_len(casa) == 3


def test_dependency_distances():
    assert calc_dependency_distances(words("La casa es blanca")) == [1, 2, 1]


def test_dependency_distances_empty():
    assert calc_dependency_distances(words("Hola")) == []


def test_tree_depth():
    assert calc_tree_depth(words("La casa blanca es muy bonita")) == 2
    assert calc_tree_depth(words("Hola")) == 0


def test_has_feature():
    token = words("Los niños juegan")[2]
    assert has_feature(token, "VerbForm", "Fin")
    assert not has_feature(token, "VerbForm", "Inf")


@pytest.mark.parametrize(
    ("text", "check", "expected"),
    [
        ("Los niños juegan", is_finite_verb, "juegan"),
        ("Quiero leer el libro", is_infinitive, "leer"),
        ("Está cantando una canción", is_gerund, "cantando"),
        ("Ha leído el libro", is_participle, "leído"),
        ("Nunca lo vi", is_negation, "Nunca"),
        ("Ningún libro es perfecto", is_negation, "Ningún"),
    ],
)
def test_word_checks(text, check, expected):
    assert [token.form for token in words(text) if check(token)] == [expected]


def test_negative_concord():
    assert [token.form for token in words("No vino nadie") if is_negation(token)] == [
        "No",
        "nadie",
    ]


def test_text_in_nfd():
    """A text in NFD reads the old spelling á and the negations as in NFC (fold_form)"""
    text = "Volvió á salir. Jamás llegó ningún análisis."
    nfd = unicodedata.normalize("NFD", text)
    stats = SyntaxStats(nfd).get_stats()
    assert stats == pytest.approx(SyntaxStats(text).get_stats(), nan_ok=True)
    negations = [token.form for token in words(nfd) if is_negation(token)]
    assert negations == [unicodedata.normalize("NFD", word) for word in ("Jamás", "ningún")]


def test_negation_conjunction():
    assert [token.form for token in words("Ni tú ni yo") if is_negation(token)] == []


def test_valency():
    tokens = words("El director hizo una revisión y firmó")
    assert calc_valency(tokens[2]) == 2


def test_coordination_chains():
    assert calc_coordination_chains(words("Compré libros, cuadernos y lápices")) == [3]


def test_coordination_chains_none():
    assert calc_coordination_chains(words("Compré un libro")) == []


def test_clause_heads():
    tokens = words("Dijo que vendría y se fue")
    assert [token.form for token in tokens if is_clause_head(token)] == ["Dijo", "vendría", "fue"]


def test_subordinate_clause_heads():
    tokens = words("Dijo que vendría cuando terminara")
    assert [token.form for token in tokens if is_subordinate_clause_head(token)] == [
        "vendría",
        "terminara",
    ]


def test_is_predicate():
    tokens = words("Ella es alta")
    assert is_predicate(tokens[2])
    assert not is_predicate(tokens[0])


def test_noun_modifiers():
    tokens = words("La casa blanca del pueblo es bonita")
    assert count_noun_modifiers(tokens[1]) == 3


def test_de_modifier():
    tokens = words("El uso del agua y la vuelta al campo")
    assert [token.form for token in tokens if is_de_modifier(token)] == ["agua"]


def test_de_chains():
    tokens = words("El aumento de la eficiencia del uso de los recursos es notable")
    assert calc_de_chains(tokens) == [3]


def test_de_chains_single():
    assert calc_de_chains(words("El uso del agua es libre")) == []


def test_de_chains_skip_punctuation():
    # A model may tag an opening quote as a complement with de
    doc = parsed(
        words=["uso", "del", "agua", "de", "«", "Bruges"],
        heads=[0, 2, 0, 4, 2, 4],
        deps=["ROOT", "case", "nmod", "case", "nmod", "flat"],
        pos=["NOUN", "ADP", "NOUN", "ADP", "PUNCT", "PROPN"],
    )
    assert calc_de_chains(tree(doc)) == []


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("La casa fue construida por los obreros", ["construida"]),
        ("La casa fue vendida", ["vendida"]),
        ("El libro ha sido leído por todos", ["leído"]),
        ("El autor ha escrito el libro", []),
        ("Se construyó la casa", ["construyó"]),
        ("El proyecto es financiado por la Unión Europea", ["financiado"]),
        ("La casa está construida", []),
        ("Los niños juegan", []),
    ],
)
def test_passive(text, expected):
    assert [token.form for token in words(text) if is_passive(token)] == expected


@pytest.mark.parametrize(
    ("forms", "deps", "lemmas", "expected"),
    [
        (["es", "financiado"], ["cop", "ROOT"], ["ser", "financiar"], True),
        (
            ["soy", "tan", "aficionado"],
            ["cop", "advmod", "ROOT"],
            ["ser", "tan", "aficionar"],
            False,
        ),
        (["es", "haber", "metido"], ["cop", "aux", "ROOT"], ["ser", "haber", "meter"], False),
        (
            ["fue", "muy", "criticada"],
            ["aux:pass", "advmod", "ROOT"],
            ["ser", "muy", "criticar"],
            True,
        ),
    ],
)
def test_passive_with_a_copula(forms, deps, lemmas, expected):
    """A participle under a copula with a degree adverb or with haber is no passive"""
    last = len(forms) - 1
    pos = ["AUX" if dep in ("cop", "aux", "aux:pass") else "ADV" for dep in deps[:-1]] + ["VERB"]
    document = parsed(
        forms, [last] * len(forms), deps, pos, lemmas, [""] * last + ["VerbForm=Part"]
    )
    assert is_passive(tree(document)[last]) is expected


def test_passive_with_a_copula_and_más_que():
    """más after the participle is no degree adverb of it (no eran conocidos más que por...)"""
    document = parsed(
        ["eran", "conocidos", "más"],
        [1, 1, 1],
        ["cop", "ROOT", "advmod"],
        ["AUX", "VERB", "ADV"],
        ["ser", "conocer", "más"],
        ["", "VerbForm=Part", ""],
    )
    assert is_passive(tree(document)[1])


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("La casa fue construida por los obreros", False),
        ("La casa fue vendida", True),
        ("El libro ha sido leído por todos", False),
    ],
)
def test_agentless(text, expected):
    passive = next(token for token in words(text) if is_passive(token))
    assert is_agentless(passive) is expected


def test_agentless_of_an_active_form():
    assert not is_agentless(words("Los niños juegan")[2])


def test_agent():
    tokens = words("La casa fue construida por los obreros")
    assert [token.form for token in tokens if is_agent(token)] == ["obreros"]


def test_has_auxiliary():
    tokens = words("La casa fue construida")
    assert has_auxiliary(tokens[-1])
    assert not has_auxiliary(tokens[1])


@pytest.mark.parametrize(
    ("text", "index", "form"),
    [
        ("La casa fue construida", -1, "Fin"),
        ("Dijo que había llegado", -1, "Fin"),
        ("Negó la acusación de haber matado", -1, "Inf"),
        ("Habiendo llegado tarde", 1, "Ger"),
        ("Llegando tarde", 0, "Ger"),
        ("Quiere salir", 1, "Inf"),
        ("La casa construida", -1, "Part"),
        ("La casa fue construida", 1, ""),
    ],
)
def test_predicate_form(text, index, form):
    assert predicate_form(words(text)[index]) == form


def test_participle_clause():
    tokens = words("La casa, construida por los obreros, se vendió")
    assert [token.form for token in tokens if is_participle_clause(token)] == ["construida"]


def test_participle_used_as_a_noun_is_not_a_clause():
    # acompañaban a los heridos - the participle has only a preposition and a determiner
    doc = parsed(
        ["Acompañaban", "a", "los", "heridos", "."],
        [0, 3, 3, 0, 0],
        ["ROOT", "case", "det", "obj", "punct"],
        ["VERB", "ADP", "DET", "VERB", "PUNCT"],
        ["acompañar", "a", "el", "herir", "."],
        [None, None, None, "VerbForm=Part", None],
    )
    assert [token.form for token in tree(doc) if is_participle_clause(token)] == []
    assert SyntaxStats(doc).n_participle_clauses == 0


def test_coordinated_gerund_clauses_count_alone():
    doc = parsed(
        ["Caminaban", "apoyándose", "en", "muletas", "y", "agarrándose", "con", "la", "mano", "."],
        [0, 0, 3, 1, 5, 1, 8, 8, 5, 0],
        ["ROOT", "advcl", "case", "obl", "cc", "conj", "case", "det", "obl", "punct"],
        ["VERB", "VERB", "ADP", "NOUN", "CCONJ", "VERB", "ADP", "DET", "NOUN", "PUNCT"],
        ["caminar", "apoyar", "en", "muleta", "y", "agarrar", "con", "el", "mano", "."],
        [None, "VerbForm=Ger", None, None, None, "VerbForm=Ger", None, None, None, None],
    )
    ss = SyntaxStats(doc)
    assert (ss.n_gerund_clauses, ss.mean_gerund_clause_len) == (2, 3.5)


def test_participle_of_a_compound_tense_is_not_a_clause():
    tokens = words("El autor ha escrito el libro")
    assert [token.form for token in tokens if is_participle_clause(token)] == []


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Hablando en voz alta, entró en la sala", ["Hablando"]),
        # A verb of a periphrasis before a comma: ir of se fue
        ("Se fue, dejando la puerta abierta", ["dejando"]),
    ],
)
def test_gerund_clause(text, expected):
    assert [token.form for token in words(text) if is_gerund_clause(token)] == expected


@pytest.mark.parametrize(
    "text",
    [
        "Está cantando una canción",
        "Sigue trabajando en el proyecto",
        "Continúa creciendo la demanda",
        "Lleva años estudiando el problema",
        "Acabó reconociendo el error",
    ],
)
def test_gerund_of_a_periphrasis_is_not_a_clause(text):
    assert [token.form for token in words(text) if is_gerund_clause(token)] == []


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("El director hizo una revisión de las cuentas", ["hizo revisión"]),
        ("Tomó una decisión", ["Tomó decisión"]),
        ("Se llevó a cabo la reforma", ["llevó cabo"]),
        ("El comité puso de manifiesto el problema", ["puso manifiesto"]),
        ("El director firmó el documento", []),
        ("Hizo una casa", []),
        ("Dio comienzo a la sesión", ["Dio comienzo"]),
        ("Se realizó una revisión de las cuentas", ["realizó revisión"]),
        ("Tomó parte en la reunión", ["Tomó parte"]),
        ("Se hizo por decisión del comité", []),
        ("Hizo el trabajo con dedicación", []),
        ("La decisión tomó forma", []),
        ("El tribunal dio traslado a las partes", ["dio traslado"]),
        ("La empresa puso en primer lugar la seguridad", []),
        ("El secretario dio lectura al acuerdo", ["dio lectura"]),
        ("Se procedió a la notificación de la resolución", ["procedió notificación"]),
        ("Llevó el asunto a la comisión", []),
        ("La reunión tuvo lugar en Madrid", ["tuvo lugar"]),
        ("El director llevó el proyecto al comienzo de su carrera", []),
        ("El tren llevó a los viajeros al comienzo de la ruta", []),
    ],
)
def test_split_predicates(text, expected):
    found = find_split_predicates(words(text))
    assert [f"{verb.form} {noun.form}" for verb, noun in found] == expected


def test_split_predicate_prefers_the_fixed_part():
    found = find_split_predicates(words("Dio comienzo a la sesión"))
    assert [noun.form for _, noun in found] == ["comienzo"]


@pytest.mark.parametrize(
    ("text", "clauses", "infinitive_clauses"),
    [
        ("Quiere salir.", 2, 1),
        ("Le hizo reír.", 2, 1),
        ("Puede salir.", 1, 0),
        ("Suele salir.", 1, 0),
        ("Empezó a reír.", 1, 0),
        ("Acaba de salir.", 1, 0),
        ("Volvió á salir.", 1, 0),
        ("Parece dormir.", 1, 0),
        ("Me pareció oír un ruido.", 1, 0),
        ("Me parece bien ir.", 2, 1),
        ("Parece cansado.", 1, 0),
        ("Quiere ser médico.", 2, 1),
        ("Quiere ser elegido.", 2, 1),
        ("Llegó a ser rey.", 1, 0),
        ("Suele ser amable.", 1, 0),
        ("Cree haber ganado.", 2, 1),
        ("Dijo que había llegado.", 2, 0),
        ("Dijo que estaba cantando.", 2, 0),
        ("Ha podido salir.", 1, 0),
        ("Está acostumbrado a vivir solo.", 2, 1),
        ("Tiene que salir.", 1, 0),
        ("Hay que salir.", 1, 0),
    ],
)
def test_clause_head_of_an_infinitive(text, clauses, infinitive_clauses):
    """An infinitive under xcomp is a clause unless it makes one predicate with its verb"""
    doc = parse_document(text)
    assert sum(is_clause_head(token) for token in tree(doc)) == clauses
    assert sum(is_infinitive_clause_head(token) for token in tree(doc)) == infinitive_clauses
    subordinate = sum(is_subordinate_clause_head(token) for token in tree(doc))
    assert subordinate == clauses - 1 - infinitive_clauses
    ss = SyntaxStats(doc)
    assert (ss.n_clauses, ss.n_infinitive_clauses) == (clauses, infinitive_clauses)


@pytest.mark.parametrize(
    ("text", "clauses", "gerund_clauses"),
    [
        ("Tenía el deseo de irse.", 1, []),
        ("Negó la acusación de haber matado a su padre.", 1, []),
        ("Tenía miedo de ser robado.", 1, []),
        ("Tenía el deseo de ser feliz.", 1, []),
        ("Llegando tarde, se fue.", 1, ["Llegando"]),
        ("Habiendo llegado tarde, se fue.", 1, ["llegado"]),
        ("Siendo elegido presidente, viajó a Roma.", 1, ["elegido"]),
        ("Era una mujer que podía ser su hija.", 2, []),
        ("Sé que os habéis posado aquí.", 2, []),
    ],
)
def test_clause_head_by_the_form_of_the_predicate(text, clauses, gerund_clauses):
    """The first auxiliary or copula gives the form of a predicate"""
    doc = parse_document(text)
    assert sum(is_clause_head(token) for token in tree(doc)) == clauses
    assert [token.form for token in tree(doc) if is_gerund_clause(token)] == gerund_clauses


@pytest.mark.parametrize(
    ("words", "deps", "lemmas", "expected"),
    [
        # a word between the verb and the infinitive that links nothing
        (
            ["Suele", "siempre", "salir"],
            ["ROOT", "advmod", "xcomp"],
            ["soler", "siempre", "salir"],
            False,
        ),
        (
            ["Quiere", "siempre", "salir"],
            ["ROOT", "advmod", "xcomp"],
            ["querer", "siempre", "salir"],
            True,
        ),
        # the old spelling á parsed as a dependent of the verb
        (["Volvió", "á", "salir"], ["ROOT", "obj", "xcomp"], ["volver", "á", "salir"], False),
    ],
)
def test_clause_head_of_an_infinitive_by_its_link(words, deps, lemmas, expected):
    doc = parsed(
        words=words,
        heads=[0, 0 if deps[1] == "obj" else 2, 0],
        deps=deps,
        pos=["VERB", "ADV" if deps[1] == "advmod" else "ADP", "VERB"],
        lemmas=lemmas,
        morphs=["", "", "VerbForm=Inf"],
    )
    assert is_clause_head(tree(doc)[2]) is expected


def test_clause_head_of_an_infinitive_under_a_misread_verb():
    """A verb the model reads as a proper noun is looked up by its lemma of lemmatize"""
    doc = parsed(
        words=["Solía", "salir"],
        heads=[0, 0],
        deps=["ROOT", "xcomp"],
        pos=["PROPN", "VERB"],
        lemmas=["Solía", "salir"],
        morphs=["", "VerbForm=Inf"],
    )
    assert not is_clause_head(tree(doc)[1])


@pytest.mark.parametrize(
    ("words", "heads", "deps", "pos", "lemmas", "clause"),
    [
        # the model attaches the infinitive of a periphrasis as csubj
        (
            ["Llega", "a", "convertirse"],
            [0, 2, 0],
            ["ROOT", "mark", "csubj"],
            ["VERB", "ADP", "VERB"],
            ["llegar", "a", "convertir"],
            False,
        ),
        # an infinitive subject of parecer heads a clause of its own
        (
            ["Desnudar", "parecía", "tolerable"],
            [1, 1, 1],
            ["csubj", "ROOT", "xcomp"],
            ["VERB", "VERB", "ADJ"],
            ["desnudar", "parecer", "tolerable"],
            True,
        ),
        # so does an infinitive coordinated with parecer
        (
            ["parecer", "y", "sentir"],
            [0, 2, 0],
            ["ROOT", "cc", "conj"],
            ["VERB", "CCONJ", "VERB"],
            ["parecer", "y", "sentir"],
            True,
        ),
    ],
)
def test_clause_head_of_an_infinitive_subject_or_conjunct(words, heads, deps, pos, lemmas, clause):
    """An infinitive under csubj or conj of a periphrasis is no clause; parecer raises only xcomp"""
    doc = parsed(
        words=words,
        heads=heads,
        deps=deps,
        pos=pos,
        lemmas=lemmas,
        morphs=["VerbForm=Inf" if word.endswith(("r", "rse")) else "" for word in words],
    )
    infinitive = next(token for token in tree(doc) if token.deprel in ("csubj", "conj"))
    assert is_clause_head(infinitive) is clause


def test_clause_head_of_an_infinitive_under_xcomp_of_parecer():
    """parecer raises an infinitive under xcomp, as under csubj after it"""
    doc = parsed(
        words=["Parece", "dormir"],
        heads=[0, 0],
        deps=["ROOT", "xcomp"],
        pos=["VERB", "VERB"],
        lemmas=["parecer", "dormir"],
        morphs=["VerbForm=Fin", "VerbForm=Inf"],
    )
    assert not is_clause_head(tree(doc)[1])


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Quiere salir.", True),
        ("Suele salir.", False),
        ("Parece dormir.", False),
        ("Intentando salir, se cayó.", False),
    ],
)
def test_infinitive_clause(text, expected):
    """An infinitive in a gerund phrase belongs to that phrase"""
    (infinitive,) = [token for token in tree(parse_document(text)) if is_infinitive(token)]
    assert is_infinitive_clause(infinitive) is expected


def test_infinitive_clauses():
    ss = SyntaxStats(parse_document("Quiere salir. Sé que os habéis posado aquí."))
    assert (ss.n_clauses, ss.n_subordinate_clauses, ss.n_infinitive_clauses) == (4, 1, 1)
    assert ss.get_stats()["infinitive_clauses_per_sent"] == 0.5
    assert ss.get_stats()["p_complex_sents"] == 0.5


@pytest.mark.parametrize(
    ("auxiliary", "form"),
    [("habéis", "Fin"), ("haberse", "Inf"), ("habiéndose", "Ger"), ("á", "Part")],
)
def test_predicate_form_of_an_auxiliary_without_a_form(auxiliary, form):
    """A form of a verb of AUXILIARY_VERBS is read by its ending, anything else skipped"""
    doc = parsed(
        words=[auxiliary, "llegado"],
        heads=[1, 1],
        deps=["aux", "ROOT"],
        morphs=["", "VerbForm=Part"],
    )
    assert predicate_form(tree(doc)[1]) == form


def test_verb_form_of_an_infinitive_read_as_a_noun():
    """The tagger can read an infinitive auxiliary as a noun without a verb form (el ser)"""
    doc = parsed(
        words=["el", "ser", "saludado"],
        heads=[1, 2, 2],
        deps=["det", "aux:pass", "ROOT"],
        pos=["DET", "NOUN", "VERB"],
        lemmas=["el", "ser", "saludar"],
        morphs=["", "", "VerbForm=Part"],
    )
    (word,) = [word for word in tree(doc) if word.form == "ser"]
    assert SyntaxStats(doc).verb_form(word) == "Inf"


@pytest.mark.parametrize(
    ("words", "heads", "deps", "morphs", "form", "clause"),
    [
        # a participle auxiliary follows a form of haber attached to another word
        (
            ["Dijo", "hubieras", "sido", "albañil"],
            [0, 0, 3, 0],
            ["ROOT", "dep", "cop", "ccomp"],
            ["VerbForm=Fin", "VerbForm=Fin", "VerbForm=Part", ""],
            "Fin",
            True,
        ),
        # the old spelling á parsed as an auxiliary has no verb form
        (
            ["Voy", "á", "decir"],
            [0, 2, 0],
            ["ROOT", "aux", "xcomp"],
            ["VerbForm=Fin", "", "VerbForm=Inf"],
            "Inf",
            False,
        ),
        # a finite complement the model gives xcomp
        (
            ["Dijo", "viene"],
            [0, 0],
            ["ROOT", "xcomp"],
            ["VerbForm=Fin", "VerbForm=Fin"],
            "Fin",
            True,
        ),
        # a finite predicate the model gives xcomp of a periphrasis verb, by its auxiliary or itself
        (
            ["hay", "que", "puede", "descasar"],
            [0, 3, 3, 0],
            ["ROOT", "mark", "aux", "xcomp"],
            ["VerbForm=Fin", "", "VerbForm=Fin", "VerbForm=Inf"],
            "Fin",
            True,
        ),
        (
            ["había", "que", "trataba"],
            [0, 2, 0],
            ["ROOT", "mark", "xcomp"],
            ["VerbForm=Fin", "", "VerbForm=Fin"],
            "Fin",
            True,
        ),
        # a relative clause with a finite auxiliary under acl
        (
            ["regalos", "que", "van", "a", "dar"],
            [0, 4, 4, 4, 0],
            ["ROOT", "obj", "aux", "mark", "acl"],
            ["", "", "VerbForm=Fin", "", "VerbForm=Inf"],
            "Fin",
            True,
        ),
    ],
)
def test_clause_head_by_a_built_form(words, heads, deps, morphs, form, clause):
    doc = parsed(
        words=words,
        heads=heads,
        deps=deps,
        pos=["AUX" if dep in ("aux", "cop") else "VERB" for dep in deps],
        lemmas=[
            {"Voy": "ir", "á": "á", "hay": "haber", "había": "haber"}.get(word, word.lower())
            for word in words
        ],
        morphs=morphs,
    )
    assert predicate_form(tree(doc)[-1]) == form
    assert is_clause_head(tree(doc)[-1]) is clause


def test_clause_head_of_a_punctuation_mark():
    assert not is_clause_head(tree(parse_document("La casa es blanca."))[-1])


@pytest.mark.parametrize(
    ("pos", "expected"),
    [("VERB", True), ("ADV", False)],
)
def test_clause_head_of_a_parenthetical(pos, expected):
    doc = parsed(
        words=["El", "libro", "es", "bueno", "claro"],
        heads=[1, 3, 3, 3, 3],
        deps=["det", "nsubj", "cop", "ROOT", "parataxis"],
        pos=["DET", "NOUN", "AUX", "ADJ", pos],
    )
    assert is_clause_head(tree(doc)[4]) is expected


def test_split_predicate_of_an_unlisted_relation():
    doc = parsed(
        words=["Hizo", "el", "trabajo", "revisión"],
        heads=[0, 2, 0, 0],
        deps=["ROOT", "det", "obj", "appos"],
        pos=["VERB", "DET", "NOUN", "NOUN"],
        lemmas=["hacer", "el", "trabajo", "revisión"],
    )
    assert find_split_predicates(get_words(tree(doc))) == []


def test_light_verb():
    tokens = words("El director hizo una revisión")
    assert [token.form for token in tokens if is_light_verb(token)] == ["hizo"]


def test_split_predicate_noun():
    verb, noun = words("Hizo una revisión")[0], words("Hizo una revisión")[2]
    assert is_split_predicate_noun(noun, verb=verb)
    assert is_split_predicate_noun(noun)


def test_split_predicate_noun_without_a_verb():
    """Without the verb a noun of a fixed expression is not checked against it"""
    cabo = next(token for token in words("Se llevó a cabo el plan") if token.form == "cabo")
    assert is_split_predicate_noun(cabo)
    with pytest.raises(SourceTypeError):
        is_split_predicate_noun(cabo, verb="llevar")


@pytest.mark.parametrize(
    ("noun_text", "verb_text", "expected"),
    [
        ("cabo", "llevó", True),
        ("cabo", "dio", False),
        ("parte", "tomó", True),
        ("parte", "dio", False),
    ],
)
def test_split_predicate_noun_of_a_fixed_expression(noun_text, verb_text, expected):
    noun = next(
        token for token in words(f"Se llevó a {noun_text} el plan") if token.form == noun_text
    )
    verb = next(
        token for token in words(f"El juez {verb_text} el plan") if token.form == verb_text
    )
    assert is_split_predicate_noun(noun, verb=verb) is expected


def test_split_predicates_attribute():
    ss = SyntaxStats("El director hizo una revisión y tomó una decisión")
    assert ss.split_predicates == ("hizo revisión", "tomó decisión")
    assert ss.n_split_predicates == 2
    assert ss.split_predicates_per_sent == 2


def test_se_constructions():
    """The passive and the impersonal se are counted by their relations"""
    doc = parsed(
        words=["Se", "construye", "la", "casa", "y", "se", "trabaja"],
        heads=[1, 1, 3, 1, 6, 6, 1],
        deps=["expl:pass", "ROOT", "det", "nsubj:pass", "cc", "expl:impers", "conj"],
        pos=["PRON", "VERB", "DET", "NOUN", "CCONJ", "PRON", "VERB"],
        lemmas=["él", "construir", "el", "casa", "y", "él", "trabajar"],
        text="Se construye la casa y se trabaja",
    )
    ss = SyntaxStats(doc)
    assert ss.n_se_passives == 1
    assert ss.n_impersonal_se == 1
    assert ss.se_passives_per_sent == 1.0


def test_single_word_sentence():
    ss = SyntaxStats("Hola")
    assert ss.n_sents == 1
    assert ss.tree_depth == 0
    assert isnan(ss.mean_dependency_distance)
    assert isnan(ss.std_dependency_distance)
    assert isnan(ss.max_dependency_distance)
    assert isnan(ss.p_adjacent_dependencies)


def test_text_without_verbs():
    ss = SyntaxStats("La casa blanca del pueblo")
    assert ss.n_verbs == 0
    assert isnan(ss.p_passive)
    assert isnan(ss.noun_verb_ratio)
    assert isnan(ss.verb_valency)


def test_empty_bases():
    ss = SyntaxStats("La casa blanca")
    assert isnan(ss.mean_coordination_chain_len)
    assert isnan(ss.mean_participle_clause_len)
    assert isnan(ss.mean_gerund_clause_len)
    assert isnan(ss.p_agentless_passive)
    assert ss.max_de_chain_len == 0


def marked_conjunct(words, deps, heads, text=None):
    """A Document of a main clause and a clause under conj with a subject of its own"""
    pos = {"ROOT": "VERB", "conj": "VERB", "nsubj": "PRON", "cc": "CCONJ"}
    return parsed(
        words=words,
        heads=heads,
        deps=deps,
        pos=[pos.get(dep, "SCONJ") for dep in deps],
        morphs=["Mood=Ind|VerbForm=Fin" if pos.get(dep) == "VERB" else "" for dep in deps],
        lemmas=[word.lower() for word in words],
        text=text,
    )


@pytest.mark.parametrize(
    ("words", "deps", "heads", "text", "expected"),
    [
        # A parser attaches a clause after y to the main one
        (
            ["Entró", "y", "como", "ella", "dormía"],
            ["ROOT", "cc", "mark", "nsubj", "conj"],
            [0, 4, 4, 4, 0],
            None,
            True,
        ),
        (
            ["Salió", "ya", "que", "ella", "dormía"],
            ["ROOT", "mark", "fixed", "nsubj", "conj"],
            [0, 4, 1, 4, 0],
            None,
            True,
        ),
        (
            ["Salió", "ya", "ella", "dormía"],
            ["ROOT", "mark", "nsubj", "conj"],
            [0, 3, 3, 0],
            None,
            False,
        ),
        (
            ["Calló", "sino", "que", "ella", "habló"],
            ["ROOT", "cc", "mark", "nsubj", "conj"],
            [0, 4, 4, 4, 0],
            None,
            False,
        ),
        # A line break of a wrapped text between the two words
        (
            ["Calló", "sino", "que", "ella", "habló"],
            ["ROOT", "cc", "mark", "nsubj", "conj"],
            [0, 4, 4, 4, 0],
            "Calló sino\nque ella habló",
            False,
        ),
        (
            ["Calló", "sino", "porque", "ella", "habló"],
            ["ROOT", "cc", "mark", "nsubj", "conj"],
            [0, 4, 4, 4, 0],
            None,
            True,
        ),
        (
            ["Habló", "y", "que", "ella", "calló"],
            ["ROOT", "cc", "mark", "nsubj", "conj"],
            [0, 4, 4, 4, 0],
            None,
            True,
        ),
    ],
)
def test_conjunct_with_a_subordinating_mark(words, deps, heads, text, expected):
    """A conjunct with a conjunction of SUBORDINATING_MARKS, of one word or fixed, is a
    subordinate clause and no T-unit of its own; sino que coordinates, sino porque does not"""
    doc = marked_conjunct(words, deps, heads, text)
    mark = next(token for token in tree(doc) if token.deprel == "mark")
    assert is_subordinating_mark(mark) is expected
    assert is_subordinate_clause_head(tree(doc)[-1]) is expected
    stats = SyntaxStats(doc)
    assert (stats.n_subordinate_clauses, stats.n_t_units) == ((1, 1) if expected else (0, 2))


def test_infinitive_conjunct_with_a_subordinating_mark():
    """An indirect question with an infinitive heads an infinitive clause with its conjunction,
    and so does its conjunct"""
    tokens = words("No sabía si quedarse o si marcharse.")
    assert [token.form for token in tokens if is_infinitive_clause_head(token)] == [
        "quedar",
        "marchar",
    ]


def test_subordinate_clause_up_a_long_chain_of_conjuncts():
    """A chain of conjuncts longer than the limit of recursion is followed up to its head"""
    n = 700
    doc = parsed(
        words=["va"] * n,
        heads=[0, *range(n - 1)],
        deps=["ROOT", "advcl", *["conj"] * (n - 2)],
        pos=["VERB"] * n,
    )
    assert is_subordinate_clause_head(tree(doc)[-1])
    assert not is_subordinate_clause_head(tree(doc)[0])
    # A clause beside the root, not under it, is not subordinate
    doc = parsed(
        words=["va", "viene", "sale"],
        heads=[0, 0, 1],
        deps=["ROOT", "parataxis", "conj"],
        pos=["VERB"] * 3,
    )
    assert not any(is_subordinate_clause_head(token) for token in tree(doc))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ayer por la tarde el gato dormía.", {"words_before_root": 6.0}),
        ("El gato duerme. Llegó el tren.", {"p_preverbal_subjects": 0.5}),
        (
            "La revisión de las cuentas del organismo fue lenta.",
            {
                "prep_chains_per_sent": 1.0,
                "max_prep_chain_len": 2,
                "de_chains_per_sent": 1.0,
                "max_de_chain_len": 2,
            },
        ),
        (
            "Sé que vendrá. Nos vamos.",
            {"t_units_per_sent": 1.0, "clauses_per_t_unit": 1.5, "p_complex_t_units": 0.5},
        ),
        # A periphrasis is one predicate; an infinitive clause is a verb phrase of its own,
        # but no clause of L2SCA
        ("Puede venir.", {"clauses_per_t_unit": 1.0, "verb_phrases_per_t_unit": 1.0}),
        ("Quiere venir.", {"clauses_per_t_unit": 1.0, "verb_phrases_per_t_unit": 2.0}),
    ],
)
def test_order_chains_and_t_units(text, expected):
    """Words before the root, preverbal subjects, prepositional chains and T-units on Spanish
    sentences, with the Spanish hooks of the clauses"""
    stats = SyntaxStats(parse_document(text)).get_stats()
    assert {key: stats[key] for key in expected} == pytest.approx(expected)


def test_similarity_of_adjacent_sentences():
    """Sentences of one structure: no edit distance of their parts of speech, the same triples"""
    stats = SyntaxStats(parse_document("El niño lee un libro. La niña escribe una carta."))
    assert (stats.pos_edit_distance, stats.syntax_similarity) == (0.0, 1.0)
    one = SyntaxStats(parse_document("El niño lee un libro."))
    assert isnan(one.pos_edit_distance) and isnan(one.syntax_similarity)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # A coordination of the subjects and of the objects of one verb phrase
        (
            "Juan y María compraron manzanas y peras.",
            {"n_coordinate_phrases": 2, "n_verb_phrases": 1, "n_t_units": 1},
        ),
        ("La casa grande de mi padre está cerca.", {"n_complex_nominals": 1}),
        ("Compré el libro.", {"n_nominal_objects": 1, "n_preverbal_objects": 0}),
    ],
)
def test_counts_of_l2sca_and_word_order(text, expected):
    stats = SyntaxStats(parse_document(text))
    assert {key: getattr(stats, key) for key in expected} == expected


def test_prep_complements_of_spanish_prepositions():
    """A contraction (del) and a preposition of several words (junto a, a pesar de) mark a
    complement; the complements of one chain make a prepositional chain"""
    doc = parse_document("Vive junto a la playa del norte. A pesar de la lluvia, salimos.")
    assert [token.form for token in tree(doc) if is_prep_complement(token)] == [
        "playa",
        "norte",
        "lluvia",
    ]
    stats = SyntaxStats(doc)
    assert (stats.n_prep_chains, stats.max_prep_chain_len) == (1, 2)
