# =============================================================================
# Vito Organizer - Suite de Editor de Dibujo y Pintura (Estilo MS Paint / KolourPaint)
# Diseño coherente con WordDocumentProcessorWidget, CodeEditorWidget, MindMap y Flowchart
# =============================================================================

import os
import math
import random
from PyQt6.QtCore import (
    Qt, pyqtSignal, QPoint, QPointF, QRect, QRectF, QSize, QByteArray
)
from PyQt6.QtGui import (
    QFont, QColor, QIcon, QPixmap, QPainter, QPen, QBrush, QPainterPath,
    QKeySequence, QShortcut, QImage, QPolygon, QTransform
)
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit,
    QComboBox, QSplitter, QMessageBox, QFileDialog, QFrame, QDialog,
    QInputDialog, QColorDialog, QSpinBox, QSlider, QScrollArea, QCheckBox,
    QButtonGroup, QApplication, QGridLayout, QFormLayout
)
from plugins.plugin_base import load_image_qimage


def make_paint_svg_icon(svg_xml: str, size: int = 18) -> QIcon:
    """Renderiza una cadena XML SVG nítida en un QIcon vectorial sin usar emojis."""
    try:
        renderer = QSvgRenderer(QByteArray(svg_xml.encode("utf-8")))
        pix = QPixmap(size, size)
        pix.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        renderer.render(painter)
        painter.end()
        return QIcon(pix)
    except Exception:
        return QIcon()


# Catálogo de iconos SVG vectoriales para el Editor de Dibujo (MS Paint / KolourPaint)
PAINT_SVG_ICONS = {
    "undo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg>""",
    "redo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3l3 2.7"/></svg>""",
    "select_rect": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2" stroke-linecap="round" stroke-dasharray="3 3"><rect x="3" y="4" width="18" height="16" rx="1"/></svg>""",
    "crop": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2v14a2 2 0 0 0 2 2h14"/><path d="M18 22V8a2 2 0 0 0-2-2H2"/></svg>""",
    "pen": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg>""",
    "brush": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9.06 11.9 8.07-8.06a2.85 2.85 0 1 1 4.03 4.03l-8.06 8.08"/><path d="M7.07 14.94c-1.66 0-3 1.35-3 3.02 0 1.33-2.5 1.52-2 2.02 1.08 1.1 2.49 2.02 4 2.02 2.2 0 4-1.8 4-4.04a3.01 3.01 0 0 0-3-3.02z"/></svg>""",
    "spray": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3h.01"/><path d="M7 5h.01"/><path d="M11 7h.01"/><path d="M3 7h.01"/><path d="M7 9h.01"/><path d="M3 11h.01"/><rect width="4" height="4" x="15" y="5"/><path d="m19 9 2 2v10c0 .6-.4 1-1 1h-6c-.6 0-1-.4-1-1V11l2-2"/></svg>""",
    "eraser": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#E11D48" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/></svg>""",
    "fill": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m19 11-8-8-8.6 8.6a2 2 0 0 0 0 2.8l5.2 5.2c.8.8 2 .8 2.8 0L19 11Z"/><path d="m5 2 5 5"/><path d="M2 13h15"/><path d="M22 20a2 2 0 1 1-4 0c0-1.6 1.7-2.4 2-4 .3 1.6 2 2.4 2 4Z"/></svg>""",
    "picker": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#7C3AED" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m2 22 1-1h3l9-9"/><path d="M3 21v-3l9-9"/><path d="m15 6 3.4-3.4a2.1 2.1 0 1 1 3 3L18 9l.4.4a2.1 2.1 0 1 1-3 3l-3.8-3.8a2.1 2.1 0 1 1 3-3l.4.4Z"/></svg>""",
    "text": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 7 4 4 20 4 20 7"/><line x1="9" y1="20" x2="15" y2="20"/><line x1="12" y1="4" x2="12" y2="20"/></svg>""",
    "line": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2.2" stroke-linecap="round"><line x1="4" y1="20" x2="20" y2="4"/></svg>""",
    "curve": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2.2" stroke-linecap="round"><path d="M3 18C3 8 21 16 21 6"/></svg>""",
    "rect": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14"/></svg>""",
    "round_rect": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="4"/></svg>""",
    "ellipse": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2"><ellipse cx="12" cy="12" rx="9" ry="7"/></svg>""",
    "triangle": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"><polygon points="12 4 21 19 3 19"/></svg>""",
    "diamond": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"><polygon points="12 3 21 12 12 21 3 12"/></svg>""",
    "arrow_shape": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"><polygon points="3 9 13 9 13 5 21 12 13 19 13 15 3 15"/></svg>""",
    "flip_h": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 7 5 5-5 5V7"/><path d="m21 7-5 5 5 5V7"/><line x1="12" y1="4" x2="12" y2="20" stroke-dasharray="2 2"/></svg>""",
    "flip_v": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m7 3 5 5 5-5H7"/><path d="m7 21 5-5 5 5H7"/><line x1="4" y1="12" x2="20" y2="12" stroke-dasharray="2 2"/></svg>""",
    "rot_right": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>""",
    "invert": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 0 0 18z" fill="#1E293B"/></svg>""",
    "grayscale": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2"><rect x="3" y="4" width="6" height="16" fill="#1E293B"/><rect x="9" y="4" width="6" height="16" fill="#94A3B8"/><rect x="15" y="4" width="6" height="16" fill="#F8FAFC"/></svg>""",
    "resize_canvas": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>""",
    "grid": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/><path d="M9 3v18"/><path d="M15 3v18"/></svg>""",
    "clear": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>""",
    "import_img": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>""",
    "export_img": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>""",
    "swap_colors": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>""",
}


# Paleta clásica de 24 colores estilo MS Paint / KolourPaint
KOLOURPAINT_PALETTE = [
    "#000000", "#475569", "#7F1D1D", "#DC2626", "#EA580C", "#D97706",
    "#EAB308", "#16A34A", "#0D9488", "#0284C7", "#2563EB", "#7C3AED",
    "#FFFFFF", "#CBD5E1", "#FCA5A5", "#F87171", "#FDBA74", "#FDE047",
    "#FEF08A", "#86EFAC", "#5EEAD4", "#7DD3FC", "#93C5FD", "#D8B4FE",
]


# =============================================================================
# 1. LIENZO DE PINTURA AVANZADO (PaintCanvas)
# =============================================================================

class PaintCanvas(QWidget):
    """
    Lienzo gráfico interactivo estilo MS Paint / KolourPaint:
    - Color 1 (Primario / Clic Izquierdo) y Color 2 (Secundario / Clic Derecho)
    - Herramientas: Selección Rectangular (mover, copiar, cortar, recortar), Lápiz, Pincel,
      Aerógrafo (Spray), Borrador (reemplaza con Color 2), Relleno (Cubo), Cuentagotas (Picker),
      Texto (con fuente y tamaño configurables), Línea, Curva / Arco, Rectángulo,
      Rectángulo Redondeado, Elipse, Triángulo, Rombo y Flecha Bloques.
    - Modos de Forma: Solo Contorno, Contorno + Relleno, Solo Relleno.
    - Transformaciones: Voltear Horizontal/Vertical, Rotar 90°/180°, Invertir Colores, Escala de Grises.
    - Zoom interactivo (50% a 800%) y cuadrícula de píxeles.
    """
    cursor_moved = pyqtSignal(int, int)
    color_picked = pyqtSignal(QColor, bool)  # (color, is_primary)
    selection_changed = pyqtSignal(QRect)
    zoom_requested = pyqtSignal(int)
    canvas_resized = pyqtSignal(int, int)

    def __init__(self, width=1024, height=680, parent=None):
        super().__init__(parent)
        self.base_width = width
        self.base_height = height
        self.zoom_factor = 1.0
        self.show_pixel_grid = False

        self.image = QImage(self.base_width, self.base_height, QImage.Format.Format_ARGB32_Premultiplied)
        self.image.fill(QColor("#FFFFFF"))

        self.tool = "pen"
        self.pen_color = QColor("#000000")   # Color 1 (Clic Izquierdo)
        self.fill_color = QColor("#FFFFFF")  # Color 2 (Clic Derecho / Fondo)
        self.shape_fill_mode = "outline"     # 'outline', 'both', 'solid'
        self.pen_width = 3
        self.font_family = "Segoe UI"
        self.font_size = 16

        self.drawing = False
        self.active_mouse_button = Qt.MouseButton.LeftButton
        self.last_point = QPoint()
        self.start_point = QPoint()
        self.temp_image = None

        # Selección flotante estilo KolourPaint / MS Paint
        self.selection_rect = QRect()
        self.floating_selection_img = None
        self.dragging_selection = False
        self.selection_drag_offset = QPoint()

        self.undo_stack = []
        self.redo_stack = []
        self.setMouseTracking(True)
        self._update_widget_size()
        self._save_undo_state()

    @property
    def use_fill(self) -> bool:
        return self.shape_fill_mode in ("both", "solid")

    @use_fill.setter
    def use_fill(self, val: bool):
        self.shape_fill_mode = "both" if val else "outline"

    def _update_widget_size(self):
        w = max(1, int(self.base_width * self.zoom_factor))
        h = max(1, int(self.base_height * self.zoom_factor))
        self.setFixedSize(w, h)
        self.update()

    def set_zoom_percent(self, percent: int):
        self.zoom_factor = max(0.25, min(8.0, percent / 100.0))
        self._update_widget_size()

    def _to_image_pos(self, widget_pos: QPoint) -> QPoint:
        ix = int(widget_pos.x() / self.zoom_factor)
        iy = int(widget_pos.y() / self.zoom_factor)
        return QPoint(max(0, min(self.base_width - 1, ix)), max(0, min(self.base_height - 1, iy)))

    def commit_floating_selection(self):
        """Funde la selección flotante actual sobre el lienzo base."""
        if self.floating_selection_img is not None and not self.selection_rect.isEmpty():
            p = QPainter(self.image)
            p.drawImage(self.selection_rect.topLeft(), self.floating_selection_img)
            p.end()
            self.floating_selection_img = None
            self.selection_rect = QRect()
            self.selection_changed.emit(QRect())
            self._save_undo_state()
            self.update()

    def _save_undo_state(self):
        if len(self.undo_stack) >= 30:
            self.undo_stack.pop(0)
        self.undo_stack.append(self.image.copy())
        self.redo_stack.clear()

    def undo(self):
        self.commit_floating_selection()
        if len(self.undo_stack) > 1:
            self.redo_stack.append(self.undo_stack.pop())
            self.image = self.undo_stack[-1].copy()
            if self.image.width() != self.base_width or self.image.height() != self.base_height:
                self.base_width = self.image.width()
                self.base_height = self.image.height()
                self._update_widget_size()
                self.canvas_resized.emit(self.base_width, self.base_height)
            self.update()

    def redo(self):
        self.commit_floating_selection()
        if self.redo_stack:
            state = self.redo_stack.pop()
            self.undo_stack.append(state.copy())
            self.image = state.copy()
            if self.image.width() != self.base_width or self.image.height() != self.base_height:
                self.base_width = self.image.width()
                self.base_height = self.image.height()
                self._update_widget_size()
                self.canvas_resized.emit(self.base_width, self.base_height)
            self.update()

    def clear_canvas(self):
        self.commit_floating_selection()
        self._save_undo_state()
        self.image.fill(self.fill_color if self.fill_color.isValid() else QColor("#FFFFFF"))
        self.update()

    def resize_canvas(self, new_w: int, new_h: int, scale_content: bool = False):
        self.commit_floating_selection()
        new_w = max(64, min(4096, int(new_w)))
        new_h = max(64, min(4096, int(new_h)))
        if new_w == self.base_width and new_h == self.base_height:
            return
        self._save_undo_state()
        if scale_content:
            self.image = self.image.scaled(new_w, new_h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        else:
            new_img = QImage(new_w, new_h, QImage.Format.Format_ARGB32_Premultiplied)
            new_img.fill(QColor("#FFFFFF"))
            p = QPainter(new_img)
            p.drawImage(0, 0, self.image)
            p.end()
            self.image = new_img
        self.base_width = new_w
        self.base_height = new_h
        self._update_widget_size()
        self._save_undo_state()
        self.canvas_resized.emit(self.base_width, self.base_height)

    def load_image(self, file_path: str):
        if os.path.exists(file_path):
            img = load_image_qimage(file_path)
            if not img.isNull():
                self.commit_floating_selection()
                self._save_undo_state()
                self.base_width = max(320, img.width())
                self.base_height = max(240, img.height())
                self.image = QImage(self.base_width, self.base_height, QImage.Format.Format_ARGB32_Premultiplied)
                self.image.fill(QColor("#FFFFFF"))
                p = QPainter(self.image)
                p.drawImage(0, 0, img)
                p.end()
                self._update_widget_size()
                self._save_undo_state()
                self.canvas_resized.emit(self.base_width, self.base_height)

    # =========================================================================
    # TRANSFORMACIONES Y FILTROS ESTILO KOLOURPAINT
    # =========================================================================

    def flip_horizontal(self):
        if self.floating_selection_img is not None:
            self.floating_selection_img = self.floating_selection_img.mirrored(True, False)
            self.update()
            return
        self.image = self.image.mirrored(True, False)
        self._save_undo_state()
        self.update()

    def flip_vertical(self):
        if self.floating_selection_img is not None:
            self.floating_selection_img = self.floating_selection_img.mirrored(False, True)
            self.update()
            return
        self.image = self.image.mirrored(False, True)
        self._save_undo_state()
        self.update()

    def rotate_90_cw(self):
        self.commit_floating_selection()
        tr = QTransform().rotate(90)
        self.image = self.image.transformed(tr, Qt.TransformationMode.SmoothTransformation)
        self.base_width = self.image.width()
        self.base_height = self.image.height()
        self._update_widget_size()
        self._save_undo_state()
        self.canvas_resized.emit(self.base_width, self.base_height)

    def invert_colors(self):
        if self.floating_selection_img is not None:
            self.floating_selection_img.invertPixels(QImage.InvertMode.InvertRgb)
            self.update()
            return
        self.image.invertPixels(QImage.InvertMode.InvertRgb)
        self._save_undo_state()
        self.update()

    def convert_grayscale(self):
        self.commit_floating_selection()
        gray = self.image.convertToFormat(QImage.Format.Format_Grayscale8)
        self.image = gray.convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
        self._save_undo_state()
        self.update()

    def crop_to_selection(self):
        if self.selection_rect.isEmpty() or self.selection_rect.width() < 8 or self.selection_rect.height() < 8:
            QMessageBox.information(self, "Recortar Lienzo", "Usa primero la herramienta Selección Rectangular para marcar el área que deseas recortar.")
            return
        if self.floating_selection_img is not None:
            cropped = self.floating_selection_img.copy()
        else:
            cropped = self.image.copy(self.selection_rect)
        self.floating_selection_img = None
        self.selection_rect = QRect()
        self.selection_changed.emit(QRect())
        self.image = cropped
        self.base_width = cropped.width()
        self.base_height = cropped.height()
        self._update_widget_size()
        self._save_undo_state()
        self.canvas_resized.emit(self.base_width, self.base_height)

    def copy_selection_to_clipboard(self):
        if self.floating_selection_img is not None:
            QApplication.clipboard().setImage(self.floating_selection_img)
        elif not self.selection_rect.isEmpty():
            QApplication.clipboard().setImage(self.image.copy(self.selection_rect))
        else:
            QApplication.clipboard().setImage(self.image)

    def paste_from_clipboard(self):
        clip_img = QApplication.clipboard().image()
        if clip_img.isNull():
            return
        self.commit_floating_selection()
        self.tool = "select"
        self.floating_selection_img = clip_img.convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
        self.selection_rect = QRect(16, 16, clip_img.width(), clip_img.height())
        self.selection_changed.emit(self.selection_rect)
        self.update()

    def delete_selection(self):
        if self.floating_selection_img is not None:
            self.floating_selection_img = None
            self.selection_rect = QRect()
            self.selection_changed.emit(QRect())
            self._save_undo_state()
            self.update()
        elif not self.selection_rect.isEmpty():
            p = QPainter(self.image)
            p.fillRect(self.selection_rect, self.fill_color)
            p.end()
            self.selection_rect = QRect()
            self.selection_changed.emit(QRect())
            self._save_undo_state()
            self.update()

    # =========================================================================
    # EVENTOS DE PINTADO Y RATÓN
    # =========================================================================

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = 25 if event.angleDelta().y() > 0 else -25
            self.zoom_requested.emit(delta)
            event.accept()
            return
        super().wheelEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, self.zoom_factor < 2.0)

        target_rect = QRect(0, 0, self.width(), self.height())
        if self.drawing and self.temp_image is not None:
            painter.drawImage(target_rect, self.temp_image)
        else:
            painter.drawImage(target_rect, self.image)

        # Dibujar selección flotante si existe
        if not self.selection_rect.isEmpty():
            scaled_sel = QRect(
                int(self.selection_rect.x() * self.zoom_factor),
                int(self.selection_rect.y() * self.zoom_factor),
                int(self.selection_rect.width() * self.zoom_factor),
                int(self.selection_rect.height() * self.zoom_factor),
            )
            if self.floating_selection_img is not None:
                painter.drawImage(scaled_sel, self.floating_selection_img)

            # Borde de hormigas marchantes (azul/blanco segmentado)
            painter.setPen(QPen(QColor("#FFFFFF"), 1, Qt.PenStyle.SolidLine))
            painter.drawRect(scaled_sel)
            painter.setPen(QPen(QColor("#0284C7"), 1.5, Qt.PenStyle.DashLine))
            painter.drawRect(scaled_sel)

        # Cuadrícula de píxeles opcional
        if self.show_pixel_grid:
            step = max(16, int(16 * self.zoom_factor))
            painter.setPen(QPen(QColor(100, 116, 139, 75), 1, Qt.PenStyle.DotLine))
            for x in range(0, self.width(), step):
                painter.drawLine(x, 0, x, self.height())
            for y in range(0, self.height(), step):
                painter.drawLine(0, y, self.width(), y)

        painter.end()

    def mousePressEvent(self, event):
        if event.button() not in (Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton):
            return

        img_pos = self._to_image_pos(event.pos())
        self.active_mouse_button = event.button()
        is_primary = self.active_mouse_button == Qt.MouseButton.LeftButton
        active_stroke_col = self.pen_color if is_primary else self.fill_color
        active_bg_col = self.fill_color if is_primary else self.pen_color

        # Herramienta Cuentagotas (Eyedropper)
        if self.tool == "picker":
            picked = self.image.pixelColor(img_pos)
            if is_primary:
                self.pen_color = picked
            else:
                self.fill_color = picked
            self.color_picked.emit(picked, is_primary)
            return

        # Herramienta Selección Rectangular
        if self.tool == "select":
            if not self.selection_rect.isEmpty() and self.selection_rect.contains(img_pos):
                # Si aún no hemos despegado la imagen del fondo, cortarla ahora
                if self.floating_selection_img is None:
                    self.floating_selection_img = self.image.copy(self.selection_rect)
                    p = QPainter(self.image)
                    p.fillRect(self.selection_rect, self.fill_color)
                    p.end()
                self.dragging_selection = True
                self.selection_drag_offset = img_pos - self.selection_rect.topLeft()
                return
            else:
                self.commit_floating_selection()
                self.drawing = True
                self.start_point = img_pos
                self.selection_rect = QRect(img_pos, QSize(1, 1))
                self.update()
                return

        # Si cambiamos a otra herramienta con una selección activa, fundirla primero
        if self.floating_selection_img is not None:
            self.commit_floating_selection()

        self.drawing = True
        self.last_point = img_pos
        self.start_point = img_pos

        if self.tool == "fill":
            self._flood_fill(img_pos, active_stroke_col)
            self.drawing = False
        elif self.tool == "text":
            text, ok = QInputDialog.getText(self, "Insertar Texto en Lienzo", "Texto a estampar:")
            if ok and text.strip():
                p = QPainter(self.image)
                p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
                p.setPen(QPen(active_stroke_col))
                p.setFont(QFont(self.font_family, max(8, self.font_size), QFont.Weight.Bold))
                p.drawText(img_pos, text.strip())
                p.end()
                self._save_undo_state()
                self.update()
            self.drawing = False
        elif self.tool == "spray":
            self._spray_at(img_pos, active_stroke_col)

    def mouseMoveEvent(self, event):
        img_pos = self._to_image_pos(event.pos())
        self.cursor_moved.emit(img_pos.x(), img_pos.y())

        if self.tool == "select" and self.dragging_selection:
            new_tl = img_pos - self.selection_drag_offset
            self.selection_rect.moveTopLeft(new_tl)
            self.selection_changed.emit(self.selection_rect)
            self.update()
            return

        if not self.drawing:
            return

        if self.tool == "select":
            self.selection_rect = QRect(self.start_point, img_pos).normalized()
            self.selection_changed.emit(self.selection_rect)
            self.update()
            return

        is_primary = self.active_mouse_button == Qt.MouseButton.LeftButton
        stroke_col = self.pen_color if is_primary else self.fill_color
        fill_col = self.fill_color if is_primary else self.pen_color

        if self.tool in ("pen", "brush", "eraser"):
            p = QPainter(self.image)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, self.tool != "pen")
            color = self.fill_color if self.tool == "eraser" else stroke_col
            w = self.pen_width * 3 if self.tool == "brush" else (self.pen_width * 5 if self.tool == "eraser" else self.pen_width)
            cap = Qt.PenCapStyle.SquareCap if self.tool == "eraser" else Qt.PenCapStyle.RoundCap
            p.setPen(QPen(color, w, Qt.PenStyle.SolidLine, cap, Qt.PenJoinStyle.RoundJoin))
            p.drawLine(self.last_point, img_pos)
            p.end()
            self.last_point = img_pos
            self.update()
        elif self.tool == "spray":
            self._spray_at(img_pos, stroke_col)
        elif self.tool in ("line", "curve", "rect", "round_rect", "ellipse", "triangle", "diamond", "arrow_shape"):
            self.temp_image = self.image.copy()
            p = QPainter(self.temp_image)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self._draw_geometric_shape(p, self.start_point, img_pos, stroke_col, fill_col)
            p.end()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.dragging_selection:
            self.dragging_selection = False
            self.update()
            return

        if self.drawing:
            self.drawing = False
            if self.tool == "select":
                if self.selection_rect.width() < 4 or self.selection_rect.height() < 4:
                    self.selection_rect = QRect()
                    self.selection_changed.emit(QRect())
                self.update()
                return

            if self.tool in ("line", "curve", "rect", "round_rect", "ellipse", "triangle", "diamond", "arrow_shape") and self.temp_image is not None:
                self.image = self.temp_image.copy()
                self.temp_image = None
            self._save_undo_state()
            self.update()

    def _spray_at(self, center: QPoint, color: QColor):
        radius = max(6, self.pen_width * 4)
        dots = max(12, self.pen_width * 6)
        p = QPainter(self.image)
        p.setPen(QPen(color, 1))
        for _ in range(dots):
            ang = random.uniform(0, 2 * math.pi)
            r = random.uniform(0, radius)
            dx = int(center.x() + math.cos(ang) * r)
            dy = int(center.y() + math.sin(ang) * r)
            if 0 <= dx < self.base_width and 0 <= dy < self.base_height:
                p.drawPoint(dx, dy)
        p.end()
        self.update()

    def _draw_geometric_shape(self, painter: QPainter, p1: QPoint, p2: QPoint, stroke_col: QColor, fill_col: QColor):
        if self.shape_fill_mode == "solid":
            painter.setPen(QPen(fill_col, 1))
            painter.setBrush(QBrush(fill_col))
        elif self.shape_fill_mode == "both":
            painter.setPen(QPen(stroke_col, self.pen_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.setBrush(QBrush(fill_col))
        else:
            painter.setPen(QPen(stroke_col, self.pen_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.setBrush(Qt.BrushStyle.NoBrush)

        r = QRect(p1, p2).normalized()

        if self.tool == "line":
            painter.setPen(QPen(stroke_col, self.pen_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(p1, p2)
        elif self.tool == "curve":
            painter.setPen(QPen(stroke_col, self.pen_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            path = QPainterPath(QPointF(p1))
            ctrl1 = QPointF(p1.x(), p2.y())
            ctrl2 = QPointF(p2.x(), p1.y())
            path.cubicTo(ctrl1, ctrl2, QPointF(p2))
            painter.drawPath(path)
        elif self.tool == "rect":
            painter.drawRect(r)
        elif self.tool == "round_rect":
            painter.drawRoundedRect(r, 12, 12)
        elif self.tool == "ellipse":
            painter.drawEllipse(r)
        elif self.tool == "triangle":
            poly = QPolygon([
                QPoint(r.center().x(), r.top()),
                QPoint(r.right(), r.bottom()),
                QPoint(r.left(), r.bottom()),
            ])
            painter.drawPolygon(poly)
        elif self.tool == "diamond":
            poly = QPolygon([
                QPoint(r.center().x(), r.top()),
                QPoint(r.right(), r.center().y()),
                QPoint(r.center().x(), r.bottom()),
                QPoint(r.left(), r.center().y()),
            ])
            painter.drawPolygon(poly)
        elif self.tool == "arrow_shape":
            cy = r.center().y()
            head_x = r.left() + int(r.width() * 0.6)
            shaft_top = r.top() + int(r.height() * 0.28)
            shaft_bot = r.bottom() - int(r.height() * 0.28)
            poly = QPolygon([
                QPoint(r.left(), shaft_top),
                QPoint(head_x, shaft_top),
                QPoint(head_x, r.top()),
                QPoint(r.right(), cy),
                QPoint(head_x, r.bottom()),
                QPoint(head_x, shaft_bot),
                QPoint(r.left(), shaft_bot),
            ])
            painter.drawPolygon(poly)

    def _flood_fill(self, pos: QPoint, fill_color: QColor):
        w, h = self.image.width(), self.image.height()
        if not (0 <= pos.x() < w and 0 <= pos.y() < h):
            return
        target_rgb = self.image.pixel(pos.x(), pos.y())
        fill_rgb = fill_color.rgba()
        if target_rgb == fill_rgb:
            return

        # Algoritmo Scanline Flood-Fill de alta velocidad
        stack = [(pos.x(), pos.y())]
        visited = set()
        while stack:
            x, y = stack.pop()
            if (x, y) in visited or y < 0 or y >= h:
                continue
            lx = x
            while lx > 0 and self.image.pixel(lx - 1, y) == target_rgb:
                lx -= 1
            rx = x
            while rx < w - 1 and self.image.pixel(rx + 1, y) == target_rgb:
                rx += 1

            span_above = False
            span_below = False
            for cx in range(lx, rx + 1):
                self.image.setPixel(cx, y, fill_rgb)
                visited.add((cx, y))
                if y > 0:
                    if self.image.pixel(cx, y - 1) == target_rgb:
                        if not span_above:
                            stack.append((cx, y - 1))
                            span_above = True
                    else:
                        span_above = False
                if y < h - 1:
                    if self.image.pixel(cx, y + 1) == target_rgb:
                        if not span_below:
                            stack.append((cx, y + 1))
                            span_below = True
                    else:
                        span_below = False

        self._save_undo_state()
        self.update()


# =============================================================================
# 2. SUITE COMPLETA DE PINTURA Y DIBUJO (PaintEditorWidget)
# =============================================================================

class PaintEditorWidget(QWidget):
    """
    Editor de Dibujo y Pintura estilo MS Paint / KolourPaint con estética 100% coherente
    con WordDocumentProcessorWidget, CodeEditorWidget, MindMap y Flowchart:
    - Cabecera oscura (#181825) con botones Volver, Exportar Imagen y Guardar Dibujo
    - Cinta de herramientas (Ribbon) de 2 filas con botones cuadrados (28x26 px) e iconos SVG
    - Herramientas de Selección Rectangular, Recorte, Lápiz, Pincel, Aerógrafo, Borrador,
      Relleno, Cuentagotas, Texto y 8 Formas Geométricas con 3 modos de relleno
    - Color 1 (Primario / Clic Izquierdo) y Color 2 (Secundario / Clic Derecho) + Paleta de 24 colores
    - Transformaciones KolourPaint: Voltear H/V, Rotar 90°, Invertir Colores, Escala de Grises y Redimensionar Lienzo
    - Mesa de trabajo gris neutra (#525659) y barra de estado con coordenadas X,Y, dimensiones y Zoom (25%-800%)
    """
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    TOOL_NAMES = {
        "select": "Selección Rectangular",
        "pen": "Lápiz Fino",
        "brush": "Pincel Suave",
        "spray": "Aerógrafo (Spray)",
        "eraser": "Goma de Borrar",
        "fill": "Cubo de Relleno",
        "picker": "Cuentagotas (Color)",
        "text": "Estampar Texto",
        "line": "Línea Recta",
        "curve": "Curva Bézier",
        "rect": "Rectángulo",
        "round_rect": "Rectángulo Redondeado",
        "ellipse": "Elipse / Círculo",
        "triangle": "Triángulo",
        "diamond": "Rombo",
        "arrow_shape": "Flecha de Bloque",
    }

    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str, sub_root: str = "laboratorio", parent=None):
        super().__init__(parent)
        self.item_calc = item_calc
        self.project_item = project_item
        self.agenda_path = agenda_path
        self.sub_root = sub_root

        self.calc_id = item_calc.get("id", "unknown")
        item_name = project_item.get("name", "Sin_Nombre").strip()
        safe_name = "".join([c for c in item_name if c.isalnum() or c in (" ", "_", "-", ".")]).strip() or "Sin_Nombre"

        self.storage_dir = os.path.join(self.agenda_path, self.sub_root, "desarrollo", safe_name, self.calc_id)
        self.tool_buttons = {}
        self._zoom_percent = 100

        self._setup_ui()
        self._setup_shortcuts()
        self._load_content()

    def _make_vsep(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("background-color: #CBD5E1; max-width: 1px; margin: 2px 3px;")
        return sep

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")

        # ─────────────────────────────────────────────────────────────────────
        # 1. BARRA SUPERIOR OSCURA (Idéntica al resto de editores de la suite)
        # ─────────────────────────────────────────────────────────────────────
        header_frame = QFrame()
        header_frame.setStyleSheet("QFrame { background-color: #181825; border-bottom: 1px solid #313244; }")
        top_bar = QHBoxLayout(header_frame)
        top_bar.setContentsMargins(12, 6, 12, 6)
        top_bar.setSpacing(10)

        self.btn_back = QPushButton(" Volver")
        icon_back = os.path.join(icons_dir, "left.svg")
        if os.path.exists(icon_back):
            self.btn_back.setIcon(QIcon(icon_back))
            self.btn_back.setIconSize(QSize(14, 14))
        self.btn_back.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; "
            "background-color: #45475A; color: #FFFFFF; border: none; } "
            "QPushButton:hover { background-color: #585B70; }"
        )
        self.btn_back.clicked.connect(self.close_requested.emit)
        top_bar.addWidget(self.btn_back)

        title_lbl = QLabel(
            f"Desarrollo y Proyectos: <b>{self.item_calc.get('name', 'Sin nombre')}</b> "
            f"<span style='font-size:12px; color:#F38BA8;'>(Editor de Dibujo / KolourPaint)</span>"
        )
        title_lbl.setStyleSheet("font-size: 14px; color: #CDD6F4; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(title_lbl, 1)

        self.btn_export = QPushButton(" Exportar PNG / JPG")
        self.btn_export.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["export_img"].replace("#1E293B", "#FFFFFF"), 14))
        self.btn_export.setIconSize(QSize(14, 14))
        self.btn_export.setToolTip("Exportar dibujo a un archivo externo PNG, JPG o BMP")
        self.btn_export.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; "
            "background-color: #0284C7; color: #FFFFFF; border: none; } "
            "QPushButton:hover { background-color: #0369A1; }"
        )
        self.btn_export.clicked.connect(self._export_image_dialog)
        top_bar.addWidget(self.btn_export)

        self.btn_save = QPushButton(" Guardar Dibujo")
        icon_save = os.path.join(icons_dir, "save.svg")
        if os.path.exists(icon_save):
            self.btn_save.setIcon(QIcon(icon_save))
            self.btn_save.setIconSize(QSize(14, 14))
        self.btn_save.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 14px; border-radius: 4px; "
            "background-color: #2E7D32; color: #FFFFFF; border: none; } "
            "QPushButton:hover { background-color: #1B5E20; }"
        )
        self.btn_save.clicked.connect(self._save_content)
        top_bar.addWidget(self.btn_save)

        layout.addWidget(header_frame)

        # ─────────────────────────────────────────────────────────────────────
        # 2. CINTA DE HERRAMIENTAS (RIBBON) DE 2 FILAS CON ICONOS SVG
        # ─────────────────────────────────────────────────────────────────────
        self.ribbon_frame = QFrame()
        self.ribbon_frame.setObjectName("paintRibbon")
        self.ribbon_frame.setStyleSheet("""
            QFrame#paintRibbon {
                background-color: #F1F5F9;
                border-bottom: 1px solid #CBD5E1;
            }
            QFrame#paintRibbon QLabel {
                color: #334155;
                font-size: 11px;
                background: transparent;
            }
            QFrame#paintRibbon QPushButton {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px;
                font-size: 11px;
                font-weight: bold;
            }
            QFrame#paintRibbon QPushButton:hover {
                background-color: #E2E8F0;
                border-color: #94A3B8;
            }
            QFrame#paintRibbon QPushButton:checked {
                background-color: #BFDBFE;
                color: #1D4ED8;
                border-color: #3B82F6;
            }
            QFrame#paintRibbon QComboBox, QFrame#paintRibbon QSpinBox {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 11px;
                font-weight: 600;
                min-height: 22px;
            }
            QFrame#paintRibbon QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #0F172A;
                selection-background-color: #DBEAFE;
                selection-color: #1D4ED8;
                border: 1px solid #94A3B8;
                outline: 0px;
            }
        """)
        ribbon_layout = QVBoxLayout(self.ribbon_frame)
        ribbon_layout.setContentsMargins(8, 5, 8, 5)
        ribbon_layout.setSpacing(4)

        # --- FILA 1: Deshacer/Rehacer | Selección y Recorte | Herramientas de Trazado | Formas Geométricas | Modo Relleno | Grosor ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)

        self.btn_undo = QPushButton()
        self.btn_undo.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["undo"], 16))
        self.btn_undo.setIconSize(QSize(16, 16))
        self.btn_undo.setFixedSize(28, 26)
        self.btn_undo.setToolTip("Deshacer trazo o acción (Ctrl+Z)")
        self.btn_undo.clicked.connect(lambda: self.canvas.undo())
        row1.addWidget(self.btn_undo)

        self.btn_redo = QPushButton()
        self.btn_redo.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["redo"], 16))
        self.btn_redo.setIconSize(QSize(16, 16))
        self.btn_redo.setFixedSize(28, 26)
        self.btn_redo.setToolTip("Rehacer trazo o acción (Ctrl+Y)")
        self.btn_redo.clicked.connect(lambda: self.canvas.redo())
        row1.addWidget(self.btn_redo)

        row1.addWidget(self._make_vsep())

        # Grupo de botones de herramientas de dibujo (exclusivos entre sí)
        self.tool_group = QButtonGroup(self)
        self.tool_group.setExclusive(True)

        draw_tools = [
            ("select", "select_rect", "Selección Rectangular (Mover, Copiar, Recortar)"),
            ("pen", "pen", "Lápiz de precisión (1 px o grosor elegido)"),
            ("brush", "brush", "Pincel suave de trazo continuo"),
            ("spray", "spray", "Aerógrafo / Spray de pintura"),
            ("eraser", "eraser", "Goma de borrar (borra con el Color 2 de fondo)"),
            ("fill", "fill", "Cubo de pintura (Relleno de área contigua)"),
            ("picker", "picker", "Cuentagotas (Clic Izq = Color 1, Clic Der = Color 2)"),
            ("text", "text", "Estampar texto en el lienzo"),
        ]
        for t_id, ico_key, tip in draw_tools:
            b = QPushButton()
            b.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS[ico_key], 16))
            b.setIconSize(QSize(16, 16))
            b.setFixedSize(28, 26)
            b.setCheckable(True)
            b.setToolTip(tip)
            b.clicked.connect(lambda _, tid=t_id: self._set_tool(tid))
            self.tool_group.addButton(b)
            self.tool_buttons[t_id] = b
            row1.addWidget(b)

        self.btn_crop = QPushButton()
        self.btn_crop.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["crop"], 16))
        self.btn_crop.setIconSize(QSize(16, 16))
        self.btn_crop.setFixedSize(28, 26)
        self.btn_crop.setToolTip("Recortar el lienzo al área seleccionada actualmente")
        self.btn_crop.clicked.connect(lambda: self.canvas.crop_to_selection())
        row1.addWidget(self.btn_crop)

        row1.addWidget(self._make_vsep())

        # Herramientas de Formas Geométricas (MS Paint / KolourPaint)
        shape_tools = [
            ("line", "line", "Línea recta"),
            ("curve", "curve", "Curva suave"),
            ("rect", "rect", "Rectángulo"),
            ("round_rect", "round_rect", "Rectángulo redondeado"),
            ("ellipse", "ellipse", "Elipse / Círculo"),
            ("triangle", "triangle", "Triángulo"),
            ("diamond", "diamond", "Rombo"),
            ("arrow_shape", "arrow_shape", "Flecha de bloque"),
        ]
        for t_id, ico_key, tip in shape_tools:
            b = QPushButton()
            b.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS[ico_key], 16))
            b.setIconSize(QSize(16, 16))
            b.setFixedSize(28, 26)
            b.setCheckable(True)
            b.setToolTip(tip)
            b.clicked.connect(lambda _, tid=t_id: self._set_tool(tid))
            self.tool_group.addButton(b)
            self.tool_buttons[t_id] = b
            row1.addWidget(b)

        self.tool_buttons["pen"].setChecked(True)

        row1.addWidget(self._make_vsep())

        row1.addWidget(QLabel("<b>Relleno:</b>"))
        self.cb_fill_mode = QComboBox()
        self.cb_fill_mode.addItems(["Solo Contorno", "Contorno + Relleno", "Relleno Sólido"])
        self.cb_fill_mode.setFixedWidth(134)
        self.cb_fill_mode.setToolTip("Modo de relleno para figuras geométricas (usa Color 1 y Color 2)")
        self.cb_fill_mode.currentIndexChanged.connect(self._on_fill_mode_changed)
        row1.addWidget(self.cb_fill_mode)

        row1.addWidget(QLabel("<b>Grosor:</b>"))
        self.spin_width = QSpinBox()
        self.spin_width.setRange(1, 50)
        self.spin_width.setValue(3)
        self.spin_width.setSuffix(" px")
        self.spin_width.setFixedWidth(68)
        self.spin_width.setToolTip("Grosor del trazo, pincel o contorno")
        self.spin_width.valueChanged.connect(self._on_width_changed)
        row1.addWidget(self.spin_width)

        row1.addStretch()
        ribbon_layout.addLayout(row1)

        # --- FILA 2: Color 1 / Color 2 + Paleta Rápida de 24 Colores | Transformaciones KolourPaint | Lienzo e Imagen ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)

        # Indicadores Color 1 (Trazo) y Color 2 (Fondo/Relleno) estilo MS Paint
        self.btn_pen_color = QPushButton("C1")
        self.btn_pen_color.setFixedSize(30, 26)
        self.btn_pen_color.setToolTip("Color 1 Primario / Clic Izquierdo (clic para abrir selector)")
        self.btn_pen_color.clicked.connect(self._pick_pen_color)
        row2.addWidget(self.btn_pen_color)

        self.btn_swap_colors = QPushButton()
        self.btn_swap_colors.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["swap_colors"], 14))
        self.btn_swap_colors.setIconSize(QSize(14, 14))
        self.btn_swap_colors.setFixedSize(24, 26)
        self.btn_swap_colors.setToolTip("Intercambiar Color 1 y Color 2")
        self.btn_swap_colors.clicked.connect(self._swap_primary_secondary_colors)
        row2.addWidget(self.btn_swap_colors)

        self.btn_fill_color = QPushButton("C2")
        self.btn_fill_color.setFixedSize(30, 26)
        self.btn_fill_color.setToolTip("Color 2 Secundario / Relleno / Clic Derecho (clic para abrir selector)")
        self.btn_fill_color.clicked.connect(self._pick_fill_color)
        row2.addWidget(self.btn_fill_color)

        # Paleta compacta de 16 colores principales en la cinta (clic izq = C1, clic der = C2)
        for hex_col in KOLOURPAINT_PALETTE[:14]:
            sw = QPushButton()
            sw.setFixedSize(18, 20)
            sw.setToolTip(f"Color {hex_col} (Clic Izq: Color 1 | Shift+Clic: Color 2)")
            sw.setStyleSheet(
                f"QPushButton {{ background-color: {hex_col}; border: 1px solid #64748B; border-radius: 3px; }} "
                f"QPushButton:hover {{ border: 2px solid #0F172A; }}"
            )
            sw.clicked.connect(lambda _, col=hex_col: self._on_palette_swatch_clicked(col))
            row2.addWidget(sw)

        row2.addWidget(self._make_vsep())

        # Transformaciones de imagen estilo KolourPaint
        self.btn_flip_h = QPushButton()
        self.btn_flip_h.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["flip_h"], 16))
        self.btn_flip_h.setIconSize(QSize(16, 16))
        self.btn_flip_h.setFixedSize(28, 26)
        self.btn_flip_h.setToolTip("Voltear horizontalmente (Espejo Horizontal)")
        self.btn_flip_h.clicked.connect(lambda: self.canvas.flip_horizontal())
        row2.addWidget(self.btn_flip_h)

        self.btn_flip_v = QPushButton()
        self.btn_flip_v.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["flip_v"], 16))
        self.btn_flip_v.setIconSize(QSize(16, 16))
        self.btn_flip_v.setFixedSize(28, 26)
        self.btn_flip_v.setToolTip("Voltear verticalmente (Espejo Vertical)")
        self.btn_flip_v.clicked.connect(lambda: self.canvas.flip_vertical())
        row2.addWidget(self.btn_flip_v)

        self.btn_rot_90 = QPushButton()
        self.btn_rot_90.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["rot_right"], 16))
        self.btn_rot_90.setIconSize(QSize(16, 16))
        self.btn_rot_90.setFixedSize(28, 26)
        self.btn_rot_90.setToolTip("Rotar lienzo 90° en sentido horario")
        self.btn_rot_90.clicked.connect(lambda: self.canvas.rotate_90_cw())
        row2.addWidget(self.btn_rot_90)

        self.btn_invert = QPushButton()
        self.btn_invert.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["invert"], 16))
        self.btn_invert.setIconSize(QSize(16, 16))
        self.btn_invert.setFixedSize(28, 26)
        self.btn_invert.setToolTip("Invertir colores (Negativo)")
        self.btn_invert.clicked.connect(lambda: self.canvas.invert_colors())
        row2.addWidget(self.btn_invert)

        self.btn_gray = QPushButton()
        self.btn_gray.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["grayscale"], 16))
        self.btn_gray.setIconSize(QSize(16, 16))
        self.btn_gray.setFixedSize(28, 26)
        self.btn_gray.setToolTip("Convertir a Escala de Grises")
        self.btn_gray.clicked.connect(lambda: self.canvas.convert_grayscale())
        row2.addWidget(self.btn_gray)

        row2.addWidget(self._make_vsep())

        # Gestión de Lienzo e Imagen Externa
        self.btn_resize_canvas = QPushButton()
        self.btn_resize_canvas.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["resize_canvas"], 16))
        self.btn_resize_canvas.setIconSize(QSize(16, 16))
        self.btn_resize_canvas.setFixedSize(28, 26)
        self.btn_resize_canvas.setToolTip("Cambiar dimensiones del lienzo (Ancho × Alto en píxeles)")
        self.btn_resize_canvas.clicked.connect(self._resize_canvas_dialog)
        row2.addWidget(self.btn_resize_canvas)

        self.btn_grid = QPushButton()
        self.btn_grid.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["grid"], 16))
        self.btn_grid.setIconSize(QSize(16, 16))
        self.btn_grid.setFixedSize(28, 26)
        self.btn_grid.setCheckable(True)
        self.btn_grid.setToolTip("Mostrar / ocultar cuadrícula guía sobre el lienzo")
        self.btn_grid.clicked.connect(self._toggle_pixel_grid)
        row2.addWidget(self.btn_grid)

        self.btn_import = QPushButton()
        self.btn_import.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["import_img"], 16))
        self.btn_import.setIconSize(QSize(16, 16))
        self.btn_import.setFixedSize(28, 26)
        self.btn_import.setToolTip("Importar imagen o fotografía externa al lienzo")
        self.btn_import.clicked.connect(self._import_image)
        row2.addWidget(self.btn_import)

        self.btn_clear = QPushButton()
        self.btn_clear.setIcon(make_paint_svg_icon(PAINT_SVG_ICONS["clear"], 16))
        self.btn_clear.setIconSize(QSize(16, 16))
        self.btn_clear.setFixedSize(28, 26)
        self.btn_clear.setToolTip("Limpiar todo el lienzo")
        self.btn_clear.clicked.connect(lambda: self.canvas.clear_canvas())
        row2.addWidget(self.btn_clear)

        row2.addStretch()
        ribbon_layout.addLayout(row2)
        layout.addWidget(self.ribbon_frame)

        # ─────────────────────────────────────────────────────────────────────
        # 3. ÁREA DE ESCRITORIO GRIS (#525659) Y LIENZO DE PAPEL CON SOMBRA
        # ─────────────────────────────────────────────────────────────────────
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #525659;
                border: none;
            }
            QScrollBar:vertical, QScrollBar:horizontal {
                background: #3B3E41;
                width: 12px;
                height: 12px;
            }
            QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
                background: #90A4AE;
                min-height: 30px;
                min-width: 30px;
                border-radius: 5px;
                margin: 2px;
            }
        """)

        self.desk_container = QWidget()
        self.desk_container.setStyleSheet("background-color: #525659;")
        desk_layout = QVBoxLayout(self.desk_container)
        desk_layout.setContentsMargins(28, 24, 28, 28)
        desk_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.canvas_frame = QFrame()
        self.canvas_frame.setStyleSheet("QFrame { background-color: #FFFFFF; border: 2px solid #1E293B; }")
        cf_layout = QVBoxLayout(self.canvas_frame)
        cf_layout.setContentsMargins(0, 0, 0, 0)

        self.canvas = PaintCanvas(1024, 680, self)
        self.canvas.cursor_moved.connect(self._on_cursor_moved)
        self.canvas.color_picked.connect(self._on_color_picked_from_canvas)
        self.canvas.selection_changed.connect(self._on_selection_changed)
        self.canvas.zoom_requested.connect(self._change_zoom_delta)
        self.canvas.canvas_resized.connect(self._on_canvas_resized)
        cf_layout.addWidget(self.canvas)

        desk_layout.addWidget(self.canvas_frame, 0, Qt.AlignmentFlag.AlignCenter)
        self.scroll_area.setWidget(self.desk_container)
        layout.addWidget(self.scroll_area, 1)

        # ─────────────────────────────────────────────────────────────────────
        # 4. BARRA DE ESTADO INFERIOR (Coordenadas, Dimensiones, Herramienta, Zoom)
        # ─────────────────────────────────────────────────────────────────────
        self.status_frame = QFrame()
        self.status_frame.setFixedHeight(28)
        self.status_frame.setStyleSheet("""
            QFrame {
                background-color: #1E293B;
                border-top: 1px solid #334155;
            }
            QLabel {
                color: #E2E8F0;
                font-size: 11px;
                padding: 0 6px;
            }
            QPushButton {
                background-color: #334155;
                color: #F8FAFC;
                border: 1px solid #475569;
                border-radius: 3px;
                padding: 1px 6px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #475569;
            }
        """)
        st_layout = QHBoxLayout(self.status_frame)
        st_layout.setContentsMargins(10, 2, 10, 2)
        st_layout.setSpacing(8)

        self.lbl_tool_status = QLabel("Herramienta: Lápiz Fino")
        self.lbl_tool_status.setStyleSheet("color: #38BDF8; font-weight: bold;")
        st_layout.addWidget(self.lbl_tool_status)

        st_layout.addWidget(QLabel("|"))

        self.lbl_coords = QLabel("X: 0, Y: 0 px")
        st_layout.addWidget(self.lbl_coords)

        st_layout.addWidget(QLabel("|"))

        self.lbl_canvas_size = QLabel("Lienzo: 1024 × 680 px")
        st_layout.addWidget(self.lbl_canvas_size)

        self.lbl_sel_size = QLabel("")
        self.lbl_sel_size.setStyleSheet("color: #FACC15; font-weight: bold;")
        st_layout.addWidget(self.lbl_sel_size)

        st_layout.addStretch()

        btn_zoom_out = QPushButton("−")
        btn_zoom_out.setFixedWidth(22)
        btn_zoom_out.setToolTip("Alejar lienzo")
        btn_zoom_out.clicked.connect(lambda: self._change_zoom_delta(-25))
        st_layout.addWidget(btn_zoom_out)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(25, 400)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(95)
        self.zoom_slider.setToolTip("Zoom del lienzo (Ctrl + Rueda del ratón)")
        self.zoom_slider.valueChanged.connect(self._on_zoom_slider_changed)
        st_layout.addWidget(self.zoom_slider)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedWidth(22)
        btn_zoom_in.setToolTip("Acercar lienzo")
        btn_zoom_in.clicked.connect(lambda: self._change_zoom_delta(25))
        st_layout.addWidget(btn_zoom_in)

        self.lbl_zoom_val = QLabel("100%")
        self.lbl_zoom_val.setFixedWidth(44)
        self.lbl_zoom_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        st_layout.addWidget(self.lbl_zoom_val)

        btn_zoom_reset = QPushButton("100%")
        btn_zoom_reset.setToolTip("Restablecer zoom a 100%")
        btn_zoom_reset.clicked.connect(lambda: self.zoom_slider.setValue(100))
        st_layout.addWidget(btn_zoom_reset)

        layout.addWidget(self.status_frame)

        self._update_color_buttons_ui()

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self._save_content)
        QShortcut(QKeySequence("Ctrl+Z"), self, activated=lambda: self.canvas.undo())
        QShortcut(QKeySequence("Ctrl+Y"), self, activated=lambda: self.canvas.redo())
        QShortcut(QKeySequence("Ctrl+C"), self, activated=lambda: self.canvas.copy_selection_to_clipboard())
        QShortcut(QKeySequence("Ctrl+V"), self, activated=lambda: self.canvas.paste_from_clipboard())
        QShortcut(QKeySequence("Delete"), self, activated=lambda: self.canvas.delete_selection())
        QShortcut(QKeySequence("Escape"), self, activated=lambda: self.canvas.commit_floating_selection())

    # =========================================================================
    # MANEJADORES DE HERRAMIENTAS, COLORES Y ZOOM
    # =========================================================================

    def _set_tool(self, tool_name: str):
        if self.canvas.tool == "select" and tool_name != "select":
            self.canvas.commit_floating_selection()
        self.canvas.tool = tool_name
        if tool_name in self.tool_buttons:
            self.tool_buttons[tool_name].setChecked(True)
        self.lbl_tool_status.setText(f"Herramienta: {self.TOOL_NAMES.get(tool_name, tool_name)}")

    def _update_color_buttons_ui(self):
        c1 = self.canvas.pen_color
        c2 = self.canvas.fill_color
        fg1 = "#FFFFFF" if c1.lightness() < 128 else "#000000"
        fg2 = "#FFFFFF" if c2.lightness() < 128 else "#000000"
        self.btn_pen_color.setStyleSheet(
            f"QPushButton {{ background-color: {c1.name()}; color: {fg1}; border: 2px solid #0F172A; border-radius: 4px; font-weight: bold; }}"
        )
        self.btn_fill_color.setStyleSheet(
            f"QPushButton {{ background-color: {c2.name()}; color: {fg2}; border: 2px solid #475569; border-radius: 4px; font-weight: bold; }}"
        )

    def _pick_pen_color(self):
        c = QColorDialog.getColor(self.canvas.pen_color, self, "Seleccionar Color 1 (Trazo Principal)")
        if c.isValid():
            self.canvas.pen_color = c
            self._update_color_buttons_ui()

    def _pick_fill_color(self):
        c = QColorDialog.getColor(self.canvas.fill_color, self, "Seleccionar Color 2 (Fondo / Relleno)")
        if c.isValid():
            self.canvas.fill_color = c
            self._update_color_buttons_ui()

    def _swap_primary_secondary_colors(self):
        self.canvas.pen_color, self.canvas.fill_color = self.canvas.fill_color, self.canvas.pen_color
        self._update_color_buttons_ui()

    def _on_palette_swatch_clicked(self, hex_col: str):
        mods = QApplication.keyboardModifiers()
        if mods & Qt.KeyboardModifier.ShiftModifier:
            self.canvas.fill_color = QColor(hex_col)
        else:
            self.canvas.pen_color = QColor(hex_col)
        self._update_color_buttons_ui()

    def _on_color_picked_from_canvas(self, color: QColor, is_primary: bool):
        self._update_color_buttons_ui()

    def _on_fill_mode_changed(self, idx: int):
        modes = ["outline", "both", "solid"]
        self.canvas.shape_fill_mode = modes[idx] if 0 <= idx < len(modes) else "outline"

    def _toggle_use_fill(self, checked: bool):
        self.canvas.use_fill = checked
        self.cb_fill_mode.setCurrentIndex(1 if checked else 0)

    def _on_width_changed(self, val: int):
        self.canvas.pen_width = val

    def _toggle_pixel_grid(self):
        self.canvas.show_pixel_grid = self.btn_grid.isChecked()
        self.canvas.update()

    def _resize_canvas_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Dimensiones del Lienzo")
        dlg.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel, QCheckBox { color: #CDD6F4; font-weight: bold; font-size: 11px; }
            QSpinBox { background-color: #181825; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 4px 8px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 6px 14px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; }
        """)
        fl = QFormLayout(dlg)
        sp_w = QSpinBox()
        sp_w.setRange(64, 4096)
        sp_w.setValue(self.canvas.base_width)
        sp_h = QSpinBox()
        sp_h.setRange(64, 4096)
        sp_h.setValue(self.canvas.base_height)
        chk_scale = QCheckBox("Escalar el dibujo actual al nuevo tamaño")

        fl.addRow("Ancho (px):", sp_w)
        fl.addRow("Alto (px):", sp_h)
        fl.addRow("", chk_scale)

        btns = QHBoxLayout()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(dlg.reject)
        btn_ok = QPushButton("Aplicar")
        btn_ok.setStyleSheet("background-color: #2E7D32; color: #FFFFFF; border: none;")
        btn_ok.clicked.connect(dlg.accept)
        btns.addStretch()
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_ok)
        fl.addRow(btns)

        if dlg.exec():
            self.canvas.resize_canvas(sp_w.value(), sp_h.value(), chk_scale.isChecked())

    def _on_cursor_moved(self, x: int, y: int):
        self.lbl_coords.setText(f"X: {x}, Y: {y} px")

    def _on_selection_changed(self, rect: QRect):
        if rect.isEmpty():
            self.lbl_sel_size.setText("")
        else:
            self.lbl_sel_size.setText(f"|  Selección: {rect.width()} × {rect.height()} px")

    def _on_canvas_resized(self, w: int, h: int):
        self.lbl_canvas_size.setText(f"Lienzo: {w} × {h} px")

    def _change_zoom_delta(self, delta: int):
        new_val = max(25, min(400, self.zoom_slider.value() + delta))
        self.zoom_slider.setValue(new_val)

    def _on_zoom_slider_changed(self, val: int):
        self._zoom_percent = val
        self.lbl_zoom_val.setText(f"{val}%")
        self.canvas.set_zoom_percent(val)

    # =========================================================================
    # IMPORTACIÓN, EXPORTACIÓN Y GUARDADO
    # =========================================================================

    def _import_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Importar Imagen al Lienzo", "",
            "Imágenes (*.png *.jpg *.jpeg *.bmp *.webp *.avif *.svg)"
        )
        if path:
            self.canvas.load_image(path)

    def _export_image_dialog(self):
        self.canvas.commit_floating_selection()
        self._ensure_storage_dir()
        safe_name = "".join([c for c in self.item_calc.get("name", "dibujo") if c.isalnum() or c in (" ", "_", "-")]).strip().replace(" ", "_") or "dibujo"
        default_path = os.path.join(self.storage_dir, f"{safe_name}.png")
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Exportar Dibujo", default_path,
            "Imagen PNG (*.png);;Imagen JPEG (*.jpg *.jpeg);;Mapa de Bits BMP (*.bmp)"
        )
        if filepath:
            try:
                fmt = "JPG" if filepath.lower().endswith((".jpg", ".jpeg")) else ("BMP" if filepath.lower().endswith(".bmp") else "PNG")
                self.canvas.image.save(filepath, fmt)
                QMessageBox.information(self, "Imagen Exportada", f"Dibujo exportado exitosamente en:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar", f"No se pudo exportar la imagen:\n{e}")

    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir, exist_ok=True)

    def _load_content(self):
        if not os.path.exists(self.storage_dir):
            return
        file_path = os.path.join(self.storage_dir, "drawing.png")
        if os.path.exists(file_path):
            self.canvas.load_image(file_path)

    def _save_content(self):
        self.canvas.commit_floating_selection()
        self._ensure_storage_dir()
        try:
            file_path = os.path.join(self.storage_dir, "drawing.png")
            self.canvas.image.save(file_path, "PNG")
            QMessageBox.information(self, "Éxito", "Dibujo guardado correctamente.")
            self.saved.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el dibujo:\n{str(e)}")
