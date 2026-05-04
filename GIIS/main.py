import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QAction, QDialog, QLabel, QToolBar,
    QWidget, QSizePolicy, QPushButton, QHBoxLayout,
)

OBJECTS_DIR = Path(__file__).resolve().parent / "objects"

from GIIS.parts import theme
from GIIS.parts.line_algorithm import LineDrawingArea, LineAlgorithmDialog
from GIIS.parts.circle_algorithm import CircleDrawingArea, CircleAlgorithmDialog
from GIIS.parts.curve_algorithms import CurveDrawingArea, CurveAlgorithmDialog
from GIIS.parts.object_algorithms import ViewerWithMenu, Object3DViewerDialog
from GIIS.parts.polygon_algorithms import ViewerWithPolygonMenu
from GIIS.parts.polygon_fill_algorithms import ViewerWithPolygonFillMenu
from GIIS.parts.triangulation_voronoi import TriangulationVoronoiDialog, DelaunayViewer, VoronoiViewer


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Graphics Lab")
        self.setGeometry(100, 100, 1300, 950)
        self.setStyleSheet(theme.WINDOW_STYLE)

        self._init_status_bar()

        self.drawing_area = LineDrawingArea()
        self.drawing_area.draw_grid()
        self.setCentralWidget(self.drawing_area)

        self.create_menu()
        self.create_toolbar()

    def _init_status_bar(self):
        bar = self.statusBar()
        self.status_mode = QLabel("Ready")
        self.status_algo = QLabel("—")
        sep1 = QLabel("·"); sep1.setStyleSheet(f"color: {theme.BORDER_STRONG}; padding: 0 6px;")
        sep2 = QLabel("·"); sep2.setStyleSheet(f"color: {theme.BORDER_STRONG}; padding: 0 6px;")
        for w in (self.status_mode, sep1, self.status_algo, sep2):
            bar.addPermanentWidget(w)
        self.status_hint = QLabel("")
        self.status_hint.setStyleSheet(f"color: {theme.TEXT_SUBTLE};")
        bar.addPermanentWidget(self.status_hint)

    def clear_canvas(self):
        area = self.drawing_area
        if area is None:
            return
        for method_name in ("reset", "clear_points"):
            method = getattr(area, method_name, None)
            if callable(method):
                method()
                return
        if hasattr(area, "scene") and hasattr(area, "draw_grid"):
            area.scene.clear()
            area.draw_grid()

    def create_menu(self):
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("Menu")

        clear_action = QAction("Clear canvas", self)
        clear_action.setShortcut("Ctrl+L")
        clear_action.triggered.connect(self.clear_canvas)
        file_menu.addAction(clear_action)
        file_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

    def create_toolbar(self):
        toolbar = QToolBar("Labs")
        toolbar.setMovable(False)
        toolbar.setFloatable(False)
        self.addToolBar(toolbar)

        labs = [
            ("Lines",         self.show_algorithm_dialog),
            ("Circles",       self.show_circle_algorithm_dialog),
            ("Curves",        self.show_curve_algorithm_dialog),
            ("3D",            self.show_3d_object_dialog),
            ("Polygons",      self.show_polygon_dialog),
            ("Polygon Fill",  self.show_polygon_fill_dialog),
            ("Triangulation", self.show_triangulation_voronoi_dialog),
        ]

        toolbar_content = QWidget()
        toolbar_content.setObjectName("labsToolbarContent")
        toolbar_content.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        toolbar_layout = QHBoxLayout(toolbar_content)
        toolbar_layout.setContentsMargins(0, 0, 0, 0)
        toolbar_layout.setSpacing(6)

        self.lab_buttons = {}
        self.active_lab_button = None
        for label, handler in labs:
            button = QPushButton(label)
            button.setObjectName("labToolbarButton")
            button.setCheckable(True)
            button.setMinimumWidth(0)
            button.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
            button.clicked.connect(lambda _checked=False, b=button, h=handler: self._activate_lab_button(b, h))
            self.lab_buttons[label] = button
            toolbar_layout.addWidget(button, 1)

        clear_tb_button = QPushButton("Clear")
        clear_tb_button.setObjectName("toolbarClearButton")
        clear_tb_button.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Preferred)
        clear_tb_button.clicked.connect(self.clear_canvas)
        toolbar_layout.addWidget(clear_tb_button)

        toolbar.addWidget(toolbar_content)

    def _activate_lab_button(self, button, handler):
        previous = self.active_lab_button
        accepted = handler()
        if accepted:
            if previous and previous is not button:
                previous.setChecked(False)
            button.setChecked(True)
            self.active_lab_button = button
            return

        button.setChecked(False)
        if previous:
            previous.setChecked(True)

    def show_algorithm_dialog(self):
        dialog = LineAlgorithmDialog()
        if dialog.exec_() == QDialog.Accepted:
            algorithm, debug_mode, clear_canvas, coordinates = dialog.get_selection()
            if algorithm:
                self.drawing_area = LineDrawingArea()
                self.setCentralWidget(self.drawing_area)
                self.drawing_area.draw_grid()
                self.drawing_area.set_algorithm(algorithm, debug_mode, clear_canvas, coordinates)
                self._update_status("Lines", algorithm, debug_mode, clear_canvas)
                return True
        return False

    def show_circle_algorithm_dialog(self):
        dialog = CircleAlgorithmDialog()
        if dialog.exec_() == QDialog.Accepted:
            curve, debug_mode, clear_canvas = dialog.get_selection()
            if curve:
                self.drawing_area = CircleDrawingArea()
                self.drawing_area.draw_grid()
                self.setCentralWidget(self.drawing_area)
                self.drawing_area.set_algorithm(curve, debug_mode, clear_canvas)
                self._update_status("Second-order curves", curve, debug_mode, clear_canvas)
                return True
        return False

    def show_curve_algorithm_dialog(self):
        dialog = CurveAlgorithmDialog()
        if dialog.exec_() == QDialog.Accepted:
            curve, debug_mode, clear_canvas = dialog.get_selection()
            if curve:
                self.drawing_area = CurveDrawingArea()
                self.drawing_area.draw_grid()
                self.setCentralWidget(self.drawing_area)
                self.drawing_area.set_algorithm(curve, debug_mode, clear_canvas)
                self._update_status("Parametric curves", curve, debug_mode, clear_canvas)
                return True
        return False

    def show_3d_object_dialog(self):
        dialog = Object3DViewerDialog()
        if dialog.exec_() == QDialog.Accepted:
            object_file = dialog.get_selection()
            if object_file:
                self.drawing_area = ViewerWithMenu()
                self.drawing_area.viewer.load_object(str(OBJECTS_DIR / object_file))
                self.drawing_area.viewer.show()
                self.setCentralWidget(self.drawing_area)
                self._update_status("3D object", object_file.replace(".txt", ""), False, False)
                return True
        return False

    def show_polygon_dialog(self):
        self.drawing_area = ViewerWithPolygonMenu(5)
        self.setCentralWidget(self.drawing_area)
        self._update_status("Polygons", "—", False, False)
        return True

    def show_polygon_fill_dialog(self):
        self.drawing_area = ViewerWithPolygonFillMenu(5)
        self.setCentralWidget(self.drawing_area)
        self._update_status("Polygon fill", "—", False, False)
        return True

    def show_triangulation_voronoi_dialog(self):
        dialog = TriangulationVoronoiDialog()
        if dialog.exec_() == QDialog.Accepted:
            choice = dialog.get_selection()
            if choice == "triangulation":
                self.drawing_area = DelaunayViewer()
                label = "Delaunay"
            elif choice == "voronoi":
                self.drawing_area = VoronoiViewer()
                label = "Voronoi"
            else:
                return False
            self.setCentralWidget(self.drawing_area)
            self._update_status("Triangulation", label, False, False)
            return True
        return False

    def _update_status(self, mode, algorithm, debug_mode, clear_after):
        self.status_mode.setText(f"{mode}")
        self.status_algo.setText(f"algo: {algorithm}")
        bits = []
        if debug_mode:
            bits.append("debug")
        if clear_after:
            bits.append("auto-clear")
        self.status_hint.setText("   ".join(bits) if bits else "")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
