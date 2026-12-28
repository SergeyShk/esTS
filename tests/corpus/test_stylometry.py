import numpy as np
import pandas as pd
import pytest

from ests import WordsExtractor
from ests.constants import FUNCTION_UD_POS
from ests.corpus import function_words_profile
from ests.exceptions import SourceError, SourceTypeError
from ests.utils import _SPANISH, get_document, parse_document

texts = {
    "A": (
        "El gato estaba en la ventana y miraba los pájaros. "
        "Los pájaros se fueron y el gato durmió en la ventana."
    ),
    "B": "El perro estaba en el suelo y dormía. Después el perro comió y otra vez dormía en el suelo.",
    "C": "Mañana el gato volverá a la ventana y mirará los pájaros, pero el perro dormirá.",
}
extractor = WordsExtractor(lowercase=True)
corpus = {name: extractor.extract(text) for name, text in texts.items()}


def test_function_words_profile():
    profile = function_words_profile(corpus["A"])
    assert list(profile) == list(FUNCTION_UD_POS)
    assert profile["ADP"] == pytest.approx(2 / 21)
    assert profile["CCONJ"] == pytest.approx(2 / 21)
    assert profile["PRON"] == pytest.approx(1 / 21)
    assert profile["DET"] == pytest.approx(6 / 21)
    assert profile["SCONJ"] == 0
    # Punctuation helps the tagging and is not counted; no is an adverb
    words = ["Él", "no", "sabía", ",", "que", "ella", "estaba", "aquí"]
    profile = function_words_profile(words)
    assert profile["PRON"] == pytest.approx(2 / 7)
    assert profile["SCONJ"] == pytest.approx(1 / 7)
    assert profile["PART"] == 0
    assert function_words_profile(["el", " ", "gato", ""]) == function_words_profile(
        ["el", "gato"]
    )
    assert function_words_profile(get_document(" ".join(words))) == profile
    # A list of words is one sentence, a Document without parts of speech is tagged by its own
    text = "Hola, Pablito. ¡Qué raro!"
    untagged = get_document(text)
    profile = function_words_profile(untagged)
    assert profile == function_words_profile(parse_document(text))
    assert profile != function_words_profile([token.text for token in untagged.tokens])


def test_function_words_profile_tagged():
    document = _SPANISH.analyzer.annotate(
        get_document("Él dijo que el gato dormía, pero ¡ay!, nadie lo vio.")
    )
    profile = function_words_profile(document)
    assert profile["PRON"] == pytest.approx(3 / 11)
    assert profile["SCONJ"] == pytest.approx(1 / 11)
    assert profile["CCONJ"] == pytest.approx(1 / 11)
    assert profile["INTJ"] == pytest.approx(1 / 11)
    assert profile["ADP"] == 0


def test_function_words_profile_errors():
    with pytest.raises(SourceError):
        function_words_profile([",", "-"])
    with pytest.raises(SourceError):
        function_words_profile([])
    with pytest.raises(SourceError):
        function_words_profile(get_document("¿?"))
    with pytest.raises(SourceTypeError):
        function_words_profile(texts["A"])


@pytest.mark.parametrize("container", [np.array, pd.Series])
def test_arrays_of_words(container):
    text = ["el", "gato", "y", "el", "perro", "duerme", "en", "la", "casa"]
    assert function_words_profile(container(text)) == function_words_profile(text)
