import importlib
import importlib.metadata
import importlib.util
import inspect
import re
import shutil
import subprocess
import sys
import time
import tomllib
import zipfile
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock

import pytest
from packaging.requirements import Requirement
from packaging.version import Version

import ests
import ests.datasets
from ests.utils import get_document

ROOT = Path(__file__).parents[1]
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
PROJECT = PYPROJECT["project"]
VERSION = Version(PROJECT["version"])
# The last release: the version itself or, for a dev version, the one before it
RELEASE = Version(
    re.search(
        r"^version: (\S+)$", (ROOT / "CITATION.cff").read_text(encoding="utf-8"), re.MULTILINE
    )[1]
)
SUBPACKAGES = ("corpus", "datasets", "visualizers")
RESOURCES = {"connectors.tsv", "google_books_top10000.txt"}
# Modules of the library and the modules of the core they build on
CORE_MODULES = {
    "ests": "anyts",
    "ests.exceptions": "anyts.exceptions",
    "ests.utils": "anyts.utils",
    "ests.extractors": "anyts.extractors",
    "ests.diversity_stats": "anyts.diversity_stats",
    "ests.cohesion_stats": "anyts.cohesion_stats",
    "ests.syntax_stats": "anyts.syntax_stats",
    "ests.style_stats": "anyts.style_stats",
    "ests.lexical_stats": "anyts.lexical_stats",
    "ests.morph_stats": "anyts.morph_stats",
    "ests.phon_stats": "anyts.phon_stats",
    "ests.corpus": "anyts.corpus",
    "ests.corpus.collocations": "anyts.corpus.collocations",
    "ests.corpus.dispersion": "anyts.corpus.dispersion",
    "ests.corpus.keyness": "anyts.corpus.keyness",
    "ests.corpus.stylometry": "anyts.corpus.stylometry",
    "ests.corpus.compare": "anyts.corpus.compare",
    "ests.corpus.kwic": "anyts.corpus.kwic",
    "ests.basic_stats": "anyts.basic_stats",
    "ests.readability_stats": "anyts.readability_stats",
    "ests.unadapted_readability_stats": "anyts.unadapted_readability_stats",
    "ests.datasets.freq_dict": "anyts.datasets",
    "ests.datasets.spanish_literature": "anyts.datasets",
    "ests.datasets.spanish_sonnets": "anyts.datasets",
    "ests.visualizers": "anyts.visualizers",
    "ests.visualizers.corpus": "anyts.visualizers.corpus",
    "ests.visualizers.fingerprinting": "anyts.visualizers.fingerprinting",
    "ests.visualizers.highlight": "anyts.visualizers.highlight",
    "ests.visualizers.sentences": "anyts.visualizers.sentences",
    "ests.visualizers.stylometry": "anyts.visualizers.stylometry",
    "ests.visualizers.verse": "anyts.visualizers.verse",
    "ests.visualizers.vocabulary": "anyts.visualizers.vocabulary",
    "ests.visualizers.word_tree": "anyts.visualizers.word_tree",
    "ests.visualizers.zipf": "anyts.visualizers.zipf",
}
# Names of the core a module of the library defines for itself: subclasses with the
# Spanish hooks, wrappers with the Spanish defaults, the pattern of Spanish numbers, the
# Spanish marks, the tables of the Spanish readability and the User-Agent of the downloads
EXTRACTORS = {"SentsExtractor", "WordsExtractor"}
READABILITY = {
    "GRADE_AGE_LEVELS",
    "POSTGRADUATE_LEVEL",
    "READABILITY_GRADE_STATS",
    "READABILITY_PRESETS",
    "READABILITY_STATS_DESC",
    "READING_EASE_GRADES",
    "READING_SPEED_NORMS",
    "READING_SPEED_WPM",
    "ReadabilityStats",
    "calc_consensus_grade",
    "calc_flesch_reading_ease",
    "calc_reading_time",
    "flesch_reading_ease_to_grade",
    "grade_to_age",
}
SPANISH = {
    "ests": {*EXTRACTORS, "CharNgramsExtractor", "DiversityStats"},
    "ests.extractors": {*EXTRACTORS, "CharNgramsExtractor", "NUMBER_PATTERN"},
    "ests.diversity_stats": {"DiversityStats"},
    "ests.cohesion_stats": {
        "COHESION_STATS_DESC",
        "CohesionStats",
        "SentsExtractor",
    },
    "ests.style_stats": {
        "STYLE_STATS_DESC",
        "StyleStats",
        "WordsExtractor",
        "calc_academic_nausea",
        "calc_parentheticals",
        "calc_phrase_density",
        "calc_water",
        "find_nausea_words",
        "find_parentheticals",
    },
    "ests.lexical_stats": {"LEXICAL_STATS_DESC", "LexicalStats", "calc_surprisal"},
    "ests.morph_stats": {"MorphStats"},
    "ests.phon_stats": {"PhonStats", "WordsExtractor", "cv_pattern"},
    "ests.syntax_stats": {
        "SYNTAX_STATS_DESC",
        "SyntaxStats",
        "is_agentless",
        "is_clause_head",
        "is_infinitive_clause",
        "is_infinitive_clause_head",
        "is_participle_clause",
        "is_passive",
        "is_predicate",
        "is_subordinate_clause_head",
        "is_subordinating_mark",
        "predicate_form",
    },
    "ests.corpus": {"compare_corpora", "corpus_features", "keyness", "kwic", "split_windows"},
    "ests.corpus.keyness": {"keyness"},
    "ests.corpus.compare": {
        "OPENING_MARKS",
        "REDUNDANT_FEATURES",
        "SYMMETRIC_MARKS",
        "compare_corpora",
        "corpus_features",
        "split_windows",
    },
    "ests.corpus.kwic": {"kwic"},
    "ests.basic_stats": {*EXTRACTORS, "BasicStats", "NUMBER_PATTERN"},
    "ests.readability_stats": {*EXTRACTORS, *READABILITY, "BasicStats"},
    "ests.unadapted_readability_stats": {"BasicStats", "UnadaptedReadabilityStats"},
    "ests.datasets.freq_dict": {"USER_AGENT"},
    "ests.datasets.spanish_literature": {"USER_AGENT"},
    "ests.datasets.spanish_sonnets": {"USER_AGENT"},
    "ests.visualizers": {"HighlightedText", "sentence_lengths", "sentence_lengths_plot"},
    "ests.visualizers.highlight": {
        "HighlightedText",
        "calc_alliteration_runs",
        "find_alliteration",
        "find_complex_words",
        "find_connector_highlights",
        "find_long_sents",
        "find_phrase_highlights",
        "find_split_predicate_highlights",
    },
    "ests.visualizers.sentences": {*EXTRACTORS, "sentence_lengths", "sentence_lengths_plot"},
}


def test_version():
    assert re.fullmatch(r"\d+\.\d+\.\d+(\.dev\d+)?", ests.__version__)
    assert ests.__version__ != "0.0.0"


def test_metadata():
    assert "Spanish" in ests.__description__
    assert "__version__" in ests.__all__
    assert ests.__all__ == sorted(ests.__all__)


def test_version_fallback(monkeypatch):
    def missing(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", missing)
    try:
        assert importlib.reload(ests).__version__ == "0.0.0"
    finally:
        monkeypatch.undo()
        importlib.reload(ests)
    assert ests.__version__ != "0.0.0"


@pytest.mark.parametrize("name", SUBPACKAGES)
def test_subpackage_exports(name):
    module = importlib.import_module(f"ests.{name}")
    assert module.__all__ == sorted(module.__all__)
    assert all(hasattr(module, attr) for attr in module.__all__)


@pytest.mark.core_sync
@pytest.mark.parametrize(("library", "core"), CORE_MODULES.items())
def test_core_names(library, core):
    """A name of the core in the library is the object of the core, not a copy of it"""
    library_module, core_module = importlib.import_module(library), importlib.import_module(core)
    # dir, not vars: a lazy package of the core imports its names on first use
    for name in dir(core_module):
        value = getattr(core_module, name)
        if (
            name.startswith("_")
            or isinstance(value, ModuleType)
            or not hasattr(library_module, name)
        ):
            continue
        own = getattr(library_module, name)
        if name in SPANISH.get(library, ()):
            assert own is not value, name
            assert not isinstance(value, type) or issubclass(own, value), name
        else:
            assert own is value, name


def test_package_data():
    package = Path(ests.__file__).parent
    assert (package / "py.typed").is_file()
    assert all((package / "resources" / name).is_file() for name in RESOURCES)


@pytest.mark.skipif(shutil.which("uv") is None, reason="the wheel is built by uv")
def test_wheel_contents(tmp_path):
    subprocess.run(
        ["uv", "build", "--no-build-isolation", "--python", sys.executable, "-o", tmp_path, ROOT],
        capture_output=True,
        check=True,
    )
    (wheel,) = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
        metadata = archive.read(f"{wheel.name.split('-py3')[0]}.dist-info/METADATA").decode()
    modules = {path.relative_to(ROOT).as_posix() for path in (ROOT / "ests").rglob("*.py")}
    assert {"ests/py.typed", *modules} <= names
    # The list of the lemmas is under the licence of Google Books Ngram, named in its README
    assert "License-Expression: MIT AND CC-BY-3.0" in metadata
    assert "License-File: ests/resources/README.md" in metadata
    assert {f"ests/resources/{name}" for name in RESOURCES} <= names
    # The archives of the datasets are downloaded, not installed
    assert not any(name.startswith("ests/datasets/data/") for name in names)


def test_license_of_the_resources():
    """The metadata names the licences of the resources and ships the README that states them"""
    readme = "ests/resources/README.md"
    assert readme in PROJECT["license-files"]
    text = (ROOT / readme).read_text(encoding="utf-8")
    versions = sorted(set(re.findall(r"creativecommons\.org/licenses/by/([\d.]+)/", text)))
    assert PROJECT["license"] == " AND ".join(["MIT", *(f"CC-BY-{v}" for v in versions)])


def test_citation_version():
    """The version of CITATION.cff is that of the package, of a dev version the last release
    before it"""
    if VERSION.is_devrelease:
        assert not RELEASE.is_prerelease and RELEASE < VERSION
    else:
        assert RELEASE == VERSION


@pytest.mark.skipif(VERSION.is_devrelease, reason="a dev version may depend on dev versions")
def test_release_requirements():
    """A release depends on released versions only and takes nothing from TestPyPI"""
    extras = PROJECT["optional-dependencies"].values()
    requirements = [*PROJECT["dependencies"], *(spec for extra in extras for spec in extra)]
    assert [spec for spec in requirements if ".dev" in spec] == []
    assert "sources" not in PYPROJECT["tool"]["uv"]


@pytest.mark.parametrize(
    ("page", "phrase"),
    [
        ("installation.md", "{} or newer within"),
        ("installation.es.md", "{} o superior dentro de"),
    ],
)
def test_installation_bounds(page, phrase):
    """The installation page states the bounds of the packages of the family"""
    text = (ROOT / "docs" / page).read_text(encoding="utf-8")
    bounds = re.findall(
        r"(anyts|anyseg|esmorph|essyntax)>=([\w.]+),<(\d+)\.(\d+)",
        " ".join(PROJECT["dependencies"]),
    )
    assert len(bounds) == 4
    for name, lower, major, minor in bounds:
        stated = rf"\[`{name}`\]\(\S+\) {phrase.format(lower)} {major}\.{int(minor) - 1},"
        assert re.search(stated, text), name


def _run(code: str) -> str:
    """Output of the code in a process of its own, where nothing is imported beforehand"""
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


@pytest.mark.parametrize(
    ("statement", "absent"),
    [
        ("import ests", ("scipy", "pandas", "matplotlib")),
        ("from ests.visualizers import highlight", ("pandas", "matplotlib")),
        ("from ests.corpus import kwic", ("pandas", "matplotlib")),
    ],
    ids=["ests", "highlight", "kwic"],
)
def test_imports_are_light(statement, absent):
    loaded = _run(f"import sys\n{statement}\nprint(' '.join(sorted(sys.modules)))").split()
    assert not set(absent) & set(loaded)


def test_lazy_packages_export_their_names():
    for package in (ests, ests.corpus, ests.visualizers):
        assert set(package.__all__) <= set(dir(package))
        assert all(getattr(package, name) is not None for name in package.__all__)
    assert callable(ests.visualizers.highlight) and callable(ests.corpus.kwic)


STATS_CLASSES = [
    "BasicStats",
    "CohesionStats",
    "DiversityStats",
    "LexicalStats",
    "MorphStats",
    "PhonStats",
    "ReadabilityStats",
    "StyleStats",
    "SyntaxStats",
    "UnadaptedReadabilityStats",
    "VerseStats",
]


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_stats_interface(name):
    """Every class of statistics has the interface of the core: get_stats, describe..."""
    from anyts.stats import Stats

    stats_class = getattr(ests, name)
    assert issubclass(stats_class, Stats)
    assert stats_class.stats_desc


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_stats_in_docstring(name):
    """Every statistic of get_stats is described in the Attributes of the docstring of its class"""
    stats_class = getattr(ests, name)
    attributes = re.search(r"Attributes:\n(.*?)\n\n", inspect.getdoc(stats_class), re.DOTALL)
    assert attributes is not None
    assert [key for key in stats_class.stats_desc if f" {key} (" not in attributes[1]] == []


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_docstring_attributes_exist(name, freq_dict):
    """Every name of the Attributes of the docstring of a class is an attribute of its object"""
    stats_class = getattr(ests, name)
    attributes = re.search(r"Attributes:\n(.*?)\n\n", inspect.getdoc(stats_class), re.DOTALL)
    assert attributes is not None
    names = [
        attribute
        for line in re.findall(r"^    (\w+(?:,\s+\w+)*) \(", attributes[1], re.MULTILINE)
        for attribute in re.split(r",\s+", line)
    ]
    assert names
    options = {"LexicalStats": {"freq_dict": freq_dict}, "BasicStats": {"normalize": True}}
    stats = stats_class("El gato duerme en la casa. El perro come.", **options.get(name, {}))
    assert [attribute for attribute in names if not hasattr(stats, attribute)] == []


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_document_counts_as_its_string(name, freq_dict):
    """A class counts the document of a string as the string, with the analyses and without"""
    options = {"freq_dict": freq_dict} if name == "LexicalStats" else {}
    stats_class = getattr(ests, name)
    for text in (
        "El informe elaborado por la comisión fue aprobado ayer. Se revisaron los expedientes, "
        "siendo necesario hacer una revisión del uso de los recursos.",
        "Dámelo ya, que no se lo dije. Vino del pueblo al mar, etc. Luego se fue.\n\n"
        "La Sra. García llegó a EE. UU. el 3.º día.",
    ):
        expected = repr(stats_class(text, **options).get_stats(flat=True))
        for document in (ests.parse_document(text), get_document(text)):
            assert repr(stats_class(document, **options).get_stats(flat=True)) == expected
        assert not any(document.column("upos"))


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_source_type_message(name):
    """A source of a wrong type names its type"""
    with pytest.raises(ests.SourceTypeError, match=r"^The data source cannot be of type int$"):
        getattr(ests, name)(5)


def test_demo_gradio_version():
    """The Space installs Gradio by sdk_version, which meets the requirement of demo/requirements.txt"""
    readme = (ROOT / "demo" / "README.md").read_text(encoding="utf-8")
    sdk_version = re.search(r"^sdk_version: (\S+)$", readme, re.MULTILINE)[1]
    requirements = (ROOT / "demo" / "requirements.txt").read_text(encoding="utf-8").split("\n")
    (gradio,) = (Requirement(line) for line in requirements if line.startswith("gradio"))
    assert gradio.specifier.contains(sdk_version)


@pytest.fixture
def demo(monkeypatch, freq_dict):
    """The module of the demo with gradio stubbed"""
    pytest.importorskip("matplotlib")
    monkeypatch.setitem(sys.modules, "gradio", MagicMock())
    monkeypatch.setattr(ests.datasets, "FreqDict", lambda: freq_dict)
    spec = importlib.util.spec_from_file_location("ests_demo", ROOT / "demo" / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_demo_computes_its_examples(demo):
    for text in demo.EXAMPLES.values():
        result = demo.compute(text, demo.DEFAULT_LAYERS)
        assert result["text"] == text
        assert result["readable"]
        assert not result["lexical"].empty and not result["keywords"].empty
        assert '<span class="ests-hl' in result["highlight"]
        assert len(demo.analyze(text, demo.DEFAULT_LAYERS)) == len(demo.outputs)
    sonnet = demo.compute(demo.EXAMPLES["Sonnet"], [])["verse"].set_index("Metric")["Value"]
    assert (sonnet["Meter"], sonnet["Number of metrical syllables"]) == ("endecasílabo", "11")


def test_demo_computes_other_texts(demo):
    """A text without Spanish words and a text of long runs of marks"""
    result = demo.compute("Привет, мир!", demo.DEFAULT_LAYERS)
    assert not result["readable"] and result["summary"] == demo.NO_WORDS_NOTE
    text = "Hola, " + "!?" * 5000 + " " + "_" * 5000 + " mundo."
    start = time.perf_counter()
    result = demo.compute(text, [])
    assert time.perf_counter() - start < 10
    assert result["text"] == text
    for text in ("", " \n", "12 34"):
        with pytest.raises(
            ValueError, match=r"^(Paste a text to analyze|The data source has no words)$"
        ):
            demo.compute(text, [])


@pytest.mark.parametrize("name", ["CohesionStats", "SyntaxStats"])
def test_pickle_of_a_parsed_text(name):
    """A copy of a class of a parsed string keeps its statistics"""
    import copy
    import pickle

    stats = getattr(ests, name)("La revisión del expediente fue realizada por el comité.")
    data = pickle.dumps(stats)
    assert len(data) < 100_000
    for clone in (pickle.loads(data), copy.deepcopy(stats)):
        assert repr(clone.get_stats()) == repr(stats.get_stats())


def test_version_of_the_files():
    """The notebooks and their pages ask for the minor version of the last release, and the
    template of an issue shows it"""
    major, minor = RELEASE.major, RELEASE.minor
    for notebook in sorted((ROOT / "examples").glob("*.ipynb")):
        text = notebook.read_text(encoding="utf-8")
        assert f"< ({major}, {minor})\\n" in text, notebook.name
        assert 'find_spec(\\"matplotlib\\") is None' in text, notebook.name
        assert f"pyests[viz]>={major}.{minor}" in text, notebook.name
        assert f"esTS {major}.{minor} or newer" in text, notebook.name
    for page, phrase in (
        ("examples/README.md", "or newer"),
        ("docs/examples.md", "or newer"),
        ("docs/examples.es.md", "o posterior"),
    ):
        assert f"esTS {major}.{minor} {phrase}" in (ROOT / page).read_text(encoding="utf-8")
    template = ROOT / ".github" / "ISSUE_TEMPLATE" / "bug_report.yml"
    assert f"ests {RELEASE} (" in template.read_text(encoding="utf-8")
