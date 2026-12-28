import shutil
from pathlib import Path

import pytest

import ests.datasets
from ests.datasets import FreqDict, SpanishLiterature
from ests.utils import _SPANISH

DATA = Path(ests.datasets.__file__).parent / "data"


@pytest.fixture(scope="session")
def bundled(tmp_path_factory):
    """Dataset extracted from its archive in the repository, without the network"""

    def extract(dataset, module):
        path = tmp_path_factory.mktemp(module.NAME)
        shutil.copy(DATA / module.ARCHIVE, path / module.ARCHIVE)
        extracted = dataset(data_dir=path)
        extracted.download()
        return extracted

    return extract


@pytest.fixture(scope="session")
def freq_dict(bundled):
    return bundled(FreqDict, ests.datasets.freq_dict)


@pytest.fixture(scope="session")
def literature(bundled):
    return bundled(SpanishLiterature, ests.datasets.spanish_literature)


@pytest.fixture
def default_dictionary(freq_dict, monkeypatch):
    """The dictionary of the tests as the one FreqDict() reads"""
    monkeypatch.setattr(FreqDict, "default_dir", freq_dict.data_dir)


@pytest.fixture
def default_literature(literature, monkeypatch):
    """The literature of the tests as the one SpanishLiterature() reads"""
    monkeypatch.setattr(SpanishLiterature, "default_dir", literature.data_dir)


class _Counted:
    """An analyzer or a parser that notes every document it annotates"""

    def __init__(self, target, name, calls):
        self._target, self._name, self._calls = target, name, calls

    def __getattr__(self, name):
        return getattr(self._target, name)

    def annotate(self, document, **params):
        self._calls.append(self._name)
        return self._target.annotate(document, **params)


@pytest.fixture
def annotated(monkeypatch):
    """The documents annotated in a test: "morphology" by esMorph, "tree" by esSyntax"""
    calls = []
    for attribute, name in (("analyzer", "morphology"), ("parser", "tree")):
        target = getattr(_SPANISH, attribute)
        monkeypatch.setattr(type(_SPANISH), attribute, _Counted(target, name, calls))
    return calls
