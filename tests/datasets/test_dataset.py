import os
import subprocess
import sys
from pathlib import Path

import anyts.datasets
import pytest

from ests.datasets import FreqDict, SpanishLiterature, SpanishSonnets
from ests.exceptions import DownloadError

ROOT = Path(__file__).parents[2]


def test_data_directory_of_the_environment(tmp_path):
    """A relative path is that of the directory the package is imported in"""
    code = (
        "import os;"
        "from ests.datasets import FreqDict, SpanishLiterature;"
        "os.chdir('..');"
        "print(FreqDict().data_dir);"
        "print(SpanishLiterature().data_dir)"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
        cwd=tmp_path,
        env={**os.environ, "ESTS_DATA_DIR": "data", "PYTHONPATH": str(ROOT)},
    )
    data = (tmp_path / "data").resolve()
    assert result.stdout.splitlines() == [str(data / "dicts"), str(data / "texts")]


@pytest.mark.parametrize("dataset", [FreqDict, SpanishLiterature, SpanishSonnets])
def test_download_as_ests(dataset, tmp_path, monkeypatch):
    agents = []

    def urlopen(request, timeout=None):
        agents.append(request.get_header("User-agent"))
        raise OSError("offline")

    monkeypatch.setattr(anyts.datasets.urllib.request, "urlopen", urlopen)
    with pytest.raises(DownloadError):
        dataset(data_dir=tmp_path).download(force=True)
    assert agents == ["esTS"]
