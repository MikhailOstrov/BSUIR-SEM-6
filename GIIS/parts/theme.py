"""Единая Material-палитра и помощники отрисовки для всех модулей Lab1.

Светлая тема с бирюзовым акцентом: чистый холст, мягкая сетка точками,
шиферные оси. Хелперы `draw_blueprint_grid` и `fill_canvas_pixel` убирают
дублирование кода сетки и «пикселей» по всем модулям.
"""

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPen, QPainter, QBrush

# ── Палитра (Material-like, светлая) ─────────────────────────────────────────
# Фоны
BG_WINDOW    = "#F7F9FA"   # фон окна/основной
BG_TOOLBAR   = "#FFFFFF"   # таб-стрип / тулбар
BG_STATUSBAR = "#FFFFFF"
BG_DIALOG    = "#FFFFFF"   # диалоги как карточки
BG_CANVAS    = QColor(255, 255, 255)  # холст — чистый белый

# Акценты
ACCENT          = "#00BFA6"   # бирюзовый (основная кнопка, актив. таб, пиксель)
ACCENT_HOVER    = "#26C6B0"
ACCENT_PRESSED  = "#00A392"
ACCENT_QCOLOR   = QColor(0, 191, 166)

# Нейтрали
SURFACE_2  = "#ECEFF1"   # края карточек, разделители
SURFACE_3  = "#CFD8DC"   # hover нейтральных кнопок
BORDER     = "#E0E4E8"
BORDER_STRONG = "#B0BEC5"
SHADOW     = "rgba(33, 43, 54, 0.08)"

# Текст
TEXT_PRIMARY = "#212B36"
TEXT_SUBTLE  = "#546E7A"
TEXT_ON_ACCENT = "#FFFFFF"

# Сетка и оси
GRID_FINE   = QColor(96, 125, 139, 28)    # тусклая голубовато-серая
GRID_COARSE = QColor(96, 125, 139, 60)    # каждая 10-я ярче
AXIS_COLOR  = QColor(144, 164, 174, 180)  # муарный шифер

# Отрисовка на канве
PIXEL_PRIMARY   = QColor(0, 191, 166, 235)    # бирюзовый «пиксель»
TEMP_MARKER     = QColor(255, 179, 0, 230)    # амбер (точка клика)
SEED_FILL       = QColor(67, 160, 71, 210)    # зелёная заливка
INTERSECTION    = QColor(229, 115, 115, 235)  # коралл
NORMAL_COLOR    = QColor(3, 169, 244, 210)    # синева для нормалей
TRIANGLE_STROKE = QColor(69, 90, 100, 170)
TRIANGLE_FILL   = QColor(0, 191, 166, 22)
VORONOI_EDGE    = QColor(239, 108, 0, 210)    # тёплый оранж
HULL_VERTEX     = QColor(255, 179, 0, 235)

# Геометрия
PIXEL_SIZE_DEFAULT = 10

# Шрифты
FONT_STACK = "'Segoe UI', 'Inter', 'Helvetica Neue', sans-serif"
FONT_MONO  = "'JetBrains Mono', 'Consolas', 'Courier New', monospace"


def mark_choice_buttons(*buttons):
    for button in buttons:
        button.setCheckable(True)
        button.setProperty("choiceButton", "true")
        button.style().unpolish(button)
        button.style().polish(button)


# ── QSS: главное окно + таб-стрип как тулбар ─────────────────────────────────
WINDOW_STYLE = f"""
QMainWindow, QWidget#centralRoot {{ background-color: {BG_WINDOW}; }}

QToolBar {{
    background-color: {BG_TOOLBAR};
    border: none;
    border-bottom: 1px solid {BORDER};
    spacing: 4px;
    padding: 4px 12px;
}}
QToolBar::separator {{ background: {BORDER}; width: 1px; margin: 6px 4px; }}

/* Тулбар-кнопка стилизована под материал-таб: подчёркивание при hover/active */
QToolButton {{
    color: {TEXT_SUBTLE};
    font-family: {FONT_STACK};
    font-size: 13px;
    font-weight: 500;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 10px 16px;
    background: transparent;
}}
QToolButton:hover {{
    color: {TEXT_PRIMARY};
    background-color: {SURFACE_2};
}}
QToolButton:pressed, QToolButton:checked {{
    color: {ACCENT};
    border-bottom: 2px solid {ACCENT};
    background: transparent;
}}

QWidget#labsToolbarContent {{
    background-color: {BG_TOOLBAR};
}}
QPushButton#labToolbarButton, QPushButton#toolbarClearButton {{
    color: {TEXT_SUBTLE};
    font-family: {FONT_STACK};
    font-size: 13px;
    font-weight: 500;
    border: none;
    border-bottom: 2px solid transparent;
    border-radius: 0;
    padding: 10px 10px;
    background: transparent;
    min-height: 20px;
}}
QPushButton#labToolbarButton:hover, QPushButton#toolbarClearButton:hover {{
    color: {TEXT_PRIMARY};
    background-color: {SURFACE_2};
}}
QPushButton#labToolbarButton:pressed, QPushButton#toolbarClearButton:pressed,
QPushButton#labToolbarButton:checked {{
    color: {ACCENT};
    border-bottom: 2px solid {ACCENT};
    background: transparent;
}}

QStatusBar {{
    background-color: {BG_STATUSBAR};
    color: {TEXT_SUBTLE};
    font-family: {FONT_MONO};
    font-size: 12px;
    border-top: 1px solid {BORDER};
    padding: 2px 12px;
}}
QStatusBar::item {{ border: none; }}

QMenuBar {{
    background-color: {BG_TOOLBAR};
    color: {TEXT_PRIMARY};
    padding: 2px 6px;
    border-bottom: 1px solid {BORDER};
}}
QMenuBar::item {{
    background: transparent;
    padding: 6px 10px;
    border-radius: 4px;
}}
QMenuBar::item:selected {{ background-color: {SURFACE_2}; }}
QMenu {{
    background-color: {BG_DIALOG};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER};
    padding: 6px;
}}
QMenu::item {{ padding: 8px 22px; border-radius: 4px; }}
QMenu::item:selected {{ background-color: {SURFACE_2}; color: {ACCENT}; }}
"""

# ── QSS: диалоги, кнопки, инпуты ─────────────────────────────────────────────
DIALOG_STYLE = f"""
QDialog {{
    background-color: {BG_DIALOG};
    color: {TEXT_PRIMARY};
    font-family: {FONT_STACK};
}}
QLabel {{
    color: {TEXT_PRIMARY};
    font-size: 13px;
}}

/* Основная кнопка — бирюзовая (акцент) */
QPushButton {{
    background-color: {ACCENT};
    color: {TEXT_ON_ACCENT};
    border: none;
    border-radius: 6px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    min-height: 18px;
}}
QPushButton:hover  {{ background-color: {ACCENT_HOVER}; }}
QPushButton:pressed {{ background-color: {ACCENT_PRESSED}; }}
QPushButton:disabled {{
    background-color: {SURFACE_2};
    color: {TEXT_SUBTLE};
}}

/* Checkable-кнопки (выбор алгоритма) — outline, подсвечиваются при выборе */
QPushButton[choiceButton="true"] {{
    background-color: {BG_DIALOG};
    color: {TEXT_PRIMARY};
    border: 1.5px solid {BORDER_STRONG};
    font-weight: 500;
}}
QPushButton[choiceButton="true"]:hover {{
    border: 1.5px solid {ACCENT_HOVER};
    color: {ACCENT};
    background-color: {BG_DIALOG};
}}
QPushButton[choiceButton="true"]:checked {{
    background-color: {ACCENT};
    color: {TEXT_ON_ACCENT};
    border: 1.5px solid {ACCENT};
}}
QPushButton[choiceButton="true"]:checked:hover {{
    background-color: {ACCENT_HOVER};
    color: {TEXT_ON_ACCENT};
    border: 1.5px solid {ACCENT_HOVER};
}}

QCheckBox {{
    color: {TEXT_PRIMARY};
    spacing: 8px;
    font-size: 13px;
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 1.5px solid {BORDER_STRONG};
    border-radius: 4px;
    background: {BG_DIALOG};
}}
QCheckBox::indicator:hover {{ border: 1.5px solid {ACCENT}; }}
QCheckBox::indicator:checked {{
    background: {ACCENT};
    border: 1.5px solid {ACCENT};
    image: none;
}}

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background-color: {BG_DIALOG};
    color: {TEXT_PRIMARY};
    border: 1.5px solid {BORDER};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    selection-background-color: {ACCENT};
    selection-color: {TEXT_ON_ACCENT};
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
    border: 1.5px solid {ACCENT};
}}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{
    background-color: {BG_DIALOG};
    color: {TEXT_PRIMARY};
    selection-background-color: {ACCENT};
    selection-color: {TEXT_ON_ACCENT};
    border: 1px solid {BORDER};
    padding: 4px;
}}

QGroupBox {{
    color: {TEXT_SUBTLE};
    border: 1px solid {BORDER};
    border-radius: 8px;
    margin-top: 14px;
    padding: 14px 12px 10px 12px;
    font-weight: 600;
    font-size: 12px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    color: {TEXT_SUBTLE};
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}

QMessageBox {{ background-color: {BG_DIALOG}; color: {TEXT_PRIMARY}; }}
QMessageBox QLabel {{ color: {TEXT_PRIMARY}; }}
QInputDialog {{ background-color: {BG_DIALOG}; color: {TEXT_PRIMARY}; }}
QInputDialog QLabel {{ color: {TEXT_PRIMARY}; }}
"""

# ── QSS: плашка со статусом режима/алгоритма поверх холста ───────────────────
OVERLAY_LABEL_STYLE = f"""
color: {TEXT_PRIMARY};
background-color: rgba(255, 255, 255, 235);
border: 1px solid {BORDER};
border-radius: 10px;
padding: 10px 14px;
font-family: {FONT_MONO};
font-size: 11px;
"""


# ── Помощники отрисовки ──────────────────────────────────────────────────────
def apply_canvas(view):
    """Настраивает QGraphicsView: белый холст + сглаживание."""
    view.setBackgroundBrush(QBrush(BG_CANVAS))
    view.setRenderHint(QPainter.Antialiasing, True)
    view.setRenderHint(QPainter.SmoothPixmapTransform, True)
    view.setRenderHint(QPainter.TextAntialiasing, True)


def draw_blueprint_grid(scene, pixel_size, coarse_step=10):
    """Рисует мягкую сетку + центральные оси.

    Крупные линии каждые `coarse_step`, мелкие — остальные. Центральные оси —
    муарный шифер, тонкий. Вызывающий сам решает, чистить ли сцену.
    """
    rect = scene.sceneRect()
    width, height = int(rect.width()), int(rect.height())

    fine_pen = QPen(GRID_FINE, 0.4)
    coarse_pen = QPen(GRID_COARSE, 0.6)

    for i, x in enumerate(range(0, width + 1, pixel_size)):
        scene.addLine(x, 0, x, height, coarse_pen if i % coarse_step == 0 else fine_pen)

    for i, y in enumerate(range(0, height + 1, pixel_size)):
        scene.addLine(0, y, width, y, coarse_pen if i % coarse_step == 0 else fine_pen)

    mid_x = (width // (2 * pixel_size)) * pixel_size
    mid_y = (height // (2 * pixel_size)) * pixel_size
    axis_pen = QPen(AXIS_COLOR, 1.0)
    scene.addLine(mid_x, 0, mid_x, height, axis_pen)
    scene.addLine(0, mid_y, width, mid_y, axis_pen)


def fill_canvas_pixel(scene, grid_x, grid_y, pixel_size, color=None):
    """Закрашивает «пиксель» на сетке; по умолчанию — бирюзовый акцент."""
    color = color or PIXEL_PRIMARY
    scene.addRect(
        grid_x * pixel_size,
        grid_y * pixel_size,
        pixel_size,
        pixel_size,
        QPen(Qt.NoPen),
        color,
    )
