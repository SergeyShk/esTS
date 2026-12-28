from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache
from typing import TYPE_CHECKING

import esmorph
import essyntax
from anyseg import Document, Segmenter
from anyts.constants import MESSAGES
from anyts.language import Language
from anyts.utils import (
    check_word,
    count_words_by_spans as count_words_by_spans,
    find_phrases as find_phrases,
    fold_form,
    is_document,
    word_cache,
)

from .constants import VERBAL_NOUN_EXCLUDED, VERBAL_NOUN_LEMMAS, VERBAL_NOUN_SUFFIXES

if TYPE_CHECKING:
    from anyts.document import Tree

# The input of Spanish: the errors of a tree name the function that parses a document
_SPANISH = Language(
    Segmenter("es"),
    esmorph.Analyzer,
    essyntax.Parser,
    messages={
        "tree_document_type": (
            "A Document of anySeg is expected, not {type}: make it with parse_document"
        ),
        "no_parse": f"{MESSAGES['no_parse']}, for example from parse_document",
    },
)


def iter_tokens(text: str) -> Iterator[tuple[int, int, str]]:
    """
    Tokenizing a string with the segmenter anySeg

    Description:
        Tokens follow the conventions of UD for Spanish (AnCora): the dashes of
        a dialogue glued to the words are tokens of their own (--No --dijo él),
        punctuation marks (¿, ¡), numbers (1.500,50, 3.º, 1990-1995) and
        abbreviations (Sr., p.ej.) are single tokens, as are contractions (del,
        al) and words with enclitic pronouns (dámelo); an abbreviation written
        with spaces is a token for each part (EE., UU.), and the period of one
        that ends a sentence is a token of its own. A byte order mark is no
        token, a lone surrogate is a token of its own

    Arguments:
        text (str): Text string

    Returns:
        iterator[tuple[int, int, str]]: Position of the first character,
            position after the last character and text of each token

    Raises:
        SourceTypeError: If the text is not a string

    Example:
        >>> from ests.utils import iter_tokens
        >>> [token for *_, token in iter_tokens("--Dámelo --dijo el Sr. García.")]
        ['--', 'Dámelo', '--', 'dijo', 'el', 'Sr.', 'García', '.']
    """
    return _SPANISH.iter_tokens(text)


def iter_text_words(text: str) -> Iterator[tuple[int, int, str]]:
    """
    Extracting words with positions from a string

    Description:
        The tokens of iter_tokens without punctuation marks and symbols,
        as in WordsExtractor

    Arguments:
        text (str): Text string

    Returns:
        iterator[tuple[int, int, str]]: Position of the first character,
            position after the last character and text of each word

    Raises:
        SourceTypeError: If the text is not a string

    Example:
        >>> from ests.utils import iter_text_words
        >>> list(iter_text_words("¡Hola, mundo!"))
        [(1, 5, 'Hola'), (7, 12, 'mundo')]
    """
    return _SPANISH.iter_text_words(text)


def iter_text_sents(text: str) -> Iterator[tuple[int, int, str]]:
    """
    Splitting a string into sentences of the segmenter anySeg, with positions

    Description:
        A sentence ends with a period, an exclamation or question mark or an
        ellipsis before a word in upper case, a digit, an inverted mark, an opening
        quote or bracket or a dash of a dialogue; a dash before a word in lower case
        opens a remark of the narrator and keeps the sentence going. A period after
        an abbreviation (Sr., p. ej.) or an initial does not end a sentence, unless
        the abbreviation may close one (etc., p. m., EE. UU.) and a word in upper
        case follows. A blank line ends a sentence, as does a line without a final
        mark before a line in upper case, a dash or a list marker (a heading, an
        item of a list); a line break before a word in lower case does not.
        Sentences are stripped of the surrounding whitespace

    Arguments:
        text (str): Text string

    Returns:
        iterator[tuple[int, int, str]]: Position of the first character,
            position after the last character and text of each sentence

    Raises:
        SourceTypeError: If the text is not a string

    Example:
        >>> from ests.utils import iter_text_sents
        >>> list(iter_text_sents("Hola.  ¿Qué tal?"))
        [(0, 5, 'Hola.'), (7, 16, '¿Qué tal?')]
        >>> [sent for *_, sent in iter_text_sents("--Sí --dijo él--. Vámonos.")]
        ['--Sí --dijo él--.', 'Vámonos.']
    """
    return _SPANISH.iter_text_sents(text)


def get_document(source: str | Document) -> Document:
    """
    Getting the document of a data source in the model of anySeg

    Description:
        A string is segmented by anySeg (the tokens of iter_tokens, the sentences
        of iter_text_sents); a Document is returned as it is

    Arguments:
        source (str|Document): Data source

    Returns:
        Document: Document of anySeg

    Raises:
        SourceTypeError: If the source is neither a string nor a Document

    Example:
        >>> from ests.utils import get_document
        >>> document = get_document("Vino del pueblo. ¿Y tú?")
        >>> [token.text for token in document.tokens]
        ['Vino', 'del', 'pueblo', '.', '¿', 'Y', 'tú', '?']
        >>> [word.form for word in document.tokens[1].words]
        ['de', 'el']
    """
    return _SPANISH.get_document(source)


def _has_morphology(source: object) -> bool:
    """Whether a source is a Document with the parts of speech and the lemmas"""
    return is_document(source) and any(source.column("upos")) and any(source.column("lemma"))


def parse_document(source: str | Document) -> Document:
    """
    Getting the document of anySeg with its morphology and syntax

    Description:
        The document of get_document with the lemmas, the parts of speech and the
        features of esMorph in the context of its sentences and the dependency tree
        of esSyntax; a token esMorph reads as several words (dámelo) gets them. A
        Document with a dependency parse is returned as it is, one without it is
        parsed as a copy with the same tokens and sentences; the copy of the last
        such document is kept, so that the syntax and the highlighting of one
        document parse it once

    Arguments:
        source (str|Document): Data source

    Returns:
        Document: Parsed document of anySeg

    Raises:
        SourceTypeError: If the source is neither a string nor a Document

    Example:
        >>> from ests import parse_document
        >>> document = parse_document("Salió del cine.")
        >>> [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
        [('Salió', 'salir', 'VERB', 0, 'root'), ('de', 'de', 'ADP', 4, 'case'), ('el', 'el', 'DET', 4, 'det'), ('cine', 'cine', 'NOUN', 1, 'obl'), ('.', '.', 'PUNCT', 1, 'punct')]
    """
    return _SPANISH.parse_document(source)


def get_tree(document: Document) -> Tree:
    """
    Getting the dependency tree of a document

    Description:
        The tree of the document of the anyTS core (anyts.document.get_tree) when
        the document has a dependency parse; an empty document has an empty tree

    Arguments:
        document (Document): Document of anySeg with a dependency parse (parse_document)

    Returns:
        Tree: Tree of the document

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse

    Example:
        >>> from ests.utils import get_tree, parse_document
        >>> [(word.form, word.deprel) for word in get_tree(parse_document("El gato duerme.")).words]
        [('El', 'det'), ('gato', 'nsubj'), ('duerme', 'root'), ('.', 'punct')]
    """
    return _SPANISH.get_tree(document)


@word_cache(maxsize=131072)
def lemmatize(word: str, *, pos: str = "") -> str:
    """
    Lemmatizing a word form with esMorph given its part of speech of Universal Dependencies

    Description:
        The lemma of the first analysis with the part of speech (vino: NOUN -
        vino, VERB - venir), and without the part of speech or such an analysis
        the lemma of the first analysis (Tienes - tener, cantándole - cantar,
        del - de); a word without analyses is its own lemma

    Arguments:
        word (str): Word form
        pos (str): Part of speech of UD

    Returns:
        str: Lemma

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ests.utils import lemmatize
        >>> lemmatize("vino"), lemmatize("vino", pos="VERB")
        ('vino', 'venir')
    """
    analyses = _SPANISH.analyzer.analyze(word)
    if not analyses:
        return word
    return next((analysis for analysis in analyses if analysis.pos == pos), analyses[0]).lemma


@lru_cache(maxsize=131072)
def _verb_lemmas(word: str) -> tuple[str, ...]:
    """Lemmas of the analyses of a word form as a verb or an auxiliary (VERB, AUX) of esMorph,
    in their order: fue - ser, ir"""
    analyses = _SPANISH.analyzer.analyze(word)
    return tuple(dict.fromkeys(a.lemma for a in analyses if a.pos in ("VERB", "AUX")))


def is_verbal_noun(lemma: str) -> bool:
    """
    Checking whether a lemma is a noun derived from a verb, by its suffix

    Description:
        A suffix of VERBAL_NOUN_SUFFIXES (-ción, -miento, -aje...) but for the
        frequent nouns of other origins of VERBAL_NOUN_EXCLUDED (ciencia), or
        a lemma of VERBAL_NOUN_LEMMAS, the nouns derived without a suffix (uso,
        pago); the rarer nouns of other origins match too (vocación)

    Arguments:
        lemma (str): Lemma of a noun

    Returns:
        bool: Result of the check

    Raises:
        SourceTypeError: If the lemma is not a string

    Example:
        >>> from ests.utils import is_verbal_noun
        >>> is_verbal_noun("revisión"), is_verbal_noun("uso"), is_verbal_noun("ciencia")
        (True, True, False)
    """
    check_word(lemma, "lemma")
    lemma = fold_form(lemma)
    return (
        lemma.endswith(VERBAL_NOUN_SUFFIXES) and lemma not in VERBAL_NOUN_EXCLUDED
    ) or lemma in VERBAL_NOUN_LEMMAS
