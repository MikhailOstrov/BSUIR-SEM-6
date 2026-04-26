"""Generate a performance chart for a lab, saved as PNG.

The line chart mirrors the format shown in the lab examples:
X = number of words, Y = processing time in seconds.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def make_chart(
    path: Path,
    *,
    word_counts: list[int],
    seconds: list[float],
    title: str = "Время обработки от количества слов",
    ylabel: str = "Время (секунды)",
    xlabel: str = "Количество слов",
) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=120)
    ax.plot(word_counts, seconds, marker="o", color="#1d4ed8", linewidth=2)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, linestyle="--", alpha=0.6)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path
