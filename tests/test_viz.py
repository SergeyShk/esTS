"""esTS without the extra viz: these tests import neither matplotlib nor graphviz and run in an
environment without them too"""

import inspect
import subprocess
import sys

import pytest

import ests.visualizers
from ests import BasicStats
from ests.cli import Command
from ests.exceptions import MissingDependencyError
from ests.report import Report

TEXT = "El gato duerme. El perro ladra en el patio."
# Functions of the package that draw nothing
NOT_PLOTS = {"highlight", "sentence_lengths"}


@pytest.fixture
def no_viz(monkeypatch):
    for package in ("matplotlib", "graphviz"):
        monkeypatch.setitem(sys.modules, package, None)


def plots():
    return [
        name
        for name in ests.visualizers.__all__
        if inspect.isfunction(getattr(ests.visualizers, name)) and name not in NOT_PLOTS
    ]


@pytest.mark.parametrize("name", plots())
def test_plot_without_viz(no_viz, name):
    plot = getattr(ests.visualizers, name)
    required = [
        parameter
        for parameter in inspect.signature(plot).parameters.values()
        if parameter.default is inspect.Parameter.empty
        and parameter.kind is not inspect.Parameter.VAR_KEYWORD
    ]
    with pytest.raises(MissingDependencyError, match=r"^Plots need \w+: install the extra viz$"):
        plot(*[None] * len(required))


def test_report_without_plots(no_viz):
    report = Report(TEXT, stats_classes={"basic": BasicStats})
    page = report.to_html()
    assert "<svg" not in page and report.texts["plots"] not in page


def test_report_marks_the_complex_words_of_the_tables():
    text = "La casa era grande. Los animales comían en el patio."
    report = Report(text, stats_classes={"basic": BasicStats})
    words = report.stats["basic"].n_complex_words
    legend = f'Complex words</span><span class="ests-highlight-count">{words}</span>'
    assert words == 2 and legend in report.to_html()


def test_command_without_viz(no_viz, tmp_path):
    source, page = tmp_path / "text.txt", tmp_path / "text.html"
    source.write_text(TEXT, encoding="utf-8")
    assert Command().run(["stats", "-s", "basic", str(source)]) == 0
    assert Command().run(["report", "-s", "basic", str(source), "-o", str(page)]) == 0
    assert "<svg" not in page.read_text(encoding="utf-8")


def test_every_module_imports_without_viz():
    """No module imports matplotlib or graphviz when it is imported"""
    code = (
        "import importlib, pkgutil, sys\n"
        "sys.modules.update(matplotlib=None, graphviz=None, mpl_toolkits=None)\n"
        "import ests, ests.corpus, ests.visualizers\n"
        "names = [info.name for info in pkgutil.walk_packages(ests.__path__, 'ests.')]\n"
        "for name in names:\n"
        "    importlib.import_module(name)\n"
        "for package in (ests.corpus, ests.visualizers):\n"
        "    for name in package.__all__:\n"
        "        getattr(package, name)\n"
        "print('ests.visualizers.sentences' in names)\n"
    )
    found = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, check=True, text=True
    )
    assert found.stdout == "True\n"
