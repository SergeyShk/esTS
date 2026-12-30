# Contributing

Bug reports, ideas and pull requests are welcome, in English or Spanish.

## Reporting a bug or proposing an idea

Open an [issue](https://github.com/SergeyShk/esTS/issues/new/choose) using a template. A bug report needs a minimal code example with the text that reproduces it, the expected and actual behaviour, and the versions of esTS (`ests.__version__`), Python and the OS. A proposal needs the statistic or tool you want and the source (paper, library) it relies on: the library follows published definitions, not formulas of its own.

## Development environment

The project uses [uv](https://docs.astral.sh/uv/) for dependencies and [ruff](https://docs.astral.sh/ruff/) for linting and formatting. Python 3.11 or newer is required.

```bash
git clone https://github.com/SergeyShk/esTS.git
cd esTS

make deps                   # create the environment and install all dependencies
uv run pre-commit install   # hooks: linters on commit, tests on push
```

The full list of commands is in `make help`.

## Checks

Before submitting a pull request, these must pass:

```bash
make lint        # ruff check --fix, ruff format (code and Python in Markdown), mypy
make test        # pytest: tests and docstring examples (doctest), without the network
make docs-build  # mkdocs build --strict, if the documentation changed
make test-examples  # the examples of the pages, if they or the numbers changed; needs Graphviz
```

CI runs the same on Python 3.11-3.15 and the free-threaded 3.14t and 3.15t (Linux) and on Windows and macOS for one Python version. Tests marked `network` download data; CI runs them in a job of their own, `uv run pytest -m network` locally.

## What a pull request is expected to contain

- **One topic per pull request.** Unrelated changes go separately.
- **Tests.** New code is covered by tests in `tests/` (mirroring the package), coverage stays at 100%. The values of new metrics are checked against an example computed by hand or against a reference implementation (textstat, quanteda, stylo, NLTK, rantanplan and the like).
- **Documentation.** Every module has a page in `docs/`; the documentation is bilingual - the English page `docs/*.md` and the Spanish page `docs/*.es.md` next to it, and `tests/test_docs.py` checks that their sections, anchors and links match. README changes go into both `README.md` and `README.es.md`. Examples in docstrings and documentation show the actual output. The English pages of the parts that come from [anyTS](https://github.com/SergeyShk/anyTS) include its text (`--8<-- "page:section"`), which `make docs-core` fetches into `docs/core` at the version of `uv.lock` (`make docs-serve ANYTS_DIR=../anyTS`, like the other targets that need the pages, takes them from a local clone of anyTS to preview its unreleased changes); the Spanish page translates each section under the mark `<!-- core: page:section digest -->`, and the test fails when the section changes in the core until the translation and its digest are updated.
- **Sources.** A new statistic cites the source of its formula in the docstring and on the documentation page; the implementation is checked against it, and differences from other libraries are stated explicitly.
- **Compatibility.** What a version promises is on the page [Versions and compatibility](https://sergeyshk.github.io/anyTS/versions/) of the core: a change that breaks the API for users waits for a major version, and a change of the numbers of a statistic comes with an explanation in the pull request description, for the release notes. A public parameter with a default is keyword-only (`tests/test_api.py`).
- **Style.** Code is formatted with ruff (`make format`), types are checked with mypy, docstrings are in English in the project format (`Description`, `Arguments`, `Returns`, `Raises`). Comments do not repeat what the code already says.
- **Commits.** Messages in English, imperative mood: "Add ...", "Fix ...", "Remove ...".

The pull request description answers two questions: what was done and why. If it closes an issue, mention its number.

## Repository layout

- `ests/` - the package: the classes of statistics, the extractors, the command `ests` (`cli.py`) and the HTML report (`report.py`), `corpus/`, `datasets/`, `visualizers/`, `resources/`.
- `tests/` - tests mirroring the package; `tests/test_docs.py` keeps the two documentation languages in sync, checks the signatures of the pages and runs their examples.
- `docs/` - MkDocs (Material) documentation, `mkdocs.yml` - navigation and its Spanish translation.
- `scripts/` - the builds of the archives of the datasets, the download of the anyTS pages of the documentation, the checks of the outputs of the notebooks and of the scansion on sonnets annotated by hand, the pipeline figure and the comparison with textstat and textacy.
- `demo/` - the Gradio demo for Hugging Face Spaces (`make demo` runs it locally).
- `examples/` - notebooks with examples; their dependencies are a group of their own (`uv sync --group examples`), after a change the notebooks run with `make notebooks`, the outputs stay in the files and nbstripout removes the metadata of the run.
- `.github/workflows/` - CI (`ci.yml`), publishing (`publish.yml`), documentation (`docs.yml`), the demo (`demo.yml`, on a release and by hand), the notebooks (`examples.yml`, every week and by hand; it fails when an output quoted by the prose has moved, `scripts/check_notebooks.py`).

The version lives in `pyproject.toml`, and `CITATION.cff` names the last release; releases are made through GitHub Releases, changes are described in the release notes, there is no separate CHANGELOG file.
