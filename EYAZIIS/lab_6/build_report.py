"""Generate the short BSUIR-style .docx report for Lab 6."""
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
    import bot  # noqa: WPS433

    base_q = "Tell me about basketball"
    # messages of increasing length
    sizes = [1, 2, 4, 6, 8, 12, 16]
    word_counts: list[int] = []
    seconds: list[float] = []
    sid = "perf-session"
    for s in sizes:
        msg = " ".join([base_q] * s)
        wc = len(msg.split())
        t0 = time.perf_counter()
        bot.respond(sid, msg)
        dt = time.perf_counter() - t0
        word_counts.append(wc)
        seconds.append(round(dt, 4))
    make_chart(
        chart_path,
        word_counts=word_counts,
        seconds=seconds,
        title="Время обработки реплики от количества слов",
    )


def main() -> None:
    assets = BASE / "assets"
    assets.mkdir(exist_ok=True)
    perf_path = assets / "perf_chart.png"
    _measure_performance(perf_path)

    spec = ReportSpec(
        lab_number=6,
        lab_title="Диалоговая система с поддержкой естественного языка",
        variant_number=20,
        goal=[
            "Освоить принципы разработки диалоговых систем с поддержкой "
            "естественного языка."
        ],
        tasks=[
            "Изучить основы создания диалоговых систем с поддержкой "
            "естественного языка.",
            "Закрепить навыки программирования при решении задач "
            "организации диалогового взаимодействия с поддержкой "
            "естественного языка.",
        ],
        task_requirements=[
            "входные данные – текстовое сообщение на заданном "
            "естественном языке;",
            "выходные данные – автоматическая реакция системы на "
            "входное сообщение на естественном языке путём формирования "
            "ответного сообщения согласно варианту задания;",
            "взаимодействие с пользователем посредством графического "
            "интерфейса (интерфейс должен быть интуитивно понятным и "
            "дружественным пользователю);",
            "наличие системы средств помощи пользователю;",
            "обеспечение возможности ведения диалога с пользователем "
            "на естественном языке, сохранения, просмотра, "
            "редактирования истории диалога либо заданной его части.",
        ],
        variant_description=(
            "Предметная область — «Спорт», язык общения — английский. "
            "В рамках работы реализован веб-чат-бот «Sports Assistant», "
            "который понимает запросы пользователя (10 намерений: "
            "greet / ask_overview / ask_rules / ask_history / "
            "ask_player / ask_team / ask_event / thanks / farewell / "
            "fallback) и формирует ответы из JSON-базы знаний (7 видов "
            "спорта, 13 игроков, 5 команд, 5 событий)."
        ),
        tools_used="библиотека SpaCy (en_core_web_sm), FastAPI и Bootstrap 5",
        figure_perf="Пример зависимости времени обработки реплики от её длины",
        image_perf=perf_path,
        conclusion=(
            "Была разработана диалоговая система «Sports Assistant» с "
            "поддержкой английского естественного языка по предметной "
            "области «Спорт». Реализован полный пайплайн NLU + DM + NLG "
            "на правилах: лемматизация, классификация намерений, "
            "извлечение слотов, управление контекстом диалога и "
            "шаблонная генерация ответа из базы знаний. В работе "
            "применены результаты лабораторных работ №1, №2, №5."
        ),
        perspectives=(
            "Переход от правил к классификатору намерений на основе "
            "sentence-embeddings (например, Sentence-BERT), расширение "
            "базы знаний до сотен фактов, добавление многоязычной "
            "поддержки (русский/английский), интеграция с внешними API "
            "для получения актуальных результатов матчей и расписаний."
        ),
        output_path=BASE / "Отчет_ЛР6.docx",
    )
    print("Saved:", build_report(spec))


if __name__ == "__main__":
    main()
