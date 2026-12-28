import re

import anyts.datasets.freq_dict
from anyts.datasets.freq_dict import Entry as Entry
from anyts.utils import check_word, fold_form

from ..constants import DEFAULT_DATA_DIR, USER_AGENT
from ..utils import _verb_lemmas, lemmatize

NAME = "freq_dict"
VERSION = 3
META = {
    "url": "https://storage.googleapis.com/books/ngrams/books/datasetsv3.html",
    "description": "Frequency dictionary of Spanish lemmas by Google Books Ngram",
    "author": "Shkarin S.S.",
    "license": "CC BY 3.0",
    "citation": (
        "Google Books Ngram Viewer, version 20200217, Spanish 1-grams "
        "(Michel J.-B. et al. Quantitative analysis of culture using millions "
        "of digitized books. Science 331 (6014), 2011)"
    ),
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "753bfd78197d7dbcc825c7cfd7d30db30bf05669"
DOWNLOAD_URL = f"https://github.com/SergeyShk/esTS/raw/{COMMIT}/ests/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "0756e3b8fdcb6726abf0378ddbaec05b8f22a2688ac30a96c29cc41b188851cb"
FILENAME = "freq_dict.tsv"
CORPUS_SIZE = 63_090_618_290
POS_TAGS = ("NOUN", "PROPN", "VERB", "ADJ", "ADV", "PRON", "DET", "ADP", "CONJ")
# Forms the dictionary and CORPUS_SIZE count: no numbers, no forms with a hyphen or a dot
WORD_PATTERN = re.compile(r"[a-záéíóúüñ]+")
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("dicts")


def lemma_key(word: str, *, pos: str = "") -> str:
    """
    Key of a word in the frequency dictionary

    Description:
        The word goes to lower case and then to its lemma by lemmatize with the
        part of speech, so a capitalized word at the start of a sentence finds
        its lemma; a proper noun keeps its form in lower case. A verb and an
        auxiliary take the first analysis of either (fue - ser), as Google
        Books tags both as verbs. The dictionary is built with this function and
        the parts of speech of Google Books

    Arguments:
        word (str): Word form in any case
        pos (str): Part of speech of UD, PROPN for a proper noun; without it the first analysis of esMorph

    Returns:
        str: Key of the dictionary

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ests.datasets.freq_dict import lemma_key
        >>> lemma_key("Miró"), lemma_key("computadoras"), lemma_key("fue")
        ('mirar', 'computadora', 'ser')
        >>> lemma_key("vino"), lemma_key("vino", pos="VERB")
        ('vino', 'venir')
        >>> lemma_key("Tomás"), lemma_key("Tomás", pos="PROPN")
        ('tomar', 'tomás')
    """
    check_word(word)
    form = fold_form(word)
    if pos == "PROPN":
        return form
    if pos in ("VERB", "AUX") and (verbs := _verb_lemmas(form)):
        return verbs[0].lower()
    return lemmatize(form, pos=pos).lower()


class FreqDict(anyts.datasets.freq_dict.FreqDict):
    """
    Frequency dictionary of Spanish lemmas by Google Books Ngram

    Description:
        86,091 lemmas (106,909 rows of a lemma and a part of speech) of the
        Spanish books of Google Books Ngram of 1980-2019, 63 billion words, with
        the frequency per million words, the range (the number of years out of
        40 in which the lemma occurs), Juilland's D over the years and the
        number of books. The forms are lower-cased and lemmatized by esMorph
        with their part of speech, so a word is looked up by its lemma_key; a
        noun form written with a capital letter in 90% of its occurrences is a
        proper noun (PROPN), as Google tags none. The rows below 0.1 ipm or
        found in fewer than 5 years are left out. The dictionary is derived
        from Google Books Ngram under CC BY 3.0 and is distributed under the
        same licence. For a lookup the parts of speech of a lemma are merged: the frequencies
        are summed, the range, the dispersion and the number of books are the
        greatest ones

    References:
        https://storage.googleapis.com/books/ngrams/books/datasetsv3.html
        https://doi.org/10.1126/science.1199644

    Example:
    Downloading and the information about the dictionary:
        >>> from ests.datasets import FreqDict
        >>> fd = FreqDict()
        >>> fd.download()  # doctest: +SKIP
        >>> fd.info["license"]
        'CC BY 3.0'

    Looking up a lemma:
        >>> fd.lookup("gato")
        Entry(lemma='gato', pos=('NOUN', 'ADJ'), ipm=25.37, range=40, dispersion=95, docs=232841)
        >>> fd.ipm("perro"), fd.ipm("computadora"), fd.ipm("computador")
        (58.41, 15.35, 4.72)

    Iterating over the dictionary:
        >>> for record in fd.get_records(pos="NOUN", limit=2):
        ...     print(record)
        {'lemma': 'año', 'pos': 'NOUN', 'ipm': 1639.31, 'range': 40, 'dispersion': 98, 'docs': 837102}
        {'lemma': 'parte', 'pos': 'NOUN', 'ipm': 1295.88, 'range': 40, 'dispersion': 99, 'docs': 852898}

    Arguments:
        data_dir (str|Path): Directory of the dictionary

    Attributes:
        entries (Mapping[str, Entry]): Entries by lemma, the parts of speech merged
        min_ipm (float): Minimum frequency in the dictionary
        word_ipm (Mapping[str, float]): Frequencies by the key a word form reaches
            without a part of speech - the reference of keyness

    Methods:
        check_data: Checking that the file of the dictionary is in place
        download: Downloading the dictionary from the network
        lookup: Getting the entry of a lemma
        ipm: Getting the frequency of a lemma
        get_texts: Getting the lemmas of the dictionary
        get_records: Getting the records of the dictionary

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
    """

    name = NAME
    meta = META
    url = DOWNLOAD_URL
    archive = ARCHIVE
    checksum = ARCHIVE_SHA256
    filename = FILENAME
    default_dir = DEFAULT_DATASET_DIR
    command = f"ests download {NAME}"
    user_agent = USER_AGENT
    pos_tags = POS_TAGS

    @classmethod
    def word_key(cls, lemma: str, pos: str, /) -> str:
        """The key of lemma_key for a proper noun, the lemma otherwise"""
        return lemma_key(lemma) if pos == "PROPN" else lemma
