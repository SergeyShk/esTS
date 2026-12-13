from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Sequence
from math import nan
from statistics import fmean
from typing import TYPE_CHECKING

import anyts.syntax_stats
from anyts.constants import AUXILIARY_DEPS
from anyts.document import TreeWord
from anyts.syntax_stats import (
    base_dep as base_dep,
    calc_edit_distance as calc_edit_distance,
    calc_modifier_chains as calc_modifier_chains,
    calc_multiset_similarity as calc_multiset_similarity,
    calc_valency as calc_valency,
    count_noun_modifiers as count_noun_modifiers,
    dependency_triples as dependency_triples,
    get_children as get_children,
    get_phrase as get_phrase,
    get_words as get_words,
    is_prep_complement as is_prep_complement,
    is_root,
    phrase_len as phrase_len,
    subtree_len as subtree_len,
)
from anyts.utils import check_tree_word, fold_form, has_feature, is_punctuation, unchecked

from .constants import (
    AGENT_PREPOSITION,
    AUXILIARY_VERBS,
    DE_PREPOSITIONS,
    DEGREE_ADVERBS,
    ENCLITICS,
    GERUND_PERIPHRASIS_VERBS,
    INFINITIVE_PERIPHRASES,
    LIGHT_VERBS,
    NEGATION_WORDS,
    NON_SUBORDINATING_PREV_PHRASES,
    PASSIVE_AUX,
    PREPOSITIONAL_LIGHT_VERBS,
    RAISING_VERBS,
    SE_IMPERSONAL_DEP,
    SE_PASSIVE_DEP,
    SPLIT_PREDICATE_NOUNS,
    SUBORDINATING_MARKS,
    SYNTAX_STATS_DESC,
)
from .utils import (
    _takes_word,
    _takes_words,
    is_verbal_noun,
    lemmatize,
    parse_document,
)

if TYPE_CHECKING:
    from anyseg import Document

# Dependencies of the nominal part of a split predicate, in the order of preference
SPLIT_PREDICATE_DEPS = ("compound", "obj", "nsubj", "iobj", "nmod", "obl")
# Relations by which a parser attaches the gerund of a periphrasis to its verb
PERIPHRASIS_DEPS = ("xcomp", "advcl")
# The endings of the infinitive and the gerund, enclitics after them
NONFINITE_ENDINGS = (
    ("Inf", re.compile(rf"r(?:{'|'.join(ENCLITICS)})*$")),
    ("Ger", re.compile(rf"ndo(?:{'|'.join(ENCLITICS)})*$")),
)
# Relations of the word that links an infinitive to the verb of its periphrasis
LINKING_DEPS = ("mark", "case", "cc")
LINKING_WORDS = frozenset(
    word for words in INFINITIVE_PERIPHRASES.values() for word in words if word
)

# The functions of the core without the check of the word, for the words of the trees
_base_dep = unchecked(base_dep)
_calc_modifier_chains = unchecked(calc_modifier_chains)
_calc_valency = unchecked(calc_valency)
_get_children = unchecked(get_children)
_get_words = unchecked(get_words)
_is_root = unchecked(is_root)
_phrase_len = unchecked(phrase_len)
_has_feature = unchecked(has_feature)
_core_is_clause_head = unchecked(anyts.syntax_stats.is_clause_head)
_core_is_subordinate_clause_head = unchecked(anyts.syntax_stats.is_subordinate_clause_head)
_core_is_infinitive_clause_head = unchecked(anyts.syntax_stats.is_infinitive_clause_head)
_core_is_subordinating_mark = unchecked(anyts.syntax_stats.is_subordinating_mark)
_core_is_infinitive_clause = unchecked(anyts.syntax_stats.is_infinitive_clause)
_core_predicate_form = unchecked(anyts.syntax_stats.predicate_form)


class SyntaxStats(anyts.syntax_stats.SyntaxStats):
    """
    Class for computing the syntactic statistics of a text

    Description:
        Extends the SyntaxStats of the anyTS core with the constructions of the
        Spanish administrative style: the clauses (is_clause_head) with the
        subordinating conjunctions of SUBORDINATING_MARKS, the passive
        with ser and with se, the gerund clauses, the chains of de, the words
        of negation of NEGATION_WORDS and the split predicates. A string and a
        Document without a dependency parse are parsed by esMorph and esSyntax
        (parse_document), a Document with a parse is read as it is

    References:
        https://universaldependencies.org/u/dep/
        https://dialogue-conf.org/media/4302/ivanovvv.pdf

    Example:
        >>> from ests import SyntaxStats
        >>> text = ("La casa, construida por los obreros en 1900, fue vendida. "
        ...         "Dijo que no vendría y se fue dando un portazo.")
        >>> ss = SyntaxStats(text)
        >>> ss.n_sents, ss.n_words
        (2, 20)
        >>> round(ss.mean_dependency_distance, 2)
        2.17
        >>> ss.c_deps["obl:agent"]
        1

    Arguments:
        source (str|Document): Data source (a string or a Document)

    Attributes:
        sents (tuple[tuple[TreeWord]]): Words of every sentence with words
        n_sents (int): Number of sentences containing words
        n_words (int): Number of words
        n_leaves (int): Number of leaves - words with no dependent word
        n_subtrees (int): Number of subtrees - words with dependent words
        n_coordination_chains (int): Number of coordination chains
        n_clauses (int): Number of clauses
        n_subordinate_clauses (int): Number of subordinate clauses
        n_complex_sents (int): Number of sentences with a subordinate clause
        n_infinitive_clauses (int): Number of infinitive clauses
        n_t_units, n_complex_t_units (int): Numbers of the T-units and of those with a
            subordinate clause
        n_verb_phrases, n_coordinate_phrases, n_complex_nominals (int): Numbers of the verb
            phrases, of the coordinate phrases and of the complex nominals
        n_nouns (int): Number of nouns
        n_prep_chains (int): Number of prepositional chains
        n_de_chains (int): Number of chains of de
        n_participle_clauses (int): Number of participial clauses
        n_gerund_clauses (int): Number of gerund clauses
        n_verbs (int): Number of verb forms
        n_passive (int): Number of passive verb forms
        n_agentless_passive (int): Number of passive forms with no agent
        n_se_passives (int): Number of passives with se
        n_impersonal_se (int): Number of impersonal sentences with se
        n_infinitives (int): Number of infinitives
        n_negations (int): Number of words of negation
        n_split_predicates (int): Number of split predicates
        n_nominal_subjects, n_preverbal_subjects (int): Numbers of the nominal subjects
            and of those before their head
        n_nominal_objects, n_preverbal_objects (int): Numbers of the nominal direct
            objects and of those before their head
        split_predicates (tuple[str]): Tuple of the split predicates (verb and noun)
        c_children (dict[int, int]): Distribution of words by number of dependent words
        c_deps (dict[str, int]): Distribution of words by syntactic relation
        mean_dependency_distance (float): Mean dependency distance
        std_dependency_distance (float): Standard deviation of the dependency distance
        max_dependency_distance (float): Mean of the longest dependencies of the
            sentences, over the sentences that have dependencies
        p_adjacent_dependencies (float): Share of adjacent dependencies - of length 1
        tree_depth (float): Depth of the dependency tree
        leaves_per_sent (float): Leaves per sentence
        subtrees_per_sent (float): Subtrees per sentence
        nodes_per_leaf (float): Mean over the sentences of the words per leaf
        words_before_root (float): Mean number of words before the root of a sentence
        verb_valency (float): Mean number of dependents of a finite verb
        coordination_chains_per_sent (float): Coordination chains per sentence
        mean_coordination_chain_len (float): Mean length of a coordination chain
        clauses_per_sent (float): Clauses per sentence
        mean_clause_len (float): Mean length of a clause in words
        subordinate_clauses_per_sent (float): Subordinate clauses per sentence
        p_complex_sents (float): Share of sentences with at least one subordinate clause
        infinitive_clauses_per_sent (float): Infinitive clauses per sentence
        t_units_per_sent (float): T-units per sentence
        mean_t_unit_len (float): Mean length of a T-unit in words
        clauses_per_t_unit (float): Clauses per T-unit
        p_complex_t_units (float): Share of the T-units with a subordinate clause
        verb_phrases_per_t_unit (float): Verb phrases per T-unit
        coordinate_phrases_per_clause (float): Coordinate phrases per clause
        complex_nominals_per_clause (float): Complex nominals per clause
        modifiers_per_noun (float): Mean number of modifiers of a noun
        prep_chains_per_sent (float): Prepositional chains per sentence
        max_prep_chain_len (int): Length of the longest prepositional chain, 0 without
            chains
        de_chains_per_sent (float): Chains of de per sentence
        max_de_chain_len (int): Maximum length of a chain of de
        participle_clauses_per_sent (float): Participial clauses per sentence
        mean_participle_clause_len (float): Mean length of a participial clause in words
        gerund_clauses_per_sent (float): Gerund clauses per sentence
        mean_gerund_clause_len (float): Mean length of a gerund clause in words
        p_passive (float): Share of passive forms among the verb forms
        p_agentless_passive (float): Share of forms with no agent among the passive ones
        se_passives_per_sent (float): Passives with se per sentence
        impersonal_se_per_sent (float): Impersonal sentences with se per sentence
        infinitives_per_sent (float): Infinitives per sentence
        negations_per_sent (float): Words of negation per sentence
        split_predicates_per_sent (float): Split predicates per sentence
        p_preverbal_subjects (float): Share of the nominal subjects before their head
        p_preverbal_objects (float): Share of the nominal direct objects before their head
        pos_edit_distance (float): Mean edit distance of the parts of speech of adjacent
            sentences over the longer one
        syntax_similarity (float): Mean similarity of the dependency triples of adjacent
            sentences
        noun_verb_ratio (float): Ratio of the number of nouns to the number of verb forms

    Methods:
        describe: Reading of a statistic by its scale, None for every statistic
        get_stats: Getting the computed syntactic statistics of the text
        to_dataframe: Getting the statistics as a table of one row
        by_parts: Getting the statistics of every sentence, line or paragraph
        print_stats: Printing the computed syntactic statistics with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words, or a Document with a dependency parse
            has no parts of speech or no lemmas
    """

    requires_lemmas = True
    negation_words = NEGATION_WORDS
    subordinating_marks = SUBORDINATING_MARKS
    stats_desc = SYNTAX_STATS_DESC

    def __init__(self, source: str | Document):
        super().__init__(source)
        words = [word for sent in self.sents for word in sent]
        de_chains = [length for sent in self.sents for length in _calc_de_chains(sent)]
        self.n_de_chains = len(de_chains)
        gerund_clauses = [_phrase_len(word) for word in words if _is_gerund_clause(word)]
        self.n_gerund_clauses = len(gerund_clauses)
        self.n_se_passives = sum(1 for word in words if word.deprel == SE_PASSIVE_DEP)
        self.n_impersonal_se = sum(1 for word in words if word.deprel == SE_IMPERSONAL_DEP)
        self.de_chains_per_sent = self.n_de_chains / self.n_sents
        self.max_de_chain_len = max(de_chains, default=0)
        self.gerund_clauses_per_sent = self.n_gerund_clauses / self.n_sents
        self.mean_gerund_clause_len = fmean(gerund_clauses) if gerund_clauses else nan
        self.se_passives_per_sent = self.n_se_passives / self.n_sents
        self.impersonal_se_per_sent = self.n_impersonal_se / self.n_sents

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg with the parse of esMorph and esSyntax (parse_document)"""
        return parse_document(source)

    def is_infinitive_periphrasis(self, word: TreeWord) -> bool:
        """Infinitive of one predicate with its verb by the Spanish rules (is_infinitive_periphrasis)"""
        return _is_infinitive_periphrasis(word)

    def is_subordinating_mark(self, word: TreeWord) -> bool:
        """Subordinating conjunction of a conjunct or a parataxis (is_subordinating_mark)"""
        return _is_subordinating_mark(word)

    def verb_form(self, word: TreeWord) -> str:
        """Verb form of a word, of an auxiliary without one by its ending (verb_form)"""
        return _verb_form(word)

    def is_passive(self, word: TreeWord) -> bool:
        """Passive with ser or with se (is_passive)"""
        return _is_passive(word)

    def is_agentless(self, word: TreeWord) -> bool:
        """Passive form with no complement of por (is_agentless)"""
        return _is_agentless(word)

    def find_split_predicates(self, words: Sequence[TreeWord]) -> list[tuple[TreeWord, TreeWord]]:
        """Split predicates of a light verb and a verbal noun (find_split_predicates)"""
        return _find_split_predicates(words)


@_takes_word
def is_participle(word: TreeWord) -> bool:
    """
    Checking whether a word is a participle

    Description:
        A word with VerbForm=Part, whatever its part of speech: a tagger may tag
        a participle that modifies a noun (la casa pintada) as an adjective

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _has_feature(word, "VerbForm", "Part")


@_takes_word
def is_gerund(word: TreeWord) -> bool:
    """
    Checking whether a word is a gerund

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _has_feature(word, "VerbForm", "Ger")


@_takes_word
def is_negation(word: TreeWord) -> bool:
    """
    Checking whether a word is a negation

    Description:
        A word with Polarity=Neg or one of NEGATION_WORDS; the conjunction ni
        is not. Every such word counts, so no vino nadie gives two

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if word.upos in ("CCONJ", "SCONJ"):
        return False
    return _has_feature(word, "Polarity", "Neg") or fold_form(word.form) in NEGATION_WORDS


@_takes_word
def is_clause_head(word: TreeWord) -> bool:
    """
    Checking whether a word heads a clause

    Description:
        The is_clause_head of the core with the Spanish rules of
        is_infinitive_periphrasis and predicate_form: the head of the sentence
        or a word with the relation ccomp, advcl, acl, csubj or parataxis, and
        under xcomp a finite predicate, which a parser gives to some finite
        complements, or an infinitive clause (is_infinitive_clause: quiere
        salir). The form of a predicate (predicate_form) decides: a participle
        or a gerund is counted apart (llegando tarde, habiendo llegado tarde),
        an infinitive under acl, not acl:relcl, is no clause (el deseo de
        irse), and había llegado and estaba cantando are finite. A parataxis or
        a conj of the head of a clause counts only as a predicate
        (is_predicate), so that parentheticals such as por ejemplo are no
        clauses, and an infinitive a parser attaches as conj or csubj to the
        verb of its periphrasis (hay que salir, llega a convertirse) is none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_clause_head(
        word, is_infinitive_periphrasis=_is_infinitive_periphrasis, verb_form=_verb_form
    )


@_takes_word
def is_subordinate_clause_head(word: TreeWord) -> bool:
    """
    Checking whether a word heads a subordinate clause

    Description:
        The is_subordinate_clause_head of the core over is_clause_head and
        is_subordinating_mark: the head of a clause whose predicate is no
        infinitive, with the relation ccomp, advcl, acl or csubj, or under xcomp,
        a coordinated predicate of a subordinate clause, and a clause under conj
        or parataxis with a subordinating conjunction (y como dormía, no quiso
        despertarle) with its conjuncts that have a subject of their own. An
        infinitive clause (quiere salir, salió para ayudar) is counted apart
        (is_infinitive_clause_head)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_subordinate_clause_head(
        word,
        is_clause_head=_is_clause_head,
        verb_form=_verb_form,
        is_subordinating_mark=_is_subordinating_mark,
    )


@_takes_word
def is_infinitive_clause_head(word: TreeWord) -> bool:
    """
    Checking whether a word heads an infinitive clause

    Description:
        The is_infinitive_clause_head of the core over is_clause_head and
        is_subordinating_mark: an infinitive that heads a clause of its own
        under xcomp, ccomp, advcl or csubj (quiere salir, le pidió salir, salió
        para ayudar, es difícil decirlo), an infinitive under conj or parataxis
        with a subordinating conjunction, or an infinitive conjunct of one; a
        finite conjunct (quiero salir y que vengas) is none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_infinitive_clause_head(
        word,
        is_clause_head=_is_clause_head,
        verb_form=_verb_form,
        is_subordinating_mark=_is_subordinating_mark,
    )


@_takes_word
def is_subordinating_mark(word: TreeWord) -> bool:
    """
    Checking whether a mark is a subordinating conjunction

    Description:
        A mark of SUBORDINATING_MARKS with the words of its fixed expression
        (ya que, puesto que), but not que after a word of
        NON_SUBORDINATING_PREV_PHRASES: sino que coordinates (no lo dijo, sino
        que lo calló), while sino porque does not

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if not _core_is_subordinating_mark(word, subordinating_marks=SUBORDINATING_MARKS):
        return False
    if word.form.lower() != "que":
        return True
    before = [
        previous.form.lower()
        for previous in word.tree.words[max(word.index - 2, 0) : word.index]
        if not is_punctuation(previous.form)
    ]
    return not any(
        " ".join(before[-n:]) in NON_SUBORDINATING_PREV_PHRASES for n in range(1, len(before) + 1)
    )


@_takes_word
def is_infinitive_clause(word: TreeWord) -> bool:
    """
    Checking whether an infinitive under xcomp heads a clause of its own

    Description:
        The is_infinitive_clause of the core with the Spanish rules: a
        predicate in the form of an infinitive (predicate_form) that completes
        its head (quiere salir, le hizo reír, quiere ser médico, quiere ser
        elegido, cree haber ganado), unless the two make one predicate
        (is_infinitive_periphrasis: puede salir, vuelve a salir, parece
        dormir) or the word it completes heads no clause (is_clause_head:
        intentando salir); a predicative adjective (parece cansado) is no
        clause

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_infinitive_clause(
        word,
        is_infinitive_periphrasis=_is_infinitive_periphrasis,
        is_clause_head=_is_clause_head,
        verb_form=_verb_form,
    )


@_takes_word
def is_infinitive_periphrasis(word: TreeWord) -> bool:
    """
    Checking whether an infinitive makes one predicate with its head

    Description:
        An infinitive under xcomp of a verb of RAISING_VERBS (parece dormir),
        or under csubj right after it when the verb has no xcomp of its own
        (parece dormir read as a subject, but desnudar parecía tolerable,
        parecía fácil fabricar bombas and me parece bien ir have their
        predicate), or the head is a verb of INFINITIVE_PERIPHRASES and the infinitive is
        linked to it by one of the words of that verb: a mark, case or cc
        before the infinitive or the word right before it, the old spelling á
        read as a; the verbs taking no word (puede salir) need none. A finite
        predicate a parser attaches as xcomp (que se puede descasar) is no periphrasis

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if _predicate_form(word) == "Fin":
        return False
    if _head_verb(word, RAISING_VERBS) in RAISING_VERBS and _is_raised(word):
        return True
    allowed = INFINITIVE_PERIPHRASES.get(_head_verb(word, INFINITIVE_PERIPHRASES))
    if allowed is None:
        return False
    links: set[str | None] = {
        _linking_word(child)
        for child in word.children
        if child.index < word.index and _base_dep(child) in LINKING_DEPS
    }
    # A parser reads the old spelling á as a dependent of the head; the head of a root is itself
    if word.index - 1 > (word.head or word).index:
        previous = _linking_word(word.tree.words[word.index - 1])
        if previous in LINKING_WORDS:
            links.add(previous)
    return bool(allowed & (links or {None}))


def _is_raised(word: TreeWord) -> bool:
    """An infinitive that takes the place of the predicate of its raising verb: under xcomp, or
    under csubj right after the verb with no xcomp (parece dormir; me parece bien ir has its
    predicate bien)"""
    if _base_dep(word) == "xcomp":
        return True
    head = word.head or word
    children = _get_children(head)
    return (
        _base_dep(word) == "csubj"
        and head.index < word.index
        and not any(_base_dep(child) == "xcomp" for child in children)
        and not any(head.index < child.index < word.index for child in children)
    )


def _head_verb(word: TreeWord, verbs: Collection[str]) -> str:
    """
    Lemma of the head of a word looked up among some verbs

    Description:
        The lemma of the head; when it is none of the verbs, the lemma of
        lemmatize, since the tagger can read a verb as a noun or give it the
        lemma of another verb (vayas - vaya, venga - vengar)
    """
    head = word.head or word
    lemma = (head.lemma or "").lower()
    return lemma if lemma in verbs else lemmatize(head.form.lower())


def _linking_word(word: TreeWord) -> str:
    """Text of a word that may link an infinitive, the old spelling á read as a"""
    return fold_form(word.form).replace("á", "a")


@_takes_word
def is_de_modifier(word: TreeWord) -> bool:
    """
    Checking whether a word is a complement introduced by de

    Description:
        A word with the relation nmod whose preposition is de or its contraction
        del: el uso del agua, but not la vuelta al campo

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if _base_dep(word) != "nmod":
        return False
    return any(
        child.deprel == "case" and child.form.lower() in DE_PREPOSITIONS for child in word.children
    )


@_takes_words
def calc_de_chains(words: Iterable[TreeWord]) -> list[int]:
    """
    Computing the lengths of the chains of de

    Description:
        A chain is two or more nested complements with de: el aumento de la
        eficiencia del uso de los recursos (length 3); the length is the number
        of complements in the longest branch

    Arguments:
        words (list[TreeWord]): Words of the tree

    Returns:
        list[int]: Lengths of the chains in the order of the words
    """
    return _calc_modifier_chains(words, _is_de_modifier)


@_takes_word
def is_participle_clause(word: TreeWord) -> bool:
    """
    Checking whether a word heads a participial clause

    Description:
        A participle that is not the head of the sentence, has no auxiliary (ha
        pintado and fue construida are predicates, not clauses) and has a
        dependent besides cc, conj, parataxis and punct and besides the case and
        det of a participle used as a noun (al herido): is_participle_clause of
        the core with the hook verb_form

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_participle_clause(word, verb_form=_verb_form)


_core_is_participle_clause = unchecked(anyts.syntax_stats.is_participle_clause)


@_takes_word
def is_gerund_clause(word: TreeWord) -> bool:
    """
    Checking whether a word heads a gerund clause

    Description:
        A predicate in the form of a gerund (predicate_form: llegando tarde,
        habiendo llegado tarde) with a valency above 0, its auxiliaries left
        out (calc_valency), outside a periphrasis: está cantando is finite,
        and a gerund after a verb of GERUND_PERIPHRASIS_VERBS that heads
        it, with no punctuation between them (sigue trabajando), is none, while
        Llegando tarde, se fue and Se fue, dejando la puerta abierta head clauses

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if _predicate_form(word) != "Ger" or _is_root(word):
        return False
    head = word.head
    if (
        word.deprel in PERIPHRASIS_DEPS
        and head is not None
        and head.index < word.index
        and (head.lemma or "").lower() in GERUND_PERIPHRASIS_VERBS
        and not any(
            is_punctuation(between.form)
            for between in word.tree.words[head.index + 1 : word.index]
        )
    ):
        return False
    return _valency(word) > 0


def _valency(word: TreeWord) -> int:
    """Valency of a predicate without its auxiliaries and copulas"""
    return _calc_valency(word) - sum(
        1 for child in word.children if _base_dep(child) in AUXILIARY_DEPS
    )


@_takes_word
def predicate_form(word: TreeWord) -> str:
    """
    Getting the verb form of a predicate

    Description:
        The form of the auxiliaries and copulas of a word: Fin when one of them
        is finite or the first one is a participle, else the form of the first
        one (había llegado is finite, de haber matado an infinitive, siendo
        elegido a gerund), and without them the form of the word itself. An
        auxiliary the tagger leaves without a form, as an infinitive read as a
        noun (puede ser, va a poder), has its form by verb_form, and one with
        none is skipped (the old spelling á). A participle auxiliary counts as
        finite: sido and estado follow a form of haber, which a parser may attach
        to another word (hubieras sido albañil). The predicate_form of the core
        with the hook verb_form

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        str: Fin, Inf, Ger or Part, an empty string for a word with no verb form
    """
    return _core_predicate_form(word, verb_form=_verb_form)


@_takes_word
def is_predicate(word: TreeWord) -> bool:
    """
    Checking whether a word can be the predicate of its clause

    Description:
        A verb, a word with a subject or a copula of its own: is_predicate of the
        core with the hook verb_form

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_predicate(word, verb_form=_verb_form)


_core_is_predicate = unchecked(anyts.syntax_stats.is_predicate)


@_takes_word
def verb_form(word: TreeWord) -> str:
    """
    Getting the verb form of a word

    Description:
        The feature VerbForm; an auxiliary or a copula the tagger leaves without
        one is read by its ending when it is a verb of AUXILIARY_VERBS. The core
        reads predicates, clauses and participial clauses by this form
        (predicate_form, is_predicate, is_clause_head, is_participle_clause)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        str: Fin, Inf, Ger or Part, an empty string for a word with no verb form
    """
    form = word.feats.get("VerbForm", "").split(",")[0]
    if form or _base_dep(word) not in AUXILIARY_DEPS:
        return form
    return _auxiliary_form(word)


_verb_form = unchecked(verb_form)


def _auxiliary_form(word: TreeWord) -> str:
    """Verb form of an auxiliary the tagger leaves without one, by its ending"""
    text = word.form.lower()
    if lemmatize(text) not in AUXILIARY_VERBS:
        return ""
    return next((form for form, ending in NONFINITE_ENDINGS if ending.search(text)), "Fin")


@_takes_word
def has_auxiliary(word: TreeWord) -> bool:
    """
    Checking whether a word carries an auxiliary or a copula

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return any(_base_dep(child) in AUXILIARY_DEPS for child in word.children)


@_takes_word
def is_passive(word: TreeWord) -> bool:
    """
    Checking whether a word is a passive verb form

    Description:
        A verb that is a participle with the auxiliary ser, as aux or cop (la
        casa fue construida, el proyecto es financiado), or carries the se of
        the passive (se construyó la casa). A participle that modifies a noun
        (la casa construida por los obreros) is a participial clause instead,
        and one with a copula and an adverb of DEGREE_ADVERBS before it or the
        auxiliary haber is none (era tan pronunciado, es haberme metido)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if word.upos != "VERB":
        return False
    if any(child.deprel == SE_PASSIVE_DEP for child in word.children):
        return True
    if not _is_participle(word):
        return False
    deps = {_base_dep(child) for child in word.children if child.lemma == PASSIVE_AUX}
    if "aux" in deps:
        return True
    return "cop" in deps and not any(
        (_base_dep(child) == "aux" and child.lemma == "haber")
        or (
            _base_dep(child) == "advmod"
            and child.index < word.index
            and fold_form(child.form) in DEGREE_ADVERBS
        )
        for child in word.children
    )


@_takes_word
def is_agentless(word: TreeWord) -> bool:
    """
    Checking whether a word is a passive form with no agent

    Description:
        A passive form with no complement introduced by por: la casa fue
        construida, but not la casa fue construida por los obreros

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if not _is_passive(word):
        return False
    return not any(_is_agent(child) for child in _get_children(word))


@_takes_word
def is_agent(word: TreeWord) -> bool:
    """
    Checking whether a word is the agent of a passive

    Description:
        A complement whose preposition is por, whatever its relation: a parser
        may give obl in place of obl:agent

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return any(
        child.deprel == "case" and child.form.lower() == AGENT_PREPOSITION
        for child in word.children
    )


@_takes_word
def is_light_verb(word: TreeWord) -> bool:
    """
    Checking whether a word is a light verb

    Description:
        A verb with a lemma of LIGHT_VERBS (hacer, dar, tomar, realizar...)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return word.upos == "VERB" and (word.lemma or "").lower() in LIGHT_VERBS


@_takes_word
def is_split_predicate_noun(word: TreeWord, *, verb: TreeWord | None = None) -> bool:
    """
    Checking whether a word can be the nominal part of a split predicate

    Description:
        A noun with a lemma derived from a verb (is_verbal_noun: revisión, uso)
        with any light verb, or a noun of SPLIT_PREDICATE_NOUNS only with the
        verb of its fixed expression (cabo with llevar, parte with tomar)

    Arguments:
        word (TreeWord): Word of the tree
        verb (TreeWord): Light verb; without it the expression is not checked

    Returns:
        bool: Result of the check
    """
    if verb is not None:
        check_tree_word(verb)
    if word.upos != "NOUN":
        return False
    lemma = (word.lemma or "").lower()
    if is_verbal_noun(lemma):
        return True
    if lemma not in SPLIT_PREDICATE_NOUNS:
        return False
    return verb is None or (verb.lemma or "").lower() in SPLIT_PREDICATE_NOUNS[lemma]


@_takes_words
def find_split_predicates(words: Iterable[TreeWord]) -> list[tuple[TreeWord, TreeWord]]:
    """
    Finding the split predicates

    Description:
        A light verb (is_light_verb) with a nominal part of its own
        (is_split_predicate_noun): hacer una revisión, llevar a cabo la reforma,
        se procedió a la votación
        A verb takes one nominal part at most, preferred by relation in the
        order compound, obj, nsubj (only with the se of the passive), iobj,
        nmod, obl. A complement with a preposition is left out unless the pair
        is a fixed expression of SPLIT_PREDICATE_NOUNS or the verb is one of
        PREPOSITIONAL_LIGHT_VERBS; the agent of a passive is always left out

    Arguments:
        words (list[TreeWord]): Words of the tree

    Returns:
        list[tuple[TreeWord, TreeWord]]: Pairs of verb and noun in the order of the words
    """
    pairs = []
    for word in _get_words(words):
        if not _is_light_verb(word):
            continue
        candidates = [
            child
            for child in _get_children(word)
            if _is_split_predicate_noun(child, verb=word) and _is_nominal_part(child, word)
        ]
        if candidates:
            pairs.append((word, min(candidates, key=_nominal_part_rank)))
    return pairs


def _is_nominal_part(child: TreeWord, verb: TreeWord) -> bool:
    dep = _base_dep(child)
    if dep not in SPLIT_PREDICATE_DEPS:
        return False
    if dep == "nsubj":
        return any(grandchild.deprel == SE_PASSIVE_DEP for grandchild in verb.children)
    if _is_agent(child):
        return False
    verb_lemma = (verb.lemma or "").lower()
    if (
        verb_lemma in SPLIT_PREDICATE_NOUNS.get((child.lemma or "").lower(), ())
        or verb_lemma in PREPOSITIONAL_LIGHT_VERBS
    ):
        return True
    return not any(grandchild.deprel == "case" for grandchild in child.children)


def _nominal_part_rank(child: TreeWord) -> int:
    return SPLIT_PREDICATE_DEPS.index(_base_dep(child))


# The functions of the module without the check of the word, for the words of its trees
_is_participle = unchecked(is_participle)
_is_gerund = unchecked(is_gerund)
_is_negation = unchecked(is_negation)
_is_clause_head = unchecked(is_clause_head)
_is_subordinate_clause_head = unchecked(is_subordinate_clause_head)
_is_infinitive_clause_head = unchecked(is_infinitive_clause_head)
_is_subordinating_mark = unchecked(is_subordinating_mark)
_is_infinitive_clause = unchecked(is_infinitive_clause)
_is_infinitive_periphrasis = unchecked(is_infinitive_periphrasis)
_is_de_modifier = unchecked(is_de_modifier)
_is_participle_clause = unchecked(is_participle_clause)
_is_gerund_clause = unchecked(is_gerund_clause)
_predicate_form = unchecked(predicate_form)
_has_auxiliary = unchecked(has_auxiliary)
_is_passive = unchecked(is_passive)
_is_agentless = unchecked(is_agentless)
_is_agent = unchecked(is_agent)
_is_light_verb = unchecked(is_light_verb)
_is_split_predicate_noun = unchecked(is_split_predicate_noun)
_calc_de_chains = unchecked(calc_de_chains)
_find_split_predicates = unchecked(find_split_predicates)
