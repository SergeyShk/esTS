"""The pages of the documentation match the code"""

from pathlib import Path

import pytest
from anyts.testing import Pages, doctest_errors

import ests

ROOT = Path(__file__).parent.parent
# Pages whose name is not that of their module
MODULES = {
    "extractors": "ests.extractors",
    "datasets/freqdict": "ests.datasets.freq_dict",
    "datasets/spanishliterature": "ests.datasets.spanish_literature",
    "datasets/spanishsonnets": "ests.datasets.spanish_sonnets",
}
PAGES = Pages(ests, ROOT / "docs", modules=MODULES)


@pytest.mark.core_sync
def test_signatures_match_the_code():
    assert PAGES.signature_errors() == []


ENGLISH = [page for page in PAGES.pages if not page.name.endswith(".es.md")]


@pytest.mark.core_sync
@pytest.mark.parametrize("page", ENGLISH, ids=lambda page: str(page.relative_to(PAGES.docs)))
def test_translations(page):
    spanish = page.with_name(page.name.replace(".md", ".es.md"))
    assert PAGES.translation_errors(page, spanish) == []


@pytest.mark.usefixtures("default_dictionary", "default_literature")
@pytest.mark.parametrize("readme", ["README.md", "README.es.md"])
def test_readme_examples(readme):
    assert doctest_errors(ROOT / readme, need_datasets=True) == []
