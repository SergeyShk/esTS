import unicodedata
from math import e, isnan, log10

import pytest
from anyts.constants import DIVERSITY_STATS_DESC

from ests import DiversityStats, WordsExtractor
from ests.diversity_stats import (
    WindowStats,
    calc_burstiness,
    calc_dugast_k,
    calc_mamtld,
    calc_mattr,
    calc_msttr,
    calc_mtld,
    calc_mttr,
    calc_orlov_z,
)
from ests.exceptions import ParameterError, SourceError, SourceTypeError
from ests.utils import get_document, parse_document

TEXT = (
    "Los tesauros son una clase especial de recursos lexicográficos que se caracterizan por"
    " los siguientes rasgos: la completitud de los significados del vocabulario de una lengua"
    " o de alguno de sus segmentos; la ordenación temática, o ideográfica, de los significados"
    " de las palabras. La diferencia entre los tesauros y las ontologías formales consiste en"
    " la salida hacia la esfera de los significados léxicos, en el establecimiento de"
    " relaciones no solo entre los significados y las palabras que los expresan, sino también"
    " entre los propios significados (el registro de diversas relaciones semánticas dentro del"
    " diccionario)."
)
RIDDLE_TEXT = (
    "Pies no tengo, ando; boca no tengo, hablo: cuándo dormir, cuándo levantarse,"
    " cuándo empezar labores"
)
# 15 words, 11 lexemes, frequency spectrum {1: 8, 2: 2, 3: 1}
riddle = (
    "pies", "no", "tengo", "ando", "boca", "no", "tengo", "hablo",
    "cuándo", "dormir", "cuándo", "levantarse", "cuándo", "empezar", "labores",
)  # fmt: skip


@pytest.fixture(scope="module")
def ds():
    return DiversityStats(TEXT)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"mattr_window_len": 0},
        {"mtld_threshold": 0},
        {"mtld_threshold": 1},
        {"mtld_min_len": -1},
        {"hdd_sample_size": 0},
        {"log_base": 1},
    ],
)
def test_init_params_error(kwargs):
    with pytest.raises(ParameterError):
        DiversityStats(TEXT, **kwargs)


def test_init_params():
    ds = DiversityStats(TEXT, mattr_window_len=20, mtld_threshold=0.9, mtld_min_len=5, log_base=e)
    assert ds.mattr == pytest.approx(calc_mattr(ds.words, window_len=20))
    assert ds.msttr == pytest.approx(calc_msttr(ds.words, segment_len=20))
    assert ds.mtld == pytest.approx(calc_mtld(ds.words, min_len=5, threshold=0.9))
    assert ds.mttr == pytest.approx(calc_mttr(ds.words, base=e))
    assert ds.mttr != pytest.approx(calc_mttr(ds.words))
    assert ds.dugast_k == pytest.approx(calc_dugast_k(ds.words, base=e))


def test_init_value_error():
    with pytest.raises(SourceError):
        DiversityStats("+ _")


@pytest.mark.parametrize("text", [666, ["a", "b"], {"a": "b"}])
def test_init_type_error(text):
    with pytest.raises(SourceTypeError):
        DiversityStats(text)


def test_init_document_lowercase():
    document = get_document(RIDDLE_TEXT)
    assert DiversityStats(document).words == DiversityStats(RIDDLE_TEXT).words == riddle
    assert DiversityStats(document).ttr == DiversityStats(RIDDLE_TEXT).ttr


def test_init_byte_order_mark():
    """The words of a string and of its Document are the same with a byte order mark"""
    text = "\ufeff" + RIDDLE_TEXT
    assert DiversityStats(text).words == DiversityStats(get_document(text)).words == riddle


def test_init_extractor_lowercase():
    """Words are lower-cased whatever the extractor, so the metrics stay case-insensitive"""
    text = "Los tesauros son una clase especial. Los TESAUROS son Una clase."
    default = DiversityStats(text)
    custom = DiversityStats(text, words_extractor=WordsExtractor())
    assert custom.words == default.words
    assert custom.ttr == default.ttr == pytest.approx(6 / 11)


def test_init_document_with_extractor():
    """A given extractor is applied to the text of a Document instead of its tokens"""
    document = get_document(RIDDLE_TEXT)
    extractor = WordsExtractor(stopwords=["no", "cuándo"])
    assert (
        DiversityStats(document, words_extractor=extractor).words
        == DiversityStats(RIDDLE_TEXT, words_extractor=extractor).words
    )
    assert "no" not in DiversityStats(document, words_extractor=extractor).words


def test_init_params_checked_first():
    with pytest.raises(ParameterError):
        DiversityStats("+ _", mattr_window_len=0)


def test_custom_words_extractor():
    extractor = WordsExtractor(lowercase=True, stopwords=["no", "cuándo"])
    ds = DiversityStats(RIDDLE_TEXT, words_extractor=extractor)
    assert ds.words == tuple(word for word in riddle if word not in ("no", "cuándo"))
    assert ds.ttr == pytest.approx(9 / 10)


def test_words(ds):
    assert len(ds.words) == 94
    assert len(set(ds.words)) == 55
    assert ds.frequency_spectrum == {1: 39, 2: 10, 3: 2, 5: 2, 9: 1, 10: 1}


def test_values(ds):
    assert ds.ttr == pytest.approx(55 / 94)
    assert ds.sttr == pytest.approx(log10(log10(55)) / log10(log10(94)))
    assert ds.mattr == pytest.approx(0.6471111111111114)
    assert ds.msttr == pytest.approx(0.66)
    assert ds.mtld == pytest.approx(35.123446561723284)
    assert ds.mamtld == pytest.approx(30.059322033898304)
    assert ds.mtldw == pytest.approx(37.712765957446805)
    assert ds.heaps_beta == pytest.approx(0.8180436061700801)


def test_single_word_nan():
    ds = DiversityStats("palabra")
    for stat in ("simpson_index", "inverse_simpson_index", "gini_simpson_index", "hapax_index"):
        assert isnan(getattr(ds, stat))


def test_windowed_riddle():
    ds = DiversityStats(RIDDLE_TEXT)
    stats = ds.windowed("ttr", window_len=5)
    assert stats == WindowStats(
        pytest.approx(0.9333333333333332),
        pytest.approx(0.11547005383792512),
        pytest.approx(0.6464898180167025),
        pytest.approx(1.220176848649964),
        3,
    )
    assert ds.windowed("ttr", window_len=5, step=2).n_windows == 6


def test_text_in_nfd():
    """A text in NFD gives the lexemes of the text in NFC (fold_form)"""
    nfd = unicodedata.normalize("NFD", TEXT)
    for extractor in (None, WordsExtractor()):
        nfd_stats = DiversityStats(nfd, words_extractor=extractor)
        nfc_stats = DiversityStats(TEXT, words_extractor=extractor)
        assert nfd_stats.words == nfc_stats.words
        assert nfd_stats.get_stats() == pytest.approx(nfc_stats.get_stats(), nan_ok=True)


def test_get_stats(ds):
    stats = ds.get_stats()
    assert list(stats) == list(DIVERSITY_STATS_DESC)
    for key in DIVERSITY_STATS_DESC:
        assert stats[key] == pytest.approx(getattr(ds, key), nan_ok=True)


def test_print_stats(capsys, ds):
    ds.print_stats()
    captured = capsys.readouterr()
    assert captured.out.count("|") == len(DIVERSITY_STATS_DESC) + 1
    assert "Yule's characteristic K" in captured.out


def test_orlov_z_and_burstiness(ds):
    """Orlov's Z and the burstiness of the core over the lower-cased Spanish words, of a string
    and of a Document"""
    words = list(ds.words)
    assert ds.orlov_z == pytest.approx(1568.9097662611887)
    assert ds.orlov_z == calc_orlov_z(words)
    # de, la, los, significados occur five times or more
    assert ds.burstiness == pytest.approx(-0.2595819943256205)
    assert ds.burstiness == calc_burstiness(words)
    document = DiversityStats(parse_document(TEXT))
    assert (document.orlov_z, document.burstiness) == (ds.orlov_z, ds.burstiness)
    assert isnan(DiversityStats(RIDDLE_TEXT).burstiness)
    assert DiversityStats("sí no sí no sí no sí no sí no").burstiness == -1.0


def test_mamtld_step(ds):
    """The moving average of MTLD over every step-th window: step 1 is the metric of the class"""
    words = list(ds.words)
    assert calc_mamtld(words, step=1) == ds.mamtld
    assert calc_mamtld(words, step=5) == pytest.approx(30.64)


def test_document_source():
    text = "El gato duerme en la casa. El perro duerme en la calle."
    assert DiversityStats(get_document(text)).get_stats() == DiversityStats(text).get_stats()
