import unicodedata

import pytest
from anyseg import Document
from anyts.document import get_tree
from anyts.visualizers.highlight import Sent, Word

from ests import CohesionStats, LexicalStats, StyleStats
from ests.constants import (
    HIGHLIGHT_DEFAULT_LAYERS,
    HIGHLIGHT_LAYER_ANNOTATIONS,
    HIGHLIGHT_LAYER_GROUPS,
    HIGHLIGHT_LAYERS_DESC,
)
from ests.exceptions import ParameterError, SourceError, SourceTypeError
from ests.utils import _SPANISH, get_document, iter_text_words, parse_document
from ests.visualizers import Highlight, HighlightedText, highlight
from ests.visualizers.highlight import (
    SYNTAX_FINDERS,
    calc_alliteration_runs,
    find_alliteration,
    find_anaphoric_mismo,
    find_cliches,
    find_complex_words,
    find_connector_highlights,
    find_de_chains,
    find_long_sents,
    find_parentheticals,
    find_phrase_highlights,
    find_stopwords,
    get_stem_sounds,
    is_anaphoric_mismo,
    plural,
)

text = (
    "El informe elaborado por la comisión fue aprobado ayer. "
    "Se revisaron los expedientes, siendo necesario hacer una revisión del aumento de la "
    "eficiencia del uso de los recursos. "
    "Sin embargo, a efectos del cobro el juez procedió al cierre a la mayor brevedad."
)
gerund = (
    "Los técnicos revisaron el informe durante la mañana, analizando con cuidado los datos "
    "del proyecto."
)
long_sent = (
    " ".join(
        ["La comisión revisó los documentos del expediente y los informes de los técnicos"] * 3
    )
    + "."
)
SYNTAX_LAYERS = sorted(
    layer
    for layer, needs in HIGHLIGHT_LAYER_ANNOTATIONS.items()
    if {"deprel", "lemma"} <= set(needs)
)


def without_lemmas(document):
    """A Document with its parse and no lemmas"""
    document.set_columns(lemma=[None] * len(document.words))
    return document


def parsed(words, heads, deprels, upos, lemmas=None, feats=None, sentence_starts=(0,)):
    """A Document of the words joined by spaces with a parse: the heads of CoNLL-U within
    each sentence, from 1 and 0 for the root"""
    starts = [sum(len(word) + 1 for word in words[:i]) for i in range(len(words))]
    document = Document.from_tokens(
        " ".join(words),
        starts,
        [start + len(word) for start, word in zip(starts, words, strict=True)],
        sentence_starts=list(sentence_starts),
    )
    none = [None] * len(words)
    document.set_columns(
        head=heads, deprel=deprels, upos=upos, lemma=lemmas or none, feats=feats or none
    )
    return document


@pytest.fixture(scope="module")
def doc():
    return parse_document(text)


@pytest.fixture(scope="module")
def ht():
    return highlight(text, layers="all")


def spans(ht, layer):
    return [ht.text[h.start : h.end] for h in ht.highlights if h.layer == layer]


def test_init_value_error():
    with pytest.raises(SourceError):
        highlight("¿? ...")
    for threshold in (0, 1.5, float("nan"), True, "0.1"):
        with pytest.raises(ParameterError, match="alliteration"):
            highlight(text, alliteration_threshold=threshold)
    with pytest.raises(ParameterError):
        highlight(text, long_sent_word_factor=0)
    with pytest.raises(ParameterError):
        highlight(text, complex_syl_factor=0)


@pytest.mark.parametrize("source", [666, ["a", "b"], {"a": "b"}])
def test_init_type_error(source):
    with pytest.raises(SourceTypeError):
        highlight(source)


def test_init_string_lists():
    with pytest.raises(SourceTypeError):
        highlight(text, stopwords="el la")
    with pytest.raises(SourceTypeError):
        highlight(text, cliches="a la mayor brevedad")


def test_init_sets_of_words():
    by_set = highlight(text, layers=["stopwords", "cliches"], stopwords={"el"}, cliches={"se"})
    by_list = highlight(text, layers=["stopwords", "cliches"], stopwords=["el"], cliches=["se"])
    assert by_set.highlights == by_list.highlights


def test_layers_generator():
    ht = highlight(text, layers=(layer for layer in ["cliches", "long_sents"]))
    assert ht.layers == ("long_sents", "cliches")


def test_highlight_returns_highlighted_text(ht):
    assert isinstance(ht, HighlightedText)
    assert repr(ht) == f"HighlightedText(counts={ht.counts})"


@pytest.mark.parametrize("source", [text, get_document(text)], ids=["str", "Document"])
def test_layers_default(source):
    """A string and a Document without a parse are parsed for the syntactic layers"""
    assert highlight(source).layers == HIGHLIGHT_DEFAULT_LAYERS


def test_layer_groups():
    layers = [layer for group in HIGHLIGHT_LAYER_GROUPS.values() for layer in group]
    assert sorted(layers) == sorted(HIGHLIGHT_LAYERS_DESC)
    # A layer of the group Syntax reads the dependency tree, as a few layers of other groups do
    assert set(HIGHLIGHT_LAYER_GROUPS["Syntax"]) <= set(SYNTAX_LAYERS)


def test_layers_selection(doc):
    assert highlight(doc, layers="cliches").layers == ("cliches",)
    assert highlight(doc, layers="all").layers == tuple(HIGHLIGHT_LAYERS_DESC)
    assert highlight(text, layers="all").layers == tuple(HIGHLIGHT_LAYERS_DESC)


def test_layers_unknown():
    with pytest.raises(ParameterError, match="Unknown layer"):
        highlight(text, layers=["cliches", "rhymes"])
    with pytest.raises(ParameterError, match="list of names"):
        highlight(text, layers=5)


@pytest.mark.parametrize(
    ("layers", "expected"),
    [
        (["long_sents", "cliches"], []),
        (["rare_words"], ["morphology"]),
        (["verbal_nouns"], ["morphology"]),
        (["connectors"], ["morphology", "tree"]),
        ("all", ["morphology", "tree"]),
    ],
)
@pytest.mark.parametrize("get_source", [str, get_document])
def test_annotations_of_the_layers(annotated, get_source, layers, expected):
    """A text is analyzed and parsed only for the layers that read it"""
    highlight(get_source(text), layers=layers)
    assert annotated == expected


def test_tree_layers_analyze_a_string_once(monkeypatch):
    """A string is analyzed by esMorph once, by its parse, for the layers that read the tree"""

    def annotate(source):
        raise AssertionError("annotated apart")

    monkeypatch.setattr(_SPANISH, "annotate_document", annotate)
    assert highlight(text).counts["passive"] == 2


@pytest.mark.parametrize(
    "text", ["Lo veré si tengo tiempo.", "La solicitud se valorará si cumple."]
)
def test_connectors_alone_read_the_tree(text):
    """The connectors of a string are those of CohesionStats whatever the other layers"""
    alone = highlight(text, layers=["connectors"]).counts["connectors"]
    assert alone == highlight(text, layers=["connectors", "passive"]).counts["connectors"]
    assert alone == len(CohesionStats(text).connector_spans) == 1


@pytest.mark.parametrize("layer", SYNTAX_LAYERS)
def test_syntax_layers_without_the_lemmas(layer):
    # the syntactic layers read the lemmas of a Document with a parse
    doc = without_lemmas(parse_document(text))
    with pytest.raises(ParameterError, match=r"parse, (parts of speech, )?lemmas"):
        highlight(doc, layers=layer)


def test_counts(ht):
    assert list(ht.counts) == list(ht.layers)
    assert ht.counts["cliches"] == 2
    assert ht.counts["compound_prepositions"] == 1
    assert ht.counts["parentheticals"] == 1


def test_counts_all_layers(doc):
    counts = highlight(doc, layers="all").counts
    assert counts["passive"] == 2
    assert counts["participle_clauses"] == 1
    assert counts["de_chains"] == 1
    assert counts["split_predicates"] == 1
    assert counts["verbal_nouns"] == 4


def test_highlights_sorted(ht):
    positions = [(h.start, -h.end) for h in ht.highlights]
    assert positions == sorted(positions)


def test_words_and_sents_of_a_string():
    sample = "Hola, mundo. ¿Qué tal estás?"
    ht = highlight(sample, layers="long_sents", long_sent_word_factor=1)
    words = ht.doc_words(ht.parse("¿Hola, mundo?"))
    assert [(word.start, word.end, word.text) for word in words] == [
        (1, 5, "Hola"),
        (7, 12, "mundo"),
    ]
    assert [(ht.text[h.start : h.end], h.note) for h in ht.highlights] == [
        ("Hola, mundo.", "long sentence, 2 words"),
        ("¿Qué tal estás?", "long sentence, 3 words"),
    ]


def test_document_sents_whitespace_start():
    doc = parse_document("\n\nHola, mundo. ¿Qué tal estás?")
    ht = highlight(doc, layers="long_sents", long_sent_word_factor=2)
    assert spans(ht, "long_sents") == ["Hola, mundo.", "¿Qué tal estás?"]


def test_plural():
    assert plural(1, "word") == "1 word"
    assert plural(3, "word") == "3 words"


def test_long_sents():
    ht = highlight(long_sent, layers="long_sents")
    assert ht.highlights == (
        Highlight(0, len(long_sent), "long_sents", "long sentence, 39 words"),
    )
    assert highlight(long_sent, layers="long_sents", long_sent_word_factor=40).counts == {
        "long_sents": 0
    }


def test_find_long_sents():
    sents = [Sent(0, 10, 3), Sent(11, 20, 5)]
    assert find_long_sents(sents, 5) == [Highlight(11, 20, "long_sents", "long sentence, 5 words")]


def test_complex_words(ht):
    # from 4 syllables by default
    assert "expedientes" in spans(ht, "complex_words")
    assert "comisión" not in spans(ht, "complex_words")
    three = highlight(text, layers="complex_words", complex_syl_factor=3)
    assert "comisión" in spans(three, "complex_words")
    assert "hacer" not in spans(three, "complex_words")


def test_find_complex_words():
    words = [Word(0, 3, "sol"), Word(4, 12, "carretera")]
    assert find_complex_words(words, 3) == [
        Highlight(4, 12, "complex_words", "complex word, 4 syllables")
    ]
    assert find_complex_words(words, 5) == []


def test_stopwords(ht):
    found = {word.lower() for word in spans(ht, "stopwords")}
    assert {"el", "la", "del", "se"} <= found
    assert "informe" not in found


def test_stopwords_list():
    ht = highlight(text, layers="stopwords", stopwords=["INFORME", "cobro"])
    assert spans(ht, "stopwords") == ["informe", "cobro"]


def test_text_in_nfd():
    """A text in NFD gets the fragments of the text in NFC (fold_form)"""

    def fragments(source, **params):
        ht = highlight(source, layers="all", **params)
        return [
            (h.layer, unicodedata.normalize("NFC", ht.text[h.start : h.end]), h.note)
            for h in ht.highlights
        ]

    sample = text + " Después, el niño leyó el análisis del felinólogo según lo previsto."
    nfd = unicodedata.normalize("NFD", sample)
    assert fragments(nfd) == fragments(sample)
    stopwords = ["Después", "según", "niño"]
    assert fragments(nfd, stopwords=stopwords) == fragments(sample, stopwords=stopwords)


def test_rare_words():
    # The words of p_beyond_top10000: no numbers, abbreviations with a period or single letters
    sample = "El Sr. felinólogo examinaba al minino con parsimonia 2020, x-23 y la letra b. ¡Bah!"
    ht = highlight(sample, layers="rare_words")
    assert spans(ht, "rare_words") == ["felinólogo", "minino", "parsimonia", "x-23", "Bah"]
    assert ht.highlights[0].note == "rare word: beyond the top 10000"
    ls = LexicalStats(sample)
    assert len(ht.highlights) == round(ls.p_beyond_top10000 * (ls.n_words - 2))


def test_rare_words_proper_nouns():
    # A proper noun keeps its form, parís, in a Document and in a string
    doc = parse_document("Viajó a París en tren.")
    assert "París" in spans(highlight(doc, layers="rare_words"), "rare_words")
    assert "París" in spans(highlight(doc.text, layers="rare_words"), "rare_words")


def test_verbal_nouns(doc):
    ht = highlight(doc, layers="verbal_nouns")
    assert spans(ht, "verbal_nouns") == ["comisión", "revisión", "eficiencia", "uso"]
    lemmas = [word.lemma for word in doc.words if word.upos == "NOUN"]
    assert StyleStats(doc).verbal_nouns == pytest.approx(100 * 4 / len(lemmas))


def test_verbal_nouns_without_the_lemmas():
    found = highlight(without_lemmas(parse_document(text)), layers="verbal_nouns").highlights
    assert found == highlight(text, layers="verbal_nouns").highlights != ()


def test_compound_prepositions(ht):
    assert spans(ht, "compound_prepositions") == ["a efectos del"]
    (fragment,) = [h for h in ht.highlights if h.layer == "compound_prepositions"]
    assert fragment.note == "compound preposition: «a efectos de»"


def test_cliches(ht):
    assert spans(ht, "cliches") == ["procedió al", "a la mayor brevedad"]
    notes = [h.note for h in ht.highlights if h.layer == "cliches"]
    assert notes == ["cliché: «proceder a»", "cliché: «a la mayor brevedad»"]
    custom = highlight(text, layers="cliches", cliches=["el informe", "hacer una revisión"])
    assert spans(custom, "cliches") == ["El informe", "hacer una revisión"]


def test_cliches_in_context():
    """The layer counts a cliché in its context, as StyleStats"""
    text = "--Sírvase usted. --Hágame usted el favor. Sírvase usted indicarme el camino."
    assert spans(highlight(text, layers="cliches"), "cliches") == ["Sírvase"]
    assert len(StyleStats(text).markers()["cliches"]) == 1


def test_cliches_of_a_set():
    words = [Word(*word) for word in iter_text_words("Se procedió a la revisión.")]
    (fragment,) = find_cliches(words, cliches={"proceder a", "Proceder a", "PROCEDER A"})
    assert fragment.note == "cliché: «PROCEDER A»"


def test_parentheticals(ht):
    assert spans(ht, "parentheticals") == ["Sin embargo"]


def test_parentheticals_set_off():
    """francamente and naturalmente count set off, as in StyleStats, every one without the text"""
    sample = (
        "Reía francamente con todos. Francamente, no lo sé. Tiene el pelo naturalmente rizado."
    )
    ht = highlight(sample, layers="parentheticals")
    assert spans(ht, "parentheticals") == ["Francamente"]
    assert len(ht.highlights) == len(StyleStats(sample).markers()["parentheticals"])
    words = [Word(*word) for word in iter_text_words(sample)]
    assert len(find_parentheticals(words)) == 3


def test_connectors(ht):
    notes = [h.note for h in ht.highlights if h.layer == "connectors"]
    assert "connector «sin embargo»: adversative, secondary" in notes


def test_connectors_split_by_a_mark():
    # a comma before que makes it a word of its own
    ht = highlight("No tire usted así, que se romperá. Así que se fue.", layers="connectors")
    assert [ht.text[h.start : h.end] for h in ht.highlights] == ["Así que"]


def test_connectors_pos():
    # pues tagged as a verb is no connector
    words = [Word(0, 2, "No"), Word(3, 7, "vino"), Word(8, 12, "pues"), Word(13, 19, "llovía")]
    sents = [Sent(0, 20, 4)]
    assert len(find_connector_highlights(words, sents)) == 1
    tagged = [
        word._replace(pos=pos)
        for word, pos in zip(words, ["ADV", "VERB", "VERB", "VERB"], strict=True)
    ]
    assert find_connector_highlights(tagged, sents) == []


def test_connectors_without_a_parse():
    """A document without a parse blocks a connector by its part of speech, as CohesionStats"""
    text = "¡Si ya te lo dije! No sé si vendrá. Sin embargo, llueve."
    words = [Word(*word) for word in iter_text_words(text)]
    doc = _SPANISH.analyzer.annotate(get_document(text))
    highlights = find_connector_highlights(words, [Sent(0, len(text), len(words))], document=doc)
    assert [text[h.start : h.end] for h in highlights] == ["Sin embargo"]


def test_connectors_si_without_a_condition():
    """The layer drops the si of CohesionStats that opens no condition"""
    text = "No sé si vendrá. Si llueve, me quedo. ¡Si ya te lo dije!"
    doc = parse_document(text)
    ht = highlight(doc, layers="connectors")
    assert [(h.start, h.end) for h in ht.highlights] == [(17, 19)]
    assert len(ht.highlights) == len(CohesionStats(doc).connector_spans)
    # A string has the parts of speech of esMorph without a parse for the layer: the si after
    # a verb of a question is dropped as in the parsed Document
    assert highlight(text, layers="connectors").highlights == ht.highlights


def test_passive(doc):
    ht = highlight(doc, layers="passive")
    assert spans(ht, "passive") == ["fue aprobado", "Se revisaron"]
    assert [h.note for h in ht.highlights] == ["passive with ser, no agent", "passive with se"]


def test_passive_with_an_agent():
    ht = highlight("La casa fue construida por los obreros.", layers="passive")
    assert [h.note for h in ht.highlights] == ["passive with ser"]


def test_participle_clauses(doc):
    ht = highlight(doc, layers="participle_clauses")
    assert spans(ht, "participle_clauses") == ["elaborado por la comisión"]
    assert ht.highlights[0].note == "participial clause, 4 words"


def test_gerund_clauses():
    ht = highlight(gerund, layers="gerund_clauses")
    assert spans(ht, "gerund_clauses") == ["analizando con cuidado los datos del proyecto"]


def test_coordinated_clauses_stand_alone():
    doc = parsed(
        ["carta", "escrita", "a", "mano", "y", "firmada", "por", "el", "ministro", "."],
        [0, 1, 4, 2, 6, 2, 9, 9, 6, 1],
        ["root", "acl", "case", "obl", "cc", "conj", "case", "det", "obl", "punct"],
        ["NOUN", "VERB", "ADP", "NOUN", "CCONJ", "VERB", "ADP", "DET", "NOUN", "PUNCT"],
        ["carta", "escribir", "a", "mano", "y", "firmar", "por", "el", "ministro", "."],
        [None, "VerbForm=Part", None, None, None, "VerbForm=Part", None, None, None, None],
    )
    ht = highlight(doc, layers="participle_clauses")
    assert spans(ht, "participle_clauses") == ["escrita a mano", "firmada por el ministro"]
    assert [h.note for h in ht.highlights] == [
        "participial clause, 3 words",
        "participial clause, 4 words",
    ]


def test_participle_used_as_a_noun_is_not_highlighted():
    doc = parsed(
        ["Acompañaban", "a", "los", "heridos", "."],
        [0, 4, 4, 1, 1],
        ["root", "case", "det", "obj", "punct"],
        ["VERB", "ADP", "DET", "VERB", "PUNCT"],
        ["acompañar", "a", "el", "herir", "."],
        [None, None, None, "VerbForm=Part", None],
    )
    assert highlight(doc, layers="participle_clauses").highlights == ()


def test_clauses_of_a_loop():
    # casa construida ayer - a broken parse hangs construida and ayer on each other
    doc = parsed(
        ["casa", "construida", "ayer", "."],
        [0, 3, 2, 1],
        ["root", "acl", "obl", "punct"],
        ["NOUN", "VERB", "ADV", "PUNCT"],
        ["casa", "construir", "ayer", "."],
        [None, "VerbForm=Part", None, None],
    )
    ht = highlight(doc, layers="participle_clauses")
    assert spans(ht, "participle_clauses") == ["construida ayer"]
    assert ht.highlights[0].note == "participial clause, 2 words"


def test_de_chains(doc):
    ht = highlight(doc, layers="de_chains")
    assert spans(ht, "de_chains") == [
        "revisión del aumento de la eficiencia del uso de los recursos"
    ]
    assert ht.highlights[0].note == "chain of 4 complements with de"


def test_de_chains_single_complement():
    ht = highlight("El uso del agua.", layers="de_chains")
    assert ht.counts == {"de_chains": 0}


def test_de_chains_skip_punctuation():
    # The layer counts the chains as calc_de_chains: a quote tagged nmod is no link
    doc = parsed(
        ["uso", "del", "agua", "de", "«", "Bruges"],
        [0, 3, 1, 5, 3, 5],
        ["root", "case", "nmod", "case", "nmod", "flat"],
        ["NOUN", "ADP", "NOUN", "ADP", "PUNCT", "PROPN"],
    )
    assert find_de_chains(doc) == []


def test_split_predicates(doc):
    ht = highlight(doc, layers="split_predicates")
    assert spans(ht, "split_predicates") == ["hacer una revisión"]
    assert ht.highlights[0].note == "split predicate: hacer revisión"


@pytest.mark.parametrize(
    ("sentence", "expected"),
    [
        ("Se revisó el expediente y se archivó el mismo.", ["el mismo"]),
        ("El contrato se firmó y la duración del mismo será de un año.", ["del mismo"]),
        ("Recibimos su reclamación y procederemos a la revisión de la misma.", ["la misma"]),
        ("El paciente ingresó el martes y el mismo fue dado de alta.", ["el mismo"]),
        ("Las bases están publicadas y los aspirantes deben leer las mismas.", ["las mismas"]),
        ("El edificio tiene tres plantas; en la misma hay oficinas.", ["la misma"]),
        ("El edificio tiene tres plantas; en la misma\nhay oficinas.", ["la misma"]),
        ("Se presentó el recurso, pero el mismo parece infundado.", ["el mismo"]),
        # The model tags the verb after la misma as an adjective
        ("Contra la misma cabe recurso de alzada.", ["la misma"]),
        # A clause after a comma explains the noun phrase
        ("Contra la misma, que pone fin a la vía administrativa, cabe recurso.", ["la misma"]),
        ("Se dio traslado del mismo, que deberá ser contestado en diez días.", ["del mismo"]),
        ("La duración del mismo y el precio se publicaron.", ["del mismo"]),
        ("Se archivó el mismo y tres días después se notificó.", ["el mismo"]),
        ("Los socios no tomaron parte en las mismas.", ["las mismas"]),
        ("El mantenimiento del mismo y su reparación corresponden al titular.", ["del mismo"]),
        ("Se recibió el expediente y se encuentra el mismo en tramitación.", ["el mismo"]),
        ("Revisado el vehículo, se encontró el mismo en perfecto estado.", ["el mismo"]),
        ("Recibido el escrito, vuelve el mismo al servicio de origen.", ["el mismo"]),
        ("Se remitió el informe al pleno, que vio el mismo en la sesión.", ["el mismo"]),
        ("Se recibió el recurso y se vio el mismo en la sesión del lunes.", ["el mismo"]),
        # The identity, the emphasis and the adjective are no anaphora
        ("Llegaron el mismo día.", []),
        ("Este informe es el mismo que enviaste ayer.", []),
        ("Los resultados son los mismos.", []),
        ("No parecía la misma.", []),
        # The lemma of the model is the form; that of lemmatize is ser
        ("Siempre serás el mismo.", []),
        ("Los mismos familiares vinieron.", []),
        ("Siguió con la misma amarga ironía.", []),
        # The model leaves the gender of these adjectives out; their noun agrees with the form
        ("Recorrió la misma angosta calle.", []),
        ("Tomó la misma opuesta dirección.", []),
        ("Los dos parecen el mismo.", []),
        ("La situación permanece la misma.", []),
        ("No le creían el mismo.", []),
        ("Si te encuentro la misma, me alegraré.", []),
        ("Seguimos en las mismas, sin noticias del juez.", []),
        ("Y se quedó en las mismas.", []),
        ("Se aplicará el mismo que en el ejercicio anterior.", []),
        # A modifier coordinated with mismo before their noun, not a new noun phrase
        ("Podrán participar los funcionarios de la misma o superior categoría.", []),
        ("Los trabajadores que se encuentren en la misma o parecida situación cobrarán.", []),
        ("Se trasladarán a la misma u otra sede.", []),
        ("Lo mismo ocurre con los demás.", []),
        ("Ella misma firmó el contrato.", []),
        ("Del mismo modo, los vecinos protestaron.", []),
        ("—El mismo.", []),
    ],
)
def test_anaphoric_mismo(sentence, expected):
    ht = highlight(sentence, layers="anaphoric_mismo")
    assert spans(ht, "anaphoric_mismo") == expected
    assert [highlight.note for highlight in ht.highlights] == [
        f"anaphoric {phrase}" for phrase in expected
    ]


@pytest.mark.parametrize(
    ("pos", "expected"),
    [
        ("VERB", True),
        ("NOUN", False),
        ("PROPN", False),
        ("ADJ", False),
        ("NUM", False),
        ("PRON", False),
    ],
)
def test_anaphoric_mismo_attached_to_its_article(pos, expected):
    """A mismo the model attaches to its article heads a noun phrase when no noun, adjective,
    numeral or pronoun follows it in its sentence"""
    doc = parsed(
        ["en", "la", "misma", "hay", ".", "Casa", "nueva"],
        [2, 4, 2, 0, 4, 0, 1],
        ["case", "obl", "det", "root", "punct", "root", "amod"],
        ["ADP", "DET", "DET", pos, "PUNCT", "NOUN", "ADJ"],
        sentence_starts=(0, 5),
    )
    assert is_anaphoric_mismo(get_tree(doc).words[2]) is expected
    if expected:
        assert [(h.start, h.end, h.note) for h in find_anaphoric_mismo(doc)] == [
            (3, 11, "anaphoric la misma")
        ]


@pytest.mark.parametrize(("gender", "expected"), [("Masc", True), ("Fem", False)])
def test_anaphoric_mismo_before_an_adjective(gender, expected):
    """An adjective after a mismo attached to its article goes on its noun phrase when the
    noun of the adjective agrees with the form; otherwise it is a verb the tagger misread
    (contra la misma cabe recurso)"""
    doc = parsed(
        ["Contra", "la", "misma", "cabe", "recurso"],
        [2, 5, 2, 5, 0],
        ["case", "obl", "det", "amod", "root"],
        ["ADP", "DET", "DET", "ADJ", "NOUN"],
        feats=[None, None, None, None, f"Gender={gender}|Number=Sing"],
    )
    assert is_anaphoric_mismo(get_tree(doc).words[2]) is expected


def test_anaphoric_mismo_without_a_parse():
    """A Document of the segmenter alone has no anaphora; the layer asks for its parse, as the
    other syntactic layers"""
    document = get_document("se archivó el mismo")
    with pytest.raises(SourceError, match=r"parse_document$"):
        find_anaphoric_mismo(document)
    assert not any(is_anaphoric_mismo(word) for word in get_tree(document).words)


@pytest.mark.parametrize("finder", SYNTAX_FINDERS.values(), ids=SYNTAX_FINDERS.keys())
def test_syntax_finders_without_a_parse(finder):
    """A syntactic finder asks for the parse of a Document of the segmenter alone, as its
    docstring says"""
    with pytest.raises(SourceError, match=r"parse_document$"):
        finder(get_document("La casa fue construida."))
    with pytest.raises(SourceTypeError, match=r"parse_document$"):
        finder("La casa fue construida.")
    assert "SourceError: If the document has no dependency parse" in finder.__doc__


def test_anaphoric_mismo_at_the_end_of_its_sentence():
    """Nothing follows the form in its sentence; the noun of the next one does not count"""
    doc = parsed(
        ["vi", "la", "misma", ".", "Casa", "nueva"],
        [0, 1, 2, 1, 0, 1],
        ["root", "obj", "det", "punct", "root", "amod"],
        ["VERB", "DET", "DET", "PUNCT", "NOUN", "ADJ"],
        sentence_starts=(0, 4),
    )
    words = get_tree(doc).words
    assert [word.form for word in words if is_anaphoric_mismo(word)] == ["misma"]


def test_document_long_sents():
    ht = highlight(parse_document(long_sent), layers="long_sents")
    assert ht.counts == {"long_sents": 1}


def test_document_text_layers(doc):
    for layer in ("complex_words", "compound_prepositions", "cliches", "parentheticals"):
        assert spans(highlight(doc, layers=layer), layer) == spans(
            highlight(text, layers=layer), layer
        )


def test_alliteration():
    ht = highlight("Boga y boga en el lago. Deje la abeja.", layers="alliteration")
    assert spans(ht, "alliteration") == ["Boga y boga en el lago", "Deje la abeja"]
    assert [h.note for h in ht.highlights] == [
        "alliteration on /g/ (g, gu)",
        "alliteration on /x/ (j, g)",
    ]
    # Machado: en and la neither break nor continue the run, nieve holds b in its v
    machado = (
        "El cierzo corre por el campo yerto alborotando en blancos torbellinos "
        "la nieve silenciosa."
    )
    ht = highlight(machado, layers="alliteration")
    assert spans(ht, "alliteration") == ["alborotando en blancos torbellinos la nieve"]
    # a sound written with its own letter has no spellings in the note
    ht = highlight(
        "Ala aleve del leve abanico.", layers="alliteration", alliteration_threshold=0.01
    )
    assert "alliteration on /l/" in [h.note for h in ht.highlights]


def test_alliteration_within_sentences():
    sample = "Boga. Boga."
    ht = highlight(sample, layers="alliteration", alliteration_threshold=0.5)
    assert ht.counts == {"alliteration": 0}
    # without the sentences, b and g repeat across the period
    words = [Word(start, end, word) for start, end, word in iter_text_words(sample)]
    assert len(find_alliteration(words, threshold=0.5)) == 2


def test_alliteration_threshold():
    sample = "La luz del sol llena la sala."
    strict = highlight(sample, layers="alliteration").counts["alliteration"]
    loose = highlight(sample, layers="alliteration", alliteration_threshold=0.5)
    assert loose.counts["alliteration"] > strict


def test_calc_alliteration_runs():
    # de is too short to break the run, the sounds count and not the letters: casa, queso and
    # fresco repeat k, 0.148 · 0.148 · 0.214 = 0.0047
    assert calc_alliteration_runs(["casa", "de", "queso", "fresco"], threshold=0.01) == [
        (0, 4, "k")
    ]
    assert calc_alliteration_runs(["casa", "de", "queso", "fresco"]) == []
    # two words are 0.022 for k and 0.08 for s: several sounds of one run
    assert calc_alliteration_runs(["casa", "queso"], threshold=0.01) == []
    assert calc_alliteration_runs(["casa", "queso"], threshold=0.5) == [(0, 2, "k"), (0, 2, "s")]


def test_calc_alliteration_runs_skips_the_stopwords():
    # que neither breaks nor continues a run of k
    assert calc_alliteration_runs(["que", "hacía", "y", "de", "que", "aquel"]) == []
    words = ["casa", "que", "con", "queso", "fresco"]
    assert calc_alliteration_runs(words, threshold=0.01) == [(0, 5, "k")]


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("cantaban", "k a n t a"),
        ("casas", "k a s a"),
        # the transcriptions are compared, so the letters at the cut keep their sound
        ("hacía", "a θ"),
        ("cogió", "k o x"),
        ("aquella", "a k e"),
        ("seguía", "s e g i"),
        # a suppletive form keeps the whole word
        ("fue", "f u e"),
        ("quiero", "k i e r o"),
    ],
)
def test_get_stem_sounds(word, expected):
    assert get_stem_sounds(word) == tuple(expected.split())


def test_to_html(ht):
    markup = ht.to_html()
    assert markup.startswith('<div class="ests-highlight"><style>')
    assert '<div class="ests-highlight-legend">' in markup
    assert 'title="cliché: «a la mayor brevedad»"' in markup
    assert ht._repr_html_() == markup


def test_to_html_without_legend_and_css(ht):
    markup = ht.to_html(legend=False, css=False)
    assert "<style>" not in markup
    assert "ests-highlight-legend" not in markup


def test_to_html_escaping():
    markup = highlight("El <gato> & el perro\nduermen.", layers="stopwords").to_html()
    assert "&lt;gato&gt; &amp;" in markup
    assert "&#10;" in markup
    # A line break of Windows or of an old Mac is one break too
    for text in ("El gato\r\nduerme.\rEl perro\n", "El gato\nduerme.\nEl perro\n"):
        markup = highlight(text, layers="stopwords").to_html()
        assert "\r" not in markup
        assert markup.count("&#10;") == 3


def test_css_paints_the_stopwords_first():
    # the densest layer comes first, so that every other background covers it
    backgrounds = [
        line.split()[0].removeprefix(".ests-hl-")
        for line in HighlightedText.css().splitlines()
        if line.startswith(".ests-hl-") and "background" in line
    ]
    assert backgrounds[:2] == ["long_sents", "stopwords"]
    ht = highlight(text, layers=["stopwords", "compound_prepositions"])
    markup = ht.to_html(legend=False, css=False)
    assert '<span class="ests-hl ests-hl-compound_prepositions ests-hl-stopwords"' in markup


def test_to_html_title():
    ht = highlight('Él dijo "sí".', layers="cliches", cliches=["dijo"])
    assert 'title="cliché: «dijo»"' in ht.to_html()


def test_to_html_nested_classes(doc):
    markup = highlight(doc, layers=["complex_words", "verbal_nouns"]).to_html(legend=False)
    assert 'class="ests-hl ests-hl-complex_words ests-hl-verbal_nouns"' in markup


@pytest.mark.parametrize(
    ("call", "error"),
    [
        (lambda: calc_alliteration_runs(["casa", "cosa"], threshold=0), ParameterError),
        (lambda: calc_alliteration_runs(["casa", "cosa"], threshold=1.5), ParameterError),
        (lambda: calc_alliteration_runs("casa cosa"), SourceTypeError),
        (lambda: find_long_sents([], 0), ParameterError),
        (lambda: find_complex_words([], 0), ParameterError),
        (lambda: find_alliteration([], threshold=2), ParameterError),
        (lambda: find_stopwords([], stopwords="de"), SourceTypeError),
        (lambda: find_stopwords([], stopwords=[1]), SourceTypeError),
        (lambda: find_cliches([], cliches="proceder a"), SourceTypeError),
        (lambda: find_phrase_highlights([], "en vez de", "cliches", "cliché"), SourceTypeError),
        (lambda: get_stem_sounds(1), SourceTypeError),
        (lambda: find_connector_highlights([], [], text=1), SourceTypeError),
    ],
)
def test_errors_of_the_finders(call, error):
    with pytest.raises(error):
        call()
