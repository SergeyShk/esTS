import unicodedata

import pytest

from ests import WordsExtractor
from ests.corpus import Keyword, check_keyness_params, keyness
from ests.corpus.keyness import (
    calc_log_likelihood,
    calc_log_ratio,
    calc_p_value,
)
from ests.datasets import FreqDict
from ests.datasets.freq_dict import CORPUS_SIZE
from ests.exceptions import DatasetNotFoundError, ParameterError, SourceTypeError

target = ["gato", "estaba", "en", "ventana", "y", "miraba", "en", "pájaros", "gato", "dormía"]
reference = ["perro", "yacía", "en", "suelo", "y", "descansaba", "perro", "comía"]


def test_keyness():
    keywords = keyness(target, reference)
    assert [keyword.word for keyword in keywords] == [
        "gato",
        "dormía",
        "estaba",
        "miraba",
        "pájaros",
        "ventana",
        "en",
    ]
    g2 = calc_log_likelihood(2, 0, 10, 8)
    assert keywords[0] == Keyword(
        "gato", 2, 0, 200000.0, 0.0, g2, calc_p_value(g2), calc_log_ratio(2, 0, 10, 8), g2
    )
    assert keywords[-1].freq_reference == 1
    assert {type(keyword.freq_reference) for keyword in keywords} == {float}
    assert keywords[-1].ipm_reference == 125000.0
    assert all(keyword.g2 > 0 for keyword in keywords)
    assert [keyword.p_value for keyword in keywords] == [
        pytest.approx(calc_p_value(keyword.g2)) for keyword in keywords
    ]


def test_keyness_against_the_frequency_dictionary(freq_dict):
    words = ["Gatos", "gato", "gatos", "el", "felinólogo", "ventana"]
    keywords = keyness(words, freq_dict)
    gato = next(keyword for keyword in keywords if keyword.word == "gato")
    reference = freq_dict.ipm("gato") * CORPUS_SIZE / 1e6
    assert gato.freq_target == 3
    assert gato.freq_reference == pytest.approx(reference)
    assert gato.ipm_reference == pytest.approx(freq_dict.ipm("gato"))
    assert gato.g2 == pytest.approx(calc_log_likelihood(3, reference, 6, CORPUS_SIZE))
    # A word out of the dictionary gets the least frequency of the dictionary
    felinologo = next(keyword for keyword in keywords if keyword.word == "felinólogo")
    assert felinologo.freq_reference == pytest.approx(freq_dict.min_ipm * CORPUS_SIZE / 1e6)
    assert [keyword.g2 for keyword in keywords] == sorted((k.g2 for k in keywords), reverse=True)


def test_keyness_against_the_frequency_dictionary_by_frequencies(freq_dict):
    by_words = keyness(["gatos", "gatos", "gato", "ventana"], freq_dict)
    by_counts = keyness({"gatos": 2, "gato": 1, "ventana": 1}, freq_dict)
    assert by_counts == by_words
    assert {keyword.word for keyword in by_words} == {"gato", "ventana"}


def test_keyness_against_the_frequency_dictionary_negative(freq_dict):
    keywords = keyness(["gato"] * 5, freq_dict, positive=False, top_n=3)
    assert [keyword.word for keyword in keywords] == ["el", "de", "y"]
    assert all(keyword.g2 < 0 for keyword in keywords)


def test_keyness_against_the_frequency_dictionary_proper_nouns(freq_dict):
    # The row of Tomás goes to tomar, the key the word Tomás reaches with no part of speech
    rows = {(r["lemma"], r["pos"]): r["ipm"] for r in freq_dict}
    tomar = (
        sum(ipm for (lemma, pos), ipm in rows.items() if lemma == "tomar") + rows["tomás", "PROPN"]
    )
    assert freq_dict.word_ipm["tomar"] >= tomar
    assert "tomás" not in freq_dict.word_ipm
    words = ["Tomás"] * 80 + ["el", "de", "la"] * 100
    keyword = keyness(words, freq_dict, top_n=1)[0]
    assert keyword.word == "tomar"
    assert keyword.freq_reference == pytest.approx(freq_dict.word_ipm["tomar"] * CORPUS_SIZE / 1e6)
    negative = keyness(words, freq_dict, positive=False)
    assert all(k.word not in ("tomás", "tomar") for k in negative)


def test_keyness_freq_dict_context(freq_dict):
    """The words of a text or of a list take the lemma of their part of speech in context"""
    text = "Bebimos vino de Rioja. Luego vino a casa y vino otra vez."
    by_text = {k.word: k.freq_target for k in keyness(text, freq_dict)}
    assert by_text["venir"] == 2
    assert by_text["vino"] == 1
    words = text.replace(".", "").lower().split()
    assert {k.word: k.freq_target for k in keyness(words, freq_dict)} == by_text
    # Frequencies have no context: the key of the word alone
    assert [k.word for k in keyness({"vino": 3}, freq_dict)] == ["vino"]
    # Every text of a list is analyzed in its own context
    texts = [["Luego", "vino", "a", "casa"], ["Bebimos", "vino", "de", "Rioja"]]
    by_texts = {k.word: k.freq_target for k in keyness(texts, freq_dict)}
    assert (by_texts["venir"], by_texts["vino"]) == (1, 1)


def test_keyness_freq_dict_lemmatize(freq_dict):
    """A target of lemmas is looked up as it is, where lemma_key would take a noun for a verb"""
    assert [k.word for k in keyness(["cuenta"], freq_dict)] == ["contar"]
    lemmas = keyness(["Cuenta", "2020"], freq_dict, lemmatize=False)
    assert [k.word for k in lemmas] == ["cuenta"]
    assert lemmas[0].freq_reference == pytest.approx(
        freq_dict.word_ipm["cuenta"] * CORPUS_SIZE / 1e6
    )
    assert keyness("Me di cuenta.", freq_dict, lemmatize=False) == keyness(
        ["Me", "di", "cuenta"], freq_dict, lemmatize=False
    )
    # Without the dictionary the words are compared as they are
    assert keyness(target, reference, lemmatize=False) == keyness(target, reference)


def test_keyness_against_the_frequency_dictionary_in_nfd(freq_dict):
    """The words of a text in NFD are those of the dictionary in NFC (fold_form)"""
    text = "El niño leyó el análisis de Tomás. Pasó un año."
    assert keyness(unicodedata.normalize("NFD", text), freq_dict) == keyness(text, freq_dict)


def test_keyness_of_a_text():
    """A text is split into the words of WordsExtractor"""
    text = "El gato duerme. ¡El gato come!"
    assert keyness(text, reference) == keyness(list(WordsExtractor().extract(text)), reference)


def test_keyness_against_the_frequency_dictionary_alphabet(freq_dict):
    words = ["Gato", "2020", "1.º", "ciudad-real", "etc.", "o[t]ras"]
    keywords = keyness(words, freq_dict)
    assert [keyword.word for keyword in keywords] == ["gato"]
    # The words left out do not count in the size of the target either
    assert keywords[0].ipm_target == 1e6


def test_keyness_against_the_frequency_dictionary_large_target(freq_dict):
    # The least frequency of the dictionary is only an upper bound for a hapax out of it
    target = {"gato": 100_000_000, "felinólogo": 1}
    negative = keyness(target, freq_dict, positive=False)
    assert "felinólogo" not in {keyword.word for keyword in negative}
    assert "el" in {keyword.word for keyword in negative}
    positive = keyness({"gato": 10, "felinólogo": 1}, freq_dict)
    assert "felinólogo" in {keyword.word for keyword in positive}


def test_keyness_without_the_dictionary(tmp_path):
    with pytest.raises(DatasetNotFoundError):
        keyness(["gato"], FreqDict(data_dir=tmp_path))


def test_keyness_checks_before_the_dictionary(tmp_path):
    """Wrong parameters and targets fail before the frequency dictionary is read"""
    freq_dict = FreqDict(data_dir=tmp_path)
    with pytest.raises(ParameterError):
        keyness(["gato"], freq_dict, measure="tf_idf")
    with pytest.raises(ParameterError):
        keyness(["gato"], freq_dict, top_n=0)
    with pytest.raises(ParameterError):
        keyness(["gato"], freq_dict, min_freq=1.5)
    with pytest.raises(SourceTypeError):
        keyness(["el gato duerme", "ya", "ladra el perro"], freq_dict)


def test_check_keyness_params():
    """The check of keyness runs on its own, before a frequency dictionary is read"""
    assert (
        check_keyness_params(measure="log_ratio", min_freq=2, top_n=10, target=["gato", "perro"])
        is None
    )
    with pytest.raises(ParameterError):
        check_keyness_params(measure="tf_idf")
    with pytest.raises(SourceTypeError):
        check_keyness_params(target="el gato duerme")


@pytest.mark.parametrize(
    ("kwargs", "error"),
    [
        ({"measure": "mi"}, ParameterError),
        ({"top_n": 0}, ParameterError),
        ({"top_n": -1}, ParameterError),
    ],
)
def test_keyness_errors(kwargs, error):
    with pytest.raises(error):
        keyness(target, reference, **kwargs)


def test_keyness_messages():
    messages = {"keyness_measure": "Medida desconocida: {measure}"}
    with pytest.raises(ParameterError, match="Medida desconocida: mi"):
        keyness(target, reference, measure="mi", messages=messages)


def test_keyness_ngrams():
    """The n-grams of the words of every text, not across two texts"""
    texts = [["el", "gato", "duerme", "en", "casa"], ["el", "gato", "come", "en", "casa"]]
    keywords = keyness(texts, [["el", "perro", "duerme", "en", "el", "jardín"]], n=2)
    assert {keyword.word: keyword.freq_target for keyword in keywords}["el_gato"] == 2
    assert "casa_el" not in {keyword.word for keyword in keywords}


def test_keyness_freq_dict_ngrams(freq_dict, monkeypatch):
    """The frequency dictionary holds words: n-grams with it fail before it is read"""
    monkeypatch.setattr(FreqDict, "word_ipm", property(lambda self: pytest.fail("read")))
    with pytest.raises(ParameterError, match=r"^The frequency dictionary holds words"):
        keyness(target, freq_dict, n=2)
    with pytest.raises(ParameterError):
        keyness(target, freq_dict, n=0)
