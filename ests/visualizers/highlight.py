from __future__ import annotations

from bisect import bisect_right
from collections.abc import Callable, Collection, Iterable, Sequence
from itertools import islice
from typing import TYPE_CHECKING

import anyts.document
import anyts.visualizers.highlight
from anyts.constants import ALLITERATION_MIN_WORD_LEN, ALLITERATION_THRESHOLD, AUXILIARY_DEPS
from anyts.document import TreeWord
from anyts.syntax_stats import base_dep, get_children, get_phrase, get_words, is_root, phrase_len
from anyts.utils import (
    check_words,
    fold_form,
    has_feature,
    has_words,
    in_order,
    is_number,
    is_punctuation,
    unchecked,
)
from anyts.visualizers.highlight import (
    Highlight as Highlight,
    Sent as Sent,
    Word as Word,
    find_words,
    group_words_by_sents as group_words_by_sents,
    tokens_span,
)

from ..cohesion_stats import CohesionStats, is_connector_blocked
from ..constants import (
    COMPOUND_PREPOSITIONS,
    CONNECTOR_CLASSES,
    CONNECTOR_KINDS,
    CONTEXT_BREAKS,
    ENCLITICS,
    HIGHLIGHT_COMPLEX_SYL_FACTOR,
    HIGHLIGHT_DEFAULT_LAYERS,
    HIGHLIGHT_LAYER_ANNOTATIONS,
    HIGHLIGHT_LAYER_STYLES,
    HIGHLIGHT_LAYERS_DESC,
    LONG_SENT_WORD_FACTOR,
    MISMO_AGREEMENT,
    MISMO_ARTICLES,
    MISMO_COMPARATIVE,
    MISMO_FORMS,
    MISMO_IDIOM_VERBS,
    OFFICIALESE_CLICHES,
    PARENTHETICALS,
    PASSIVE_AUX,
    PREDICATIVE_OBJECT_VERBS,
    PREDICATIVE_VERBS,
    SE_PASSIVE_DEP,
    SET_OFF_PARENTHETICALS,
    SOUND_FREQUENCIES,
    SOUND_SPELLINGS,
    VOWEL_SOUNDS,
)
from ..datasets.freq_dict import lemma_key
from ..extractors import NUMBER_PATTERN
from ..lexical_stats import _is_out_of_bands, get_rank
from ..phon_stats import CONSONANT_SOUNDS, transcribe
from ..style_stats import _is_set_off, expand_phrases, is_cliche_in_context, is_stopword
from ..syllables import count_syllables
from ..syntax_stats import (
    find_split_predicates,
    is_agentless,
    is_de_modifier,
    is_gerund_clause,
    is_participle_clause,
    is_passive,
)
from ..utils import (
    _annotate_text,
    _takes_word,
    get_document,
    get_tree,
    is_verbal_noun,
    lemmatize,
    parse_document,
)

if TYPE_CHECKING:
    from anyseg import Document

# Frequencies of the consonant sounds for the alliteration
ALLITERATION_FREQUENCIES = {sound: SOUND_FREQUENCIES[sound] for sound in CONSONANT_SOUNDS}
# Relations of an anaphoric el mismo to its head, of the words of its noun phrase, and the parts of
# speech that go on a noun phrase after a mismo a parser attaches to its article
ARGUMENT_DEPS = frozenset({"nsubj", "obj", "iobj", "obl", "nmod", "conj"})
NP_DEPS = frozenset({"det", "case", "cc"})
NOMINAL_POS = frozenset({"NOUN", "PROPN", "ADJ", "NUM", "PRON"})
# Pronoun types of a determiner that opens a noun phrase of its own, not a modifier coordinated
# with mismo before their noun (de la misma o distinta categoría)
NP_OPENING_PRON_TYPES = frozenset({"Art", "Prs"})

# Functions of a word of the tree without its check, for the words of the trees of this module
_base_dep = unchecked(base_dep)
_get_children = unchecked(get_children)
_get_words = unchecked(get_words)
_is_root = unchecked(is_root)
_get_phrase = unchecked(get_phrase)
_phrase_len = unchecked(phrase_len)
_has_feature = unchecked(has_feature)
_is_connector_blocked = unchecked(is_connector_blocked)
_find_split_predicates = unchecked(find_split_predicates)
_is_agentless = unchecked(is_agentless)
_is_de_modifier = unchecked(is_de_modifier)
_is_gerund_clause = unchecked(is_gerund_clause)
_is_participle_clause = unchecked(is_participle_clause)
_is_passive = unchecked(is_passive)


class HighlightedText(anyts.visualizers.highlight.HighlightedText):
    """
    Class for highlighting a text by layers, in the manner of the style checkers

    Description:
        Every layer marks the fragments a statistic of the library counts:
            long_sents - sentences of long_sent_word_factor words or more (BasicStats)
            complex_words - words of complex_syl_factor syllables or more (BasicStats)
            rare_words - words with a lemma beyond the embedded top 10000 (LexicalStats)
            passive - passive verb forms with their auxiliary or se (SyntaxStats)
            participle_clauses - participial clauses (SyntaxStats)
            gerund_clauses - gerund clauses (SyntaxStats)
            de_chains - chains of complements with de and their head (SyntaxStats)
            split_predicates - split predicates from the verb to the noun (SyntaxStats)
            verbal_nouns - nouns derived from a verb (StyleStats)
            compound_prepositions - compound prepositions (StyleStats)
            cliches - clichés of OFFICIALESE_CLICHES or of the list passed (StyleStats)
            anaphoric_mismo - the anaphoric el mismo with its article, of no statistic
            stopwords - stopwords of STOPWORDS or of the list passed, the water (StyleStats)
            parentheticals - parenthetical expressions (StyleStats)
            connectors - discourse markers, with the class and the kind in the note
                (CohesionStats)
            alliteration - repetitions of a consonant sound in neighbouring words,
                unlikely by the frequencies of the Spanish sounds (PhonStats)
        HIGHLIGHT_LAYER_GROUPS groups the layers. A string gets the parts of
        speech and the lemmas of esMorph in the context of its sentences, and for
        the syntactic layers (passive to split_predicates and anaphoric_mismo) and
        the connectors, whose rule of si reads the tree, a string and a Document
        without a dependency parse are parsed by esMorph and esSyntax
        (parse_document); a Document must carry the parts of speech and the lemmas
        for verbal_nouns.
        By default the layers of HIGHLIGHT_DEFAULT_LAYERS are on (long sentences,
        complex words, passive, chains of de, split predicates, clichés)
        A word is complex from 4 syllables here; complex_syl_factor=3 shows the
        words of n_complex_words
        The result shows in Jupyter as HTML with a legend (to_html); fragments of
        different layers may overlap

    Example:
        >>> from ests.visualizers import highlight
        >>> text = (
        ...     "La comisión procedió a la revisión del expediente en el marco del plan a "
        ...     "la mayor brevedad. Sin embargo, el gato duerme."
        ... )
        >>> ht = highlight(text)
        >>> ht.counts
        {'long_sents': 0, 'complex_words': 1, 'passive': 0, 'de_chains': 0, 'split_predicates': 1, 'cliches': 2}
        >>> ht = highlight(text, layers=["cliches", "compound_prepositions"])
        >>> ht.highlights[0]
        Highlight(start=12, end=22, layer='cliches', note='cliché: «proceder a»')
        >>> highlight(text, layers="parentheticals").to_html(legend=False, css=False)
        '<div class="ests-highlight"><div class="ests-highlight-text">La comisión procedió ... <span class="ests-hl ests-hl-parentheticals" title="parenthetical expression: «sin embargo»">Sin embargo</span>, el gato duerme.</div></div>'

    Arguments:
        source (str|Document): Data source (a string or a Document)
        layers (list[str]|str): Layers of the highlighting; the layers of
            HIGHLIGHT_DEFAULT_LAYERS if not set; "all" - every layer
        long_sent_word_factor (int): Minimum number of words of a long sentence
        complex_syl_factor (int): Minimum number of syllables of a complex word
        stopwords (list[str]|set[str]): Stopwords; STOPWORDS and the one-word parenthetical
            expressions if not set
        cliches (list[str]|set[str]): List or set of clichés; OFFICIALESE_CLICHES if not set
        alliteration_threshold (float): Probability of a repetition of a consonant
            under an independent spread of the sounds, below which the repetition
            is alliteration

    Attributes:
        text (str): Text of the source
        layers (tuple[str]): Layers turned on, in the order of drawing
        highlights (tuple[Highlight]): Highlighted fragments in the order of the text
        counts (dict[str, int]): Number of fragments of every layer

    Methods:
        to_html: Getting the HTML markup of the highlighted text
        css: Getting the styles of the layers

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words
        SourceTypeError: If the stopwords or the clichés are not a list or a set of strings
        ParameterError: If a layer is unknown or not allowed by a Document that lacks
            its annotation (HIGHLIGHT_LAYER_ANNOTATIONS), or a threshold of a layer is
            out of its range
    """

    layers_desc = HIGHLIGHT_LAYERS_DESC
    default_layers = HIGHLIGHT_DEFAULT_LAYERS
    layer_annotations = HIGHLIGHT_LAYER_ANNOTATIONS
    layer_styles = HIGHLIGHT_LAYER_STYLES
    css_prefix = "ests"

    def __init__(
        self,
        source: str | Document,
        *,
        layers: Iterable[str] | str | None = None,
        long_sent_word_factor: int = LONG_SENT_WORD_FACTOR,
        complex_syl_factor: int = HIGHLIGHT_COMPLEX_SYL_FACTOR,
        stopwords: Collection[str] | None = None,
        cliches: Collection[str] | None = None,
        alliteration_threshold: float = ALLITERATION_THRESHOLD,
    ):
        anyts.visualizers.highlight.check_params(
            long_sent_word_factor,
            complex_syl_factor,
            alliteration_threshold,
            messages=self.messages,
        )
        if stopwords is not None:
            check_words(stopwords, "stopwords", ordered=False)
            stopwords = in_order(stopwords)
        if cliches is not None:
            check_words(cliches, "clichés", ordered=False)
            cliches = in_order(cliches)
        self._long_sent_word_factor = long_sent_word_factor
        self._complex_syl_factor = complex_syl_factor
        self._stopwords = stopwords
        self._cliches = cliches
        self._alliteration_threshold = alliteration_threshold
        # A generator or a set of layers is read twice: here and in the core
        chosen = (
            tuple(layers)
            if isinstance(layers, Iterable) and not isinstance(layers, str | Sequence)
            else layers
        )
        self._tree = _needs_tree(self.default_layers if chosen is None else chosen)
        super().__init__(source, layers=chosen)

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg (ests.utils.get_document), a string with the analyses of
        esMorph in the context of its sentences; for the layers that read the tree its parse by
        esMorph and esSyntax (ests.utils.parse_document)"""
        if self._tree:
            return parse_document(source)
        return _annotate_text(source) if isinstance(source, str) else get_document(source)

    def find(
        self, layer: str, words: Sequence[Word], sents: Sequence[Sent], doc: Document
    ) -> list[Highlight]:
        """
        Finding the fragments of a layer

        Arguments:
            layer (str): Layer of the highlighting
            words (list[Word]): Words of the text with their positions
            sents (list[Sent]): Sentences of the text with their positions
            doc (Document): Document of the source (parse)

        Returns:
            list[Highlight]: Fragments of the layer
        """
        if layer in SYNTAX_FINDERS:
            return SYNTAX_FINDERS[layer](doc)
        finders: dict[str, Callable[[], list[Highlight]]] = {
            "long_sents": lambda: find_long_sents(sents, self._long_sent_word_factor),
            "complex_words": lambda: find_complex_words(words, self._complex_syl_factor),
            "rare_words": lambda: find_rare_words(words),
            "stopwords": lambda: find_stopwords(words, stopwords=self._stopwords),
            "verbal_nouns": lambda: find_verbal_nouns(words),
            "compound_prepositions": lambda: find_compound_prepositions(words),
            "cliches": lambda: find_cliches(words, cliches=self._cliches, sents=sents),
            "parentheticals": lambda: find_parentheticals(words, sents=sents, text=self.text),
            "connectors": lambda: find_connector_highlights(
                words, sents, text=self.text, document=doc
            ),
            "alliteration": lambda: find_alliteration(
                words, threshold=self._alliteration_threshold, sents=sents
            ),
        }
        return finders[layer]()


def _needs_tree(layers: object) -> bool:
    """Whether the layers read the dependency tree: the syntactic layers and the connectors; the
    core checks wrong layers"""
    if isinstance(layers, str):
        return layers == "all" or layers in TREE_LAYERS
    return isinstance(layers, Sequence) and any(
        isinstance(layer, str) and layer in TREE_LAYERS for layer in layers
    )


def highlight(
    source: str | Document,
    *,
    layers: Iterable[str] | str | None = None,
    long_sent_word_factor: int = LONG_SENT_WORD_FACTOR,
    complex_syl_factor: int = HIGHLIGHT_COMPLEX_SYL_FACTOR,
    stopwords: Collection[str] | None = None,
    cliches: Collection[str] | None = None,
    alliteration_threshold: float = ALLITERATION_THRESHOLD,
) -> HighlightedText:
    """
    Highlighting a text by layers, in the manner of the style checkers

    Description:
        The layers and the annotations of a Document they need are described in
        HighlightedText

    Arguments:
        source (str|Document): Data source (a string or a Document)
        layers (list[str]|str): Layers of the highlighting; the layers of
            HIGHLIGHT_DEFAULT_LAYERS if not set; "all" - every layer
        long_sent_word_factor (int): Minimum number of words of a long sentence
        complex_syl_factor (int): Minimum number of syllables of a complex word
        stopwords (list[str]|set[str]): Stopwords; STOPWORDS and the one-word parenthetical
            expressions if not set
        cliches (list[str]|set[str]): List or set of clichés; OFFICIALESE_CLICHES if not set
        alliteration_threshold (float): Probability of a repetition of a consonant
            under an independent spread of the sounds, below which the repetition
            is alliteration

    Returns:
        HighlightedText: Highlighted text with an HTML view for Jupyter

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words
        SourceTypeError: If the stopwords or the clichés are not a list or a set of strings
        ParameterError: If a layer is unknown or not allowed by a Document that lacks
            its annotation (HIGHLIGHT_LAYER_ANNOTATIONS), or a threshold of a layer is
            out of its range
    """
    return HighlightedText(
        source,
        layers=layers,
        long_sent_word_factor=long_sent_word_factor,
        complex_syl_factor=complex_syl_factor,
        stopwords=stopwords,
        cliches=cliches,
        alliteration_threshold=alliteration_threshold,
    )


def plural(n: int, noun: str) -> str:
    """
    Writing a number with its noun in the singular or the plural

    Arguments:
        n (int): Number
        noun (str): Noun in the singular, whose plural adds s

    Returns:
        str: Number with the noun
    """
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def find_long_sents(sents: Iterable[Sent], long_sent_word_factor: int) -> list[Highlight]:
    """
    Finding the long sentences

    Description:
        The find_long_sents of the core with the note of the number of words

    Arguments:
        sents (list[Sent]): Sentences with their positions and numbers of words
        long_sent_word_factor (int): Minimum number of words of a long sentence

    Returns:
        list[Highlight]: Fragments of the layer long_sents

    Raises:
        ParameterError: If the number of words is not an integer of at least one
    """
    return anyts.visualizers.highlight.find_long_sents(
        sents, long_sent_word_factor, note=lambda n: f"long sentence, {plural(n, 'word')}"
    )


def find_complex_words(words: Iterable[Word], complex_syl_factor: int) -> list[Highlight]:
    """
    Finding the complex words

    Description:
        The find_complex_words of the core with the syllables of count_syllables

    Arguments:
        words (list[Word]): Words with their positions
        complex_syl_factor (int): Minimum number of syllables of a complex word

    Returns:
        list[Highlight]: Fragments of the layer complex_words

    Raises:
        ParameterError: If the number of syllables is not an integer of at least one
    """
    return anyts.visualizers.highlight.find_complex_words(
        words,
        complex_syl_factor,
        count_syllables,
        note=lambda n: f"complex word, {plural(n, 'syllable')}",
    )


def find_stopwords(
    words: Iterable[Word], *, stopwords: Collection[str] | None = None
) -> list[Highlight]:
    """
    Finding the stopwords

    Description:
        The words are matched in any case

    Arguments:
        words (list[Word]): Words with their positions
        stopwords (list[str]|set[str]): List or set of stopwords; is_stopword if not set

    Returns:
        list[Highlight]: Fragments of the layer stopwords

    Raises:
        SourceTypeError: If the stopwords are not a list or a set of strings
    """
    if stopwords is None:
        return find_words(words, lambda word: is_stopword(word.text), "stopwords", note="stopword")
    check_words(stopwords, "stopwords", ordered=False)
    chosen = {fold_form(word) for word in stopwords}
    return find_words(
        words, lambda word: fold_form(word.text) in chosen, "stopwords", note="stopword"
    )


def find_rare_words(words: Iterable[Word]) -> list[Highlight]:
    """
    Finding the rare words

    Description:
        The words whose lemma_key with their part of speech is beyond the
        10,000 most frequent lemmas (get_rank), as p_beyond_top10000 of
        LexicalStats counts them: no numbers, abbreviations with a period or
        single letters; a proper noun keeps its form

    Arguments:
        words (list[Word]): Words with their positions

    Returns:
        list[Highlight]: Fragments of the layer rare_words
    """

    def is_rare(word: Word) -> bool:
        if not has_words(word.text) or is_number(word.text, pattern=NUMBER_PATTERN):
            return False
        rank = get_rank(lemma_key(word.text, pos=word.pos or ""))
        return rank is None and not _is_out_of_bands(word.text, rank)

    return find_words(words, is_rare, "rare_words", note="rare word: beyond the top 10000")


def find_verbal_nouns(words: Iterable[Word]) -> list[Highlight]:
    """
    Finding the verbal nouns

    Description:
        The words tagged NOUN with a lemma derived from a verb (is_verbal_noun)

    Arguments:
        words (list[Word]): Words with their parts of speech and lemmas

    Returns:
        list[Highlight]: Fragments of the layer verbal_nouns
    """
    return find_words(
        words,
        lambda word: word.pos == "NOUN" and word.lemma is not None and is_verbal_noun(word.lemma),
        "verbal_nouns",
        note="verbal noun",
    )


def find_phrase_highlights(
    words: Sequence[Word],
    phrases: Collection[str],
    layer: str,
    label: str,
    *,
    is_match: Callable[[Sequence[str], str, int, int], bool] | None = None,
) -> list[Highlight]:
    """
    Finding the phrases of a list

    Description:
        The phrases are matched with their contractions and the forms of their
        verbs (expand_phrases); a fragment covers the words from the first to the
        last, and the note gives the phrase of the list. An occurrence counts when
        is_match accepts it. The find_phrase_highlights of the core

    Arguments:
        words (list[Word]): Words with their positions
        phrases (list[str]|set[str]): Phrases, words separated by spaces
        layer (str): Layer of the highlighting
        label (str): Label of the fragment in the note
        is_match (callable): Whether an occurrence counts in its context (the words of
            the text, the phrase of the list, the bounds of the occurrence); every one
            if not given

    Returns:
        list[Highlight]: Fragments of the layer

    Raises:
        SourceTypeError: If the phrases are not a list or a set of strings
    """
    expanded = expand_phrases([word.text for word in words], phrases)
    return anyts.visualizers.highlight.find_phrase_highlights(
        words, expanded, layer, note=lambda phrase: f"{label}: «{phrase}»", is_match=is_match
    )


def find_compound_prepositions(words: Sequence[Word]) -> list[Highlight]:
    """
    Finding the compound prepositions of COMPOUND_PREPOSITIONS

    Arguments:
        words (list[Word]): Words with their positions

    Returns:
        list[Highlight]: Fragments of the layer compound_prepositions
    """
    return find_phrase_highlights(
        words, COMPOUND_PREPOSITIONS, "compound_prepositions", "compound preposition"
    )


def find_cliches(
    words: Sequence[Word],
    *,
    cliches: Collection[str] | None = None,
    sents: Sequence[Sent] | None = None,
) -> list[Highlight]:
    """
    Finding the clichés

    Description:
        A cliché in its context, as in StyleStats (is_cliche_in_context): the words
        after it are those of its sentence

    Arguments:
        words (list[Word]): Words with their positions
        cliches (list[str]|set[str]): List or set of clichés; OFFICIALESE_CLICHES if not set
        sents (list[Sent]): Sentences with their positions; without them the text is one
            sentence

    Returns:
        list[Highlight]: Fragments of the layer cliches

    Raises:
        SourceTypeError: If the clichés are not a list or a set of strings
    """
    if cliches is not None:
        check_words(cliches, "clichés", ordered=False)
    starts = [sent.start for sent in sents or ()]
    sentences = [bisect_right(starts, word.start) for word in words] if sents else None

    def in_context(text: Sequence[str], phrase: str, start: int, end: int) -> bool:
        return is_cliche_in_context(text, phrase, start, end, sentences=sentences)

    return find_phrase_highlights(
        words,
        OFFICIALESE_CLICHES if cliches is None else cliches,
        "cliches",
        "cliché",
        is_match=in_context,
    )


def find_parentheticals(
    words: Sequence[Word],
    *,
    sents: Sequence[Sent] | None = None,
    text: str | None = None,
) -> list[Highlight]:
    """
    Finding the parenthetical expressions of PARENTHETICALS

    Description:
        With the text of the words an expression of SET_OFF_PARENTHETICALS
        counts only set off, as in StyleStats

    Arguments:
        words (list[Word]): Words with their positions
        sents (list[Sent]): Sentences with their positions; without them the text is one
            sentence
        text (str): Text of the words; without it every occurrence counts

    Returns:
        list[Highlight]: Fragments of the layer parentheticals
    """
    is_match = None
    if text is not None:
        starts = [sent.start for sent in sents or ()]
        sentences = [bisect_right(starts, word.start) for word in words] if sents else None
        breaks = [
            index > 0 and not CONTEXT_BREAKS.isdisjoint(text[words[index - 1].end : word.start])
            for index, word in enumerate(words)
        ]

        def is_match(forms: Sequence[str], phrase: str, start: int, end: int) -> bool:
            return phrase not in SET_OFF_PARENTHETICALS or _is_set_off(
                forms, start, end, sentences, breaks
            )

    return find_phrase_highlights(
        words, PARENTHETICALS, "parentheticals", "parenthetical expression", is_match=is_match
    )


def find_connector_highlights(
    words: Sequence[Word],
    sents: Sequence[Sent],
    *,
    text: str | None = None,
    document: Document | None = None,
) -> list[Highlight]:
    """
    Finding the connectors

    Description:
        The connectors are looked for inside every sentence by the matcher of
        CohesionStats (SpanishConnectorMatcher), a one-word one checked by its
        part of speech when the words have it; with the text, the rules read
        no word across a punctuation mark between the words, and with the document
        no connector starts at a si that opens no condition, as in
        CohesionStats (is_connector_blocked). The note gives the class and the
        kind of the connector. The find_connector_highlights of the core

    Arguments:
        words (list[Word]): Words with their positions
        sents (list[Sent]): Sentences with their positions
        text (str): Text of the words, for the punctuation marks between them
        document (Document): Document of the words, for the rules by its tree

    Returns:
        list[Highlight]: Fragments of the layer connectors

    Raises:
        SourceTypeError: If the text is not a string
    """
    return anyts.visualizers.highlight.find_connector_highlights(
        words,
        sents,
        CohesionStats.connector_matcher(),
        note=lambda connector: (
            f"connector «{connector.text}»: {CONNECTOR_CLASSES[connector.cls]}, "
            f"{CONNECTOR_KINDS[connector.kind]}"
        ),
        text=text,
        blocked=None if document is None else _blocked_words(document),
    )


def _blocked_words(doc: Document) -> Callable[[Word], bool]:
    """Whether no connector starts at a word of a document, by the position of its token"""
    # Without a parse the parts of speech block a connector, as in CohesionStats
    tree = anyts.document.get_tree(doc)
    starts = frozenset(word.start for word in tree.words if _is_connector_blocked(word))
    return lambda word: word.start in starts


def get_stem_sounds(word: str) -> tuple[str, ...]:
    """
    Getting the sounds of the stem of a word form

    Description:
        The common start of the transcriptions of the word form and of its
        lemma (transcribe, lemmatize): hacía - a θ, cogió - k o x. When it is
        shorter than two sounds, as for the suppletive forms (fue - ser), the
        stem is the whole word form

    Arguments:
        word (str): Word form in lower case

    Returns:
        tuple[str]: Sounds of the stem

    Raises:
        SourceTypeError: If the word is not a string
    """
    sounds, lemma_sounds = transcribe(word), transcribe(lemmatize(word))
    length = 0
    for sound, lemma_sound in zip(sounds, lemma_sounds, strict=False):
        if sound != lemma_sound:
            break
        length += 1
    return sounds[:length] if length >= 2 else sounds


def calc_alliteration_runs(
    text: Sequence[str], *, threshold: float = ALLITERATION_THRESHOLD
) -> list[tuple[int, int, str]]:
    """
    Finding the repetitions of a consonant sound in neighbouring words

    Description:
        A repetition is a run of two neighbouring words or more with the same
        consonant sound in the stem of each (get_stem_sounds); the words shorter
        than three letters, the stopwords and the words without vowels neither
        break nor continue a run. The probability of a run under an independent
        spread of the sounds is the product over its words of 1 - (1 - f)^n,
        where f is the frequency of the consonant in SOUND_FREQUENCIES and n the
        number of the sounds of the stem; a run is alliteration when the
        probability is below the threshold. The calc_alliteration_runs of the core

    Arguments:
        text (list[str]): List of words
        threshold (float): Probability threshold

    Returns:
        list[tuple[int, int, str]]: Positions of the first word and after the last
            word of every run and its consonant, in the order of the text

    Raises:
        SourceTypeError: If the words are not a list of strings
        ParameterError: If the threshold does not lie in (0, 1]
    """
    return anyts.visualizers.highlight.calc_alliteration_runs(
        text,
        ALLITERATION_FREQUENCIES,
        threshold=threshold,
        stem=get_stem_sounds,
        is_transparent=_is_transparent,
    )


def _is_transparent(word: str) -> bool:
    """A word that neither breaks nor continues a run: short, a stopword or without vowels"""
    return (
        len(word) < ALLITERATION_MIN_WORD_LEN
        or is_stopword(word)
        or not any(sound in VOWEL_SOUNDS for sound in transcribe(word))
    )


def find_alliteration(
    words: Sequence[Word],
    *,
    threshold: float = ALLITERATION_THRESHOLD,
    sents: Sequence[Sent] | None = None,
) -> list[Highlight]:
    """
    Finding the alliterations

    Description:
        The repetitions are looked for inside the sentences, in the whole text
        without them; the note gives the sound and the letters that write it.
        The find_alliteration of the core

    Arguments:
        words (list[Word]): Words with their positions
        threshold (float): Probability threshold, see calc_alliteration_runs
        sents (list[Sent]): Sentences with their positions

    Returns:
        list[Highlight]: Fragments of the layer alliteration

    Raises:
        ParameterError: If the threshold does not lie in (0, 1]
    """
    return anyts.visualizers.highlight.find_alliteration(
        words,
        sents,
        ALLITERATION_FREQUENCIES,
        threshold=threshold,
        stem=get_stem_sounds,
        is_transparent=_is_transparent,
        note=_alliteration_note,
    )


def _alliteration_note(sound: str) -> str:
    """Note of an alliteration: the sound and the letters that write it"""
    spellings = SOUND_SPELLINGS[sound]
    return f"alliteration on /{sound}/" + (f" ({spellings})" if spellings != sound else "")


def find_passive(doc: Document) -> list[Highlight]:
    """
    Finding the passive verb forms

    Description:
        A form of is_passive is highlighted with its auxiliary ser (fue
        construida) or its se (se construyó); the note tells the passive with se
        from the one with ser, and a passive with ser without an agent

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer passive

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse
    """
    highlights = []
    for token in get_tree(doc).words:
        if is_punctuation(token.form) or not _is_passive(token):
            continue
        se = [child for child in token.children if child.deprel == SE_PASSIVE_DEP]
        auxiliaries = [
            child
            for child in token.children
            if _base_dep(child) in AUXILIARY_DEPS and child.lemma == PASSIVE_AUX
        ]
        start, end = tokens_span([token, *se, *auxiliaries])
        if se:
            note = "passive with se"
        else:
            note = "passive with ser, no agent" if _is_agentless(token) else "passive with ser"
        highlights.append(Highlight(start, end, "passive", note))
    return highlights


def find_participle_clauses(doc: Document) -> list[Highlight]:
    """
    Finding the participial clauses

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer participle_clauses

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse
    """
    highlights = []
    for token in get_tree(doc).words:
        if _is_participle_clause(token):
            start, end = tokens_span(_get_phrase(token))
            n_words = _phrase_len(token)
            note = f"participial clause, {plural(n_words, 'word')}"
            highlights.append(Highlight(start, end, "participle_clauses", note))
    return highlights


def find_gerund_clauses(doc: Document) -> list[Highlight]:
    """
    Finding the gerund clauses

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer gerund_clauses

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse
    """
    highlights = []
    for token in get_tree(doc).words:
        if _is_gerund_clause(token):
            start, end = tokens_span(_get_phrase(token))
            n_words = _phrase_len(token)
            note = f"gerund clause, {plural(n_words, 'word')}"
            highlights.append(Highlight(start, end, "gerund_clauses", note))
    return highlights


def find_split_predicate_highlights(doc: Document) -> list[Highlight]:
    """
    Finding the split predicates

    Description:
        The pairs of a light verb and a noun of find_split_predicates; a fragment
        covers the words from the first to the last of the pair (hacer una
        revisión). The find_split_predicate_highlights of the core

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer split_predicates

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse
    """
    return anyts.visualizers.highlight.find_split_predicate_highlights(
        _find_split_predicates(get_tree(doc).words)
    )


@_takes_word
def is_anaphoric_mismo(word: TreeWord) -> bool:
    """
    Checking whether a word is an anaphoric el mismo

    Description:
        A form of MISMO_FORMS that heads a noun phrase of its own with an
        article of MISMO_ARTICLES and no other dependent but a conjunct and a
        clause after a comma, as an argument (se archivó el mismo, la duración
        del mismo y el precio, contra la misma, que pone fin...), but not as the
        subject or the object after a verb of PREDICATIVE_VERBS by its lemma or
        that of lemmatize, or as the object after a verb of
        PREDICATIVE_OBJECT_VERBS with a clitic pronoun, where it means the same
        one (no parecía la misma, serás el mismo, no le creían el mismo), right
        before que (el mismo que el año pasado) or before a conjunction and an
        adjective or a determiner that shares its noun (de la misma o distinta
        categoría), nor in the idiom en las mismas with a verb of
        MISMO_IDIOM_VERBS (seguimos en las mismas). A parser may attach
        some of them to their article (en la misma hay oficinas): such a form
        counts when no noun, adjective, numeral or pronoun follows it in its
        sentence, an adjective whose noun disagrees with the form being a verb
        (contra la misma cabe recurso). The identity of el mismo día, es el
        mismo, lo mismo and él mismo is no anaphora; a word without a parse is
        none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if word.form.lower() not in MISMO_FORMS or not word.deprel:
        return False
    words = word.tree.words
    sent_end = word.tree.sentences[word.sentence][-1].index + 1
    after = list(islice(words[word.index + 1 : sent_end], 2))
    if after and after[0].form.lower() == MISMO_COMPARATIVE:
        return False
    if len(after) == 2 and after[0].upos == "CCONJ" and _is_modifier(after[1]):
        return False
    children = _get_children(word)
    if any(
        child.form.lower() in MISMO_ARTICLES and _base_dep(child) in NP_DEPS for child in children
    ):
        # A clause after a comma explains the noun phrase (contra la misma, que pone fin a...)
        explained = bool(after) and after[0].form == ","
        if _base_dep(word) not in ARGUMENT_DEPS or any(
            _base_dep(child) not in NP_DEPS | {"conj"}
            and not (explained and _base_dep(child) == "acl")
            for child in children
        ):
            return False
        # The head of a root is itself
        head = word.head or word
        lemmas = {head.lemma or "", lemmatize(head.form.lower())}
        if (
            word.form.lower() == "mismas"
            and any(child.form.lower() == "en" for child in children)
            and MISMO_IDIOM_VERBS & lemmas
        ):
            return False
        if head.index > word.index or _base_dep(word) not in ("nsubj", "obj"):
            return True
        if PREDICATIVE_VERBS & lemmas:
            return False
        return not (
            _base_dep(word) == "obj"
            and PREDICATIVE_OBJECT_VERBS & lemmas
            and any(_is_object_clitic(child) for child in head.children)
        )
    head = word.head or word
    if children or head.index != word.index - 1 or head.form.lower() not in MISMO_ARTICLES:
        return False
    following = next(
        (other for other in words[word.index + 1 : sent_end] if not is_punctuation(other.form)),
        None,
    )
    return following is None or not _is_nominal(following, word)


def _is_object_clitic(word: TreeWord) -> bool:
    """Whether a word is a clitic pronoun of a person, not the se of a pronominal or a passive verb"""
    return word.upos == "PRON" and fold_form(word.form) in ENCLITICS and _base_dep(word) != "expl"


def _is_nominal(word: TreeWord, form: TreeWord) -> bool:
    """Whether a word goes on the noun phrase of a form of mismo; an adjective whose noun after it
    disagrees with the form in gender or number is a verb the model misread (contra la misma cabe
    recurso: recurso is masculine)"""
    if word.upos not in NOMINAL_POS:
        return False
    noun = word.head or word
    if word.upos != "ADJ" or noun.index <= word.index or noun.upos not in ("NOUN", "PROPN"):
        return True
    gender, number = MISMO_AGREEMENT[form.form.lower()]
    return not (_disagrees(noun, "Gender", gender) or _disagrees(noun, "Number", number))


def _disagrees(word: TreeWord, feature: str, value: str) -> bool:
    """Whether a word has a feature without the value"""
    values = word.feats[feature].split(",") if feature in word.feats else []
    return bool(values) and value not in values


def _is_modifier(word: TreeWord) -> bool:
    """Whether a word after a conjunction modifies a noun with the word before it: an adjective,
    or a determiner other than an article or a possessive"""
    if word.upos == "ADJ":
        return True
    return word.upos == "DET" and not any(
        _has_feature(word, "PronType", value) for value in NP_OPENING_PRON_TYPES
    )


def find_anaphoric_mismo(doc: Document) -> list[Highlight]:
    """
    Finding the anaphoric el mismo

    Description:
        Every form of is_anaphoric_mismo with its article (la misma, del
        mismo); the note gives the fragment

    Arguments:
        doc (Document): Document with a dependency parse, the parts of speech and the
            lemmas

    Returns:
        list[Highlight]: Fragments of the layer anaphoric_mismo

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse
    """
    highlights = []
    for token in get_tree(doc).words:
        if not _is_anaphoric_mismo(token):
            continue
        article = next(
            (child for child in token.children if child.form.lower() in MISMO_ARTICLES),
            token.head or token,
        )
        start, end = tokens_span([article, token])
        note = "anaphoric " + " ".join(doc.text[start:end].lower().split())
        highlights.append(Highlight(start, end, "anaphoric_mismo", note))
    return highlights


def _de_chain(token: TreeWord) -> tuple[list[TreeWord], int]:
    tokens = [token]
    depth = 1
    for child in _get_children(token):
        if _is_de_modifier(child):
            child_tokens, child_depth = _de_chain(child)
            tokens += child_tokens
            depth = max(depth, child_depth + 1)
    return tokens, depth


def find_de_chains(doc: Document) -> list[Highlight]:
    """
    Finding the chains of de

    Description:
        A chain is two or more nested complements with de, as calc_de_chains
        counts them; a fragment covers the head and every complement of the
        chain: el aumento de la eficiencia del uso de los recursos

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer de_chains

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse
    """
    highlights = []
    for token in _get_words(get_tree(doc).words):
        if not _is_de_modifier(token):
            continue
        head = token.head or token
        if not _is_root(token) and not is_punctuation(head.form) and _is_de_modifier(head):
            continue
        chain, depth = _de_chain(token)
        if depth < 2:
            continue
        start, end = tokens_span([head, *chain])
        note = f"chain of {plural(depth, 'complement')} with de"
        highlights.append(Highlight(start, end, "de_chains", note))
    return highlights


# Finders of the layers read from the dependency tree of a document
SYNTAX_FINDERS: dict[str, Callable[[Document], list[Highlight]]] = {
    "passive": find_passive,
    "participle_clauses": find_participle_clauses,
    "gerund_clauses": find_gerund_clauses,
    "de_chains": find_de_chains,
    "split_predicates": find_split_predicate_highlights,
    "anaphoric_mismo": find_anaphoric_mismo,
}
# Layers that read the dependency tree: the syntactic ones and the connectors (is_connector_blocked)
TREE_LAYERS = frozenset({*SYNTAX_FINDERS, "connectors"})


# The functions of the module without the check of the word, for the words of its trees
_is_anaphoric_mismo = unchecked(is_anaphoric_mismo)
