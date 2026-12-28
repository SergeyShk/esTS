import pickle
import unicodedata
from math import isnan

import pytest
from anyts.document import get_tree

from ests import CohesionStats, SentsExtractor
from ests.cohesion_stats import (
    Connector,
    find_connectors,
    is_connector_blocked,
    load_connectors,
    token_info,
)
from ests.constants import (
    COHESION_STATS_DESC,
    CONNECTOR_CLASSES,
    CONNECTOR_KINDS,
    CONNECTOR_PARCELLATION,
    CONNECTOR_SPLIT_BY_MARKS,
    CONNECTOR_SUBORDINATORS,
)
from ests.exceptions import ParameterError, SourceError, SourceTypeError
from ests.utils import _SPANISH, get_document, parse_document

TEXT = (
    "El gato estaba en la ventana. Miraba a los pájaros. "
    "Sin embargo, los pájaros se fueron y el gato se durmió."
)


@pytest.fixture(scope="module")
def cs():
    return CohesionStats(TEXT)


def test_words_and_lemmas(cs):
    assert cs.words[1] == ("Miraba", "a", "los", "pájaros")
    assert cs.lemmas[1] == ("mirar", "a", "el", "pájaro")


def test_counts(cs):
    assert cs.n_sents == 3
    assert cs.n_words == sum(len(sent) for sent in cs.words)
    # embargo of the connector Sin embargo is no noun
    assert cs.n_nouns == 5
    # fueron of se fueron is ir, a content word
    assert cs.n_content_words == 9


def test_get_stats(cs):
    assert tuple(cs.get_stats()) == tuple(COHESION_STATS_DESC)


def test_overlaps(cs):
    assert cs.noun_overlap_adjacent == 0.5
    assert cs.noun_overlap_all == pytest.approx(2 / 3)
    assert cs.argument_overlap_adjacent == 0.5
    assert cs.content_overlap_adjacent == 0.5


def test_temporal_cohesion(cs):
    assert cs.tense_repetition == 0.5
    assert cs.mood_repetition == 1
    assert cs.temporal_cohesion == 0.75


def test_connectors(cs):
    assert cs.connector_spans == (
        Connector(sent=2, start=0, end=2, text="sin embargo", cls="adversative", kind="secondary"),
        Connector(sent=2, start=6, end=7, text="y", cls="additive", kind="primary"),
    )
    assert cs.c_connectors == {"sin embargo": 1, "y": 1}
    assert cs.n_connectors == 2
    assert cs.connectors == pytest.approx(2000 / cs.n_words)
    assert cs.connectors_adversative == pytest.approx(1000 / cs.n_words)
    assert cs.connectors_primary == pytest.approx(1000 / cs.n_words)
    assert cs.connectors_secondary == pytest.approx(1000 / cs.n_words)
    # sin embargo opens its sentence and links it to the one before
    assert cs.connectors_inter == pytest.approx(1000 / cs.n_words)
    assert cs.connectors_intra == pytest.approx(1000 / cs.n_words)


def test_connectors_by_place():
    cs = CohesionStats("No vino. Porque llovía. Ya que estás aquí, ayúdame. Cuando llegue, avisa.")
    assert [c.text for c in cs.connector_spans] == ["porque", "ya que", "cuando"]
    # porque opens a sentence linking it to the one before; ya que and cuando, their clause
    assert cs.n_inter_connectors == 1
    assert cs.connectors_intra == pytest.approx(2000 / cs.n_words)


@pytest.mark.parametrize(
    ("words", "pos", "expected"),
    [
        (["Ya", "que", "estás", "aquí"], "ADV", True),
        (["A", "pesar", "de", "la", "lluvia"], "ADP", True),
        (["A", "pesar", "de", "todo"], "ADP", False),
        (["Cuando", "llegó"], "SCONJ", True),
        (["Porque", "llovía"], "SCONJ", False),
        (["Conque", "vayamos"], "SCONJ", False),
        (["Sin", "embargo", "no"], "ADP", False),
    ],
)
def test_subordinators(words, pos, expected):
    matcher = CohesionStats.connector_matcher()
    assert matcher.is_subordinator(matcher.find(words)[0], pos=pos) is expected


@pytest.mark.parametrize(
    ("text", "found", "inter"),
    [
        ("Llovía. A pesar de todo, salimos.", ["a pesar de todo"], 1),
        ("Llovía. A pesar de todo el esfuerzo, salimos.", ["a pesar de"], 0),
        ("Llovía. A pesar de todo lo que hizo, salimos.", ["a pesar de"], 0),
        ("Llovía. Pese a todo ello, salimos.", ["pese a todo"], 1),
        ("Llovía. Gracias a ello, nos quedamos.", ["gracias a ello"], 1),
    ],
)
def test_anaphoric_forms_link_to_the_sentence_before(text, found, inter):
    cs = CohesionStats(text)
    assert [c.text for c in cs.connector_spans] == found
    assert cs.n_inter_connectors == inter


@pytest.mark.parametrize("determiner", ["el", "mi", "nuestro", "vuestras", "aquellos"])
def test_anaphoric_form_before_a_noun_phrase_of_a_string(determiner):
    found = find_connectors(["A", "pesar", "de", "todo", determiner, "esfuerzo"])
    assert [c.text for c in found] == ["a pesar de"]


def test_consecutive_connector_after_a_comma():
    # old texts put a comma before the que of a consecutive connector
    cs = CohesionStats("Se enfureció de tal modo, que gritó.")
    assert [c.text for c in cs.connector_spans] == ["de tal modo que"]


def test_lists_of_the_connectors_are_in_the_dictionary():
    connectors = load_connectors()
    lists = (CONNECTOR_SUBORDINATORS, CONNECTOR_PARCELLATION, CONNECTOR_SPLIT_BY_MARKS)
    assert all(text in connectors for texts in lists for text in texts)


def test_pronouns_exclude_articles():
    cs = CohesionStats("El libro es mío. Este libro me gusta. Yo lo leí.")
    assert cs.n_pronouns == 5
    assert cs.n_demonstratives == 1


def test_pronouns_exclude_quantifiers():
    cs = CohesionStats("Cada libro tiene su autor. Todos los libros son suyos. Este libro es mío.")
    assert cs.n_pronouns == 4
    assert cs.p_demonstratives == pytest.approx(1 / cs.n_words)


def test_noun_inside_a_connector_counts(cs):
    assert "embargo" in cs.lemmas[2]
    assert "embargo" in {lemma for sent in cs.lemmas for lemma in sent}


def test_given():
    cs = CohesionStats("El gato duerme en la casa. El gato come en la casa. La ventana es blanca.")
    assert cs.n_given == 2
    assert cs.p_given == pytest.approx(2 / cs.n_content_words)


def test_print_stats(cs, capsys):
    cs.print_stats()
    out = capsys.readouterr().out.splitlines()
    assert [cell.strip() for cell in out[0].split("|")] == ["Statistic", "Value"]
    assert set(out[1]) == {"-"}
    assert len(out) == len(COHESION_STATS_DESC) + 2
    assert [cell.strip() for cell in out[2].split("|")] == [
        "Noun overlap in adjacent sentences",
        "0.50",
    ]


def test_rules_do_not_read_across_a_comma():
    # «y» after a determiner is no connector, but a comma between them breaks the rule
    cs = CohesionStats("Su padre tiene un hijo feo y sin gracia alguna, y el amor le ciega.")
    assert [(c.text, c.start) for c in cs.connector_spans] == [("y", 6), ("y", 10)]


def test_pickle(cs):
    restored = pickle.loads(pickle.dumps(cs))
    assert repr(restored.get_stats()) == repr(cs.get_stats())


def test_document_source(cs):
    assert CohesionStats(parse_document(TEXT)).get_stats() == cs.get_stats()


def test_sents_extractor_of_a_string():
    text = "El gato duerme. Los niños juegan."
    assert CohesionStats(text).n_sents == 2
    assert CohesionStats(text, sents_extractor=SentsExtractor(min_len=16)).n_sents == 1


def test_sents_extractor_of_a_parsed_document():
    document = parse_document("El gato duerme. Los niños juegan.")
    assert CohesionStats(document).n_sents == 2
    assert CohesionStats(document, sents_extractor=SentsExtractor(min_len=16)).n_sents == 1


@pytest.mark.parametrize("source", [1, ["El", "gato"], None])
def test_source_type_error(source):
    with pytest.raises(SourceTypeError):
        CohesionStats(source)


@pytest.mark.parametrize("source", ["", "   ", "¡¿...!"])
def test_source_without_words(source):
    with pytest.raises(SourceError, match="no words"):
        CohesionStats(source)


def test_document_without_a_parse(annotated):
    """A Document with the analyses is not parsed, one without them is parsed as a string"""
    text = "Lo veré si tengo tiempo. El gato duerme, pero él no."
    document = _SPANISH.annotate_document(text)
    annotated.clear()
    # the object that makes the si a condition is seen in a tree alone
    assert [c.text for c in CohesionStats(document).connector_spans] == ["pero"]
    assert annotated == []
    expected = CohesionStats(text)
    assert [c.text for c in expected.connector_spans] == ["si", "pero"]
    assert CohesionStats(get_document(text)).get_stats() == expected.get_stats()


def test_single_sentence():
    cs = CohesionStats("El gato duerme en la ventana")
    assert cs.n_sents == 1
    assert isnan(cs.noun_overlap_adjacent)
    assert isnan(cs.noun_overlap_all)
    assert isnan(cs.content_overlap_prop_adjacent)
    assert isnan(cs.tense_repetition)
    assert isnan(cs.temporal_cohesion)


def test_text_without_nouns():
    cs = CohesionStats("Duerme mucho. Trabaja bien.")
    assert cs.n_nouns == 0
    assert isnan(cs.pronoun_noun_ratio)


def test_custom_connectors():
    cs = CohesionStats(TEXT, connectors={"sin embargo": ("causal", "primary")})
    assert cs.c_connectors == {"sin embargo": 1}
    assert cs.connectors_causal == pytest.approx(1000 / cs.n_words)
    assert cs.connectors_additive == 0


@pytest.mark.parametrize(
    "connectors",
    [{"y": ("unknown", "primary")}, {"y": ("additive", "unknown")}],
)
def test_unknown_connector_class(connectors):
    with pytest.raises(ParameterError, match="Unknown class or kind"):
        CohesionStats(TEXT, connectors=connectors)


def test_load_connectors():
    connectors = load_connectors()
    assert len(connectors) == 273
    assert connectors["sin embargo"] == ("adversative", "secondary")
    assert all(cls in CONNECTOR_CLASSES for cls, _ in connectors.values())
    assert all(kind in CONNECTOR_KINDS for _, kind in connectors.values())


def test_load_connectors_cached():
    assert load_connectors() is load_connectors()


def test_load_connectors_is_read_only():
    with pytest.raises(TypeError):
        load_connectors()["ojalá"] = ("temporal", "primary")  # type: ignore[index]


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("Pues bien no vino", []),
        ("No vino pues estaba enfermo", ["pues"]),
        ("En cuanto a la casa", []),
        ("En cuanto llegó se fue", ["en cuanto"]),
        ("Y encima llueve", ["y", "encima"]),
        ("Encima llueve", ["encima"]),
        ("Está encima de la mesa", []),
        ("Pasó por encima", []),
        ("Es algo así como un perro", []),
        ("Así como los gatos", ["así como"]),
    ],
)
def test_find_connectors_in_context(text, found):
    """A marker that opens a reply or belongs to a phrase of its own is no connector"""
    assert [c.text for c in find_connectors(text.split())] == found


def test_find_connectors_longest_match():
    assert [c.text for c in find_connectors(["Sin", "embargo", "no", "vino"])] == ["sin embargo"]


def test_find_connectors_do_not_overlap():
    found = find_connectors(["por", "lo", "tanto", "y", "además"])
    assert [(c.start, c.end, c.text) for c in found] == [
        (0, 3, "por lo tanto"),
        (3, 4, "y"),
        (4, 5, "además"),
    ]


def test_find_connectors_period_variant():
    assert [c.text for c in find_connectors(["p", "ej", "el", "agua"])] == ["p. ej."]


def test_find_connectors_pos_filter():
    words = ["El", "antes", "y", "el", "después"]
    pos = ["DET", "ADV", "CCONJ", "DET", "ADV"]
    assert [c.text for c in find_connectors(words, pos=pos)] == ["y"]
    assert [c.text for c in find_connectors(words)] == ["antes", "y", "después"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("El antes y el después no importan.", ["y"]),
        ("Resumiendo, el texto es claro.", ["resumiendo"]),
        ("Primeramente, hay que leer.", ["primeramente"]),
        ("Luego salió de casa.", ["luego"]),
        ("No vino, pues estaba enfermo.", ["pues"]),
        ("Hay frutas tropicales, verbigracia, la papaya.", ["verbigracia"]),
    ],
)
def test_connector_spans_of_a_parsed_text(text, expected):
    assert [connector.text for connector in CohesionStats(text).connector_spans] == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Antes de la reunión firmó el acta.", []),
        ("Antes, firmó el acta.", ["antes"]),
        ("Por encima de 80 casos.", []),
        ("Encima, no vino.", ["encima"]),
        ("Al final de la línea hay un guion.", []),
        ("Al final, no vino.", ["al final"]),
        ("La métrica se calcula sobre todo el texto.", []),
        ("Sobre todo cuando el texto es largo.", ["sobre todo", "cuando"]),
        ("Luego de la reunión firmó.", []),
        ("Luego firmó el acta.", ["luego"]),
    ],
)
def test_connectors_inside_a_prepositional_phrase(text, expected):
    assert [connector.text for connector in CohesionStats(text).connector_spans] == expected


def test_find_connectors_blocked_without_pos():
    assert find_connectors(["antes", "de", "la", "reunión"]) == []
    assert [c.text for c in find_connectors(["por", "encima", "de", "todo"])] == []


def test_find_connectors_blocked_by_the_preceding_word():
    assert find_connectors(["por", "encima", "no", "vino"]) == []
    assert [c.text for c in find_connectors(["encima", "no", "vino"])] == ["encima"]


def test_find_connectors_of_a_word_without_pos():
    assert [c.text for c in find_connectors(["además"], pos=[None])] == ["además"]


def test_find_connectors_pos_extra():
    assert [c.text for c in find_connectors(["Resumiendo"], pos=["VERB"])] == ["resumiendo"]
    assert find_connectors(["Duerme"], pos=["VERB"]) == []


@pytest.mark.parametrize(
    "words",
    [["No", "tire", "así", "que", "se", "romperá"], ["Lo", "de", "siempre", "que", "derrocho"]],
)
def test_find_connectors_split_by_a_mark(words):
    # a mark before que makes it a word of its own
    assert find_connectors(words)
    assert find_connectors(words, breaks={3}) == []


@pytest.mark.parametrize(("breaks", "error"), [("x", SourceTypeError), ([1.5], ParameterError)])
def test_find_connectors_breaks_errors(breaks, error):
    with pytest.raises(error):
        find_connectors(["así", "que", "vino"], breaks=breaks)


def test_find_connectors_sent_index():
    found = find_connectors(["además"], sent_index=3)
    assert found[0].sent == 3


def test_find_connectors_of_a_punctuation_connector():
    assert find_connectors(["y", "así"], connectors={".": ("additive", "primary")}) == []


def test_find_connectors_custom():
    found = find_connectors(["bueno"], connectors={"bueno": ("additive", "primary")})
    assert found[0] == Connector(0, 0, 1, "bueno", "additive", "primary")


def tree(source):
    """The words of the tree of a source"""
    return get_tree(get_document(source)).words


def test_token_info():
    tokens = {word.form: word for word in tree(parse_document("Este libro me gusta mucho"))}
    assert token_info(tokens["libro"]).noun
    assert token_info(tokens["Este"]).demonstrative
    assert token_info(tokens["me"]).pronoun
    assert token_info(tokens["gusta"]).tense == "Pres"
    assert token_info(tokens["gusta"]).mood == "Ind"
    assert not token_info(tokens["Este"]).content
    assert token_info(tree(parse_document("Mi libro"))[0]).pronoun
    assert not token_info(tree(parse_document("El libro"))[0]).pronoun


PARAGRAPHS = (
    "El gato duerme en la casa. El perro mira la calle. La casa es grande.\n\n"
    "El perro corre por la casa.\n\nEl gato salta."
)


def test_paragraphs():
    """A paragraph is a line, of a string and of a Document; with blank_lines, a part between
    blank lines, so the wrapped lines of a paragraph make one"""
    lines = PARAGRAPHS.replace("\n\n", "\n")
    for source in (PARAGRAPHS, parse_document(PARAGRAPHS), lines, parse_document(lines)):
        cs = CohesionStats(source)
        assert cs.n_paragraphs == 3
        # gato, casa, perro, calle | perro, casa | gato (salta): 2 of 4 and 0 of 2 come again
        assert cs.noun_overlap_para == pytest.approx(1 / 3)
    assert CohesionStats(PARAGRAPHS, blank_lines=True).n_paragraphs == 3
    for source in (lines, parse_document(lines)):
        cs = CohesionStats(source, blank_lines=True)
        assert (cs.blank_lines, cs.n_paragraphs) == (True, 1)
        assert isnan(cs.noun_overlap_para)


def test_paragraph_without_content_words_joins_the_next():
    """The number of a chapter is no paragraph of its own"""
    cs = CohesionStats("1\nEl gato duerme en la casa.\nLa casa es grande.")
    # gato, casa | casa
    assert (cs.n_paragraphs, cs.noun_overlap_para) == (2, 0.5)


def test_overlaps_with_the_next_two_sentences():
    """The nouns of a sentence with two after it that one of them repeats"""
    cs = CohesionStats(PARAGRAPHS)
    # gato, casa | perro, calle | casa: casa, perro and casa of the five nouns
    assert cs.noun_overlap_2_sent == pytest.approx(0.6)
    assert cs.get_stats()["noun_overlap_2_sent"] == cs.noun_overlap_2_sent


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Si llueve, me quedo.", ["si"]),
        ("No sé si vendrá.", []),
        ("Voy a ver si puedo venir.", []),
        ("Me preguntó si tenía hambre.", []),
        ("¡Si ya te lo dije!", []),
        # The verbs of the administrative style, an imperative the model reads as a name
        ("La comisión valorará si el proyecto se ajusta a las bases.", []),
        ("Se hará constar si el interesado comparece.", []),
        ("Indique si desea recibir notificaciones.", []),
        ("Indíquenos si acepta la propuesta.", []),
        ("Indíquenos si tiene dudas.", []),
        ("Señálenos si hay errores.", []),
        ("—Indique si desea factura.", []),
        ("Confírmenos si desea recibir la información.", []),
        ("Indícanos si desea recibir la información.", []),
        # The complement of the verb before si: a condition
        ("Lo veré si tengo tiempo.", ["si"]),
        ("Te lo explicaré si me dejas.", ["si"]),
        ("Indíquelo si es necesario.", ["si"]),
        ("Deberá indicarlo si procede.", ["si"]),
        ("La solicitud se valorará si cumple los requisitos.", ["si"]),
        ("El dato constará si se aporta el certificado.", ["si"]),
        # A dative tagged as an object and the pronominal se are no complements
        ("Le preguntaré si puede venir.", []),
        ("El juez se preguntaba si valía la pena.", []),
        ("Indique su domicilio si es distinto del anterior.", ["si"]),
        ("Lo miró como si fuera un fantasma.", []),
        ("Vaya si lo sé.", []),
        ("Si bien es cierto, no lo creo.", ["si bien"]),
        ("Te lo diré si me lo pides.", ["si"]),
        # The model leaves the verb without its lemma, lemmatize gives it
        ("Ya verás si tengo razón.", []),
        ("Decidiremos si vamos.", []),
        # lemmatize gives the verb of the reflexive form, the model its lemma with the pronoun
        ("Empezó a preguntarse si valía la pena.", []),
    ],
)
def test_si_without_a_condition(text, expected):
    """si of an indirect question, of an exclamation and of a comparison is no conditional"""
    assert [connector.text for connector in CohesionStats(text).connector_spans] == expected


def test_si_in_nfd():
    """A verb in NFD before si is read as in NFC (fold_form): its object clitic is a complement"""
    text = "Señálelo si puede. Señálenos si hay errores."
    cs = CohesionStats(unicodedata.normalize("NFD", text))
    assert [connector.text for connector in cs.connector_spans] == ["si"]
    assert cs.get_stats() == pytest.approx(CohesionStats(text).get_stats(), nan_ok=True)


def test_si_with_an_object_after_it():
    """An object the parser attaches to the verb after si is no complement before it"""
    document = get_document("no sé si tema o espere")
    document.set_columns(
        head=[2, 0, 4, 2, 6, 4],
        deprel=["advmod", "root", "mark", "obj", "cc", "conj"],
        upos=["ADV", "VERB", "SCONJ", "VERB", "CCONJ", "VERB"],
        lemma=["no", "saber", "si", "temer", "o", "esperar"],
    )
    assert is_connector_blocked(tree(document)[2])


def test_is_connector_blocked():
    words = tree(parse_document("No sé si vendrá. Si llueve, me quedo. ¡Si ya te lo dije!"))
    assert [is_connector_blocked(word) for word in words if word.form.lower() == "si"] == [
        True,
        False,
        True,
    ]
    assert not any(is_connector_blocked(word) for word in words if word.form.lower() != "si")
    # Without the parts of speech only the exclamation is known
    words = tree("No sé si vendrá. ¡Si ya te lo dije!")
    assert [is_connector_blocked(word) for word in words if word.form.lower() == "si"] == [
        False,
        True,
    ]


@pytest.mark.parametrize(
    ("text", "blocked"),
    [
        ("No sabría decir si fue él o si fue ella.", [True, True]),
        ("Si llueve y si hace frío, me quedo.", [False, False]),
        ("Hablaron sobre si iría. Lo hará por si llueve.", [True, False]),
        ("¡Pero si es un folletín! Pero si llueve, me quedo.", [True, False]),
        ("Sabía traerlo al orden, y hasta si era preciso, obligarle a callar.", [False]),
        ("El contrato se prorrogará, excepto si alguna de las partes lo denuncia.", [False]),
    ],
)
def test_is_connector_blocked_in_context(text, blocked):
    """A si after decir, after a preposition of no condition, after ¡ with pero, or
    coordinated with a blocked si opens no condition"""
    words = tree(parse_document(text))
    assert [is_connector_blocked(word) for word in words if word.form.lower() == "si"] == blocked


def test_find_connectors_blocked():
    """The positions of is_connector_blocked drop the si that CohesionStats drops"""
    words = [word for word in tree(parse_document("No sé si vendrá.")) if word.upos != "PUNCT"]
    texts, pos = [word.form for word in words], [word.upos for word in words]
    assert [c.text for c in find_connectors(texts, pos=pos)] == ["si"]
    blocked = {i for i, word in enumerate(words) if is_connector_blocked(word)}
    assert blocked == {2}
    assert find_connectors(texts, pos=pos, blocked=blocked) == []
    with pytest.raises(ParameterError):
        find_connectors(texts, blocked={4})


def test_paragraphs_of_a_parsed_document():
    """A blank line ends the sentence of a paragraph without a final mark, as the string has
    it, in the Document of parse_document"""
    text = "El gato duerme en la casa\n\nEl perro mira la casa"
    for source in (text, parse_document(text)):
        cs = CohesionStats(source)
        assert (cs.n_sents, cs.n_paragraphs, cs.noun_overlap_adjacent) == (2, 2, 1.0)
