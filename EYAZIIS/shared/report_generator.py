"""Builds the .docx report in the short BSUIR/ЕЯзИИС format approved by
the teacher: 1 cover page + ~5–7 content pages with six figures (UI,
help, perf chart, data structure, architecture, algorithm).

The report text is deliberately minimal — the real weight is in the
screenshots/diagrams the student pastes in. For every figure we emit a
centred placeholder caption so the student can drop the image above it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

STUDENT_NAME_SHORT = "Остров М. А."
STUDENT_GROUP = "321703"
TEACHER = "Ю. Б. Крапивин"
COURSE = "Естественно-языковой интерфейс интеллектуальных систем"
FACULTY = "Факультет информационных технологий и управления"
DEPARTMENT = "Кафедра интеллектуальных информационных технологий"
YEAR = "2026"
CITY = "Минск"


@dataclass
class ReportSpec:
    lab_number: int
    lab_title: str
    variant_number: int
    goal: list[str]
    tasks: list[str]
    task_requirements: list[str]
    variant_description: str
    tools_used: str
    figure_interface: str = "Пример интерфейса системы"
    figure_help: str = "Пример вкладки «Помощь»"
    figure_perf: str = "Пример зависимости времени обработки от количества слов"
    figure_data: str = "Структура хранения данных"
    figure_arch: str = "Структурная схема приложения"
    figure_algo: str = "Алгоритм обработки текста"
    image_interface: Path | None = None
    image_help: Path | None = None
    image_perf: Path | None = None
    image_data: Path | None = None
    image_arch: Path | None = None
    image_algo: Path | None = None
    conclusion: str = ""
    perspectives: str = ""
    output_path: Path = Path("report.docx")


def _set_normal_font(document) -> None:
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)
    pf = style.paragraph_format
    pf.line_spacing = 1.5
    pf.first_line_indent = Cm(1.25)
    pf.space_after = Pt(0)


def _p(document, text: str, *, indent: bool = True, align=None, bold: bool = False):
    p = document.add_paragraph()
    if not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    return p


def _p_bold(document, text: str):
    """Section header in bold but not a Word heading (matches the samples)."""
    p = document.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    return p


def _title_page(document, spec: ReportSpec) -> None:
    _p(document, "Министерство образования Республики Беларусь",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    document.add_paragraph()
    _p(document, "Учреждение образования",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    _p(document, "БЕЛОРУССКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    _p(document, "ИНФОРМАТИКИ И РАДИОЭЛЕКТРОНИКИ",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)

    for _ in range(2):
        document.add_paragraph()

    _p(document, FACULTY, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    _p(document, DEPARTMENT, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)

    for _ in range(4):
        document.add_paragraph()

    _p(document, "ОТЧЁТ", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    _p(document, f"по лабораторной работе №{spec.lab_number}",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    _p(document, f"«{spec.lab_title}»",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)

    document.add_paragraph()
    _p(document, f"по курсу «{COURSE}»",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)

    for _ in range(6):
        document.add_paragraph()

    # Left block: student / teacher labels; right: names.
    # python-docx doesn't do two-column flows natively; we use a 2-col
    # no-border table for a clean look.
    table = document.add_table(rows=2, cols=2)
    table.autofit = True

    def _cell(cell, text: str, align=WD_ALIGN_PARAGRAPH.LEFT):
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.first_line_indent = Cm(0)
        p.alignment = align
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)

    _cell(table.rows[0].cells[0], f"Студент гр. {STUDENT_GROUP}")
    _cell(table.rows[0].cells[1], STUDENT_NAME_SHORT, align=WD_ALIGN_PARAGRAPH.RIGHT)
    _cell(table.rows[1].cells[0], "Проверил:")
    _cell(table.rows[1].cells[1], TEACHER, align=WD_ALIGN_PARAGRAPH.RIGHT)

    for _ in range(8):
        document.add_paragraph()

    _p(document, f"{CITY} {YEAR}",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    document.add_page_break()


def _figure_block(document, caption: str, img_path: Path | None) -> None:
    """Inserts an image centred if available, then a bold centred caption.
    If no image is supplied a placeholder line replaces the image so the
    student can drop a screenshot in Word."""
    p = document.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if img_path is not None and img_path.exists():
        run = p.add_run()
        run.add_picture(str(img_path), width=Cm(15))
    else:
        run = p.add_run("[Вставьте скриншот здесь]")
        run.italic = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(120, 120, 120)

    cap = document.add_paragraph()
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(caption)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    document.add_paragraph()


def build_report(spec: ReportSpec) -> Path:
    document = Document()
    _set_normal_font(document)

    _title_page(document, spec)

    # ----- Цель работы -----
    _p_bold(document, "Цель работы:")
    for item in spec.goal:
        _p(document, item)

    # ----- Задачи -----
    _p_bold(document, "Задачи лабораторной работы:")
    for i, item in enumerate(spec.tasks, 1):
        _p(document, f"{i}. {item}", indent=False)

    # ----- Вариант -----
    document.add_paragraph()
    _p(document, f"Вариант {spec.variant_number}",
       indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)

    # ----- Задание -----
    _p_bold(document, "Задание:")
    intro = ("Требуется спроектировать и программно реализовать структуры "
             "хранения данных, алгоритмы их обработки, необходимые в рамках "
             "следующих базовых требований к разрабатываемому приложению:")
    _p(document, intro)
    for i, item in enumerate(spec.task_requirements, 1):
        _p(document, f"{i}) {item}", indent=False)
    document.add_paragraph()
    variant_line = spec.variant_description
    if spec.tools_used:
        variant_line = f"{variant_line} Для выполнения работы использовалась {spec.tools_used}."
    _p(document, variant_line)

    # ----- Интерфейс -----
    _p_bold(document, "Интерфейс:")
    _figure_block(document, f"Рис.1 {spec.figure_interface}", spec.image_interface)

    # ----- Вкладка помощь -----
    _p_bold(document, "Вкладка помощь:")
    _figure_block(document, f"Рис.2 {spec.figure_help}", spec.image_help)

    # ----- Тест производительности -----
    _p_bold(document, "Тест производительности:")
    _figure_block(document, f"Рис.3 {spec.figure_perf}", spec.image_perf)

    # ----- Структура хранения данных -----
    _p_bold(document, "Структура хранения данных:")
    _figure_block(document, f"Рис.4 {spec.figure_data}", spec.image_data)

    # ----- Структурная схема -----
    _p_bold(document, "Структурная схема приложения:")
    _figure_block(document, f"Рис.5 {spec.figure_arch}", spec.image_arch)

    # ----- Алгоритм -----
    _p_bold(document, "Описание алгоритмов:")
    _figure_block(document, f"Рис.6 {spec.figure_algo}", spec.image_algo)

    # ----- Вывод -----
    p = document.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run("Вывод: ")
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run2 = p.add_run(spec.conclusion)
    run2.font.name = "Times New Roman"
    run2.font.size = Pt(14)

    # ----- Перспективы -----
    p = document.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run("Перспективы развития: ")
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run2 = p.add_run(spec.perspectives)
    run2.font.name = "Times New Roman"
    run2.font.size = Pt(14)

    spec.output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(spec.output_path)
    return spec.output_path
