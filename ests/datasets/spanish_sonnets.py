import json
from collections import Counter
from collections.abc import Iterator
from itertools import islice
from pathlib import Path
from typing import Any

from anyts.datasets import (
    Dataset,
    Filters,
    check_limit,
    fetch_archive,
    length_filters,
    name_filter,
    substring_filter,
    to_path,
)

from ..constants import DEFAULT_DATA_DIR, USER_AGENT
from ..exceptions import DataFileError, DatasetNotFoundError, ParameterError
from .spanish_literature import _fold_title

NAME = "spanish_sonnets"
VERSION = 1
META = {
    "url": "https://github.com/pruizf/disco",
    "description": "Diachronic Spanish Sonnet Corpus (DISCO), the sonnets in the public domain",
    "author": "Ruiz Fabo P., Bermúdez Sabel H., Martínez Cantón C., Calvo Tello J.",
    "license": "CC BY 4.0",
    "citation": (
        "Ruiz Fabo P., Bermúdez Sabel H., Martínez Cantón C., Calvo Tello J. Diachronic "
        "Spanish Sonnet Corpus (DISCO), version 5.0. Madrid: UNED, 2017-2023. "
        "https://github.com/pruizf/disco"
    ),
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "641a12fe7fe3d518252edfa3b28c24b350f8755d"
DOWNLOAD_URL = f"https://github.com/SergeyShk/esTS/raw/{COMMIT}/ests/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "5d45887d2c4aa8b8565410cbc22a652d1fa2cc8809143d80a58be63b0abd5ee9"
FILENAME = "sonnets.jsonl"
# Periods of the subcorpora of DISCO, in the order of the records
PERIODS = ("15th-17th", "18th", "19th", "20th")
GENDERS = ("F", "M")
# Typos of the names of DISCO
AUTHOR_FIXES = {"juan Martín del Barrio": "Juan Martín del Barrio"}
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("texts")


class SpanishSonnets(Dataset):
    """
    Collection of Spanish sonnets of the Diachronic Spanish Sonnet Corpus (DISCO)

    Description:
        The sonnets of DISCO 5.0 in the public domain: of the authors who died
        before 1946, of the authors of the 15th-18th centuries whose death is
        unknown and of the authors of the 19th-century anthology born before
        1866 or with no dates, unless VIAF puts them later. The years of life
        and the country of birth are taken from the biographical line of the
        source where DISCO misread them. Every line carries its metrical pattern
        (+ for a stressed syllable, - for an unstressed one) and the label of
        its rhyme, both annotated automatically by DISCO: the scansion by ADSO
        (accuracy 0.91) and Jumper (0.95), the rhyme by RhymeTagger, which
        labels a line that rhymes with no other with -; a label DISCO does not
        give (20 sonnets, the long sequences after the letter N) is empty. A
        record is one sonnet, a sonnet with an estrambote or a sequence that
        DISCO keeps in one file; the sonnets of a sequence in separate files
        have the title "Part of: " and the title of the sequence. The speakers
        of the dialogues and the calls of the footnotes are left out of the
        lines. DISCO is distributed under CC BY 4.0, and so is this dataset;
        the archive is downloaded from the repository of the library

    References:
        https://github.com/pruizf/disco
        https://doi.org/10.1093/llc/fqaa035

    Example:
    Information about the dataset:
        >>> from ests.datasets import SpanishSonnets
        >>> ss = SpanishSonnets()
        >>> ss.info["license"]
        'CC BY 4.0'
        >>> ss.authors.most_common(2)
        [('Rubén Darío', 140), ('José Santos Chocano', 130)]

    Iterating over the dataset:
        >>> record = next(ss.get_records(author="rubén darío"))
        >>> sorted(record)
        ['author', 'birth', 'country', 'death', 'gender', 'id', 'meter', 'period', 'rhyme', 'text', 'title']
        >>> record["title"], record["period"], record["country"], record["death"]
        ('LA FE', '19th', 'Nicaragua', 1916)
        >>> print(record["text"].split("\\n")[0])
        En medio del abismo de la duda
        >>> record["meter"][0], "".join(record["rhyme"])
        ('-+---+---+-', 'ABBAABBACDCDEE')
        >>> sum(1 for _ in ss.get_texts(period="18th"))
        321

    Arguments:
        data_dir (str|Path): Directory of the dataset

    Attributes:
        periods (tuple[str]): Periods of the subcorpora
        authors (Counter): Number of sonnets by author

    Methods:
        check_data: Checking that the file of the dataset is in place
        download: Downloading the dataset from the network
        get_texts: Getting the texts (without the headers) of the dataset
        get_records: Getting the records (with the headers) of the dataset

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
    """

    def __init__(self, *, data_dir: str | Path = DEFAULT_DATASET_DIR) -> None:
        super().__init__(NAME, meta=META)
        self.data_dir = to_path(data_dir).resolve()
        self.periods = PERIODS
        self._archive = self.data_dir.joinpath(ARCHIVE)
        self._filepath = self.data_dir.joinpath(f"{NAME}_v{VERSION}", FILENAME)

    @property
    def filepath(self) -> str | None:
        """
        Path to the file of the dataset
        """
        if self._filepath.is_file():
            return str(self._filepath)
        return None

    @property
    def authors(self) -> Counter[str]:
        """
        Number of sonnets by author
        """
        return Counter(record["author"] for record in self)

    def check_data(self) -> bool:
        """
        Checking that the file of the dataset is in place

        Returns:
            bool: Result of the check

        Raises:
            DatasetNotFoundError: If the dataset is not found
        """
        if not self._filepath.is_file():
            msg = (
                f"The dataset {NAME} is not found\n"
                "Download it with the commands:\n"
                ">>> ss = SpanishSonnets()\n"
                ">>> ss.download()"
            )
            raise DatasetNotFoundError(msg)
        return True

    def download(self, *, force: bool = False) -> None:
        """
        Downloading the dataset from the network and extracting the file

        Description:
            The archive is verified against its SHA-256 checksum and downloaded
            again once if it fails, and removed once the file is in place; a
            missing file is downloaded again

        Arguments:
            force (bool): Download the dataset even if it is already downloaded

        Raises:
            DownloadError: If the archive cannot be downloaded or fails the checksum
        """
        missing = not self._filepath.is_file()
        fetch_archive(
            DOWNLOAD_URL,
            self._archive,
            ARCHIVE_SHA256,
            missing,
            force=force,
            user_agent=USER_AGENT,
        )
        self.check_data()

    def get_texts(
        self,
        *,
        period: str | None = None,
        author: str | None = None,
        title: str | None = None,
        country: str | None = None,
        gender: str | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[str]:
        """
        Getting the texts (without the headers) of the dataset

        Arguments:
            period (str): Period from PERIODS
            author (str): Author (the words of the name or the name with initials,
                regardless of case and accents)
            title (str): Title (a substring, regardless of case, accents and punctuation)
            country (str): Country of birth (a substring of the name in Spanish,
                regardless of case and accents)
            gender (str): Gender of the author, F or M
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of texts

        Returns:
            iterator[str]: Texts of the sonnets
        """
        for record in self.get_records(
            period=period,
            author=author,
            title=title,
            country=country,
            gender=gender,
            min_len=min_len,
            max_len=max_len,
            limit=limit,
        ):
            yield record["text"]

    def get_records(
        self,
        *,
        period: str | None = None,
        author: str | None = None,
        title: str | None = None,
        country: str | None = None,
        gender: str | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[dict[str, Any]]:
        """
        Getting the records (with the headers) of the dataset

        Description:
            The fields of a record: id - the identifier of the sonnet in DISCO,
            period, author, title, country of birth (empty when unknown) and
            gender of the author, birth and death - the years of life (None
            when unknown), text - the lines, the stanzas separated by a blank
            line, meter - the metrical pattern of every line, rhyme - the label
            of the rhyme of every line

        Arguments:
            period (str): Period from PERIODS
            author (str): Author (the words of the name or the name with initials,
                regardless of case and accents)
            title (str): Title (a substring, regardless of case, accents and punctuation)
            country (str): Country of birth (a substring of the name in Spanish,
                regardless of case and accents)
            gender (str): Gender of the author, F or M
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of records

        Returns:
            iterator[dict[str, object]]: Records

        Raises:
            ParameterError: If the period or the gender is unknown, or the author, the title
                or the country is not a string
            ParameterError: If a length is not an integer, not greater than 0 or
                the minimum is greater than the maximum
            ParameterError: If the number of records is not an integer or is negative
        """
        filters = self._get_filters(period, author, title, country, gender, min_len, max_len)
        check_limit(limit)
        records = (record for record in self if all(filter_(record) for filter_ in filters))
        yield from islice(records, limit)

    def __iter__(self) -> Iterator[dict[str, Any]]:
        """
        Iterating over the dataset

        Description:
            The sonnets in the order of PERIODS, within a period by the
            identifier of DISCO with its numbers compared as numbers
            (1035e_269 before 1035e_1360)

        Returns:
            iterator[dict[str, object]]: Records

        Raises:
            DataFileError: If a line of the file cannot be read
        """
        self.check_data()
        with self._filepath.open(encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as e:
                    raise DataFileError(f"Line {number} of {self._filepath} cannot be read") from e
                record["author"] = AUTHOR_FIXES.get(record["author"], record["author"])
                record["meter"] = tuple(record["meter"])
                record["rhyme"] = tuple(record["rhyme"])
                yield record

    @staticmethod
    def _get_filters(
        period: str | None,
        author: str | None,
        title: str | None,
        country: str | None,
        gender: str | None,
        min_len: int | None,
        max_len: int | None,
    ) -> Filters:
        """
        Filters of the records

        Arguments:
            period (str): Period from PERIODS
            author (str): Author (the words of the name or the name with initials)
            title (str): Title (a substring)
            country (str): Country of birth (a substring of the name)
            gender (str): Gender of the author, F or M
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)

        Returns:
            Filters: Predicates on the records

        Raises:
            ParameterError: If the period or the gender is unknown, or the author, the title
                or the country is not a string
        """
        filters: Filters = []
        if period is not None:
            if period not in PERIODS:
                raise ParameterError(f"Unknown period {period}, expected one of {PERIODS}")
            filters.append(lambda record: record["period"] == period)
        if gender is not None:
            if gender not in GENDERS:
                raise ParameterError(f"Unknown gender {gender}, expected one of {GENDERS}")
            filters.append(lambda record: record["gender"] == gender)
        if author is not None:
            # A Spanish name is shortened by its last surname, so no middle word is skipped
            filters.append(name_filter("author", author, skip_middle=False))
        if title is not None:
            filters.append(substring_filter("title", title, fold=_fold_title))
        if country is not None:
            filters.append(substring_filter("country", country))
        filters.extend(length_filters(min_len, max_len))
        return filters
