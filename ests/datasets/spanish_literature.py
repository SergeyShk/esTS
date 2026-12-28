from anyts.datasets.literature import Literature

from ..constants import DEFAULT_DATA_DIR, USER_AGENT

NAME = "spanish_literature"
VERSION = 1
META = {
    "url": "https://www.gutenberg.org",
    "description": "Spanish-language literature in the public domain",
    "author": "Shkarin S.S.",
    "license": "Public domain",
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "0aa4b629d5f5f0f561576c9147e6b6f13ba5a501"
DOWNLOAD_URL = f"https://github.com/SergeyShk/esTS/raw/{COMMIT}/ests/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "a11d5e3f54f6b9808e13f5312253f6d2315810f3f710d8231d46083fb96f0e9c"
GENRES = ("prose", "poems", "drama", "publicism")
AUTHORS = {
    "alarcon": "Pedro Antonio de Alarcón",
    "arniches": "Carlos Arniches",
    "blasco_ibanez": "Vicente Blasco Ibáñez",
    "cervantes": "Miguel de Cervantes",
    "clarin": "Leopoldo Alas «Clarín»",
    "dario": "Rubén Darío",
    "dicenta": "Joaquín Dicenta",
    "galdos": "Benito Pérez Galdós",
    "hernandez": "José Hernández",
    "ingenieros": "José Ingenieros",
    "larra": "Mariano José de Larra",
    "lope": "Lope de Vega",
    "lugones": "Leopoldo Lugones",
    "machado": "Antonio Machado",
    "marti": "José Martí",
    "moratin": "Leandro Fernández de Moratín",
    "palacio_valdes": "Armando Palacio Valdés",
    "palma": "Ricardo Palma",
    "pardo_bazan": "Emilia Pardo Bazán",
    "payro": "Roberto J. Payró",
    "pereda": "José María de Pereda",
    "quevedo": "Francisco de Quevedo",
    "quiroga": "Horacio Quiroga",
    "ramon_y_cajal": "Santiago Ramón y Cajal",
    "rizal": "José Rizal",
    "rodo": "José Enrique Rodó",
    "rosalia_de_castro": "Rosalía de Castro",
    "ruiz_de_alarcon": "Juan Ruiz de Alarcón",
    "sarmiento": "Domingo Faustino Sarmiento",
    "unamuno": "Miguel de Unamuno",
    "valera": "Juan Valera",
    "valle_inclan": "Ramón del Valle-Inclán",
    "zorrilla": "José Zorrilla",
}
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("texts")


class SpanishLiterature(Literature):
    """
    Collection of Spanish-language literature in the public domain

    Description:
        150 works by 33 authors from Spain, Latin America and the Philippines,
        from the Golden Age to the 1920s, in four genres: prose, poems, drama
        and publicism. The texts are transcriptions of Project Gutenberg
        without its licence and trademark, cut to the text of the author (no
        title pages, notes, tables of contents, introductions or footnotes).
        Every work is in the public domain both in Spain (the author died
        before 1946) and in the United States (published before 1931). Works
        in several volumes are joined in one text. The years are those of the
        first publication. The archive is downloaded from the repository of
        the library

    References:
        https://www.gutenberg.org

    Example:
    Information about the dataset:
        >>> from pprint import pprint
        >>> from ests.datasets import SpanishLiterature
        >>> sl = SpanishLiterature()
        >>> pprint(sl.info)
        {'author': 'Shkarin S.S.',
         'description': 'Spanish-language literature in the public domain',
         'license': 'Public domain',
         'name': 'spanish_literature',
         'url': 'https://www.gutenberg.org'}

    Iterating over the dataset:
        >>> record = next(sl.get_records(genre="drama", author="lope"))
        >>> sorted(record)
        ['author', 'country', 'file', 'genre', 'id', 'text', 'title', 'year_from', 'year_to']
        >>> record["title"], record["year_from"], record["country"], record["file"].name
        ('Fuenteovejuna', 1619, 'España', '60198.txt')
        >>> for record in sl.get_records(author="galdos", year_from=1880, year_to=1884):
        ...     print(record["title"], record["year_from"], len(record["text"]))
        La desheredada 1881 820454
        El amigo Manso 1882 521156
        La de Bringas 1884 413730
        Tormento 1884 477286

    Arguments:
        data_dir (str|Path): Directory of the dataset

    Attributes:
        genres (tuple[str]): Genres
        authors (dict[str, str]): Names of the authors by the names of their folders

    Methods:
        check_data: Checking that the directories and files of the dataset are in place
        download: Downloading the dataset from the network
        get_texts: Getting the texts (without the headers) of the dataset
        get_records: Getting the records (with the headers) of the dataset

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
    """

    name = NAME
    meta = META
    url = DOWNLOAD_URL
    archive = ARCHIVE
    checksum = ARCHIVE_SHA256
    default_dir = DEFAULT_DATASET_DIR
    user_agent = USER_AGENT
    genres = GENRES
    authors = AUTHORS
    # A Spanish name is shortened by its last surname, so no middle word is skipped
    skip_middle_names = False
