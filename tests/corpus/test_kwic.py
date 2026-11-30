import pytest

from ests.corpus import Concordance, format_kwic, kwic, print_kwic
from ests.exceptions import ParameterError, SourceTypeError
from ests.utils import get_document, parse_document

text = (
    "El gato estaba en la ventana. Al gato lo llamaban Tom, y los gatos querían la ventana. "
    "Porque el gato dormía."
)


def test_kwic():
    assert kwic(text, "gato", window=2) == [
        Concordance(3, 7, "El", "gato", "estaba en"),
        Concordance(33, 37, "ventana. Al", "gato", "lo llamaban"),
        Concordance(97, 101, "Porque el", "gato", "dormía"),
    ]


def test_kwic_without_context():
    assert kwic(text, "gato", window=0) == [
        Concordance(3, 7, "", "gato", ""),
        Concordance(33, 37, "", "gato", ""),
        Concordance(97, 101, "", "gato", ""),
    ]


def test_kwic_by_case():
    assert [line.keyword for line in kwic("Gato y gato", "gato")] == ["Gato", "gato"]
    assert [line.keyword for line in kwic("Gato y gato", "gato", ignore_case=False)] == ["gato"]
    # An abbreviation is the same word in every case, with or without the period the end of a
    # sentence splits off
    assert [line.keyword for line in kwic("Era el Sr. Pérez.", "sr. pérez")] == ["Sr. Pérez"]
    assert [line.keyword for line in kwic("Vive en ee. uu. ahora", "EE. UU.")] == ["ee. uu."]
    assert [line.keyword for line in kwic("DEL ILMO. SR. OBISPO", "sr. obispo")] == ["SR. OBISPO"]
    assert [line.keyword for line in kwic("Ver PÁG. 5", "Pág. 5")] == ["PÁG. 5"]
    assert [line.keyword for line in kwic("Abre a las 10 A.M. y cierra", "10 a.m.")] == ["10 A.M."]
    assert [line.keyword for line in kwic("El Sr. García vino. Vino el Sr.", "Sr.")] == [
        "Sr.",
        "Sr",
    ]


@pytest.mark.parametrize("ignore_case", [True, False])
def test_kwic_abbreviation_of_a_document(ignore_case):
    """An abbreviation of a keyword is found in a Document with or without folding the case"""
    document = parse_document("El Sr. García vino y vio la Pág. 5.")
    for keyword in ("Sr.", "Sr. García", "Pág. 5"):
        assert [line.keyword for line in kwic(document, keyword, ignore_case=ignore_case)] == [
            keyword
        ]
        assert [
            line.keyword for line in kwic(document.text, keyword, ignore_case=ignore_case)
        ] == [keyword]
    assert kwic(document, "sr.", ignore_case=False) == []


def test_kwic_abbreviation_by_lemma():
    """An abbreviation and its form at the end of a sentence share a lemma"""
    text = "Compró pan, etc. y leche. Vio la pág. 5. Compró pan, etc."
    for source in (text, parse_document(text)):
        found = kwic(source, "etc.", by_lemma=True)
        assert [line.keyword.removesuffix(".") for line in found] == ["etc", "etc"]
        assert [line.keyword for line in kwic(source, "pág.", by_lemma=True)] == ["pág."]
    # Inside the keyword and at its end an abbreviation has the same lemmas
    text = "Llegó el señor García. Vio al Sr. García."
    assert [line.keyword for line in kwic(text, "Sr. García", by_lemma=True)] == ["Sr. García"]


def test_kwic_by_lemma_of_a_verb_with_clitics():
    """A token of several words is found by the lemma of its first word, as a verb"""
    for source in ("Dime la verdad.", parse_document("Dime la verdad.")):
        assert [line.keyword for line in kwic(source, "decir", by_lemma=True)] == ["Dime"]


def test_kwic_by_lemma():
    assert [line.keyword for line in kwic(text, "gato", by_lemma=True)] == [
        "gato",
        "gato",
        "gatos",
        "gato",
    ]
    assert kwic(text, "gatos", by_lemma=True) == kwic(text, "gato", by_lemma=True)


def test_kwic_of_a_phrase():
    expected = [Concordance(67, 85, "gatos", "querían la ventana", ". Porque")]
    assert kwic(text, "querían la ventana", window=1) == expected
    assert kwic(text, "querer la ventana", window=1, by_lemma=True) == expected


def test_kwic_phrase_stays_within_a_sentence():
    text = "Vi al gato. Duerme mucho. El gato duerme."
    assert [line.start for line in kwic(text, "gato duerme")] == [29]
    assert [line.keyword for line in kwic(text, "gato. Duerme")] == ["gato. Duerme", "gato duerme"]
    assert [line.start for line in kwic(parse_document(text), "gato duerme")] == [29]


@pytest.mark.parametrize(
    ("text", "keyword", "found"),
    [
        (
            "Tú eres un hombre honrado... piensa en tus hijas.",
            "honrado piensa",
            "honrado... piensa",
        ),
        ("Iba de caza, pero ¡ay! tomaba el sendero de la montaña.", "ay tomaba", "ay! tomaba"),
    ],
)
def test_kwic_phrase_within_a_spanish_sentence(text, keyword, found):
    """A string, a Document and a parsed Document end a sentence by the Spanish rules"""
    for source in (text, get_document(text), parse_document(text)):
        assert [line.keyword for line in kwic(source, keyword)] == [found]


def test_kwic_of_an_absent_word():
    assert kwic(text, "perro") == []


def test_kwic_does_not_overlap():
    assert kwic("gato gato gato", "gato gato") == [Concordance(0, 9, "", "gato gato", "gato")]


def test_kwic_collapses_whitespace():
    assert kwic("El gato:\n\n  «duerme» tranquilo", "duerme", window=1) == [
        Concordance(13, 19, "gato: «", "duerme", "» tranquilo")
    ]
    assert kwic("gato\n\tduerme en la cama", "gato duerme", window=1) == [
        Concordance(0, 12, "", "gato duerme", "en")
    ]


def test_kwic_of_a_document():
    assert kwic(get_document(text), "gato", window=2) == kwic(text, "gato", window=2)


def test_kwic_by_lemma_with_the_part_of_speech():
    """A word takes the lemma of its part of speech: of the tags of a Document, of esMorph in
    the context of its sentence in a string"""
    text = "Mi amigo vino con una botella de vino."
    for source in (text, parse_document(text)):
        assert [(line.start, line.keyword) for line in kwic(source, "venir", by_lemma=True)] == [
            (9, "vino")
        ]
        assert [line.start for line in kwic(source, "vino", by_lemma=True)] == [9, 33]


@pytest.mark.parametrize(
    ("keyword", "expected"),
    [
        ("venir", ["vendrían", "vinieron"]),
        ("vendrían", ["vendrían", "vinieron"]),
        ("poner", ["pusiste"]),
    ],
)
def test_kwic_of_a_document_finds_what_the_tagger_misreads(keyword, expected):
    text = "Ellas dijeron que vendrían mañana, pero no vinieron. ¿Dónde pusiste las llaves?"
    document = parse_document(text)
    assert [line.keyword for line in kwic(document, keyword, by_lemma=True)] == expected
    assert {line.keyword for line in kwic(text, keyword, by_lemma=True)} <= set(expected)


def test_kwic_of_a_document_finds_every_word_by_its_own_form():
    text = "Ellas dijeron que vendrían mañana, pero no vinieron. ¿Dónde pusiste las llaves?"
    document = parse_document(text)
    for word in ("dijeron", "vendrían", "vinieron", "pusiste", "llaves"):
        assert word in [line.keyword for line in kwic(document, word, by_lemma=True)]


@pytest.mark.parametrize(
    ("text", "keyword", "expected"),
    [
        ("Viajó a EE. UU. en mayo.", "EE. UU.", "EE. UU."),
        ("¿Dónde está?", "¿Dónde", "Dónde"),
        ("Pagó 20 € por él.", "20 €", "20"),
    ],
)
def test_kwic_splits_the_keyword_like_the_text(text, keyword, expected):
    assert [line.keyword for line in kwic(text, keyword)] == [expected]
    assert [line.keyword for line in kwic(parse_document(text), keyword)] == [expected]


def test_kwic_of_a_wrong_source():
    with pytest.raises(SourceTypeError):
        kwic(["gato"], "gato")


@pytest.mark.parametrize(("keyword", "window"), [("  ", 5), ("¿?", 5), ("gato", -1)])
def test_kwic_errors(keyword, window):
    with pytest.raises(ParameterError):
        kwic(text, keyword, window=window)


def test_format_kwic():
    lines = kwic(text, "gato", window=2, by_lemma=True)
    assert format_kwic(lines, width=10).split("\n") == [
        "        El  gato   estaba en",
        "entana. Al  gato   lo llamaba",
        "     y los  gatos  querían la",
        " Porque el  gato   dormía",
    ]
    assert format_kwic([]) == ""
    assert format_kwic(kwic("gato\nduerme", "gato duerme"), width=1).split("\n") == [
        "   gato duerme  "
    ]


@pytest.mark.parametrize("width", [0, -1])
def test_format_kwic_errors(width):
    with pytest.raises(ParameterError):
        format_kwic(kwic(text, "gato"), width=width)


def test_print_kwic(capsys):
    lines = kwic(text, "gato", window=2)
    print_kwic(lines, width=10)
    assert capsys.readouterr().out == format_kwic(lines, width=10) + "\n"


def test_kwic_byte_order_mark():
    text = "\ufeffGato y gato."
    assert len(kwic(text, "gato")) == len(kwic(parse_document(text), "gato")) == 2
