from collections import Counter
from math import isnan
from typing import ClassVar

import anyts.basic_stats
import numpy as np
import pytest

from ests import BasicStats, ReadabilityStats, SentsExtractor, WordsExtractor
from ests.constants import (
    PRESET_SCALES,
    READABILITY_GRADE_STATS,
    READABILITY_PRESETS,
    READABILITY_STATS_DESC,
    READING_EASE_SCALES,
    READING_SPEED_NORMS,
    STOPWORDS,
)
from ests.exceptions import ParameterError, SourceTypeError, UnknownStatError
from ests.readability_stats import (
    calc_consensus_grade,
    calc_crawford_grade,
    calc_flesch_reading_ease,
    calc_gutierrez_polini_index,
    calc_lix,
    calc_mu_index,
    calc_reading_time,
    calc_rix,
    calc_smog_index,
    calc_sol_grade,
    flesch_reading_ease_to_grade,
    flesch_reading_ease_to_level,
    grade_to_age,
    mu_to_level,
)
from ests.utils import get_document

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
QUOTE = "Hay tres clases de mentiras: mentiras, malditas mentiras y estadísticas"


@pytest.fixture(scope="module")
def rs():
    return ReadabilityStats(TEXT)


@pytest.fixture(scope="module")
def quote():
    return ReadabilityStats(QUOTE)


def test_init_value_error():
    with pytest.raises(ValueError):
        ReadabilityStats("+ _")


@pytest.mark.parametrize("text", [666, ["a", "b"], {"a": "b"}])
def test_init_type_error(text):
    with pytest.raises(TypeError):
        ReadabilityStats(text)


def test_init_no_sents_error():
    with pytest.raises(ValueError, match="sentences"):
        ReadabilityStats("Un texto. Otro texto.", sents_extractor=SentsExtractor(min_len=1000))


def test_init_preset_error():
    with pytest.raises(ValueError):
        ReadabilityStats(TEXT, preset="unknown")


def test_init_basic_stats(rs):
    basic = BasicStats(TEXT)
    from_basic = ReadabilityStats(basic, preset="classic")
    assert from_basic.bs is basic
    assert from_basic.preset == "classic"
    assert ReadabilityStats(basic).get_stats() == rs.get_stats()


def test_init_basic_stats_of_the_core():
    class Stats(anyts.basic_stats.BasicStats):
        def count_syllables(self, word):
            return 1

    with pytest.raises(SourceTypeError, match="BasicStats"):
        ReadabilityStats(Stats(TEXT))


def test_init_document(rs):
    assert ReadabilityStats(get_document(TEXT)).get_stats() == rs.get_stats()


def test_default_preset(rs):
    assert rs.preset == "general"
    assert rs.coefficients == READABILITY_PRESETS["general"]


def test_coefficients_copy():
    rs = ReadabilityStats(TEXT)
    rs.coefficients["flesch_reading_ease"] = (1.02, 60.0, 206.84)
    assert rs.flesch_reading_ease == pytest.approx(22.942553191489367)
    assert READABILITY_PRESETS["general"]["flesch_reading_ease"] == (1.0, 62.3, 206.835)
    assert ReadabilityStats(TEXT).flesch_reading_ease == pytest.approx(18.66585106382979)


@pytest.mark.parametrize(
    ("preset", "flesch_reading_ease"),
    [("general", 18.66585106382979), ("classic", 22.942553191489367)],
)
def test_presets(preset, flesch_reading_ease):
    rs = ReadabilityStats(TEXT, preset=preset)
    assert rs.flesch_reading_ease == pytest.approx(flesch_reading_ease)
    assert rs.crawford_grade == pytest.approx(7.260021276595744)


def test_reading_ease_named_by_preset(capsys):
    """print_stats names the formula of the reading ease of the preset"""
    ReadabilityStats(TEXT, preset="classic").print_stats()
    assert "Flesch reading ease (Fernández Huerta)" in capsys.readouterr().out
    assert ReadabilityStats(TEXT).stats_desc["flesch_reading_ease"].endswith("(Szigriszt-Pazos)")


class TestQuoteByHand:
    """The docstring example: 10 words, 1 sentence, 23 syllables, 60 letters, 5 words of
    three or more syllables and 5 words of seven or more letters, checked by hand"""

    def test_flesch_reading_ease(self, quote):
        assert quote.flesch_reading_ease == pytest.approx(206.835 - 62.3 * 2.3 - 10)
        assert ReadabilityStats(QUOTE, preset="classic").flesch_reading_ease == pytest.approx(
            206.84 - 60 * 2.3 - 1.02 * 10
        )

    def test_gutierrez_polini_index(self, quote):
        assert quote.gutierrez_polini_index == pytest.approx(95.2 - 9.7 * 6 - 0.35 * 10)

    def test_crawford_grade(self, quote):
        assert quote.crawford_grade == pytest.approx(-0.205 * 10 + 0.049 * 230 - 3.407)

    def test_mu_index(self, quote):
        # letters per word 3, 4, 6, 2, 8, 8, 8, 8, 1, 12: mean 6, sample variance 106 / 9
        assert quote.mu_index == pytest.approx(6 / (106 / 9) * 100)
        assert quote.mu_index == pytest.approx(50.943396226415096)

    def test_sol_grade(self, quote):
        smog = 1.043 * (5 * 30) ** 0.5 + 3.1291
        assert quote.sol_grade == pytest.approx(-2.51 + 0.74 * smog)

    def test_lix_rix(self, quote):
        assert quote.lix == 60.0
        assert quote.rix == 5.0

    def test_consensus_grade(self, quote):
        # Crawford 5.8 -> 6, SOL 9.3 -> 9, reading ease 53.5 -> 11: median 9
        assert quote.consensus_grade == 9.0

    def test_reading_time(self, quote):
        assert quote.reading_time == pytest.approx(10 / 278)

    def test_descriptions(self, quote):
        assert quote.describe_level() == "algo difícil"
        assert quote.describe_level(scale="szigriszt") == "normal"
        # the classic preset is read on the scale of its own author
        classic = ReadabilityStats(QUOTE, preset="classic")
        assert classic.describe_level() == "bastante difícil"
        assert classic.describe_level(scale="inflesz") == "normal"
        assert quote.describe_level("mu_index") == "difícil"
        assert quote.describe_grade() == "ESO (12-16 years)"
        assert quote.describe_grade("crawford_grade") == "primary school, grades 4-6 (9-12 years)"


def test_flesch_reading_ease(rs):
    assert rs.flesch_reading_ease == pytest.approx(18.66585106382979)
    assert calc_flesch_reading_ease(23, 10, 1) == pytest.approx(53.545)
    assert calc_flesch_reading_ease(23, 10, 1, a=1.02, b=60, c=206.84) == pytest.approx(58.64)


def test_gutierrez_polini_index(rs):
    assert rs.gutierrez_polini_index == pytest.approx(25.193617021276605)
    assert calc_gutierrez_polini_index(60, 10, 1) == pytest.approx(33.5)


def test_crawford_grade(rs):
    assert rs.crawford_grade == pytest.approx(7.260021276595744)
    assert calc_crawford_grade(23, 10, 1) == pytest.approx(5.813)
    assert calc_crawford_grade(150, 100, 5) == pytest.approx(2.918)


def test_gutierrez_polini_index_with_word_filter():
    """The mean word length comes from the extracted words, not from the whole text"""
    rs = ReadabilityStats(TEXT, words_extractor=WordsExtractor(stopwords=STOPWORDS))
    letters = sum(letters * count for letters, count in rs.bs.c_letters.items())
    assert (rs.bs.n_words, letters) == (41, 372)
    assert rs.gutierrez_polini_index == pytest.approx(95.2 - 9.7 * 372 / 41 - 0.35 * 41 / 2)
    assert rs.gutierrez_polini_index > 95.2 - 9.7 * 519 / 41 - 0.35 * 41 / 2


def test_mu_index(rs):
    assert rs.mu_index == pytest.approx(41.096135343851365)
    # the worked example of the authors' manual: 18 words, mean 6.9444, sample variance 13.5844
    # (sum 125, sum of squares 1099), µ = 51.12
    manual = Counter([4, 6, 5, 5, 8, 14, 11, 11, 6, 1, 4, 10, 9, 11, 7, 3, 9, 1])
    assert calc_mu_index(manual) == pytest.approx(51.12, abs=0.01)
    assert calc_mu_index({3: 5, 5: 5}) == pytest.approx(360.0)
    assert calc_mu_index({0: 4, 3: 5, 5: 5}) == calc_mu_index({3: 5, 5: 5})
    assert isnan(calc_mu_index({3: 1}))
    assert isnan(calc_mu_index({3: 5}))
    assert isnan(calc_mu_index({}))


def test_sol_grade(rs):
    assert rs.sol_grade == pytest.approx(17.74101003761885)
    assert calc_smog_index(0, 1) == pytest.approx(3.1291)
    assert calc_smog_index(30, 30) == pytest.approx(8.8418, abs=0.0001)
    assert calc_sol_grade(30, 30) == pytest.approx(4.033, abs=0.001)
    assert calc_sol_grade(0, 1) == pytest.approx(-0.194466, abs=0.000001)


def test_formulas_of_the_core(rs):
    """The English formulas of the core stay attributes, outside get_stats"""
    n_complex = rs.bs.count_words_by_syllables(3)
    assert rs.smog_index == calc_smog_index(n_complex, rs.bs.n_sents)
    assert rs.sol_grade == pytest.approx(-2.51 + 0.74 * rs.smog_index)
    for stat in ("flesch_kincaid_grade", "coleman_liau_index", "gunning_fog_index"):
        assert isinstance(getattr(rs, stat), float)
        assert stat not in rs.get_stats()


def test_lix(rs):
    assert rs.lix == pytest.approx(84.23404255319149)
    assert calc_lix(5, 10, 1) == 60.0


def test_rix(rs):
    assert rs.rix == pytest.approx(17.5)
    assert calc_rix(2, 1) == 2.0


def test_consensus_grade(rs):
    assert rs.consensus_grade == 13.0
    grades = [getattr(rs, stat) for stat in READABILITY_GRADE_STATS]
    assert rs.consensus_grade == calc_consensus_grade(
        grades, flesch_reading_ease=rs.flesch_reading_ease, preset=rs.preset
    )


@pytest.mark.parametrize(("preset", "grade"), [("general", 8.0), ("classic", 8.5)])
def test_reading_ease_to_grade(preset, grade):
    assert ReadabilityStats(TEXT, preset=preset).reading_ease_to_grade(60) == grade


@pytest.mark.parametrize("preset", ["general", "classic"])
def test_reading_ease_by_the_preset(preset):
    rs = ReadabilityStats(TEXT, preset=preset)
    assert rs.level_scale("flesch_reading_ease") == READING_EASE_SCALES[PRESET_SCALES[preset]]
    for value in (-50, 0, 40, 65, 100, 130):
        assert rs.reading_ease_to_grade(value) == flesch_reading_ease_to_grade(
            value, preset=preset
        )


def test_subclass_presets():
    general = ReadabilityStats(TEXT)

    class Narrowed(ReadabilityStats):
        presets: ClassVar = {"general": READABILITY_PRESETS["general"]}

    class Added(ReadabilityStats):
        presets: ClassVar = {**READABILITY_PRESETS, "mine": READABILITY_PRESETS["general"]}

    # a preset of a subclass is read by the scales of the general one
    mine = Added(TEXT, preset="mine")
    assert Narrowed(TEXT).describe_level() == mine.describe_level() == general.describe_level()
    assert mine.reading_ease_to_grade(60) == general.reading_ease_to_grade(60)


def test_calc_consensus_grade():
    assert calc_consensus_grade([5.813, 9.258], flesch_reading_ease=53.545) == 9.0
    # the same reading ease is grade 11 on the INFLESZ bands and 10 on those of Flesch
    assert calc_consensus_grade([12.0], flesch_reading_ease=53.545) == 11.5
    assert calc_consensus_grade([12.0], flesch_reading_ease=53.545, preset="classic") == 11.0
    with pytest.raises(ValueError):
        calc_consensus_grade([1.0], flesch_reading_ease=50.0, preset="unknown")
    assert calc_consensus_grade([2.5, 2.5, 3.4]) == 3.0
    assert calc_consensus_grade([7.0]) == 7.0
    assert calc_consensus_grade([], flesch_reading_ease=60) == 8.0
    assert calc_consensus_grade([8, 8, 9, 9], flesch_reading_ease=60) == 8.0
    assert calc_consensus_grade([8.5]) == 9.0
    with pytest.raises(ValueError):
        calc_consensus_grade([])


@pytest.mark.parametrize(
    ("flesch_reading_ease", "grade"),
    [
        (120, 3),
        (80, 3),
        (79.9, 5),
        (65, 5),
        (60, 8),
        (55, 8),
        (54.9, 11),
        (40, 11),
        (39.9, 13),
        (-50, 13),
    ],
)
def test_flesch_reading_ease_to_grade(flesch_reading_ease, grade):
    assert flesch_reading_ease_to_grade(flesch_reading_ease) == grade
    assert flesch_reading_ease_to_grade(flesch_reading_ease, preset="general") == grade


@pytest.mark.parametrize(
    ("flesch_reading_ease", "grade"),
    [
        (120, 5),
        (90, 5),
        (89.9, 6),
        (80, 6),
        (75, 7),
        (65, 8.5),
        (55, 10),
        (45, 11),
        (35, 12),
        (29.9, 13),
        (-50, 13),
    ],
)
def test_flesch_reading_ease_to_grade_classic(flesch_reading_ease, grade):
    """The bands of Fernández Huerta are those of Flesch, with his own grades"""
    assert flesch_reading_ease_to_grade(flesch_reading_ease, preset="classic") == grade


def test_flesch_reading_ease_to_grade_preset_error():
    with pytest.raises(ValueError):
        flesch_reading_ease_to_grade(50.0, preset="unknown")


@pytest.mark.parametrize(
    ("value", "scale", "level"),
    [
        (95, "inflesz", "muy fácil"),
        (80, "inflesz", "muy fácil"),
        (79.9, "inflesz", "bastante fácil"),
        (65, "inflesz", "bastante fácil"),
        (60, "inflesz", "normal"),
        (55, "inflesz", "normal"),
        (54.9, "inflesz", "algo difícil"),
        (40, "inflesz", "algo difícil"),
        (39.9, "inflesz", "muy difícil"),
        (-10, "inflesz", "muy difícil"),
        (90, "szigriszt", "muy fácil"),
        (86, "szigriszt", "muy fácil"),
        (85, "szigriszt", "fácil"),
        (76, "szigriszt", "fácil"),
        (75, "szigriszt", "bastante fácil"),
        (66, "szigriszt", "bastante fácil"),
        (65, "szigriszt", "normal"),
        (51, "szigriszt", "normal"),
        (50, "szigriszt", "bastante difícil"),
        (36, "szigriszt", "bastante difícil"),
        (35, "szigriszt", "árido"),
        (16, "szigriszt", "árido"),
        (15, "szigriszt", "muy difícil"),
        (-5, "szigriszt", "muy difícil"),
        (95, "fernandez_huerta", "muy fácil"),
        (85, "fernandez_huerta", "fácil"),
        (75, "fernandez_huerta", "bastante fácil"),
        (65, "fernandez_huerta", "normal"),
        (55, "fernandez_huerta", "bastante difícil"),
        (40, "fernandez_huerta", "difícil"),
        (29.9, "fernandez_huerta", "muy difícil"),
    ],
)
def test_flesch_reading_ease_to_level(value, scale, level):
    assert flesch_reading_ease_to_level(value, scale=scale) == level


def test_flesch_reading_ease_to_level_error():
    with pytest.raises(ValueError):
        flesch_reading_ease_to_level(50, scale="unknown")


@pytest.mark.parametrize(
    ("value", "level"),
    [
        (100, "muy fácil"),
        (91, "muy fácil"),
        (90.9, "fácil"),
        (81, "fácil"),
        (75, "un poco fácil"),
        (65, "adecuado"),
        (55, "un poco difícil"),
        (40, "difícil"),
        (30, "muy difícil"),
        (0, "muy difícil"),
        (533.3, "muy fácil"),
    ],
)
def test_mu_to_level(value, level):
    assert mu_to_level(value) == level


def test_level_of_an_undefined_value():
    with pytest.raises(ParameterError, match="finite"):
        mu_to_level(float("nan"))
    with pytest.raises(ParameterError, match="finite"):
        flesch_reading_ease_to_level(float("nan"))


@pytest.mark.parametrize(
    ("grade", "expected"),
    [
        (-3, "primary school, grades 1-3 (6-9 years)"),
        (0.4, "primary school, grades 1-3 (6-9 years)"),
        (3.5, "primary school, grades 4-6 (9-12 years)"),
        (6.49, "primary school, grades 4-6 (9-12 years)"),
        (8, "ESO (12-16 years)"),
        (10.4, "ESO (12-16 years)"),
        (10.5, "bachillerato (16-18 years)"),
        (12, "bachillerato (16-18 years)"),
        (14, "university (18-22 years)"),
        (16.4, "university (18-22 years)"),
        (16.5, "postgraduate (over 22 years)"),
        (40, "postgraduate (over 22 years)"),
    ],
)
def test_grade_to_age(grade, expected):
    assert grade_to_age(grade) == expected


def test_grade_to_age_levels():
    levels = ((1, 6, "primaria", "6-12 años"),)
    assert (
        grade_to_age(4, levels=levels, above=("secundaria", "más de 12 años"))
        == "primaria (6-12 años)"
    )
    assert (
        grade_to_age(7, levels=levels, above=("secundaria", "más de 12 años"))
        == "secundaria (más de 12 años)"
    )


def test_describe_grade(rs):
    assert rs.describe_grade() == grade_to_age(rs.consensus_grade)
    assert rs.describe_grade("sol_grade") == grade_to_age(rs.sol_grade)
    assert ReadabilityStats("Mi mamá me mima.").describe_grade() == (
        "primary school, grades 1-3 (6-9 years)"
    )
    with pytest.raises(ValueError):
        rs.describe_grade("lix")


def test_describe_level(rs):
    assert rs.describe_level() == "muy difícil"
    assert rs.describe_level() == rs.describe_level(scale=PRESET_SCALES[rs.preset])
    assert rs.describe_level(scale="szigriszt") == "árido"
    assert rs.describe_level(scale="fernandez_huerta") == "muy difícil"
    assert rs.describe_level("mu_index") == "difícil"
    assert rs.describe_level("lix") == "very hard texts, laws and bureaucratic language"
    assert rs.describe_level(scale="inflesz") == rs.describe_level()
    with pytest.raises(ParameterError, match="no scale of bands"):
        rs.describe_level("rix")
    with pytest.raises(ParameterError, match="no scale of bands"):
        rs.describe_level("gutierrez_polini_index")
    with pytest.raises(ParameterError):
        rs.describe_level(scale="unknown")
    with pytest.raises(ParameterError, match="choice of scales"):
        rs.describe_level("mu_index", scale="szigriszt")
    # A name or a scale that is not a string is no metric and no scale
    for stat in (["lix"], np.array(["lix"]), None):
        assert rs.level_scale(stat) is None
        with pytest.raises(UnknownStatError):
            rs.describe_level(stat)
    with pytest.raises(ParameterError, match="Unknown scale"):
        rs.describe_level(scale=[])


@pytest.mark.parametrize(
    ("preset", "expected"),
    [
        (
            "general",
            {
                "flesch_reading_ease": "algo difícil",
                "gutierrez_polini_index": None,
                "crawford_grade": "primary school, grades 4-6 (9-12 years)",
                "mu_index": "difícil",
                "sol_grade": "ESO (12-16 years)",
                "lix": "very hard texts, laws and bureaucratic language",
                "rix": "ESO (12-16 years)",
                "consensus_grade": "ESO (12-16 years)",
                "reading_time": None,
            },
        ),
        ("classic", {"flesch_reading_ease": "bastante difícil"}),
    ],
)
def test_describe(preset, expected):
    rs = ReadabilityStats(QUOTE, preset=preset)
    for stat, reading in expected.items():
        assert rs.describe(stat) == reading
    assert rs.describe("flesch_reading_ease") == rs.describe_level()
    for stat in (
        "flesch_kincaid_grade",
        "coleman_liau_index",
        "automated_readability_index",
        "smog_index",
        "gunning_fog_index",
    ):
        assert rs.describe(stat) is None


def test_describe_rix_by_the_school_stages():
    # RIX 5.0 is grade 10 of Anderson, the last year of ESO
    assert ReadabilityStats(QUOTE).rix == 5.0
    assert ReadabilityStats(QUOTE).describe("rix") == grade_to_age(10)


def test_describe_an_undefined_value():
    rs = ReadabilityStats("Sol.")
    assert isnan(rs.mu_index)
    assert rs.describe("mu_index") is None
    with pytest.raises(ParameterError, match="finite"):
        rs.describe_level("mu_index")


def test_describe_unknown_metric(rs):
    with pytest.raises(UnknownStatError):
        rs.describe("unknown")


def test_reading_time(rs):
    assert rs.reading_time == pytest.approx(94 / 278)
    assert calc_reading_time(278, wpm=139) == 2.0
    with pytest.raises(ValueError):
        calc_reading_time(100, wpm=0)


def test_reading_time_by_speed(rs):
    assert rs.reading_time_by_speed(278) == rs.reading_time
    assert rs.reading_time_by_speed(94) == 1.0
    with pytest.raises(ValueError):
        rs.reading_time_by_speed(-1)


def test_reading_time_by_norm(rs):
    aloud, silent = rs.reading_time_by_norm("grade_4")
    assert (aloud, silent) == (pytest.approx(94 / 104), pytest.approx(94 / 125))
    assert rs.reading_time_by_norm("adult")[1] == rs.reading_time
    assert rs.reading_time_by_norm("grade_1")[0] < rs.reading_time_by_norm("grade_1")[1]
    assert list(READING_SPEED_NORMS) == [f"grade_{i}" for i in range(1, 12)] + ["adult"]
    with pytest.raises(ValueError):
        rs.reading_time_by_norm("grade_12")


def test_get_stats(rs):
    stats = rs.get_stats()
    assert isinstance(stats, dict)
    assert list(stats) == list(READABILITY_STATS_DESC)
    for key in READABILITY_STATS_DESC:
        assert stats[key] == getattr(rs, key)


def test_print_stats(capsys, rs):
    rs.print_stats()
    captured = capsys.readouterr()
    assert captured.out.count("|") == len(READABILITY_STATS_DESC) + 1
    assert "Legibilidad µ" in captured.out


@pytest.mark.parametrize(
    "value",
    [
        lambda: calc_gutierrez_polini_index(10, 0, 1),
        lambda: calc_gutierrez_polini_index(10, 5, 0),
        lambda: calc_crawford_grade(10, 0, 2),
        lambda: calc_sol_grade(3, 0),
        lambda: calc_flesch_reading_ease(10, 5, 0),
    ],
)
def test_formulas_without_words_or_sentences(value):
    assert isnan(value())


def test_crawford_grade_without_sentences():
    assert calc_crawford_grade(10, 5, 0) == pytest.approx(0.049 * 100 * 10 / 5 - 3.407)


@pytest.mark.parametrize("formula", [calc_crawford_grade, calc_gutierrez_polini_index])
def test_formula_counts(formula):
    """A count is a non-negative integer, as in the formulas of the core"""
    with pytest.raises(ParameterError, match=r"^The n_words cannot be negative$"):
        formula(10, -1, 2)
    with pytest.raises(ParameterError, match=r"^The n_words must be an integer"):
        formula(10, 5.5, 2)
