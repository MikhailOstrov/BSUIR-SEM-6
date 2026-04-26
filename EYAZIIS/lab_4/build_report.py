"""Generate the short BSUIR-style .docx report for Lab 4."""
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
    import semantic  # noqa: WPS433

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
        semantic.analyse_text(text, render_svg=False)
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
        lab_number=4,
        lab_title="Семантико-синтаксический анализ текстов "
                  "естественного языка",
        variant_number=20,
        goal=[
            "Освоить принципы разработки прикладных сервисных программ "
            "для решения задачи автоматического семантико-синтаксического "
            "анализа текста естественного языка."
        ],
        tasks=[
            "Познакомиться с назначением, структурой и функциональностью, "
            "предоставляемой базовым ЛП для решения задачи автоматического "
            "семантико-синтаксического анализа ТЕЯ.",
            "Закрепить навыки программирования при решении задач "
            "автоматической обработки ТЕЯ.",
        ],
        task_requirements=[
            "входные данные – текст заданного естественного языка;",
            "выходные данные – структуры, полученные при проведении "
            "автоматического семантико-синтаксического анализа "
            "предложений входного текста согласно варианту задания;",
            "взаимодействие с пользователем посредством графического "
            "интерфейса (интерфейс должен быть интуитивно понятным и "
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
            "Для каждого предложения формируются: дерево зависимостей, "
            "перечень именованных сущностей (NER), семантические роли "
            "аргументов глаголов и синсеты WordNet для значимых слов."
        ),
        tools_used="библиотека SpaCy (en_core_web_sm), NLTK WordNet и FastAPI",
        figure_perf="Пример зависимости времени обработки от количества слов",
        image_perf=perf_path,
        conclusion=(
            "Был реализован веб-сервис семантико-синтаксического анализа "
            "англоязычных RTF-документов. Для каждого предложения "
            "строится дерево зависимостей, извлекаются именованные "
            "сущности (PERSON, ORG, GPE, DATE и др.), формируются "
            "семантические роли (agent, patient, recipient, предложные "
            "фразы) и подгружаются синсеты WordNet с определениями, "
            "гиперонимами и гипонимами."
        ),
        perspectives=(
            "Переход от rule-based SRL к моделям PropBank / FrameNet, "
            "интеграция ConceptNet для расширения семантического "
            "покрытия, визуализация сети именованных сущностей и "
            "отношений между ними."
        ),
        output_path=BASE / "Отчет_ЛР4.docx",
    )
    print("Saved:", build_report(spec))


if __name__ == "__main__":
    main()
