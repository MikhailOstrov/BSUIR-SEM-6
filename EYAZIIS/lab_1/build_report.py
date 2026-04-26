"""Generate the short BSUIR-style .docx report for Lab 1."""
from __future__ import annotations

import sys
import time
from pathlib import Path

BASE = Path(__file__).parent
sys.path.insert(0, str(BASE.parent / "shared"))

from make_perf_chart import make_chart  # noqa: E402
from report_generator import ReportSpec, build_report  # noqa: E402

sys.path.insert(0, str(BASE))
import nlp_core  # noqa: E402


def _measure_performance(chart_path: Path) -> None:
    """Run the real NLP pipeline over the sample English texts and record
    how long it takes for different input sizes."""
    base_text = (BASE.parent / "shared" / "corpus_sports" / "01_football.txt").read_text(
        encoding="utf-8"
    )
    sizes = [1, 2, 4, 6, 8, 12, 16]
    word_counts: list[int] = []
    seconds: list[float] = []
    for s in sizes:
        text = (base_text + "\n") * s
        wc = sum(1 for w in text.split() if w.isalpha() or w.isalnum())
        t0 = time.perf_counter()
        tokens = nlp_core.analyze_text(text)
        lex = nlp_core.build_lexicon(tokens)
        cols = nlp_core.extract_collocations(tokens)
        nlp_core.assign_collocations(lex, cols)
        dt = time.perf_counter() - t0
        word_counts.append(wc)
        seconds.append(round(dt, 3))
    make_chart(
        chart_path,
        word_counts=word_counts,
        seconds=seconds,
    )


def main() -> None:
    assets = BASE / "assets"
    assets.mkdir(exist_ok=True)
    perf_path = assets / "perf_chart.png"
    _measure_performance(perf_path)

    spec = ReportSpec(
        lab_number=1,
        lab_title="Разработка автоматизированной системы формирования словаря "
                  "естественного языка",
        variant_number=20,
        goal=[
            "Освоить принципы разработки прикладных сервисных программ для "
            "решения задачи автоматического лексического и "
            "лексико-грамматического анализа текста естественного языка."
        ],
        tasks=[
            "Познакомиться с назначением, структурой и функциональностью, "
            "предоставляемой базовым ЛП для решения задачи автоматического "
            "лексического и лексико-грамматического анализа ТЕЯ.",
            "Закрепить навыки программирования при решении задач "
            "автоматической обработки ТЕЯ.",
        ],
        task_requirements=[
            "входные данные – текст заданного естественного языка;",
            "выходные данные – перечень лексем с дополнительной информацией "
            "согласно задания;",
            "взаимодействие с пользователем посредствам графического "
            "интерфейса (интерфейс должен быть интуитивно-понятным и "
            "дружественным пользователю);",
            "наличие системы средств помощи пользователю;",
            "обеспечение возможности построения, сохранения, просмотра, "
            "редактирования, пополнения, фильтрации и поиска по заданному "
            "условию, документирования автоматически получаемого словаря "
            "либо заданной его части;",
            "поддержка различных форматов представления входных данных (PDF).",
        ],
        variant_description=(
            "Список слов, упорядоченный по алфавиту и включающий только "
            "лексемы с дополнительно оформленными записями для образования "
            "словосочетаний. В этих записях хранятся слова, с которыми "
            "данное слово может сочетаться; словосочетания автоматически "
            "извлекаются из исходных текстов (англ. яз., вход — PDF)."
        ),
        tools_used="библиотека SpaCy, NLTK и FastAPI",
        figure_interface="Пример интерфейса системы",
        figure_help="Пример вкладки «Помощь»",
        figure_perf="Пример зависимости времени обработки от количества слов",
        figure_data="Структура хранения данных",
        figure_arch="Структурная схема приложения",
        figure_algo="Алгоритм обработки текста",
        image_perf=perf_path,
        conclusion=(
            "Была реализована программа обработки англоязычных текстов "
            "в формате PDF, которая преобразует загруженный пользователем "
            "документ в список лексем, упорядоченный по алфавиту, с "
            "дополнительно оформленными записями о словосочетаниях. "
            "Коллокации извлекаются автоматически по мере log-likelihood "
            "средствами NLTK."
        ),
        perspectives=(
            "Добавить поддержку других форматов входных документов "
            "(DOCX, HTML), усовершенствовать алгоритм извлечения "
            "коллокаций с помощью дополнительных статистических мер "
            "(PMI, t-score), расширить функционал редактирования и "
            "экспорта словаря."
        ),
        output_path=BASE / "Отчет_ЛР1.docx",
    )
    print("Saved:", build_report(spec))


if __name__ == "__main__":
    main()
