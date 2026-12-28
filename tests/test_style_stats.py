import os
import subprocess
import sys
import unicodedata
from math import isnan

import numpy as np
import pandas as pd
import pytest

from ests import StyleStats, WordsExtractor
from ests.constants import (
    COMPOUND_PREPOSITIONS,
    OFFICIALESE_CLICHES,
    PARENTHETICALS,
    STOPWORDS,
    STYLE_STATS_DESC,
)
from ests.exceptions import SourceError, SourceTypeError
from ests.style_stats import (
    calc_academic_nausea,
    calc_classic_nausea,
    calc_keyword_density,
    calc_parentheticals,
    calc_phrase_density,
    calc_spam,
    calc_verbal_nouns,
    calc_water,
    calc_zipf_naturalness,
    expand_phrases,
    find_nausea_words,
    find_parentheticals,
    is_cliche_in_context,
    is_parenthetical,
    is_stopword,
    noun_lemmas,
)
from ests.utils import get_document, parse_document

text = (
    "La revisión de los expedientes se hizo durante el mes de marzo. Sin embargo, el "
    "nombramiento de la comisión no llegó hasta abril, es decir, después de la votación. "
    "Por ejemplo, el uso de los datos exigió una nueva revisión."
)
# 12 words, 9 word types, the frequency spectrum {1: 6, 2: 3}
riddle = (
    "tres", "tristes", "tigres", "tragaban", "trigo", "en", "un", "trigal",
    "en", "tres", "tristes", "trastos",
)  # fmt: skip
riddle_text = "Tres tristes tigres tragaban trigo en un trigal, en tres tristes trastos"
# 33 words: the prepositions a efectos del, en el marco de, conforme al; the clichés se
# procedió a, a la mayor brevedad, dio cumplimiento; the parenthetical no obstante
officialese = (
    "A efectos del cobro, se procedió a la revisión del expediente en el marco de la ley. "
    "No obstante, conforme al reglamento, la comisión dio cumplimiento a la resolución "
    "a la mayor brevedad."
)


@pytest.fixture(scope="module")
def ss():
    return StyleStats(text)


def test_init_value_error():
    with pytest.raises(SourceError):
        StyleStats("¿? ...")
    with pytest.raises(ValueError):
        StyleStats(text, top_n=0)


@pytest.mark.parametrize("source", [666, ["a", "b"], {"a": "b"}])
def test_init_type_error(source):
    with pytest.raises(TypeError):
        StyleStats(source)


def test_init_lists_as_a_string():
    # A string would be taken letter by letter
    with pytest.raises(TypeError, match="stopwords must be a list of strings"):
        StyleStats(text, stopwords="de la")
    with pytest.raises(TypeError, match="cliches must be a list of strings"):
        StyleStats(text, cliches="a la mayor brevedad")


def test_init_document():
    assert StyleStats(riddle_text).words == riddle
    assert StyleStats(get_document(riddle_text)).words == riddle
    stats = StyleStats(parse_document(text)).get_stats()
    assert stats == StyleStats(text).get_stats()


def test_init_lexemes():
    ss = StyleStats(text, words_extractor=WordsExtractor(use_lexemes=True, lowercase=True))
    assert ss.forms == StyleStats(text).forms
    assert ss.spam > StyleStats(text).spam


def test_document_with_an_extractor():
    # The extractor takes the text of the Document; the nouns still come from its parse
    lemmas = WordsExtractor(use_lexemes=True, lowercase=True)
    document = parse_document("Se procedió a la revisión de los proyectos.")
    ss = StyleStats(document, words_extractor=lemmas)
    assert ss.words == lemmas.extract(document.text)
    assert ss.markers()["verbal_nouns"] == ("revisión",)


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("y", True),
        ("no", True),
        ("jamás", True),
        ("de", True),
        ("Él", True),
        ("aquel", True),
        ("cuyo", True),
        ("aquí", True),
        ("dónde", True),
        ("á", True),
        ("ay", True),
        ("finalmente", True),
        ("gato", False),
        ("rápidamente", False),
        ("leer", False),
        ("100", False),
    ],
)
def test_is_stopword(word, expected):
    assert is_stopword(word) is expected


def test_text_in_nfd():
    """A text in NFD matches the lists in NFC (fold_form): the stopwords of the words of an
    extractor and the nouns of the markers"""
    sample = text + " ¿Dónde está él? Aquí."
    nfd = unicodedata.normalize("NFD", sample)
    for extractor in (None, WordsExtractor()):
        stats = StyleStats(nfd, words_extractor=extractor).get_stats()
        assert stats == StyleStats(sample, words_extractor=extractor).get_stats()
    assert StyleStats(nfd).markers() == StyleStats(sample).markers()
    assert is_stopword(unicodedata.normalize("NFD", "Dónde"))


def test_stopwords_are_lower_case():
    assert all(word == word.lower() for word in STOPWORDS)


def test_classic_nausea(ss):
    assert calc_classic_nausea(riddle) == pytest.approx(2**0.5)
    assert ss.classic_nausea == pytest.approx(ss.words.count("de") ** 0.5)
    assert calc_classic_nausea([]) == 0.0


def test_academic_nausea():
    # The stopwords en, en, un are left out of the most frequent words, not of the text
    assert calc_academic_nausea(riddle, top_n=1) == pytest.approx(100 * 2 / 12)
    assert calc_academic_nausea(riddle, top_n=3) == pytest.approx(100 * 5 / 12)
    assert calc_academic_nausea(riddle, top_n=100) == pytest.approx(100 * 9 / 12)
    assert calc_academic_nausea(riddle, top_n=100, stopwords=[]) == 100.0
    assert StyleStats(riddle_text, top_n=3).academic_nausea == pytest.approx(100 * 5 / 12)
    assert calc_academic_nausea([], top_n=3) == 0.0


def test_find_nausea_words():
    assert find_nausea_words(riddle, top_n=3) == {"tres": 2, "tristes": 2, "tigres": 1}
    # A list of stopwords is compared in any case and replaces is_stopword
    assert find_nausea_words(riddle, top_n=2, stopwords=["TRES", "Tristes"]) == {
        "en": 2,
        "tigres": 1,
    }
    assert find_nausea_words([], top_n=3) == {}


def test_nausea_words():
    ss = StyleStats(riddle_text, top_n=2, nausea_stopwords={"tres"})
    assert ss.nausea_stopwords == ("tres",)
    assert ss.nausea_words() == {"tristes": 2, "en": 2}
    assert ss.academic_nausea == pytest.approx(100 * 4 / 12)
    # The stopwords of the water stay apart
    assert StyleStats(riddle_text, stopwords=["tres"], top_n=2).nausea_words() == {
        "tres": 2,
        "tristes": 2,
    }


def test_water(ss):
    # stopwords: en x2, un
    assert calc_water(riddle) == pytest.approx(100 * 3 / 12)
    assert calc_water(riddle, stopwords=["en", "tres"]) == pytest.approx(100 * 4 / 12)
    assert calc_water(riddle, stopwords=["EN"]) == pytest.approx(100 * 2 / 12)
    assert calc_water(riddle, stopwords=[]) == 0.0
    assert StyleStats(riddle_text, stopwords=["tres"]).water == pytest.approx(100 * 2 / 12)
    n_stopwords = sum(1 for word in ss.words if is_stopword(word))
    assert ss.water == pytest.approx(100 * n_stopwords / len(ss.words))


def test_spam(ss):
    assert calc_spam(riddle) == pytest.approx(100 * 3 / 12)
    assert calc_spam(["a", "b", "c"]) == 0.0
    assert calc_spam(["a", "a", "a"]) == pytest.approx(200 / 3)
    assert ss.spam == pytest.approx(100 * (1 - len(set(ss.words)) / len(ss.words)))


def test_zipf_naturalness():
    # rank 2 has the frequency 2 against the ideal 1: the deviation is 1
    assert calc_zipf_naturalness(riddle) == 0.0
    assert calc_zipf_naturalness(["a"] * 12 + ["b"] * 6 + ["c"] * 4 + ["d"] * 3) == 100.0
    assert calc_zipf_naturalness(["a"] * 6 + ["b"] * 6 + ["c"] * 6 + ["d"] * 6) == 0.0
    # frequencies 3 and 1 on the ranks 2 and 3 against the ideal 2 and 4/3: deviations 1/2 and 1/4
    assert calc_zipf_naturalness(["a"] * 4 + ["b"] * 3 + ["c"]) == pytest.approx(
        100 * (1 - (1 / 2 + 1 / 4) / 2)
    )
    # integer deviations 5, 13, 3 and 1 against the span of 44: exactly the norm of 50%
    exact = ["a"] * 11 + ["b"] * 8 + ["c"] * 8 + ["d"] * 2 + ["e"] * 2
    assert calc_zipf_naturalness(exact, top_n=5) == 50.0
    # no ranks to compare: hapaxes alone, one word type, top_n below 2
    assert isnan(calc_zipf_naturalness(["a", "b", "c"]))
    assert isnan(calc_zipf_naturalness(["a", "a", "a"]))
    assert isnan(calc_zipf_naturalness(riddle, top_n=1))
    assert isnan(calc_zipf_naturalness([]))
    assert isnan(StyleStats(riddle_text, top_n=1).zipf_naturalness)


def test_keyword_density():
    assert calc_keyword_density(riddle, ["tres", "tres tristes", "TRIGO en", "perro", ""]) == {
        "tres": pytest.approx(100 * 2 / 12),
        "tres tristes": pytest.approx(100 * 2 / 12),
        "TRIGO en": pytest.approx(100 / 12),
        "perro": 0.0,
        "": 0.0,
    }
    # occurrences of a phrase may overlap
    assert calc_keyword_density(["a", "a", "a"], ["a a"]) == {"a a": pytest.approx(200 / 3)}
    assert StyleStats(riddle_text).keyword_density("trigo") == {"trigo": pytest.approx(100 / 12)}


def test_verbal_nouns(ss):
    assert calc_verbal_nouns(["revisión", "proyecto", "nombramiento", "casa"]) == 50.0
    assert calc_verbal_nouns(noun_lemmas(parse_document(text))) == ss.verbal_nouns
    with pytest.raises(SourceTypeError):
        noun_lemmas(text)
    assert calc_verbal_nouns(["uso", "viaje", "Aprendizaje"]) == 100.0
    # The frequent nouns of other origins are excluded, the rarer ones are not
    assert calc_verbal_nouns(["ciencia", "Ocasión", "vocación"]) == pytest.approx(100 / 3)
    # A lemma in NFD matches the suffixes and the lemmas in NFC (fold_form)
    nfd = [unicodedata.normalize("NFD", lemma) for lemma in ("revisión", "envío")]
    assert calc_verbal_nouns(nfd) == 100.0
    assert isnan(calc_verbal_nouns([]))
    # revisión x2, nombramiento, comisión, votación, uso among the 13 nouns
    assert [noun for noun, _ in ss.nouns()].count("revisión") == 2
    assert len(ss.nouns()) == 13
    assert ss.verbal_nouns == pytest.approx(100 * 6 / 13)
    assert StyleStats(parse_document(text)).verbal_nouns == ss.verbal_nouns


def test_verbal_nouns_without_the_annotation(annotated):
    """A Document without the analyses gets them when the nouns are read"""
    expected = StyleStats(text)
    ss = StyleStats(get_document(text))
    assert ss.water == expected.water and annotated == []
    assert ss.verbal_nouns == expected.verbal_nouns and annotated == ["morphology"] * 2
    # the parts of speech without the lemmas give every noun an empty lemma
    document = parse_document(text)
    document.set_columns(lemma=[None] * len(document.words))
    assert StyleStats(document).verbal_nouns == expected.verbal_nouns


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Sírvase usted indicarme el camino.", ("sírvase",)),
        ("Sírvase V., pues, pasar por esta su casa.", ("sírvase",)),
        ("Sírvanse declarar su nombre.", ("sírvanse",)),
        ("--Sírvase usted. --Hágame usted el favor.", ()),
        ("Le ruego que sírvase.\n\nIndicarme algo no es fácil.", ()),
    ],
)
def test_cliches_in_context(text, expected):
    """sírvase is a cliché before an infinitive of its sentence, not at table"""
    assert StyleStats(text).markers()["cliches"] == expected


def test_phrase_density_of_cliches_in_context():
    """calc_phrase_density counts a cliché in its context, as StyleStats"""
    assert calc_phrase_density(["sírvase", "usted", "el", "plato"], OFFICIALESE_CLICHES) == 0.0
    assert calc_phrase_density(
        ["sírvase", "usted", "indicarme"], OFFICIALESE_CLICHES
    ) == pytest.approx(100 / 3)


def test_is_cliche_in_context():
    words = ["sírvase", "usted", "indicarme"]
    assert is_cliche_in_context(words, "sírvase", 0, 1)
    assert not is_cliche_in_context(words, "sírvase", 0, 1, sentences=[0, 0, 1])
    assert not is_cliche_in_context(["sírvase", "usted", "el", "plato", "ahora"], "sírvase", 0, 1)
    assert is_cliche_in_context(["dar", "curso"], "dar curso", 0, 2)


def test_parentheticals(ss):
    words = ["sin", "embargo", "finalmente", "el", "gato", "es", "decir", "duerme"]
    assert calc_parentheticals(words) == pytest.approx(100 * 3 / 8)
    # sin embargo, es decir, por ejemplo
    assert ss.parentheticals == pytest.approx(100 * 3 / len(ss.forms))
    assert is_parenthetical("Finalmente")
    assert not is_parenthetical("embargo")
    with pytest.raises(SourceTypeError):
        is_parenthetical(5)
    assert find_parentheticals(words) == [(0, 2), (2, 3), (5, 7)]
    assert find_parentheticals([]) == []
    # The class counts francamente set off only; the list of words has no punctuation
    sample = "Francamente, no lo sé. Reía francamente con todos. Pero, francamente, lo sé."
    assert StyleStats(sample).markers()["parentheticals"] == ("francamente", "francamente")
    assert len(find_parentheticals(StyleStats(sample).forms)) == 3


def test_officialese():
    ss = StyleStats(officialese)
    assert len(ss.forms) == 33
    assert ss.compound_prepositions == pytest.approx(100 * 3 / 33)
    assert ss.cliches == pytest.approx(100 * 3 / 33)
    assert ss.parentheticals == pytest.approx(100 / 33)


@pytest.mark.parametrize("phrases", [COMPOUND_PREPOSITIONS, OFFICIALESE_CLICHES, PARENTHETICALS])
def test_lists_are_sorted_and_lower_case(phrases):
    assert list(phrases) == sorted(phrases)
    assert all(phrase == phrase.lower() for phrase in phrases)
    assert len(set(phrases)) == len(phrases)


def test_expand_phrases_in_one_order():
    """The order of the phrases does not follow the hash seed"""
    code = (
        "from ests.style_stats import expand_phrases;"
        "print(list(expand_phrases(['se', 'procedió', 'al', 'cierre'], ['proceder a'])))"
    )
    outputs = {
        subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            check=True,
            env={**os.environ, "PYTHONHASHSEED": seed},
        ).stdout
        for seed in ("0", "1", "2", "3")
    }
    assert len(outputs) == 1


def test_expand_phrases():
    assert sorted(expand_phrases(["x"], ["a efectos de", "conforme a", "sírvase", ""])) == [
        "a efectos de",
        "a efectos del",
        "conforme a",
        "conforme al",
        "sírvase",
    ]
    # an infinitive at the start takes the forms of the text with its lemma
    words = ["dio", "cumplimiento", "y", "dar", "curso", "se", "llevará", "a", "cabo"]
    assert sorted(expand_phrases(words, ["dar cumplimiento", "llevar a cabo"])) == [
        "dar cumplimiento",
        "dio cumplimiento",
        "llevar a cabo",
        "llevará a cabo",
    ]
    assert calc_phrase_density(words, OFFICIALESE_CLICHES) == pytest.approx(100 * 3 / 9)
    # a word that is no infinitive stays as it is
    assert expand_phrases(["cabe"], ["cabe destacar"]) == {"cabe destacar": "cabe destacar"}
    # every spelled-out phrase keeps the phrase of the list
    assert expand_phrases(words, ["llevar a cabo"])["llevará a cabo"] == "llevar a cabo"


@pytest.mark.parametrize(
    "phrase",
    [
        # the irregular participles of the perfect and the imperative with se
        "ha dado cumplimiento",
        "se ha hecho entrega",
        "ha puesto de manifiesto",
        "han resultado beneficiarios",
        "dese traslado a las partes",
        # ser as an auxiliary, and fue and fuere of ir as well
        "fue de aplicación",
        "si fuere de aplicación",
        "dénse por notificados",
        # pronominal forms: llevarse, ponerse
        "llévese a cabo",
        "deberá llevarse a cabo",
        "poniéndose de manifiesto",
    ],
)
def test_expand_phrases_of_the_verb_forms(phrase):
    words = phrase.split()
    cliches = ["dar cumplimiento", "hacer entrega", "poner de manifiesto", "dar traslado"]
    cliches += ["resultar beneficiarios", "dar por notificados", "llevar a cabo"]
    cliches += ["ser de aplicación"]
    assert calc_phrase_density(words, cliches) == pytest.approx(100 / len(words))


def test_expand_phrases_leaves_the_nouns():
    words = ["el", "hecho", "de", "que", "el", "puesto", "de", "trabajo"]
    assert calc_phrase_density(words, OFFICIALESE_CLICHES) == 0.0


def test_phrase_density():
    words = ["en", "el", "marco", "de", "la", "ley", "en", "el", "marco"]
    assert calc_phrase_density(words, ["en el marco de", "en el"]) == pytest.approx(100 * 2 / 9)
    assert calc_phrase_density(words, []) == 0.0


def test_custom_cliches():
    ss = StyleStats(riddle_text, cliches=["tres tristes", "trigal en"])
    assert ss.cliches == pytest.approx(100 * 3 / 12)
    assert ss.markers()["cliches"] == ("tres tristes", "trigal en", "tres tristes")


def test_markers():
    ss = StyleStats(officialese)
    markers = ss.markers()
    assert markers == {
        "verbal_nouns": ("revisión", "comisión", "cumplimiento", "resolución"),
        "compound_prepositions": ("a efectos del", "en el marco de", "conforme al"),
        "parentheticals": ("no obstante",),
        "cliches": ("procedió a", "dio cumplimiento", "a la mayor brevedad"),
    }
    # The markers are the ones the metrics count
    for name in ("compound_prepositions", "parentheticals", "cliches"):
        assert getattr(ss, name) == pytest.approx(100 * len(markers[name]) / len(ss.forms))
    assert StyleStats(parse_document(officialese)).markers() == markers
    # revisión twice, in the order of the text
    assert StyleStats(text).markers()["verbal_nouns"] == (
        "revisión",
        "nombramiento",
        "comisión",
        "votación",
        "uso",
        "revisión",
    )


def test_markers_without_the_annotation():
    assert StyleStats(get_document(officialese)).markers() == StyleStats(officialese).markers()


def test_get_stats(ss):
    stats = ss.get_stats()
    assert list(stats) == list(STYLE_STATS_DESC)
    assert all(isinstance(value, float) for value in stats.values())


def test_print_stats(ss, capsys):
    ss.print_stats()
    output = capsys.readouterr().out
    assert all(desc in output for desc in STYLE_STATS_DESC.values())


def test_sets_of_words():
    """Stopwords, clichés, keywords and phrases may be sets, the order of a list not counting"""
    words = ["sin", "embargo", "el", "gato", "duerme", "sin", "embargo"]
    assert calc_water(words, stopwords={"el"}) == calc_water(words, stopwords=["el"])
    assert calc_keyword_density(words, {"gato"}) == calc_keyword_density(words, ["gato"])
    phrases = frozenset({"sin embargo"})
    assert calc_phrase_density(words, phrases) == calc_phrase_density(words, ["sin embargo"])
    assert expand_phrases(words, phrases) == expand_phrases(words, ["sin embargo"])
    # A phrase written so wins over the forms of another, whatever the order of a set
    colliding = ["a", "efectos", "del"]
    expected = {"a efectos de": "a efectos de", "a efectos del": "a efectos del"}
    assert expand_phrases(colliding, {"a efectos de", "a efectos del"}) == expected
    assert expand_phrases(colliding, ["a efectos de", "a efectos del"]) == expected
    # An array or a Series keeps its order, as a list does
    for keywords in (np.array(["perro", "gato"]), pd.Series(["perro", "gato"])):
        assert list(calc_keyword_density(words, keywords)) == ["perro", "gato"]
    by_set = StyleStats(text, stopwords={"el", "la"}, cliches={"a la mayor brevedad"})
    by_list = StyleStats(text, stopwords=["el", "la"], cliches=["a la mayor brevedad"])
    assert by_set.get_stats() == by_list.get_stats()
