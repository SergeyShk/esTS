import unicodedata
from math import isnan
from typing import ClassVar

import pytest
from anyts.document import get_tree

from ests import MorphStats
from ests.constants import MORPHOLOGY_FEATURES, MORPHOLOGY_MARKERS_DESC, MORPHOLOGY_STATS_DESC
from ests.exceptions import SourceError, SourceTypeError, UnknownStatError
from ests.morph_stats import is_auxiliary, is_diminutive
from ests.utils import _annotate_text, get_document, parse_document

TEXT = (
    "El gato duerme en la ventana mientras los niños juegan. "
    "Si tuviera tiempo, leería el libro que me recomendaste ayer, pero no lo tengo. "
    "Ella está cansada y él es alto, aunque hable rápidamente."
)


@pytest.fixture(scope="module")
def ms():
    return MorphStats(TEXT)


@pytest.fixture(scope="module")
def short():
    return MorphStats("Los niños juegan alegremente")


def test_words(short):
    assert short.words == ("Los", "niños", "juegan", "alegremente")


def test_lemmas(short):
    assert short.lemmas == ("el", "niño", "jugar", "alegremente")


def test_tags(short):
    assert short.tags == (
        "Definite=Def|Gender=Masc|Number=Plur|PronType=Art",
        "Gender=Masc|Number=Plur",
        "Mood=Ind|Number=Plur|Person=3|Tense=Pres|VerbForm=Fin",
        "_",
    )


def test_pos(short):
    assert short.pos == ("DET", "NOUN", "VERB", "ADV")


def test_polite():
    ms = MorphStats("Pase usted primero")
    assert "Form" in ms.polite


def test_features(short):
    assert short.number == ("Plur", "Plur", "Plur", None)
    assert short.person == (None, None, "3", None)
    assert short.definite == ("Def", None, None, None)
    assert short.gender == ("Masc", "Masc", None, None)
    assert short.mood == (None, None, "Ind", None)
    assert short.tense == (None, None, "Pres", None)
    assert short.verb_form == (None, None, "Fin", None)
    assert short.pron_type == ("Art", None, None, None)


@pytest.mark.parametrize("stat", MORPHOLOGY_FEATURES)
def test_feature_length(ms, stat):
    assert len(getattr(ms, stat)) == len(ms.words)


@pytest.mark.parametrize(
    ("text", "stat", "expected"),
    [
        ("No lo sé", "polarity", "Neg"),
        ("Es mi libro", "poss", "Yes"),
        ("Se lava las manos", "reflex", "Yes"),
        ("Compré dos libros", "num_type", "Card"),
        ("Es el mejor libro", "degree", "Cmp"),
        ("Es un libro buenísimo", "degree", "Abs"),
        ("Ella lo ve", "case", "Acc"),
        ("Ese libro es mío", "pron_type", "Dem"),
        ("Algunos libros son tuyos", "pron_type", "Ind"),
    ],
)
def test_feature_values(text, stat, expected):
    assert expected in getattr(MorphStats(text), stat)


def test_multiple_values():
    assert "Acc,Nom" in MorphStats("Usted lo ve").case


def test_punctuations_and_symbols_dropped():
    ms = MorphStats("El 50 % de los libros, ¡vaya!")
    assert ms.words == ("El", "50", "de", "los", "libros", "vaya")


def test_document_source(ms):
    """A Document of parse_document has the analyses of esMorph, as a string"""
    assert MorphStats(parse_document(TEXT)).tags == ms.tags
    assert MorphStats("No sé qué quieres").pron_type == (None, None, "Int", None)


def test_text_in_nfd():
    """A text in NFD gives the statistics of the text in NFC (fold_form)"""
    text = "Dámelo, que el cafecito está frío; se lo dijo ayer y pasábase la mañana leyéndolo."
    nfd = MorphStats(unicodedata.normalize("NFD", text))
    assert nfd.get_stats() == MorphStats(text).get_stats()
    assert nfd.get_markers() == pytest.approx(MorphStats(text).get_markers(), nan_ok=True)


@pytest.mark.parametrize("source", [1, ["El", "gato"], None])
def test_source_type_error(source):
    with pytest.raises(SourceTypeError):
        MorphStats(source)


@pytest.mark.parametrize("source", ["", "   ", "¡¿...!", get_document("¡¿...!"), get_document("")])
def test_source_without_words(source):
    with pytest.raises(SourceError, match="no words"):
        MorphStats(source)


def test_source_without_annotation():
    with pytest.raises(SourceError, match="parts of speech"):
        MorphStats(get_document("Los niños juegan"))


def test_get_stats_all(ms):
    assert tuple(ms.get_stats()) == tuple(MORPHOLOGY_STATS_DESC)


def test_get_stats_selected(short):
    assert short.get_stats("pos", "number") == {
        "pos": {"DET": 1, "NOUN": 1, "VERB": 1, "ADV": 1},
        "number": {"Plur": 3, None: 1},
    }


def test_get_stats_filter_none(short):
    assert short.get_stats("number", filter_none=True) == {"number": {"Plur": 3}}


def test_get_stats_counts_words(ms):
    assert sum(ms.get_stats("pos")["pos"].values()) == len(ms.words)


def test_get_stats_flat(short):
    assert short.get_stats("number", flat=True) == {"number_Plur": 3}
    frame = short.to_dataframe()
    assert frame.shape[0] == 1 and frame.loc[0, "pos_NOUN"] == 1


def test_describe(short):
    assert all(short.describe(stat) is None for stat in MORPHOLOGY_STATS_DESC)
    assert all(short.describe(column) is None for column in short.to_dataframe())
    with pytest.raises(UnknownStatError):
        short.describe("lemma")


def test_messages_of_a_subclass():
    class Translated(MorphStats):
        messages: ClassVar = {**MorphStats.messages, "no_pos": "Sin categorías"}

    with pytest.raises(SourceError, match=r"^Sin categorías$"):
        Translated(get_document("Los niños juegan"))


def test_get_stats_unknown():
    with pytest.raises(UnknownStatError, match="lemma"):
        MorphStats("Los niños juegan").get_stats("lemma")


def test_explain_text(short):
    assert short.explain_text("pos", "mood") == (
        ("Los", {"pos": "DET", "mood": None}),
        ("niños", {"pos": "NOUN", "mood": None}),
        ("juegan", {"pos": "VERB", "mood": "Ind"}),
        ("alegremente", {"pos": "ADV", "mood": None}),
    )


def test_explain_text_filter_none(short):
    assert short.explain_text("pos", "mood", filter_none=True)[0] == ("Los", {"pos": "DET"})


def test_explain_text_all(ms):
    explained = ms.explain_text()
    assert len(explained) == len(ms.words)
    assert tuple(explained[0][1]) == tuple(MORPHOLOGY_STATS_DESC)


def test_explain_text_unknown(short):
    with pytest.raises(UnknownStatError, match="tags"):
        short.explain_text("tags")


def test_markers(ms):
    markers = ms.get_markers()
    assert tuple(markers) == tuple(MORPHOLOGY_MARKERS_DESC)
    assert markers["p_indicative"] == pytest.approx(6 / 9)
    assert markers["p_subjunctive"] == pytest.approx(2 / 9)
    assert markers["p_conditional"] == pytest.approx(1 / 9)
    assert markers["p_ser"] == pytest.approx(0.5)
    assert markers["p_mente_adverbs"] == pytest.approx(1 / 3)


def test_markers_moods_sum_to_one(ms):
    markers = ms.get_markers()
    assert sum(markers[marker] for marker in ("p_indicative", "p_subjunctive")) + sum(
        markers[marker] for marker in ("p_conditional", "p_imperative")
    ) == pytest.approx(1)


@pytest.mark.parametrize("source", [str, parse_document])
def test_markers_clitics(source):
    """A verb with enclitics and one after proclitics, in a string and in a Document alike"""
    text = "Dámelo ya, que no se lo dije y quiero leerlo hallándose escrito."
    markers = MorphStats(source(text)).get_markers()
    # da, dije, quiero, leer, hallando (escrito is an adjective): three with enclitics, one
    # after proclitics
    assert markers["p_enclitics"] == pytest.approx(3 / 5)
    assert markers["p_proclitics"] == pytest.approx(1 / 5)


@pytest.mark.parametrize("source", [str, parse_document])
def test_markers_enclitics_split_by_the_segmenter(source):
    """Imperatives and infinitives that anySeg splits and esMorph alone would not"""
    text = "Dale el libro. Date prisa. ¡Cállate! Dinos la verdad. Fue a buscarla."
    assert MorphStats(source(text)).get_markers()["p_enclitics"] == pytest.approx(5 / 6)


def test_markers_clitics_of_the_subjunctive_in_se():
    """The imperfect subjunctive in -se is one word, no verb with an enclitic"""
    markers = MorphStats("Si hablase y comiese más, se quedase.").get_markers()
    assert markers["p_enclitics"] == 0.0
    assert markers["p_proclitics"] == pytest.approx(1 / 3)


def test_markers_non_finite():
    markers = MorphStats("Quiero leer un libro escrito cantando").get_markers()
    assert markers["p_infinitive"] == pytest.approx(1 / 3)
    assert markers["p_gerund"] == pytest.approx(1 / 3)
    assert markers["p_indicative"] == pytest.approx(1)


def test_markers_adjectival_participle_ignored():
    ms = MorphStats("La casa blanca está pintada")
    assert "Part" in ms.verb_form
    assert ms.get_markers()["p_participle"] == 0


def test_markers_verbal_participle_counted():
    ms = MorphStats("He leído el libro")
    assert ms.get_markers()["p_participle"] == pytest.approx(0.5)


@pytest.mark.parametrize(
    ("text", "marker"),
    [
        ("La casa blanca", "p_indicative"),
        ("La casa blanca", "p_infinitive"),
        ("Los niños juegan", "p_ser"),
        ("Los niños juegan", "p_mente_adverbs"),
    ],
)
def test_markers_without_base(text, marker):
    assert isnan(MorphStats(text).get_markers()[marker])


@pytest.mark.parametrize(
    "text",
    [
        "El libro fue escrito por Cervantes y ha sido leído por todos",
        "Ella está cantando y él está comiendo",
    ],
)
def test_markers_auxiliaries_are_not_copulas(text):
    ms = MorphStats(text)
    assert "ser" in ms.lemmas or "estar" in ms.lemmas
    assert isnan(ms.get_markers()["p_ser"])


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("El proyecto es financiado por el estado", None),
        ("El libro fue escrito por Cervantes", None),
        ("La puerta está cerrada", 0.0),
        ("Ella es alta pero está cansada", 0.5),
    ],
)
def test_markers_passive_auxiliary_is_not_a_copula(text, expected):
    value = MorphStats(text).get_markers()["p_ser"]
    assert isnan(value) if expected is None else value == expected


@pytest.mark.parametrize("text", ["Así está\n\nCantando llegó el día", "Ya lo sé, así es"])
def test_auxiliary_within_its_sentence(text):
    """A copula at the end of a sentence or of the text is no auxiliary of the next verb form"""
    tree = get_tree(_annotate_text(text))
    assert not any(is_auxiliary(word) for word in tree.words)


def test_auxiliary_before_an_adverb():
    """Adverbs may stand between the copula and the verb form it makes a passive or a
    progressive with"""
    tree = get_tree(
        _annotate_text("El proyecto fue ayer aprobado y el niño está siempre cantando.")
    )
    assert [word.form for word in tree.words if is_auxiliary(word)] == ["fue", "está"]


def test_source_without_lemmas():
    document = _annotate_text("Los niños juegan")
    document.set_columns(lemma=[None] * len(document.words))
    with pytest.raises(SourceError, match="no lemmas"):
        MorphStats(document)


@pytest.mark.parametrize("source", [str, parse_document])
def test_markers_diminutives(source):
    """The diminutives among the nouns, adjectives and adverbs; a form of its own in the
    dictionary is none"""
    text = "El gatito durmió un poquito en el bolsillo de la abuelita. Ahorita viene."
    # gatito, poquito, abuelita, ahorita of gatito, poquito, bolsillo, abuelita, ahorita
    assert MorphStats(source(text)).get_markers()["p_diminutives"] == pytest.approx(4 / 5)
    assert isnan(MorphStats("Ella viene.").get_markers()["p_diminutives"])


def test_is_diminutive():
    tree = get_tree(_annotate_text("La casita del cigarrillo y el tomillo, un granito de arena."))
    assert [word.form for word in tree.words if is_diminutive(word)] == ["casita"]


def test_markers_copulas():
    assert MorphStats("Ella es alta pero hoy está cansada").get_markers()["p_ser"] == 0.5


def test_markers_ser_without_parse():
    """The auxiliaries are found by the morphology, so a Document without a parse has p_ser"""
    document = _annotate_text("Ella es alta pero hoy está cansada")
    assert not any(document.column("head"))
    assert MorphStats(document).get_markers()["p_ser"] == 0.5


def test_print_stats(short, capsys):
    short.print_stats("pos")
    assert capsys.readouterr().out == (
        "-------------Part of speech-------------\n"
        "Determiner                    |    1     \n"
        "Noun                          |    1     \n"
        "Verb                          |    1     \n"
        "Adverb                        |    1     \n"
        "\n"
    )


def test_print_stats_filter_none(short, capsys):
    short.print_stats("number", filter_none=True)
    assert "Unknown" not in capsys.readouterr().out


@pytest.mark.parametrize(
    ("text", "stat", "expected"),
    [
        ("Usted lo ve", "case", "Accusative / Nominative"),
    ],
)
def test_print_stats_combined_value(text, stat, expected, capsys):
    MorphStats(text).print_stats(stat, filter_none=True)
    assert expected in capsys.readouterr().out


def test_print_stats_unknown_value(short, capsys):
    ms = MorphStats("Los niños juegan")
    ms.number = ("Dual",) * len(ms.words)
    ms.print_stats("number")
    assert "Dual" in capsys.readouterr().out


def test_print_stats_all(ms, capsys):
    ms.print_stats()
    out = capsys.readouterr().out
    assert all(str(desc["name"]) in out for desc in MORPHOLOGY_STATS_DESC.values())


def test_print_stats_unknown(short):
    with pytest.raises(UnknownStatError):
        short.print_stats("tags")


def test_print_markers(short, capsys):
    short.print_markers()
    out = capsys.readouterr().out.splitlines()
    assert [part.strip() for part in out[0].split("|")] == ["Marker", "Value"]
    assert out[2] == "Indicative among the finite forms                   |   1.00   "
    assert out[-1] == "Diminutives among the nouns, adjectives and adverbs |   0.00   "
    assert out[-2] == "Adverbs in -mente among the adverbs                 |   1.00   "
    assert out[-3] == "ser among the copulas ser and estar                 |   nan    "


def test_multiple_values_of_a_feature():
    """A feature of several values of the annotation is kept whole, as in the core"""
    document = get_document("usted ve")
    document.set_columns(
        upos=["PRON", "VERB"],
        lemma=["usted", "ver"],
        feats=["Case=Acc,Nom|Number=Sing|Person=3|PronType=Prs", "Mood=Ind|VerbForm=Fin"],
    )
    ms = MorphStats(document)
    assert ms.case == ("Acc,Nom", None)
    assert ms.tags[0] == "Case=Acc,Nom|Number=Sing|Person=3|PronType=Prs"
    assert ms.lemmas == ("usted", "ver")


def test_markers_of_a_feature_of_several_values():
    """A mood or a form of several values counts in the share of each, over the words"""
    document = get_document("sea ve salir")
    document.set_columns(
        upos=["AUX", "VERB", "VERB"],
        lemma=["ser", "ver", "salir"],
        feats=["Mood=Ind,Sub|VerbForm=Fin", "Mood=Ind|VerbForm=Fin", "VerbForm=Fin,Inf"],
    )
    markers = MorphStats(document).get_markers()
    assert markers["p_indicative"] == 2 / 3
    assert markers["p_subjunctive"] == 1 / 3
    assert markers["p_infinitive"] == 1 / 3


def test_analyze_of_another_source(short):
    """analyze parses a string and leaves the statistics of the object as they are"""
    lemmas, pos = short.lemmas, short.pos
    words = short.analyze("El perro ladra.")
    assert [word.word for word in words] == ["El", "perro", "ladra"]
    assert all(word.pos for word in words)
    assert (short.lemmas, short.pos) == (lemmas, pos)
    assert short.get_markers() == MorphStats(" ".join(short.words)).get_markers()
