from __future__ import annotations

import functools
from collections.abc import Callable, Iterable, Iterator
from functools import lru_cache
from typing import TYPE_CHECKING, Any, TypeVar, cast

import anyts.document
import esmorph
import essyntax
from anyseg import Document, Segmenter
from anyts.constants import MESSAGES
from anyts.document import to_document
from anyts.utils import (
    check_tree_word,
    check_word,
    count_words_by_spans as count_words_by_spans,
    find_phrases as find_phrases,
    fold_form,
    is_punctuation,
)

from .constants import VERBAL_NOUN_EXCLUDED, VERBAL_NOUN_LEMMAS, VERBAL_NOUN_SUFFIXES
from .exceptions import SourceError, SourceTypeError

if TYPE_CHECKING:
    from anyts.document import Tree

# The segmenter of Spanish into tokens and sentences
_SEGMENTER = Segmenter("es")

F = TypeVar("F", bound=Callable[..., Any])


def _takes_word(function: F) -> F:
    """A function of a word of the tree: a value that is not a TreeWord raises SourceTypeError;
    the package calls the version without the check (unchecked of the core)"""

    @functools.wraps(function)
    def checked(word: object, *args: Any, **kwargs: Any) -> Any:
        check_tree_word(word)
        return function(word, *args, **kwargs)

    checked.__unchecked__ = function  # type: ignore[attr-defined]
    return cast(F, checked)


def _takes_words(function: F) -> F:
    """A function of a sequence of words of the tree: every word is checked, an iterator is
    read once"""

    @functools.wraps(function)
    def checked(words: Iterable[object], *args: Any, **kwargs: Any) -> Any:
        words = list(words)
        for word in words:
            check_tree_word(word)
        return function(words, *args, **kwargs)

    checked.__unchecked__ = function  # type: ignore[attr-defined]
    return cast(F, checked)


def _word_cache(maxsize: int) -> Callable[[F], F]:
    """A cache of a function of a word that checks the word before the cache: a word that is not
    a string raises SourceTypeError, not the TypeError of hashing; cache_info and cache_clear are
    those of the cache"""

    def decorate(function: F) -> F:
        cached = lru_cache(maxsize=maxsize)(function)

        @functools.wraps(function)
        def checked(word: object, *args: Any, **kwargs: Any) -> Any:
            check_word(word)
            return cached(word, *args, **kwargs)

        checked.cache_info = cached.cache_info  # type: ignore[attr-defined]
        checked.cache_clear = cached.cache_clear  # type: ignore[attr-defined]
        return cast(F, checked)

    return decorate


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
    _check_text(text)
    return ((span.start, span.end, span.text) for span in _SEGMENTER.tokenize(text))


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
    return (token for token in iter_tokens(text) if not is_punctuation(token[2]))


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
    _check_text(text)
    return ((span.start, span.end, span.text) for span in _SEGMENTER.sentenize(text))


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
    if isinstance(source, str):
        return _SEGMENTER.segment(source)
    return to_document(source)


def _annotate_text(text: str) -> Document:
    """The document of a string (get_document) with the lemmas, the parts of speech and the
    features of esMorph in the context of its sentences; a token esMorph reads as several
    words (dámelo) gets them"""
    return _get_morph_analyzer().annotate(_SEGMENTER.segment(text))


@lru_cache(maxsize=1)
def _get_syntax_parser() -> essyntax.Parser:
    """
    Getting the dependency parser esSyntax

    Returns:
        Parser: Dependency parser
    """
    return essyntax.Parser()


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
    global _last_parse
    document = get_document(source)
    if isinstance(source, str):
        return _parsed(document)
    if any(head is not None for head in document.column("head")):
        return document
    last = _last_parse
    if last is not None and last[0] is document:
        return last[1]
    parsed = _parsed(_copy_tokens(document))
    _last_parse = (document, parsed)
    return parsed


# A document without a dependency parse and its parsed copy from the last call of parse_document
_last_parse: tuple[Document, Document] | None = None


def _parsed(document: Document) -> Document:
    """The document with the analyses of esMorph and the tree of esSyntax"""
    document = _get_morph_analyzer().annotate(document)
    _get_syntax_parser().annotate(document)
    return document


def _copy_tokens(document: Document) -> Document:
    """A document with the tokens, the sentences and the words of the multiword tokens of
    document (buscarlas - buscar, las), without the annotation of the words"""
    tokens = document.tokens
    starts: list[int] = []
    sentence = -1
    for number, token in enumerate(tokens):
        if token.sentence.index != sentence:
            starts.append(number)
            sentence = token.sentence.index
    return Document.from_tokens(
        document.text,
        [token.start for token in tokens],
        [token.end for token in tokens],
        sentence_starts=starts,
        words={
            number: [word.form for word in token.words]
            for number, token in enumerate(tokens)
            if len(token.words) > 1
        },
    )


# The error of a source that is no Document names the function that parses one
_TREE_MESSAGES = {
    "tree_document_type": (
        "A Document of anySeg is expected, not {type}: make it with parse_document"
    )
}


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
    tree = anyts.document.get_tree(document, messages=_TREE_MESSAGES)
    if tree.words and not any(document.column("deprel")):
        raise SourceError(f"{MESSAGES['no_parse']}, for example from parse_document")
    return tree


def _check_text(text: object) -> None:
    """A text that is not a string"""
    if not isinstance(text, str):
        raise SourceTypeError(MESSAGES["text_type"].format(type=type(text).__name__))


@lru_cache(maxsize=1)
def _get_morph_analyzer() -> esmorph.Analyzer:
    """
    Getting the morphological analyzer esMorph

    Returns:
        Analyzer: Morphological analyzer
    """
    return esmorph.Analyzer()


@_word_cache(maxsize=131072)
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
    analyses = _get_morph_analyzer().analyze(word)
    if not analyses:
        return word
    return next((analysis for analysis in analyses if analysis.pos == pos), analyses[0]).lemma


@lru_cache(maxsize=131072)
def _verb_lemmas(word: str) -> tuple[str, ...]:
    """Lemmas of the analyses of a word form as a verb or an auxiliary (VERB, AUX) of esMorph,
    in their order: fue - ser, ir"""
    analyses = _get_morph_analyzer().analyze(word)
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
