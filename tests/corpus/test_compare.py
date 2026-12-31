from math import isnan

import numpy as np
import pytest

from ests import CohesionStats, SyntaxStats
from ests.constants import MORPHOLOGY_MARKERS_DESC, MORPHOLOGY_STATS_DESC, SYNTAX_STATS_DESC
from ests.corpus import (
    compare_corpora,
    corpus_features,
    sentence_rhythm,
    split_windows,
    text_features,
)
from ests.corpus.compare import COMPARISON_COLUMNS, REDUNDANT_FEATURES
from ests.exceptions import ParameterError, SourceError, SourceTypeError
from ests.morph_stats import FINITE_MOODS
from ests.utils import iter_text_sents, parse_document

text = (
    "El gato estaba en la ventana. Miraba los pájaros, pero los pájaros se fueron. "
    "El gato durmió. Mañana volverá a estar en la ventana y mirará los pájaros."
)
short = [
    "El gato duerme. El perro come. Llueve mucho. El gato salta. Sale el sol. El niño lee.",
    "Era de noche. La luz ardía. El gato esperaba. Un ratón corrió. El gato saltó. Todo calló.",
    "Llegó la mañana. Cantaban los pájaros. El gato despertó. Salió el sol. Brillaba el rocío.",
]
long = [
    "Cuando al otro lado de la ventana amanecía un día largo y brumoso, el viejo gato se "
    "levantaba despacio del sillón hundido y se acercaba al cristal frío, tras el cual "
    "despertaba el patio.",
    "El perro, que había vivido once años en aquella casa y conocía cada rincón, cada tabla "
    "que crujía y cada olor, estaba tumbado junto a la puerta esperando a que el dueño "
    "tomara la correa.",
    "La lluvia, que había empezado ya por la noche, no terminaba nunca, y los chorros grises "
    "corrían por los cristales, por los tejados y por las hojas del viejo tilo, bajo el cual "
    "había un banco olvidado.",
]


def test_split_windows():
    windows = [
        "El gato estaba en la",
        "ventana. Miraba los pájaros, pero",
        "los pájaros se fueron. El",
        "gato durmió. Mañana volverá a",
        "estar en la ventana y",
    ]
    assert split_windows(text, window=5) == windows
    assert split_windows(text, window=5, min_words=3) == [*windows, "mirará los pájaros."]
    assert split_windows(text, window=None) == [text]
    assert split_windows(text, window=28) == [text]
    # A text shorter than a window gives no window by default
    assert split_windows(text, window=29) == []
    assert split_windows(text, window=100, min_words=1) == [text]
    assert split_windows(text, window=100, min_words=28) == [text]
    assert split_windows(text, window=100, min_words=29) == []
    assert split_windows(" \n" + text + "\n ", window=None) == [text]
    assert len(split_windows(text, window=8)) == 3
    assert split_windows("¿Quién es?! Nadie… ¡¡Se fueron!!", window=None) == [
        "¿Quién es?! Nadie… ¡¡Se fueron!!"
    ]
    # Opening marks stay with the first word of the next window
    assert split_windows("El gato duerme mucho. ¿Dónde está el perro?", window=4) == [
        "El gato duerme mucho.",
        "¿Dónde está el perro?",
    ]
    assert split_windows("(Gato) duerme. «Perro» come.", window=2) == [
        "(Gato) duerme.",
        "«Perro» come.",
    ]
    assert split_windows("—Se fueron —dijo él—. —Todos se fueron.", window=4, min_words=1) == [
        "—Se fueron —dijo él—.",
        "—Todos se fueron.",
    ]
    assert split_windows("«Gato» duerme.\n¡Perro! come", window=2) == [
        "«Gato» duerme.",
        "¡Perro! come",
    ]
    # A quote or a dash glued to the end of a word closes it and stays in its window
    assert split_windows('uno dos tres "cuatro" cinco seis siete ocho', window=4) == [
        'uno dos tres "cuatro"',
        "cinco seis siete ocho",
    ]
    assert split_windows("uno dos tres —dijo Juan— y se fue ya", window=5, min_words=1) == [
        "uno dos tres —dijo Juan—",
        "y se fue ya",
    ]
    assert split_windows("uno dos tres ―dijo Juan― y se fue ya", window=5, min_words=1) == [
        "uno dos tres ―dijo Juan―",
        "y se fue ya",
    ]
    # A dash after a closing mark opens the next line of dialogue
    for glued in ("cuatro. —¿Cinco?", "cuatro.—¿Cinco?"):
        assert split_windows(f"uno dos tres {glued} seis siete ocho", window=4) == [
            "uno dos tres cuatro.",
            "—¿Cinco? seis siete ocho",
        ]
    # A quote after a closing mark closes the window
    assert split_windows('Dijo "adiós." Y se fue ya', window=2) == [
        'Dijo "adiós."',
        "Y se",
        "fue ya",
    ]
    assert (
        text_features("—Se fueron —dijo él.")["punct_dash"]
        == corpus_features(["—Se fueron —dijo él."], window=None)["punct_dash"].iloc[0]
    )
    # Windows of exactly the size, the rest only with min_words words
    for n_words, min_words, lengths in (
        (2500, None, [1000, 1000]),
        (2500, 500, [1000, 1000, 500]),
        (2500, 501, [1000, 1000]),
        (999, None, []),
        (999, 1, [999]),
    ):
        windows = split_windows(" ".join(["a"] * n_words), window=1000, min_words=min_words)
        assert [len(chunk.split()) for chunk in windows] == lengths
    assert split_windows("", window=5) == []
    assert split_windows("... ¡!", window=5) == []
    with pytest.raises(ParameterError):
        split_windows(text, window=0)
    with pytest.raises(ParameterError):
        split_windows(text, window=5, min_words=0)
    with pytest.raises(ParameterError):
        split_windows(text, window=5, min_words=6)


def test_text_features():
    features = text_features(text, syntax=False)
    prefixes = {key.split("_", 1)[0] for key in features}
    assert prefixes == {"basic", "readability", "diversity", "morph", "sents", "punct", "cohesion"}
    assert len(features) == 154
    # The cohesion but the overlaps between paragraphs, which the windows cut
    assert sum(1 for key in features if key.startswith("cohesion_")) == 30
    assert not any(key.endswith("_para") for key in features)
    assert features["sents_mean"] == 7.0
    assert features["basic_letters_per_word"] == pytest.approx(4.5, rel=0.2)
    assert features["morph_pos_NOUN"] == pytest.approx(7 / 28)
    assert features["morph_pos_INTJ"] == 0.0
    assert features["morph_mood_Sub"] == 0.0
    assert isnan(text_features("El gato, el perro, la casa.")["morph_tense_Past"])
    values = {
        f"morph_{name}_{value}"
        for name, desc in MORPHOLOGY_STATS_DESC.items()
        for value in desc["values"]
    }
    # The markers of the moods repeat the shares of mood
    markers = {f"morph_{marker}" for marker in set(MORPHOLOGY_MARKERS_DESC) - set(FINITE_MOODS)}
    assert {key for key in features if key.startswith("morph_")} == (
        values | markers
    ) - REDUNDANT_FEATURES
    # Features that only follow the size of the window or repeat another one are left out
    for repeated in (
        "readability_reading_time",
        "basic_p_unique_words",
        "basic_words_per_sent",
        "morph_number_Sing",
    ):
        assert repeated not in features
    assert features["punct_period"] == pytest.approx(4 / 28 * 1000)
    assert isnan(features["punct_inverted_share"])
    assert text_features("¿Vienes? ¡Ven!")["punct_inverted_share"] == 0.5
    assert all(isinstance(value, float) for value in features.values())
    with pytest.raises(SourceError):
        text_features("...")


def test_text_features_morphology():
    # A feature of a single value is a share of all the words; usted is half Nom, half Acc
    features = text_features("Usted no sabe qué pasó.")
    assert features["morph_polarity_Neg"] == 0.2
    assert features["morph_case_Nom"] == features["morph_case_Acc"] == 0.5
    assert sum(features[f"morph_case_{value}"] for value in ("Nom", "Acc", "Dat")) == 1.0
    assert isnan(text_features("Juan duerme.")["morph_pron_type_Int"])


def test_text_features_syntax():
    """The syntax adds the statistics of the parse of esSyntax, the rest stays"""
    features = text_features(text)
    plain = text_features(text, syntax=False)
    syntax = {key for key in features if key.startswith("syntax_")}
    assert syntax == {f"syntax_{key}" for key in SYNTAX_STATS_DESC}
    assert set(features) - set(plain) == syntax
    assert len(features) == 199
    assert {key: features[key] for key in plain} == pytest.approx(plain, nan_ok=True)
    assert text_features("El gato es negro y está en casa.")["morph_p_ser"] == 0.5


def test_text_features_sentences_of_the_parse():
    """The cohesion and the syntax take the sentences of the rhythm, which keep the dialogue tag
    with its turn"""
    dialogue = (
        "—¿Viniste a casa? —preguntó la madre.\n—Vine a casa ayer por la tarde.\n—Pues bien."
    )
    assert len(list(iter_text_sents(dialogue))) == 3
    document = parse_document(dialogue)
    syntax, cohesion = SyntaxStats(document), CohesionStats(document)
    assert syntax.n_sents == cohesion.n_sents == 3
    features = text_features(dialogue)
    assert features["syntax_clauses_per_sent"] == syntax.clauses_per_sent
    # casa of the first turn comes again in the second: one of the two adjacent pairs
    assert features["cohesion_noun_overlap_adjacent"] == cohesion.noun_overlap_adjacent == 0.5


def test_sentence_rhythm():
    rhythm = sentence_rhythm([4, 8, 2, 7])
    assert rhythm["sents_mean"] == 5.25
    assert rhythm["sents_std"] == pytest.approx(np.std([4, 8, 2, 7], ddof=1))
    assert rhythm["sents_cv"] == pytest.approx(rhythm["sents_std"] / 5.25)
    centered = np.array([4, 8, 2, 7]) - 5.25
    assert rhythm["sents_autocorr"] == pytest.approx(
        (centered[:-1] * centered[1:]).sum() / (centered**2).sum()
    )
    assert sentence_rhythm([5, 5, 5])["sents_std"] == 0
    assert isnan(sentence_rhythm([5, 5, 5])["sents_autocorr"])
    assert isnan(sentence_rhythm([3])["sents_std"])
    assert isnan(sentence_rhythm([3, 4])["sents_autocorr"])
    assert all(isnan(value) for value in sentence_rhythm([]).values())


def test_corpus_features_skip_the_texts_without_words():
    """A text of numbers has words for the windows, but not for the statistics"""
    table = corpus_features(
        ["El gato duerme.", "!!!", "10/10", "1939–1945", "Llovía."], window=None
    )
    assert list(table.index) == [(0, 0), (4, 0)]
    with pytest.raises(SourceError, match="no words"):
        corpus_features(["10/10", "5"], window=None)
    compared = compare_corpora(
        ["El gato duerme.", "10/10"], ["Llovía."], window=None, n_bootstrap=10
    )
    assert compared.loc["basic_p_long_words", ["n_texts_A", "n_texts_B"]].tolist() == [1, 1]


def test_corpus_features():
    table = corpus_features([text, "El gato duerme."], window=8)
    assert table.index.names == ["text", "window"]
    assert list(table.index) == [(0, 0), (0, 1), (0, 2)]
    assert (1, 0) in corpus_features([text, "El gato duerme."], window=8, min_words=1).index
    assert "morph_pos_NOUN" in table.columns
    assert table.dtypes.eq(float).all()
    custom = corpus_features([text], window=None, features=lambda t: {"length": len(t)})
    assert custom.loc[(0, 0), "length"] == len(text)
    assert corpus_features([text, "..."], window=None).shape[0] == 1
    with pytest.raises(SourceError):
        corpus_features(["...", ""])
    with pytest.raises(SourceError):
        corpus_features(["El gato duerme."], window=1000)
    with pytest.raises(SourceTypeError):
        corpus_features(text)


@pytest.mark.parametrize(
    ("found", "message"),
    [
        (None, "not NoneType"),
        ([1, 2], "not list"),
        ({"a": "x"}, "not 'a': 'x'"),
        ({"a": "1.5"}, "not 'a': '1.5'"),
    ],
)
def test_corpus_features_of_a_function_giving_no_numbers(found, message):
    with pytest.raises(SourceTypeError, match=f"mapping of numbers by name, {message}$"):
        corpus_features([text], window=None, features=lambda t: found)


def test_corpus_features_with_a_missing_value():
    """None is a missing value, as a missing key is"""
    table = corpus_features([text, text], window=None, features=lambda t: {"a": None, "b": 1})
    assert table["a"].isna().all() and (table["b"] == 1.0).all()


def test_compare_corpora():
    result = compare_corpora(
        short, long, window=None, labels=("cortos", "largos"), n_bootstrap=200
    )
    columns = [
        column.replace("_a", "_cortos").replace("_b", "_largos") for column in COMPARISON_COLUMNS
    ]
    assert list(result.columns) == columns
    row = result.loc["sents_mean"]
    assert row["mean_cortos"] < row["mean_largos"]
    assert row["cliff_delta"] == -1.0
    assert row["auc"] == 0.0
    assert row["ci_low"] <= row["median_diff"] <= row["ci_high"]
    assert row["n_cortos"] == 3 and row["n_largos"] == 3
    assert row["n_texts_cortos"] == 3 and row["n_texts_largos"] == 3
    assert result["n_cortos"].dtype.kind == "i"
    assert result["cliff_delta"].abs().dropna().is_monotonic_decreasing
    assert (result["p_holm"].dropna() >= result["p_value"].dropna()).all()
    assert abs(result.iloc[0]["cliff_delta"]) == 1.0
    assert result["cliff_delta"].isna().sum() == result["u"].isna().sum()
    assert np.isfinite(result.drop(columns=["p_holm"]).dropna()).all().all()
    undefined = result[result["cliff_delta"].isna()]
    assert list(undefined.index) == list(result.index[-len(undefined) :])
    # One sentence per long text: no standard deviation of the lengths
    assert result.loc["sents_std", "n_largos"] == 0


def test_compare_corpora_rare_values():
    a = ["¡Ay! El gato duerme en casa. ¡Oh! El gato duerme en la cama."] * 3
    b = ["El gato duerme en casa. El gato duerme en la cama."] * 3
    result = compare_corpora(a, b, window=None, n_bootstrap=10)
    row = result.loc["morph_pos_INTJ"]
    assert row["mean_A"] == pytest.approx(2 / 13)
    assert row["mean_B"] == 0.0
    assert row["cliff_delta"] == 1.0
    assert (row["n_A"], row["n_B"]) == (3, 3)
    # B has no question or exclamation marks: no values there, no statistics
    inverted = result.loc["punct_inverted_share"]
    assert isnan(inverted["mean_A"]) and isnan(inverted["cliff_delta"])
    assert (inverted["n_A"], inverted["n_B"]) == (3, 0)


def test_compare_corpora_options():
    def lengths(text):
        return {"length": float(len(text)), "constant": 1.0}

    result = compare_corpora(short, long, window=None, features=lengths, n_bootstrap=50, seed=1)
    assert list(result.index) == ["length", "constant"]
    assert result.loc["length", "cliff_delta"] == -1.0
    assert isnan(result.loc["constant", "cohen_d"])
    assert result.loc["constant", "cliff_delta"] == 0.0
    repeated = compare_corpora(short, long, window=None, features=lengths, n_bootstrap=50, seed=1)
    assert result.equals(repeated)
    windowed = compare_corpora(short, long, window=5, features=lengths, n_bootstrap=50)
    assert windowed.loc["length", "n_A"] > 3
    assert windowed.loc["length", "n_texts_A"] == 3
    with pytest.raises(ParameterError):
        compare_corpora(short, long, features=lengths, n_bootstrap=0)
    with pytest.raises(SourceError):
        compare_corpora(["..."], long, features=lengths)
    single = compare_corpora(short[:1], long, window=None, features=lengths, n_bootstrap=50)
    assert isnan(single.loc["length", "cliff_delta"])
    assert (single.loc["length", "n_A"], single.loc["length", "n_B"]) == (1, 3)


def test_windows_of_spanish():
    """The windows of the features are those of split_windows, a compound is one word"""
    windows = []

    def features(window):
        windows.append(window)
        return {"chars": len(window)}

    texts, other = ["El político-social gato."], ["La web-app del gato."]
    compare_corpora(texts, other, window=2, features=features, n_bootstrap=10)
    assert windows == ["El político-social", "La web-app", "del gato."]
    windows.clear()
    corpus_features(texts, window=2, features=features)
    assert windows == ["El político-social"]


def test_windows_are_checked_before_the_features():
    def spy(text):
        raise AssertionError("features computed")

    for window, min_words in ((0, None), (5, 0), (5, 6)):
        with pytest.raises(ParameterError):
            compare_corpora(short, long, window=window, min_words=min_words, features=spy)
        with pytest.raises(ParameterError):
            corpus_features(short, window=window, min_words=min_words, features=spy)
