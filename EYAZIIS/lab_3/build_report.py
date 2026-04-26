"""Generate the short BSUIR-style .docx report for Lab 3."""
from __future__ import annotations

import sys
import time
from pathlib import Path

BASE = Path(__file__).parent
sys.path.insert(0, str(BASE.parent / "shared"))
sys.path.insert(0, str(BASE))

from make_perf_chart import make_chart  # noqa: E402
from report_generator import ReportSpec, build_report  # noqa: E402


def _measure_performance(chart_path: Path) -> None:
    import syntax  # noqa: WPS433

    base = (BASE.parent / "shared" / "corpus_sports" / "01_football.txt").read_text(
        encoding="utf-8"
    )
    sizes = [1, 2, 4, 6, 8, 12, 16]
    word_counts: list[int] = []
    seconds: list[float] = []
    for s in sizes:
        text = (base + "\n") * s
        wc = sum(1 for w in text.split() if any(ch.isalpha() for ch in w))
        t0 = time.perf_counter()
        syntax.parse_text(text, render_svg=False)
        dt = time.perf_counter() - t0
        word_counts.append(wc)
        seconds.append(round(dt, 3))
    make_chart(chart_path, word_counts=word_counts, seconds=seconds)


def main() -> None:
    assets = BASE / "assets"
    assets.mkdir(exist_ok=True)
    perf_path = assets / "perf_chart.png"
    _measure_performance(perf_path)

    spec = ReportSpec(
        lab_number=3,
        lab_title="Синтаксический анализ текстов естественного языка",
        variant_number=20,
        goal=[
            "Освоить принципы разработки прикладных сервисных программ "
            "для решения задачи автоматического синтаксического анализа "
            "текста естественного языка."
        ],
        tasks=[
            "Познакомиться с назначением, структурой и функциональностью, "
            "предоставляемой базовым ЛП для решения задачи "
            "автоматического синтаксического анализа ТЕЯ.",
            "Закрепить навыки программирования при решении задач "
            "автоматической обработки ТЕЯ.",
        ],
        task_requirements=[
            "входные данные – текст заданного естественного языка;",
            "выходные данные – структуры, полученные при проведении "
            "автоматического синтаксического анализа предложений "
            "входного текста согласно варианту задания;",
            "взаимодействие с пользователем посредствам графического "
            "интерфейса (интерфейс должен быть интуитивно-понятным и "
            "дружественным пользователю);",
            "наличие системы средств помощи пользователю;",
            "обеспечение возможности построения, сохранения, просмотра, "
            "редактирования, документирования автоматически получаемого "
            "результата либо заданной его части;",
            "поддержка различных форматов представления входных данных "
            "(TXT, RTF, PDF, HTML, DOC, DOCX).",
        ],
        variant_description=(
            "Язык текстов — английский, основной формат входного "
            "документа — RTF (вариант 20 по кругу — 8-й из 12-ти). "
            "Результатом анализа является дерево зависимостей каждого "
            "предложения входного текста, отрисованное визуализатором "
            "displaCy."
        ),
        tools_used="библиотека SpaCy (en_core_web_sm), displaCy и FastAPI",
        figure_perf="Пример зависимости времени обработки от количества слов",
        image_perf=perf_path,
        conclusion=(
            "Был реализован веб-сервис автоматического синтаксического "
            "анализа англоязычных RTF-документов. Для каждого "
            "предложения строится дерево зависимостей (Universal "
            "Dependencies), выводится морфологическая информация по "
            "каждому токену; результат визуализируется средствами "
            "displaCy и сохраняется в JSON."
        ),
        perspectives=(
            "Добавление поддержки грамматик составляющих (constituency "
            "parsing), экспорт результатов в формат CoNLL-U для "
            "совместимости с другими NLP-системами, интеграция с "
            "лабораторной работой №4 для семантико-синтаксического "
            "анализа."
        ),
        output_path=BASE / "Отчет_ЛР3.docx",
    )
    print("Saved:", build_report(spec))


if __name__ == "__main__":
    main()
