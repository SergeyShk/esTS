"""
Readability benchmark of esTS against textstat and textacy on Spanish texts

There is no open Spanish corpus with grade labels, so the benchmark compares the same formulas:
Spearman's correlation and the median difference of each formula of esTS and of the other library
on windows of 500 words of SpanishLiterature; the words whose
syllables esTS and the hyphenation of pyphen (used by both libraries) count differently, with a
random sample of them, weighted by frequency, for a check by hand; the time of each library on the windows.
SpanishLiterature is downloaded into DIRECTORY on the first run. textstat, textacy and the spaCy
model are not dependencies of esTS - uv run --with installs them.

Usage:
    uv run --with textstat==0.7.13 --with textacy==0.13.0 \\
        --with "es_core_news_sm @ https://github.com/explosion/spacy-models/releases/download/es_core_news_sm-3.8.0/es_core_news_sm-3.8.0-py3-none-any.whl" \\
        python scripts/benchmark.py DIRECTORY
"""

import sys
import time
from collections import Counter
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pyphen
import spacy
import textstat
from scipy.stats import spearmanr
from textacy.text_stats import readability

from ests import BasicStats, ReadabilityStats, WordsExtractor
from ests.corpus import split_windows
from ests.datasets import SpanishLiterature
from ests.syllables import count_syllables, syllabify

WINDOW = 500
WINDOWS_PER_WORK = 8
SAMPLE = 100
SEED = 0
Scorer = Callable[[str], dict[str, float]]
FORMULAS = {
    "szigriszt_pazos": "Szigriszt-Pazos",
    "fernandez_huerta": "Fernández Huerta",
    "gutierrez_polini": "Gutiérrez de Polini",
    "crawford": "Crawford",
    "mu": "Legibilidad µ",
}


def literature_windows(directory: Path) -> list[str]:
    """Full windows of 500 words of the prose of SpanishLiterature, up to 8 evenly per work"""
    dataset = SpanishLiterature(data_dir=directory)
    dataset.download()
    windows = []
    for text in dataset.get_texts(genre="prose"):
        parts = split_windows(text, window=WINDOW, min_words=None)
        if parts:
            count = min(len(parts), WINDOWS_PER_WORK)
            windows += [
                parts[i] for i in np.linspace(0, len(parts) - 1, count).round().astype(int)
            ]
    return windows


def tools() -> dict[str, Scorer]:
    """The formulas of each library; esTS counts once for both presets"""
    textstat.set_lang("es")
    nlp = spacy.load("es_core_news_sm")

    def ests_scores(text: str) -> dict[str, float]:
        basic = BasicStats(text, filter_nums=True)  # the words of ReadabilityStats(text)
        stats = ReadabilityStats(basic)
        return {
            "szigriszt_pazos": stats.flesch_reading_ease,
            "fernandez_huerta": ReadabilityStats(basic, preset="classic").flesch_reading_ease,
            "gutierrez_polini": stats.gutierrez_polini_index,
            "crawford": stats.crawford_grade,
            "mu": stats.mu_index,
        }

    def textstat_scores(text: str) -> dict[str, float]:
        return {
            "szigriszt_pazos": textstat.szigriszt_pazos(text),
            "fernandez_huerta": textstat.fernandez_huerta(text),
            "gutierrez_polini": textstat.gutierrez_polini(text),
            "crawford": textstat.crawford(text),
        }

    def textacy_scores(text: str) -> dict[str, float]:
        doc = nlp(text)
        return {
            "szigriszt_pazos": readability.perspicuity_index(doc),
            "fernandez_huerta": readability.flesch_reading_ease(doc, lang="es"),
            "mu": readability.mu_legibility_index(doc),
        }

    return {"esTS": ests_scores, "textstat": textstat_scores, "textacy": textacy_scores}


def agreement(windows: list[str], scorers: dict[str, Scorer]) -> dict[str, float]:
    """Table of agreement of each formula with esTS; returns the time of each library, s"""
    results, seconds = {}, {}
    for name, scorer in scorers.items():
        scorer(windows[0][:200])
        start = time.perf_counter()
        results[name] = [scorer(text) for text in windows]
        seconds[name] = time.perf_counter() - start
    chars = sum(len(text) for text in windows)
    print(f"\nSpanishLiterature: {len(windows)} windows, {chars} characters\n")
    print("| Formula | Library | Spearman's ρ with esTS | Median difference from esTS |")
    print("| :------ | :------ | :--------------------- | :-------------------------- |")
    for key, label in FORMULAS.items():
        ests = np.array([result[key] for result in results["esTS"]])
        for name in ("textstat", "textacy"):
            if key not in results[name][0]:
                continue
            values = np.array([result[key] for result in results[name]])
            rho = spearmanr(values, ests).statistic
            print(f"| {label} | {name} | {rho:.2f} | {np.median(values - ests):+.1f} |")
    return seconds


def syllables(windows: list[str]) -> None:
    """Words whose syllables esTS and pyphen count differently, and a random sample of them"""
    hyphenator = pyphen.Pyphen(lang="es")
    extractor = WordsExtractor(lowercase=True, filter_nums=True)
    counts = Counter(
        word for text in windows for word in extractor.extract(text) if word.isalpha()
    )
    differ = Counter(
        {
            word: n
            for word, n in counts.items()
            if count_syllables(word) != len(hyphenator.positions(word)) + 1
        }
    )
    total = sum(counts.values())
    print(
        f"\nWords: {total}, {len(counts)} distinct; esTS and pyphen differ on "
        f"{sum(differ.values())} words ({sum(differ.values()) / total:.1%}), {len(differ)} distinct\n"
    )
    words = sorted(differ)
    weights = np.array([differ[word] for word in words], dtype=float)
    sample = np.random.default_rng(SEED).choice(
        words, SAMPLE, replace=False, p=weights / weights.sum()
    )
    print("| Word | esTS | pyphen |")
    print("| :--- | :--- | :----- |")
    for word in sorted(sample):
        print(f"| {word} | {'-'.join(syllabify(word))} | {hyphenator.inserted(word)} |")


def main() -> None:
    directory = Path(sys.argv[1])
    directory.mkdir(parents=True, exist_ok=True)
    windows = literature_windows(directory)
    seconds = agreement(windows, tools())
    syllables(windows)
    chars = sum(len(text) for text in windows)
    print("\n| Library | Time, s | Thousand characters per second |")
    print("| :------ | :------ | :----------------------------- |")
    for name, value in seconds.items():
        print(f"| {name} | {value:.1f} | {chars / value / 1000:.0f} |")


if __name__ == "__main__":
    main()
