"""Generate the short BSUIR-style .docx report for Lab 2."""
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
    from corpus_manager import Corpus

    base = (BASE.parent / "shared" / "corpus_sports" / "01_football.txt").read_text(
        encoding="utf-8"
    )
    sizes = [1, 2, 4, 6, 8, 12, 16]
    c = Corpus()
    word_counts: list[int] = []
    seconds: list[float] = []
    for s in sizes:
        text = (base + "\n") * s
        wc = sum(1 for w in text.split() if any(ch.isalpha() for ch in w))
        t0 = time.perf_counter()
        from nlp_core import analyze_text  # noqa: WPS433

        tokens = analyze_text(text)
        # simulate a KWIC lookup over the freshly tokenised text
        for q in ["football", "sport", "championship", "player"]:
            _ = [t for t in tokens if t.lemma == q]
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
        lab_number=2,
        lab_title="Построение и использование корпусов текстов "
                  "естественного языка",
        variant_number=20,
        goal=[
            "Изучить принципы построения корпусов текстов, виды разметки "
            "и способы аннотирования, инструменты работы с корпусами "
            "текстов.",
            "Построить корпус текстов и разработать корпусный менеджер.",
        ],
        tasks=[
            "Сформировать электронный корпус текстов по выбранной "
            "предметной области.",
            "Используя результаты лабораторной работы №1 (возможность "
            "получения лингвистических сведений для произвольной "
            "лексемы естественного языка) разработать корпусный "
            "менеджер, обеспечивающий базовую функциональность работы "
            "с созданным корпусом текстов.",
        ],
        task_requirements=[
            "входные данные – фрагмент текста (фраза или слово) на "
            "естественном языке – запрос корпусному менеджеру;",
            "выходные данные – частотные характеристики словоформ, "
            "лексем, грамматических категорий, леммы, морфологические "
            "характеристики словоформ и их метаданные (библиографические, "
            "типологические), конкордансные списки, согласно "
            "согласованным с преподавателем требованиям к "
            "функциональности корпусного менеджера;",
            "взаимодействие с пользователем посредствам графического "
            "интерфейса (интерфейс должен быть интуитивно-понятным и "
            "дружественным пользователю);",
            "наличие системы средств помощи пользователю;",
            "обеспечение возможности построения, сохранения, просмотра, "
            "редактирования, пополнения, фильтрации и поиска по "
            "заданному условию, документирования текста и/или его "
            "фрагмента в соответствии с реализуемой функциональностью "
            "корпусного менеджера;",
            "поддержка различных форматов представления входных данных "
            "(TXT, RTF, PDF, DOC, DOCX).",
        ],
        variant_description=(
            "Предметная область — «Спорт», язык текстов — английский. "
            "Сформированный электронный корпус состоит из коротких "
            "англоязычных статей про различные виды спорта (футбол, "
            "баскетбол, теннис, хоккей, Олимпийские игры, плавание, "
            "волейбол)."
        ),
        tools_used="библиотека SpaCy, NLTK и FastAPI",
        figure_perf="Пример зависимости времени обработки от количества слов",
        image_perf=perf_path,
        conclusion=(
            "Был реализован корпусный менеджер, использующий результаты "
            "лабораторной работы №1, который обеспечивает базовую "
            "функциональность работы с англоязычным корпусом текстов "
            "по предметной области «Спорт»: KWIC-конкорданс, частотные "
            "характеристики словоформ и лексем, управление метаданными "
            "документов, добавление и удаление документов."
        ),
        perspectives=(
            "Расширение корпуса до сотен документов, добавление "
            "дополнительных уровней разметки (тематическая, "
            "стилистическая), оптимизация индексации средствами "
            "пакетной обработки spaCy.pipe, интеграция с системой "
            "семантического поиска."
        ),
        output_path=BASE / "Отчет_ЛР2.docx",
    )
    print("Saved:", build_report(spec))


if __name__ == "__main__":
    main()
