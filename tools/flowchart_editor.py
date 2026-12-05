# =============================================================================
# Vito Organizer - Suite de Editor de Diagramas de Flujo (Estilo Draw.io / diagrams.net)
# Diseño coherente con WordDocumentProcessorWidget, CodeEditorWidget y MindMapEditorWidget
# =============================================================================

import os
import re
import json
import math
import xml.etree.ElementTree as ET
from PyQt6.QtCore import (
    Qt, pyqtSignal, QPointF, QRectF, QLineF, QRect, QSize, QPoint, QByteArray, QMarginsF
)
from PyQt6.QtGui import (
    QFont, QColor, QIcon, QPixmap, QPainter, QPen, QBrush, QPainterPath,
    QKeySequence, QShortcut, QImage, QPolygonF, QPageSize, QPageLayout
)
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit,
    QComboBox, QSplitter, QMessageBox, QFileDialog, QFrame, QDialog,
    QInputDialog, QColorDialog, QSlider, QGraphicsView, QGraphicsScene,
    QGraphicsItem, QGraphicsTextItem, QGraphicsPathItem, QListWidget,
    QListWidgetItem, QMenu, QFormLayout, QTextEdit, QScrollArea, QGridLayout, QToolButton
)
from PyQt6.QtPrintSupport import QPrinter


def make_flowchart_svg_icon(svg_xml: str, size: int = 18) -> QIcon:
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


# Catálogo de iconos SVG vectoriales para el Editor de Diagramas de Flujo Draw.io
FLOWCHART_SVG_ICONS = {
    "undo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg>""",
    "redo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3l3 2.7"/></svg>""",
    "shape_start": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2.2"><rect x="2" y="6" width="20" height="12" rx="6"/></svg>""",
    "shape_process": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#2563EB" stroke-width="2.2"><rect x="3" y="5" width="18" height="14" rx="2"/></svg>""",
    "shape_decision": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#D97706" stroke-width="2.2" stroke-linejoin="round"><polygon points="12 2 22 12 12 22 2 12"/></svg>""",
    "shape_input": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#7C3AED" stroke-width="2.2" stroke-linejoin="round"><polygon points="6 5 21 5 18 19 3 19"/></svg>""",
    "shape_subroutine": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="1"/><line x1="6" y1="5" x2="6" y2="19"/><line x1="18" y1="5" x2="18" y2="19"/></svg>""",
    "shape_database": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0D9488" stroke-width="2"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12c0 1.66 3.58 3 8 3s8-1.34 8-3"/></svg>""",
    "shape_document": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#E11D48" stroke-width="2"><path d="M4 4h16v14c-4 3-8-3-16 0V4z"/></svg>""",
    "shape_delay": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#4F46E5" stroke-width="2"><path d="M4 5h9a7 7 0 0 1 0 14H4V5z"/></svg>""",
    "shape_manual": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#9333EA" stroke-width="2"><polygon points="3 9 21 4 21 19 3 19"/></svg>""",
    "shape_connector": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#EA580C" stroke-width="2.2"><circle cx="12" cy="12" r="7"/></svg>""",
    "shape_note": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#64748B" stroke-width="2"><path d="M14 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V10l-7-7z"/><polyline points="14 3 14 10 21 10"/></svg>""",
    "connect_mode": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="5" cy="6" r="3"/><circle cx="19" cy="18" r="3"/><path d="M8 6h4v12h4"/><polyline points="14 15 17 18 14 21"/></svg>""",
    "edit_text": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg>""",
    "duplicate": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>""",
    "delete": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>""",
    "palette": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="13.5" cy="6.5" r="1.5" fill="#EF4444"/><circle cx="17.5" cy="10.5" r="1.5" fill="#F59E0B"/><circle cx="8.5" cy="7.5" r="1.5" fill="#10B981"/><circle cx="6.5" cy="12.5" r="1.5" fill="#3B82F6"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></svg>""",
    "border_color": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><rect x="3" y="3" width="18" height="18" rx="3" stroke="#2563EB" stroke-width="3"/></svg>""",
    "align_h": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><line x1="12" y1="2" x2="12" y2="22"/><rect x="4" y="6" width="16" height="4" rx="1"/><rect x="7" y="14" width="10" height="4" rx="1"/></svg>""",
    "align_v": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><line x1="2" y1="12" x2="22" y2="12"/><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="7" width="4" height="10" rx="1"/></svg>""",
    "auto_layout_v": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#7C3AED" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="2" width="8" height="4" rx="1"/><polygon points="12 9 17 12 12 15 7 12"/><rect x="8" y="18" width="8" height="4" rx="1"/><line x1="12" y1="6" x2="12" y2="9"/><line x1="12" y1="15" x2="12" y2="18"/></svg>""",
    "auto_layout_h": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="8" width="5" height="8" rx="1"/><polygon points="10 12 13 7 16 12 13 17"/><rect x="18" y="8" width="4" height="8" rx="1"/><line x1="7" y1="12" x2="10" y2="12"/><line x1="16" y1="12" x2="18" y2="12"/></svg>""",
    "snap_grid": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 15-4-4 6.75-6.77a7.79 7.79 0 0 1 11 11L13 22l-4-4 6.39-6.36a2.14 2.14 0 0 0-3-3L6 15"/><path d="m5 8 4 4"/><path d="m12 15 4 4"/></svg>""",
    "grid": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/><path d="M9 3v18"/><path d="M15 3v18"/></svg>""",
    "center_view": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/></svg>""",
    "palette_panel": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/><rect x="12" y="7" width="6" height="4" rx="1"/><polygon points="15 14 18 17 15 20 12 17"/></svg>""",
    "import_drawio": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>""",
    "export_drawio": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>""",
    "export_img": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>""",
    "dimensions": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/></svg>""",
}


FLOW_THEMES = {
    "Draw.io Oscuro": {
        "bg": "#181825",
        "grid_minor": "#232436",
        "grid_major": "#2F3147",
        "edge": "#A6E3A1",
        "edge_label_bg": "#1E1E2E",
        "edge_label_fg": "#F9E2AF",
    },
    "Draw.io Claro (Papel)": {
        "bg": "#F8FAFC",
        "grid_minor": "#E2E8F0",
        "grid_major": "#CBD5E1",
        "edge": "#334155",
        "edge_label_bg": "#FFFFFF",
        "edge_label_fg": "#0F172A",
    },
    "Blueprint Técnico": {
        "bg": "#0F172A",
        "grid_minor": "#1E293B",
        "grid_major": "#1E3A8A",
        "edge": "#38BDF8",
        "edge_label_bg": "#0F172A",
        "edge_label_fg": "#FACC15",
    },
}


# Catálogo de formas estándar de diagramas de flujo ISO 5807 / Draw.io
FLOW_SHAPES_CATALOG = [
    ("start", "Inicio / Fin", "Terminador de inicio o fin de flujo", "shape_start", "#1E3A8A", "#60A5FA", 130, 54),
    ("process", "Proceso", "Operación, cálculo o instrucción general", "shape_process", "#313244", "#89B4FA", 140, 60),
    ("decision", "Decisión", "Evaluación condicional (Sí / No)", "shape_decision", "#3B2F4A", "#F9E2AF", 146, 78),
    ("input", "Entrada / Salida", "Lectura o escritura de datos (I/O)", "shape_input", "#1F3A3D", "#94E2D5", 146, 60),
    ("subroutine", "Subproceso", "Llamada a función, módulo o subrutina", "shape_subroutine", "#28354A", "#38BDF8", 146, 60),
    ("database", "Base de Datos", "Almacenamiento persistente o registro", "shape_database", "#1E3A34", "#A6E3A1", 126, 74),
    ("document", "Documento", "Reporte impreso, archivo o informe", "shape_document", "#3D2938", "#F38BA8", 140, 64),
    ("delay", "Retardo / Espera", "Temporizador o espera de evento (Delay)", "shape_delay", "#3B2E2A", "#FAB387", 136, 58),
    ("manual", "Entrada Manual", "Intervención manual del operador", "shape_manual", "#312E48", "#CBA6F7", 140, 60),
    ("connector", "Nodo Conector", "Referencia o unión de flujo en página", "shape_connector", "#3B322C", "#F59E0B", 56, 56),
    ("note", "Nota / Comentario", "Anotación técnica o especificación", "shape_note", "#334155", "#CBD5E1", 146, 66),
]


# =============================================================================
# 1. ELEMENTO GRÁFICO DE DIAGRAMA DE FLUJO (FlowchartItem)
# =============================================================================

class FlowchartItem(QGraphicsItem):
    """
    Elemento interactivo de diagrama de flujo estilo Draw.io:
    - Soporta 11 geometrías estándar ISO / Draw.io:
      'start', 'process', 'decision', 'input', 'subroutine', 'database',
      'document', 'delay', 'manual', 'connector', 'note'
    - Puntos de conexión (ports) Norte, Sur, Este y Oeste visibles al seleccionar o pasar el cursor
    - Ajuste a cuadrícula (Snap to Grid) opcional al arrastrar
    """
    def __init__(
        self,
        item_id: str,
        shape_type: str,
        text: str,
        x: float,
        y: float,
        color: str = "#313244",
        border_color: str = "#89B4FA",
        text_color: str = "#F8FAFC",
        width: float = 136,
        height: float = 60,
    ):
        super().__init__()
        self.item_id = item_id
        self.shape_type = shape_type
        self.text = text
        self.bg_color = color
        self.border_color = border_color
        self.text_color = text_color
        self.item_width = max(44.0, float(width))
        self.item_height = max(40.0, float(height))
        self.rect = QRectF(-self.item_width / 2, -self.item_height / 2, self.item_width, self.item_height)
        self._hovered = False
        self._suppress_move = False

        self.setPos(x, y)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

        self.text_item = QGraphicsTextItem(text, self)
        self.text_item.setDefaultTextColor(QColor(self.text_color))
        self.text_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self._recalculate_geometry()

    def _recalculate_geometry(self):
        self.text_item.setPlainText(self.text)
        self.text_item.setDefaultTextColor(QColor(self.text_color))
        r_txt = self.text_item.boundingRect()
        pad_x = 34 if self.shape_type in ("decision", "input", "subroutine") else 22
        pad_y = 26 if self.shape_type in ("decision", "database") else 16
        w = max(self.item_width, r_txt.width() + pad_x)
        h = max(self.item_height, r_txt.height() + pad_y)
        if self.shape_type == "connector":
            side = max(w, h, 52.0)
            w = h = side
        self.prepareGeometryChange()
        self.rect = QRectF(-w / 2, -h / 2, w, h)
        y_off = 4 if self.shape_type == "database" else 0
        self.text_item.setPos(-r_txt.width() / 2, -r_txt.height() / 2 + y_off)
        self.update()

    def boundingRect(self) -> QRectF:
        return self.rect.adjusted(-10, -10, 10, 10)

    def set_text(self, text: str):
        self.text = text
        self._recalculate_geometry()
        scene = self.scene()
        if scene and hasattr(scene, "update_arrows"):
            scene.update_arrows()

    def set_fill_color(self, hex_color: str):
        self.bg_color = hex_color
        c = QColor(hex_color)
        lum = 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()
        self.text_color = "#11111B" if lum > 155 else "#F8FAFC"
        self._recalculate_geometry()

    def set_border_color(self, hex_color: str):
        self.border_color = hex_color
        self.update()

    def set_size(self, width: float, height: float):
        self.item_width = max(44.0, float(width))
        self.item_height = max(40.0, float(height))
        self._recalculate_geometry()
        scene = self.scene()
        if scene and hasattr(scene, "update_arrows"):
            scene.update_arrows()

    def get_port_scene_points(self) -> dict:
        """Retorna las coordenadas en escena de los 4 puertos cardinales (N, S, E, W)."""
        r = self.rect
        p = self.pos()
        return {
            "N": QPointF(p.x(), p.y() + r.top()),
            "S": QPointF(p.x(), p.y() + r.bottom()),
            "E": QPointF(p.x() + r.right(), p.y()),
            "W": QPointF(p.x() + r.left(), p.y()),
        }

    def hoverEnterEvent(self, event):
        self._hovered = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._hovered = False
        self.update()
        super().hoverLeaveEvent(event)

    def _build_main_path(self, r: QRectF) -> QPainterPath:
        path = QPainterPath()
        st = self.shape_type

        if st == "start":
            rad = min(r.width(), r.height()) / 2.0
            path.addRoundedRect(r, rad, rad)
        elif st == "decision":
            poly = QPolygonF([
                QPointF(0, r.top()),
                QPointF(r.right(), 0),
                QPointF(0, r.bottom()),
                QPointF(r.left(), 0),
            ])
            path.addPolygon(poly)
            path.closeSubpath()
        elif st == "input":
            skew = min(20.0, r.width() * 0.16)
            poly = QPolygonF([
                QPointF(r.left() + skew, r.top()),
                QPointF(r.right(), r.top()),
                QPointF(r.right() - skew, r.bottom()),
                QPointF(r.left(), r.bottom()),
            ])
            path.addPolygon(poly)
            path.closeSubpath()
        elif st == "document":
            path.moveTo(r.left(), r.top())
            path.lineTo(r.right(), r.top())
            path.lineTo(r.right(), r.bottom() - 10)
            path.cubicTo(
                QPointF(r.center().x() + r.width() * 0.22, r.bottom() + 8),
                QPointF(r.center().x() - r.width() * 0.22, r.bottom() - 20),
                QPointF(r.left(), r.bottom() - 6),
            )
            path.closeSubpath()
        elif st == "delay":
            rad = r.height() / 2.0
            path.moveTo(r.left(), r.top())
            path.lineTo(r.right() - rad, r.top())
            path.arcTo(QRectF(r.right() - 2 * rad, r.top(), 2 * rad, r.height()), 90, -180)
            path.lineTo(r.left(), r.bottom())
            path.closeSubpath()
        elif st == "manual":
            slope = min(14.0, r.height() * 0.25)
            poly = QPolygonF([
                QPointF(r.left(), r.top() + slope),
                QPointF(r.right(), r.top()),
                QPointF(r.right(), r.bottom()),
                QPointF(r.left(), r.bottom()),
            ])
            path.addPolygon(poly)
            path.closeSubpath()
        elif st == "connector":
            path.addEllipse(r)
        elif st == "note":
            fold = 14.0
            poly = QPolygonF([
                QPointF(r.left(), r.top()),
                QPointF(r.right() - fold, r.top()),
                QPointF(r.right(), r.top() + fold),
                QPointF(r.right(), r.bottom()),
                QPointF(r.left(), r.bottom()),
            ])
            path.addPolygon(poly)
            path.closeSubpath()
        elif st == "database":
            ry = 9.0
            path.moveTo(r.left(), r.top() + ry)
            path.arcTo(QRectF(r.left(), r.top(), r.width(), ry * 2), 180, -180)
            path.lineTo(r.right(), r.bottom() - ry)
            path.arcTo(QRectF(r.left(), r.bottom() - ry * 2, r.width(), ry * 2), 0, -180)
            path.closeSubpath()
        else:  # 'process', 'subroutine'
            path.addRoundedRect(r, 6, 6)
        return path

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = self.rect

        # 1. Sombra proyectada estilo Draw.io
        shadow_path = self._build_main_path(r.translated(2.5, 3.5))
        painter.fillPath(shadow_path, QBrush(QColor(0, 0, 0, 65)))

        # 2. Relleno y borde principal
        main_path = self._build_main_path(r)
        painter.fillPath(main_path, QBrush(QColor(self.bg_color)))

        if self.isSelected():
            pen = QPen(QColor("#FACC15"), 2.8, Qt.PenStyle.DashLine)
        else:
            pen = QPen(QColor(self.border_color), 2.0)
        painter.setPen(pen)
        painter.drawPath(main_path)

        # 3. Detalles internos para Subproceso, Base de Datos y Nota
        painter.setPen(QPen(QColor(self.border_color), 1.6))
        if self.shape_type == "subroutine":
            inset = 12.0
            painter.drawLine(QPointF(r.left() + inset, r.top()), QPointF(r.left() + inset, r.bottom()))
            painter.drawLine(QPointF(r.right() - inset, r.top()), QPointF(r.right() - inset, r.bottom()))
        elif self.shape_type == "database":
            ry = 9.0
            painter.drawArc(QRectF(r.left(), r.top(), r.width(), ry * 2), 180 * 16, 180 * 16)
        elif self.shape_type == "note":
            fold = 14.0
            painter.drawLine(QPointF(r.right() - fold, r.top()), QPointF(r.right() - fold, r.top() + fold))
            painter.drawLine(QPointF(r.right() - fold, r.top() + fold), QPointF(r.right(), r.top() + fold))

        # 4. Puertos de conexión Draw.io (N, S, E, W) al pasar el ratón o seleccionar
        if self._hovered or self.isSelected():
            port_pts = [
                QPointF(0, r.top()),
                QPointF(0, r.bottom()),
                QPointF(r.right(), 0),
                QPointF(r.left(), 0),
            ]
            painter.setBrush(QBrush(QColor("#38BDF8")))
            painter.setPen(QPen(QColor("#0F172A"), 1.2))
            for pt in port_pts:
                painter.drawEllipse(pt, 4.0, 4.0)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and not self._suppress_move:
            scene = self.scene()
            if scene and getattr(scene, "snap_to_grid", False):
                grid = 20.0
                new_pos = value
                snapped_x = round(new_pos.x() / grid) * grid
                snapped_y = round(new_pos.y() / grid) * grid
                return QPointF(snapped_x, snapped_y)
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged and not self._suppress_move:
            scene = self.scene()
            if scene and hasattr(scene, "update_arrows"):
                scene.update_arrows()
        return super().itemChange(change, value)


# =============================================================================
# 2. ESCENA Y VISTA INTERACTIVA DE DIAGRAMA DE FLUJO (FlowchartScene)
# =============================================================================

class FlowchartScene(QGraphicsScene):
    """
    Escena interactiva de Diagrama de Flujo con:
    - Enrutamiento de flechas Ortogonal (ángulos rectos tipo Draw.io), Curvo o Directo
    - Puntas de flecha vectoriales rellenas y etiquetas con pastilla de fondo legible
    - Modo de conexión interactivo clic-a-clic entre bloques
    """
    item_double_clicked = pyqtSignal(str)
    connection_created = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items_dict = {}  # item_id: FlowchartItem
        self.connections = []  # list of (source_id, target_id, label)
        self.arrow_items = []
        self.edge_style = "orthogonal"  # 'orthogonal', 'curved', 'straight'
        self.theme_name = "Draw.io Oscuro"
        self.show_grid = True
        self.snap_to_grid = True
        self.connect_mode = False
        self._connect_source_id = None

    def clear_all(self):
        self.clear()
        self.items_dict.clear()
        self.connections.clear()
        self.arrow_items.clear()
        self._connect_source_id = None

    def add_flow_item(
        self,
        item_id: str,
        shape_type: str,
        text: str,
        x: float,
        y: float,
        color: str = None,
        border_color: str = None,
        width: float = 136,
        height: float = 60,
    ) -> FlowchartItem:
        default_bg = "#313244"
        default_border = "#89B4FA"
        for st, _name, _tip, _ico, c_bg, c_bd, def_w, def_h in FLOW_SHAPES_CATALOG:
            if st == shape_type:
                default_bg = c_bg
                default_border = c_bd
                if width == 136 and height == 60:
                    width, height = def_w, def_h
                break

        item = FlowchartItem(
            item_id=item_id,
            shape_type=shape_type,
            text=text,
            x=x,
            y=y,
            color=color or default_bg,
            border_color=border_color or default_border,
            width=width,
            height=height,
        )
        self.addItem(item)
        self.items_dict[item_id] = item
        self.update_arrows()
        return item

    def connect_items(self, source_id: str, target_id: str, label: str = ""):
        if source_id == target_id:
            return
        if source_id in self.items_dict and target_id in self.items_dict:
            # Si ya existe conexión entre ambos, actualizar etiqueta
            for i, (s, t, _l) in enumerate(self.connections):
                if s == source_id and t == target_id:
                    self.connections[i] = (source_id, target_id, label)
                    self.update_arrows()
                    return
            self.connections.append((source_id, target_id, label))
            self.update_arrows()

    def _choose_best_ports(self, src: FlowchartItem, dst: FlowchartItem) -> tuple:
        sp = src.get_port_scene_points()
        dp = dst.get_port_scene_points()
        dx = dst.pos().x() - src.pos().x()
        dy = dst.pos().y() - src.pos().y()

        if abs(dy) >= abs(dx) * 0.65:
            if dy >= 0:
                return sp["S"], dp["N"], "V"
            else:
                return sp["N"], dp["S"], "V"
        else:
            if dx >= 0:
                return sp["E"], dp["W"], "H"
            else:
                return sp["W"], dp["E"], "H"

    def update_arrows(self):
        for elem in self.arrow_items:
            self.removeItem(elem)
        self.arrow_items.clear()

        theme = FLOW_THEMES.get(self.theme_name, FLOW_THEMES["Draw.io Oscuro"])
        edge_col = QColor(theme["edge"])
        pen = QPen(edge_col, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

        for s_id, t_id, label in self.connections:
            if s_id not in self.items_dict or t_id not in self.items_dict:
                continue
            src = self.items_dict[s_id]
            dst = self.items_dict[t_id]
            p1, p2, orient = self._choose_best_ports(src, dst)

            path = QPainterPath(p1)
            if self.edge_style == "orthogonal":
                if orient == "V":
                    mid_y = (p1.y() + p2.y()) / 2.0
                    path.lineTo(QPointF(p1.x(), mid_y))
                    path.lineTo(QPointF(p2.x(), mid_y))
                    path.lineTo(p2)
                    last_dir = QPointF(0, 1 if p2.y() >= mid_y else -1)
                else:
                    mid_x = (p1.x() + p2.x()) / 2.0
                    path.lineTo(QPointF(mid_x, p1.y()))
                    path.lineTo(QPointF(mid_x, p2.y()))
                    path.lineTo(p2)
                    last_dir = QPointF(1 if p2.x() >= mid_x else -1, 0)
            elif self.edge_style == "curved":
                if orient == "V":
                    cy = (p2.y() - p1.y()) * 0.5
                    path.cubicTo(QPointF(p1.x(), p1.y() + cy), QPointF(p2.x(), p2.y() - cy), p2)
                else:
                    cx = (p2.x() - p1.x()) * 0.5
                    path.cubicTo(QPointF(p1.x() + cx, p1.y()), QPointF(p2.x() - cx, p2.y()), p2)
                last_dir = p2 - p1
            else:
                path.lineTo(p2)
                last_dir = p2 - p1

            path_item = QGraphicsPathItem(path)
            path_item.setPen(pen)
            path_item.setZValue(-1)
            self.addItem(path_item)
            self.arrow_items.append(path_item)

            # Punta de flecha vectorial rellena en p2
            angle = math.atan2(last_dir.y(), last_dir.x()) if (last_dir.x() or last_dir.y()) else math.pi / 2
            arrow_len = 10.0
            arrow_ang = 0.48
            a1 = QPointF(
                p2.x() - arrow_len * math.cos(angle - arrow_ang),
                p2.y() - arrow_len * math.sin(angle - arrow_ang),
            )
            a2 = QPointF(
                p2.x() - arrow_len * math.cos(angle + arrow_ang),
                p2.y() - arrow_len * math.sin(angle + arrow_ang),
            )
            head_path = QPainterPath()
            head_path.addPolygon(QPolygonF([p2, a1, a2]))
            head_path.closeSubpath()
            head_item = QGraphicsPathItem(head_path)
            head_item.setPen(QPen(edge_col, 1))
            head_item.setBrush(QBrush(edge_col))
            head_item.setZValue(-1)
            self.addItem(head_item)
            self.arrow_items.append(head_item)

            # Etiqueta del conector con fondo tipo pastilla
            if label:
                mid_pt = QPointF((p1.x() + p2.x()) / 2.0, (p1.y() + p2.y()) / 2.0)
                txt_item = QGraphicsTextItem(label)
                txt_item.setDefaultTextColor(QColor(theme["edge_label_fg"]))
                txt_item.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                tr = txt_item.boundingRect()
                txt_item.setPos(mid_pt.x() - tr.width() / 2.0, mid_pt.y() - tr.height() / 2.0)

                bg_path = QPainterPath()
                bg_path.addRoundedRect(
                    QRectF(mid_pt.x() - tr.width() / 2.0 - 4, mid_pt.y() - tr.height() / 2.0, tr.width() + 8, tr.height()),
                    4, 4
                )
                bg_item = QGraphicsPathItem(bg_path)
                bg_item.setPen(QPen(edge_col, 1))
                bg_item.setBrush(QBrush(QColor(theme["edge_label_bg"])))
                bg_item.setZValue(0)
                txt_item.setZValue(1)
                self.addItem(bg_item)
                self.addItem(txt_item)
                self.arrow_items.append(bg_item)
                self.arrow_items.append(txt_item)

    def drawBackground(self, painter: QPainter, rect: QRectF):
        theme = FLOW_THEMES.get(self.theme_name, FLOW_THEMES["Draw.io Oscuro"])
        painter.fillRect(rect, QColor(theme["bg"]))

        if not self.show_grid:
            return

        minor_step = 20
        major_step = 100

        left = int(rect.left()) - (int(rect.left()) % minor_step)
        top = int(rect.top()) - (int(rect.top()) % minor_step)

        minor_lines = []
        major_lines = []

        x = left
        while x < rect.right():
            line = QLineF(x, rect.top(), x, rect.bottom())
            if x % major_step == 0:
                major_lines.append(line)
            else:
                minor_lines.append(line)
            x += minor_step

        y = top
        while y < rect.bottom():
            line = QLineF(rect.left(), y, rect.right(), y)
            if y % major_step == 0:
                major_lines.append(line)
            else:
                minor_lines.append(line)
            y += minor_step

        painter.setPen(QPen(QColor(theme["grid_minor"]), 1))
        painter.drawLines(minor_lines)
        painter.setPen(QPen(QColor(theme["grid_major"]), 1.2))
        painter.drawLines(major_lines)

    def mousePressEvent(self, event):
        if self.connect_mode and event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.scenePos(), QPainter().transform())
            while item and not isinstance(item, FlowchartItem):
                item = item.parentItem()
            if isinstance(item, FlowchartItem):
                if self._connect_source_id is None:
                    self._connect_source_id = item.item_id
                    self.clearSelection()
                    item.setSelected(True)
                elif self._connect_source_id != item.item_id:
                    src_id = self._connect_source_id
                    self._connect_source_id = None
                    self.connect_items(src_id, item.item_id, "")
                    self.connection_created.emit()
                event.accept()
                return
            else:
                self._connect_source_id = None
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        item = self.itemAt(event.scenePos(), QPainter().transform())
        while item and not isinstance(item, FlowchartItem):
            item = item.parentItem()
        if isinstance(item, FlowchartItem):
            self.item_double_clicked.emit(item.item_id)
            event.accept()
            return
        super().mouseDoubleClickEvent(event)


class FlowchartCanvasView(QGraphicsView):
    """Vista de lienzo Draw.io con zoom (Ctrl+Rueda) y paneo con botón central."""
    zoom_changed = pyqtSignal(int)

    def __init__(self, scene: FlowchartScene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self._zoom_percent = 100
        self._panning = False
        self._pan_start = QPoint()

    def set_zoom_percent(self, percent: int):
        percent = max(35, min(220, int(percent)))
        self._zoom_percent = percent
        factor = percent / 100.0
        self.resetTransform()
        self.scale(factor, factor)
        self.zoom_changed.emit(self._zoom_percent)

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = 10 if event.angleDelta().y() > 0 else -10
            self.set_zoom_percent(self._zoom_percent + delta)
            event.accept()
            return
        super().wheelEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self._panning = True
            self._pan_start = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._panning:
            delta = event.pos() - self._pan_start
            self._pan_start = event.pos()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton and self._panning:
            self._panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)


# =============================================================================
# 3. SUITE DE DIAGRAMA DE FLUJO COMPLETA (FlowchartEditorWidget)
# =============================================================================

class FlowchartEditorWidget(QWidget):
    """
    Editor de Diagramas de Flujo profesional estilo Draw.io (diagrams.net) con estética
    100% coherente con WordDocumentProcessorWidget, CodeEditorWidget y MindMapEditorWidget:
    - Cabecera oscura (#181825) con botones Volver, Exportar PNG/PDF y Guardar Diagrama
    - Cinta de herramientas (Ribbon) de 2 filas con botones cuadrados (28x26 px) e iconos SVG
    - Panel lateral izquierdo de Librería de Formas Draw.io (11 figuras ISO + Conectores)
    - Enrutador Ortogonal en ángulo recto, Curvo o Directo con puntas de flecha rellenas
    - Modo Conectar interactivo clic-a-clic, Alineación Horizontal/Vertical, Auto-Layout y Snap-to-Grid
    - Compatibilidad total de importación y exportación nativa `.drawio` / `.xml`
    """
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    EDGE_STYLE_LABELS = {
        "Ortogonal (Draw.io)": "orthogonal",
        "Curva Bézier": "curved",
        "Línea Directa": "straight",
    }
    EDGE_TO_LABEL = {v: k for k, v in EDGE_STYLE_LABELS.items()}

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

        self._undo_stack = []
        self._redo_stack = []
        self._restoring = False
        self._palette_visible = True

        self._setup_ui()
        self._setup_shortcuts()
        self._load_content()
        self._push_undo_snapshot()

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
        # 1. BARRA SUPERIOR OSCURA (Coherente con Word, Code y MindMap Editor)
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
            f"<span style='font-size:12px; color:#F9E2AF;'>(Diagrama de Flujo Draw.io)</span>"
        )
        title_lbl.setStyleSheet("font-size: 14px; color: #CDD6F4; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(title_lbl, 1)

        self.btn_export_img = QPushButton(" Exportar PNG / PDF")
        self.btn_export_img.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["export_img"].replace("#1E293B", "#FFFFFF"), 14))
        self.btn_export_img.setIconSize(QSize(14, 14))
        self.btn_export_img.setToolTip("Exportar diagrama de flujo como imagen PNG de alta resolución o documento PDF")
        self.btn_export_img.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; "
            "background-color: #0284C7; color: #FFFFFF; border: none; } "
            "QPushButton:hover { background-color: #0369A1; }"
        )
        self.btn_export_img.clicked.connect(self._export_image_or_pdf)
        top_bar.addWidget(self.btn_export_img)

        self.btn_save = QPushButton(" Guardar Diagrama")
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
        self.ribbon_frame.setObjectName("flowchartRibbon")
        self.ribbon_frame.setStyleSheet("""
            QFrame#flowchartRibbon {
                background-color: #F1F5F9;
                border-bottom: 1px solid #CBD5E1;
            }
            QFrame#flowchartRibbon QLabel {
                color: #334155;
                font-size: 11px;
                background: transparent;
            }
            QFrame#flowchartRibbon QPushButton {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px;
                font-size: 11px;
                font-weight: bold;
            }
            QFrame#flowchartRibbon QPushButton:hover {
                background-color: #E2E8F0;
                border-color: #94A3B8;
            }
            QFrame#flowchartRibbon QPushButton:checked {
                background-color: #BFDBFE;
                color: #1D4ED8;
                border-color: #3B82F6;
            }
            QFrame#flowchartRibbon QComboBox {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 11px;
                font-weight: 600;
                min-height: 22px;
            }
            QFrame#flowchartRibbon QComboBox:hover {
                border-color: #64748B;
            }
            QFrame#flowchartRibbon QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #0F172A;
                selection-background-color: #DBEAFE;
                selection-color: #1D4ED8;
                border: 1px solid #94A3B8;
                outline: 0px;
                padding: 2px;
            }
        """)
        ribbon_layout = QVBoxLayout(self.ribbon_frame)
        ribbon_layout.setContentsMargins(8, 5, 8, 5)
        ribbon_layout.setSpacing(4)

        # --- FILA 1: Deshacer/Rehacer | Inserción Rápida de Bloques ISO | Conectar | Editar/Duplicar/Eliminar | Importar/Exportar .drawio ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)

        self.btn_undo = QPushButton()
        self.btn_undo.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["undo"], 16))
        self.btn_undo.setIconSize(QSize(16, 16))
        self.btn_undo.setFixedSize(28, 26)
        self.btn_undo.setToolTip("Deshacer (Ctrl+Z)")
        self.btn_undo.clicked.connect(self._undo)
        row1.addWidget(self.btn_undo)

        self.btn_redo = QPushButton()
        self.btn_redo.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["redo"], 16))
        self.btn_redo.setIconSize(QSize(16, 16))
        self.btn_redo.setFixedSize(28, 26)
        self.btn_redo.setToolTip("Rehacer (Ctrl+Y)")
        self.btn_redo.clicked.connect(self._redo)
        row1.addWidget(self.btn_redo)

        row1.addWidget(self._make_vsep())

        # Botones cuadrados SVG para las 8 formas más usadas
        quick_shapes = [
            ("start", "Inicio", "Insertar bloque Inicio / Fin", "shape_start"),
            ("process", "Proceso", "Insertar bloque de Proceso", "shape_process"),
            ("decision", "¿Condición?", "Insertar rombo de Decisión (Sí / No)", "shape_decision"),
            ("input", "Entrada / Salida", "Insertar paralelogramo de Entrada / Salida", "shape_input"),
            ("subroutine", "Subproceso", "Insertar bloque de Subrutina / Función", "shape_subroutine"),
            ("database", "Base de Datos", "Insertar cilindro de Base de Datos", "shape_database"),
            ("document", "Documento", "Insertar bloque de Documento / Reporte", "shape_document"),
            ("delay", "Retardo", "Insertar bloque de Retardo / Espera", "shape_delay"),
        ]
        for stype, def_txt, tip, ico_key in quick_shapes:
            b = QPushButton()
            b.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS[ico_key], 16))
            b.setIconSize(QSize(16, 16))
            b.setFixedSize(28, 26)
            b.setToolTip(tip)
            b.clicked.connect(lambda _, s=stype, d=def_txt: self._add_shape(s, d))
            row1.addWidget(b)

        row1.addWidget(self._make_vsep())

        self.btn_connect_mode = QPushButton()
        self.btn_connect_mode.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["connect_mode"], 16))
        self.btn_connect_mode.setIconSize(QSize(16, 16))
        self.btn_connect_mode.setFixedSize(28, 26)
        self.btn_connect_mode.setCheckable(True)
        self.btn_connect_mode.setToolTip("Conectar dos bloques seleccionados (o activar Modo Conectar clic-a-clic)")
        self.btn_connect_mode.clicked.connect(self._on_connect_button_clicked)
        row1.addWidget(self.btn_connect_mode)

        self.btn_edit_text = QPushButton()
        self.btn_edit_text.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["edit_text"], 16))
        self.btn_edit_text.setIconSize(QSize(16, 16))
        self.btn_edit_text.setFixedSize(28, 26)
        self.btn_edit_text.setToolTip("Editar texto del bloque o etiqueta de conexión (F2 o Doble Clic)")
        self.btn_edit_text.clicked.connect(self._edit_selected)
        row1.addWidget(self.btn_edit_text)

        self.btn_duplicate = QPushButton()
        self.btn_duplicate.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["duplicate"], 16))
        self.btn_duplicate.setIconSize(QSize(16, 16))
        self.btn_duplicate.setFixedSize(28, 26)
        self.btn_duplicate.setToolTip("Duplicar bloque seleccionado (Ctrl+D)")
        self.btn_duplicate.clicked.connect(self._duplicate_selected)
        row1.addWidget(self.btn_duplicate)

        self.btn_delete = QPushButton()
        self.btn_delete.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["delete"], 16))
        self.btn_delete.setIconSize(QSize(16, 16))
        self.btn_delete.setFixedSize(28, 26)
        self.btn_delete.setToolTip("Eliminar bloques seleccionados (Supr)")
        self.btn_delete.clicked.connect(self._delete_selected)
        row1.addWidget(self.btn_delete)

        row1.addWidget(self._make_vsep())

        self.btn_import_drawio = QPushButton()
        self.btn_import_drawio.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["import_drawio"], 16))
        self.btn_import_drawio.setIconSize(QSize(16, 16))
        self.btn_import_drawio.setFixedSize(28, 26)
        self.btn_import_drawio.setToolTip("Importar archivo .drawio / .xml externo")
        self.btn_import_drawio.clicked.connect(self._import_drawio)
        row1.addWidget(self.btn_import_drawio)

        self.btn_export_drawio = QPushButton()
        self.btn_export_drawio.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["export_drawio"], 16))
        self.btn_export_drawio.setIconSize(QSize(16, 16))
        self.btn_export_drawio.setFixedSize(28, 26)
        self.btn_export_drawio.setToolTip("Exportar diagrama como archivo .drawio compatible con diagrams.net")
        self.btn_export_drawio.clicked.connect(self._export_drawio)
        row1.addWidget(self.btn_export_drawio)

        row1.addStretch()
        ribbon_layout.addLayout(row1)

        # --- FILA 2: Colores y Medidas | Estilo Conector | Tema Lienzo | Alineación y Auto-Layout | Cuadrícula e Imán ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)

        self.btn_fill_color = QPushButton()
        self.btn_fill_color.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["palette"], 16))
        self.btn_fill_color.setIconSize(QSize(16, 16))
        self.btn_fill_color.setFixedSize(28, 26)
        self.btn_fill_color.setToolTip("Cambiar color de relleno del bloque")
        self.btn_fill_color.clicked.connect(self._change_fill_color)
        row2.addWidget(self.btn_fill_color)

        self.btn_border_color = QPushButton()
        self.btn_border_color.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["border_color"], 16))
        self.btn_border_color.setIconSize(QSize(16, 16))
        self.btn_border_color.setFixedSize(28, 26)
        self.btn_border_color.setToolTip("Cambiar color de borde del bloque")
        self.btn_border_color.clicked.connect(self._change_border_color)
        row2.addWidget(self.btn_border_color)

        # Muestras rápidas de temas de bloque Draw.io (Fondo + Borde)
        presets = [
            ("#1E3A8A", "#60A5FA", "Azul Técnico"),
            ("#14532D", "#4ADE80", "Verde Operativo"),
            ("#78350F", "#FBBF24", "Ámbar Decisión"),
            ("#4C1D95", "#C084FC", "Púrpura I/O"),
            ("#7F1D1D", "#F87171", "Rojo Crítico"),
            ("#313244", "#89B4FA", "Gris Pizarra"),
        ]
        for bg_c, bd_c, p_name in presets:
            sw = QPushButton()
            sw.setFixedSize(18, 18)
            sw.setToolTip(f"Estilo rápido: {p_name}")
            sw.setStyleSheet(
                f"QPushButton {{ background-color: {bg_c}; border: 2px solid {bd_c}; border-radius: 3px; }} "
                f"QPushButton:hover {{ border-color: #FFFFFF; }}"
            )
            sw.clicked.connect(lambda _, b=bg_c, d=bd_c: self._apply_quick_style(b, d))
            row2.addWidget(sw)

        self.btn_dimensions = QPushButton()
        self.btn_dimensions.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["dimensions"], 16))
        self.btn_dimensions.setIconSize(QSize(16, 16))
        self.btn_dimensions.setFixedSize(28, 26)
        self.btn_dimensions.setToolTip("Definir dimensiones exactas del bloque (Ancho × Alto)")
        self.btn_dimensions.clicked.connect(self._resize_selected_dialog)
        row2.addWidget(self.btn_dimensions)

        row2.addWidget(self._make_vsep())

        row2.addWidget(QLabel("<b>Conector:</b>"))
        self.cb_edge_style = QComboBox()
        self.cb_edge_style.addItems(list(self.EDGE_STYLE_LABELS.keys()))
        self.cb_edge_style.setFixedWidth(142)
        self.cb_edge_style.setToolTip("Tipo de enrutamiento para las flechas conectoras")
        self.cb_edge_style.currentTextChanged.connect(self._on_edge_style_changed)
        row2.addWidget(self.cb_edge_style)

        row2.addWidget(QLabel("<b>Lienzo:</b>"))
        self.cb_theme = QComboBox()
        self.cb_theme.addItems(list(FLOW_THEMES.keys()))
        self.cb_theme.setFixedWidth(146)
        self.cb_theme.setToolTip("Tema visual del lienzo Draw.io")
        self.cb_theme.currentTextChanged.connect(self._on_theme_changed)
        row2.addWidget(self.cb_theme)

        row2.addWidget(self._make_vsep())

        # Alineación y Auto-Layouts
        self.btn_align_h = QPushButton()
        self.btn_align_h.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["align_h"], 16))
        self.btn_align_h.setIconSize(QSize(16, 16))
        self.btn_align_h.setFixedSize(28, 26)
        self.btn_align_h.setToolTip("Alinear verticalmente en el mismo eje X los bloques seleccionados")
        self.btn_align_h.clicked.connect(self._align_selected_x)
        row2.addWidget(self.btn_align_h)

        self.btn_align_v = QPushButton()
        self.btn_align_v.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["align_v"], 16))
        self.btn_align_v.setIconSize(QSize(16, 16))
        self.btn_align_v.setFixedSize(28, 26)
        self.btn_align_v.setToolTip("Alinear horizontalmente en el mismo eje Y los bloques seleccionados")
        self.btn_align_v.clicked.connect(self._align_selected_y)
        row2.addWidget(self.btn_align_v)

        self.btn_layout_v = QPushButton()
        self.btn_layout_v.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["auto_layout_v"], 16))
        self.btn_layout_v.setIconSize(QSize(16, 16))
        self.btn_layout_v.setFixedSize(28, 26)
        self.btn_layout_v.setToolTip("Auto-organizar diagrama en Flujo Vertical (Arriba hacia Abajo)")
        self.btn_layout_v.clicked.connect(lambda: self._apply_auto_flow_layout(vertical=True))
        row2.addWidget(self.btn_layout_v)

        self.btn_layout_h = QPushButton()
        self.btn_layout_h.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["auto_layout_h"], 16))
        self.btn_layout_h.setIconSize(QSize(16, 16))
        self.btn_layout_h.setFixedSize(28, 26)
        self.btn_layout_h.setToolTip("Auto-organizar diagrama en Flujo Horizontal (Izquierda a Derecha)")
        self.btn_layout_h.clicked.connect(lambda: self._apply_auto_flow_layout(vertical=False))
        row2.addWidget(self.btn_layout_h)

        row2.addWidget(self._make_vsep())

        self.btn_center = QPushButton()
        self.btn_center.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["center_view"], 16))
        self.btn_center.setIconSize(QSize(16, 16))
        self.btn_center.setFixedSize(28, 26)
        self.btn_center.setToolTip("Centrar diagrama en pantalla")
        self.btn_center.clicked.connect(self._center_diagram)
        row2.addWidget(self.btn_center)

        self.btn_snap = QPushButton()
        self.btn_snap.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["snap_grid"], 16))
        self.btn_snap.setIconSize(QSize(16, 16))
        self.btn_snap.setFixedSize(28, 26)
        self.btn_snap.setCheckable(True)
        self.btn_snap.setChecked(True)
        self.btn_snap.setToolTip("Ajustar bloques automáticamente a la cuadrícula (Snap to Grid)")
        self.btn_snap.clicked.connect(self._toggle_snap_grid)
        row2.addWidget(self.btn_snap)

        self.btn_grid = QPushButton()
        self.btn_grid.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["grid"], 16))
        self.btn_grid.setIconSize(QSize(16, 16))
        self.btn_grid.setFixedSize(28, 26)
        self.btn_grid.setCheckable(True)
        self.btn_grid.setChecked(True)
        self.btn_grid.setToolTip("Mostrar / ocultar cuadrícula técnica estilo Draw.io")
        self.btn_grid.clicked.connect(self._toggle_grid)
        row2.addWidget(self.btn_grid)

        self.btn_palette_panel = QPushButton()
        self.btn_palette_panel.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["palette_panel"], 16))
        self.btn_palette_panel.setIconSize(QSize(16, 16))
        self.btn_palette_panel.setFixedSize(28, 26)
        self.btn_palette_panel.setCheckable(True)
        self.btn_palette_panel.setChecked(True)
        self.btn_palette_panel.setToolTip("Mostrar / ocultar panel lateral de Formas y Conexiones Draw.io")
        self.btn_palette_panel.clicked.connect(self._toggle_palette_panel)
        row2.addWidget(self.btn_palette_panel)

        row2.addStretch()
        ribbon_layout.addLayout(row2)
        layout.addWidget(self.ribbon_frame)

        # ─────────────────────────────────────────────────────────────────────
        # 3. ÁREA CENTRAL: PALETA LATERAL DRAW.IO + LIENZO INTERACTIVO
        # ─────────────────────────────────────────────────────────────────────
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter.setHandleWidth(2)
        self.main_splitter.setStyleSheet("QSplitter::handle { background-color: #313244; }")

        # 3A. Panel lateral izquierdo de Librería de Formas Draw.io + Lista de Conexiones
        self.side_panel = QFrame()
        self.side_panel.setMinimumWidth(185)
        self.side_panel.setMaximumWidth(265)
        self.side_panel.setStyleSheet("""
            QFrame {
                background-color: #181825;
                border-right: 1px solid #313244;
            }
            QLabel#secHeader {
                color: #94A3B8;
                font-size: 10px;
                font-weight: bold;
                padding: 6px 8px;
                background-color: #11111B;
                border-bottom: 1px solid #313244;
            }
            QPushButton#shapeBtn {
                background-color: #1E1E2E;
                color: #CDD6F4;
                border: 1px solid #313244;
                border-radius: 4px;
                padding: 5px 8px;
                font-size: 11px;
                font-weight: 600;
                text-align: left;
            }
            QPushButton#shapeBtn:hover {
                background-color: #252637;
                border-color: #38BDF8;
                color: #FFFFFF;
            }
            QListWidget {
                background-color: #181825;
                color: #CDD6F4;
                border: none;
                font-size: 11px;
                outline: none;
            }
            QListWidget::item {
                padding: 4px 8px;
                border-bottom: 1px solid #1E1E2E;
            }
            QListWidget::item:hover {
                background-color: #252637;
                color: #38BDF8;
            }
        """)
        sp_layout = QVBoxLayout(self.side_panel)
        sp_layout.setContentsMargins(0, 0, 0, 0)
        sp_layout.setSpacing(0)

        lbl_shapes = QLabel("FORMAS ESTÁNDAR (DRAW.IO)")
        lbl_shapes.setObjectName("secHeader")
        sp_layout.addWidget(lbl_shapes)

        shapes_box = QWidget()
        shapes_grid = QVBoxLayout(shapes_box)
        shapes_grid.setContentsMargins(6, 6, 6, 6)
        shapes_grid.setSpacing(4)

        for stype, sname, stip, ico_key, _bg, _bd, _w, _h in FLOW_SHAPES_CATALOG:
            btn = QPushButton(f"  {sname}")
            btn.setObjectName("shapeBtn")
            btn.setIcon(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS[ico_key], 16))
            btn.setIconSize(QSize(16, 16))
            btn.setToolTip(f"{sname}: {stip} (Clic para agregar al lienzo)")
            btn.clicked.connect(lambda _, s=stype, n=sname: self._add_shape(s, n))
            shapes_grid.addWidget(btn)

        sp_layout.addWidget(shapes_box)

        lbl_conns = QLabel("CONECTORES (DOBLE CLIC EDITAR)")
        lbl_conns.setObjectName("secHeader")
        sp_layout.addWidget(lbl_conns)

        self.list_connections = QListWidget()
        self.list_connections.setToolTip("Doble clic sobre una conexión para cambiar su etiqueta (ej: Sí / No) o eliminarla")
        self.list_connections.itemDoubleClicked.connect(self._on_connection_list_double_clicked)
        sp_layout.addWidget(self.list_connections, 1)

        self.main_splitter.addWidget(self.side_panel)

        # 3B. Lienzo Gráfico Interactivo Draw.io
        self.scene = FlowchartScene(self)
        self.scene.setSceneRect(-2200, -1600, 4400, 3200)
        self.scene.selectionChanged.connect(self._on_scene_selection_changed)
        self.scene.item_double_clicked.connect(self._on_item_double_clicked)
        self.scene.connection_created.connect(self._on_interactive_connection_created)

        self.view = FlowchartCanvasView(self.scene, self)
        self.view.setStyleSheet("QGraphicsView { border: none; }")
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.view.customContextMenuRequested.connect(self._show_context_menu)
        self.view.zoom_changed.connect(self._on_view_zoom_changed)

        self.main_splitter.addWidget(self.view)
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setSizes([205, 900])

        layout.addWidget(self.main_splitter, 1)

        # ─────────────────────────────────────────────────────────────────────
        # 4. BARRA DE ESTADO INFERIOR (Idéntica al resto de la suite)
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

        self.lbl_status_counts = QLabel("Bloques: 4  •  Conexiones: 3")
        self.lbl_status_counts.setStyleSheet("color: #38BDF8; font-weight: bold;")
        st_layout.addWidget(self.lbl_status_counts)

        st_layout.addWidget(QLabel("|"))

        self.lbl_mode_status = QLabel("Modo: Selección y Arrastre")
        st_layout.addWidget(self.lbl_mode_status)

        st_layout.addStretch()

        self.lbl_hint = QLabel("Ctrl+Clic: Seleccionar 2 bloques y Conectar  •  Doble Clic: Editar texto")
        self.lbl_hint.setStyleSheet("color: #94A3B8;")
        st_layout.addWidget(self.lbl_hint)

        st_layout.addWidget(QLabel("|"))

        btn_zoom_out = QPushButton("−")
        btn_zoom_out.setFixedWidth(22)
        btn_zoom_out.setToolTip("Alejar diagrama")
        btn_zoom_out.clicked.connect(lambda: self.view.set_zoom_percent(self.view._zoom_percent - 10))
        st_layout.addWidget(btn_zoom_out)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(35, 220)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(95)
        self.zoom_slider.setToolTip("Zoom del diagrama (Ctrl + Rueda del ratón)")
        self.zoom_slider.valueChanged.connect(self.view.set_zoom_percent)
        st_layout.addWidget(self.zoom_slider)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedWidth(22)
        btn_zoom_in.setToolTip("Acercar diagrama")
        btn_zoom_in.clicked.connect(lambda: self.view.set_zoom_percent(self.view._zoom_percent + 10))
        st_layout.addWidget(btn_zoom_in)

        self.lbl_zoom_val = QLabel("100%")
        self.lbl_zoom_val.setFixedWidth(42)
        self.lbl_zoom_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        st_layout.addWidget(self.lbl_zoom_val)

        btn_zoom_reset = QPushButton("100%")
        btn_zoom_reset.setToolTip("Restablecer zoom a 100%")
        btn_zoom_reset.clicked.connect(lambda: self.view.set_zoom_percent(100))
        st_layout.addWidget(btn_zoom_reset)

        layout.addWidget(self.status_frame)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self._save_content)
        QShortcut(QKeySequence("Ctrl+Z"), self, activated=self._undo)
        QShortcut(QKeySequence("Ctrl+Y"), self, activated=self._redo)
        QShortcut(QKeySequence("Ctrl+D"), self, activated=self._duplicate_selected)
        QShortcut(QKeySequence("F2"), self, activated=self._edit_selected)
        QShortcut(QKeySequence("Delete"), self.view, activated=self._delete_selected)

    # =========================================================================
    # HISTORIAL UNDO / REDO Y SINCRONIZACIÓN DE PANELES
    # =========================================================================

    def _serialize_state(self) -> dict:
        nodes = []
        for iid, item in self.scene.items_dict.items():
            pos = item.pos()
            nodes.append({
                "id": iid,
                "shape_type": item.shape_type,
                "text": item.text,
                "x": round(pos.x(), 2),
                "y": round(pos.y(), 2),
                "bg_color": item.bg_color,
                "border_color": item.border_color,
                "width": item.item_width,
                "height": item.item_height,
            })
        return {
            "theme": self.scene.theme_name,
            "edge_style": self.scene.edge_style,
            "nodes": nodes,
            "connections": list(self.scene.connections),
        }

    def _restore_state(self, state: dict):
        self._restoring = True
        try:
            self.scene.clear_all()
            t_name = state.get("theme", "Draw.io Oscuro")
            if t_name in FLOW_THEMES:
                self.scene.theme_name = t_name
                self.cb_theme.blockSignals(True)
                self.cb_theme.setCurrentText(t_name)
                self.cb_theme.blockSignals(False)

            e_style = state.get("edge_style", "orthogonal")
            if e_style in self.EDGE_TO_LABEL:
                self.scene.edge_style = e_style
                self.cb_edge_style.blockSignals(True)
                self.cb_edge_style.setCurrentText(self.EDGE_TO_LABEL[e_style])
                self.cb_edge_style.blockSignals(False)

            for n in state.get("nodes", []):
                self.scene.add_flow_item(
                    item_id=n["id"],
                    shape_type=n.get("shape_type", "process"),
                    text=n.get("text", "Proceso"),
                    x=n.get("x", 0.0),
                    y=n.get("y", 0.0),
                    color=n.get("bg_color"),
                    border_color=n.get("border_color"),
                    width=n.get("width", 136),
                    height=n.get("height", 60),
                )
            for s_id, t_id, lbl in state.get("connections", []):
                self.scene.connect_items(s_id, t_id, lbl)
            self.scene.update()
            self._refresh_status_and_connections()
        finally:
            self._restoring = False

    def _push_undo_snapshot(self):
        if self._restoring:
            return
        snap = json.dumps(self._serialize_state(), sort_keys=True)
        if self._undo_stack and self._undo_stack[-1] == snap:
            return
        self._undo_stack.append(snap)
        if len(self._undo_stack) > 40:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._refresh_status_and_connections()

    def _undo(self):
        if len(self._undo_stack) <= 1:
            return
        curr = self._undo_stack.pop()
        self._redo_stack.append(curr)
        self._restore_state(json.loads(self._undo_stack[-1]))

    def _redo(self):
        if not self._redo_stack:
            return
        nxt = self._redo_stack.pop()
        self._undo_stack.append(nxt)
        self._restore_state(json.loads(nxt))

    def _refresh_status_and_connections(self):
        n_items = len(self.scene.items_dict)
        n_conns = len(self.scene.connections)
        self.lbl_status_counts.setText(f"Bloques: {n_items}  •  Conexiones: {n_conns}")

        self.list_connections.clear()
        for idx, (s_id, t_id, lbl) in enumerate(self.scene.connections):
            s_name = self.scene.items_dict[s_id].text if s_id in self.scene.items_dict else s_id
            t_name = self.scene.items_dict[t_id].text if t_id in self.scene.items_dict else t_id
            tag = f" [{lbl}]" if lbl else ""
            item = QListWidgetItem(f"{s_name}  →  {t_name}{tag}")
            item.setData(Qt.ItemDataRole.UserRole, idx)
            self.list_connections.addItem(item)

    # =========================================================================
    # OPERACIONES SOBRE FORMAS, CONECTORES Y ALINEACIÓN
    # =========================================================================

    def _get_selected_items(self) -> list:
        return [it for it in self.scene.selectedItems() if isinstance(it, FlowchartItem)]

    def _get_selected_item(self) -> FlowchartItem:
        items = self._get_selected_items()
        return items[0] if items else None

    def _generate_unique_id(self) -> str:
        idx = len(self.scene.items_dict) + 1
        while f"item_{idx}" in self.scene.items_dict:
            idx += 1
        return f"item_{idx}"

    def _add_shape(self, shape_type: str, default_text: str):
        selected_prev = self._get_selected_item()
        text, ok = QInputDialog.getText(self, "Insertar Bloque Draw.io", "Texto del bloque:", QLineEdit.EchoMode.Normal, default_text)
        if ok and text.strip():
            item_id = self._generate_unique_id()
            if selected_prev:
                x = selected_prev.pos().x()
                y = selected_prev.pos().y() + 120
            else:
                count = len(self.scene.items_dict)
                x = -80
                y = -120 + count * 110

            new_item = self.scene.add_flow_item(item_id, shape_type, text.strip(), x, y)
            if selected_prev:
                lbl = "Sí" if selected_prev.shape_type == "decision" else ""
                self.scene.connect_items(selected_prev.item_id, item_id, lbl)

            self.scene.clearSelection()
            new_item.setSelected(True)
            self._push_undo_snapshot()

    def _on_connect_button_clicked(self):
        selected = self._get_selected_items()
        if len(selected) == 2:
            self.btn_connect_mode.setChecked(False)
            self.scene.connect_mode = False
            lbl, ok = QInputDialog.getText(self, "Etiqueta de Conector", "Etiqueta opcional (ej: Sí / No / Error):")
            if ok:
                self.scene.connect_items(selected[0].item_id, selected[1].item_id, lbl.strip())
                self._push_undo_snapshot()
            return

        # Alternar Modo Conectar clic-a-clic
        is_conn = self.btn_connect_mode.isChecked()
        self.scene.connect_mode = is_conn
        self.scene._connect_source_id = None
        if is_conn:
            self.lbl_mode_status.setText("Modo: Conectar (Haz clic en el bloque origen y luego en el destino)")
            self.lbl_mode_status.setStyleSheet("color: #FACC15; font-weight: bold;")
        else:
            self.lbl_mode_status.setText("Modo: Selección y Arrastre")
            self.lbl_mode_status.setStyleSheet("color: #E2E8F0;")

    def _on_interactive_connection_created(self):
        self.btn_connect_mode.setChecked(False)
        self.scene.connect_mode = False
        self.lbl_mode_status.setText("Modo: Selección y Arrastre")
        self.lbl_mode_status.setStyleSheet("color: #E2E8F0;")
        self._push_undo_snapshot()

    def _on_scene_selection_changed(self):
        sel = self._get_selected_items()
        if not self.scene.connect_mode:
            if len(sel) == 1:
                self.lbl_mode_status.setText(f"Seleccionado: {sel[0].text}")
            elif len(sel) > 1:
                self.lbl_mode_status.setText(f"Seleccionados: {len(sel)} bloques")
            else:
                self.lbl_mode_status.setText("Modo: Selección y Arrastre")

    def _on_item_double_clicked(self, item_id: str):
        if item_id in self.scene.items_dict:
            self.scene.clearSelection()
            self.scene.items_dict[item_id].setSelected(True)
            self._edit_selected()

    def _edit_selected(self):
        item = self._get_selected_item()
        if item:
            text, ok = QInputDialog.getText(self, "Editar Bloque", "Texto del bloque:", QLineEdit.EchoMode.Normal, item.text)
            if ok and text.strip():
                item.set_text(text.strip())
                self._push_undo_snapshot()

    def _on_connection_list_double_clicked(self, list_item: QListWidgetItem):
        idx = list_item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(idx, int) or not (0 <= idx < len(self.scene.connections)):
            return
        s_id, t_id, curr_lbl = self.scene.connections[idx]
        new_lbl, ok = QInputDialog.getText(
            self,
            "Editar Conector",
            "Etiqueta del conector (escribe ELIMINAR para borrar la flecha):",
            QLineEdit.EchoMode.Normal,
            curr_lbl,
        )
        if ok:
            if new_lbl.strip().upper() == "ELIMINAR":
                self.scene.connections.pop(idx)
            else:
                self.scene.connections[idx] = (s_id, t_id, new_lbl.strip())
            self.scene.update_arrows()
            self._push_undo_snapshot()

    def _duplicate_selected(self):
        items = self._get_selected_items()
        if not items:
            return
        self.scene.clearSelection()
        for it in items:
            new_id = self._generate_unique_id()
            dup = self.scene.add_flow_item(
                item_id=new_id,
                shape_type=it.shape_type,
                text=it.text,
                x=it.pos().x() + 40,
                y=it.pos().y() + 40,
                color=it.bg_color,
                border_color=it.border_color,
                width=it.item_width,
                height=it.item_height,
            )
            dup.setSelected(True)
        self._push_undo_snapshot()

    def _delete_selected(self):
        items = self._get_selected_items()
        if not items:
            return
        for item in items:
            iid = item.item_id
            if iid in self.scene.items_dict:
                del self.scene.items_dict[iid]
                self.scene.removeItem(item)
            self.scene.connections = [c for c in self.scene.connections if c[0] != iid and c[1] != iid]
        self.scene.update_arrows()
        self._push_undo_snapshot()

    def _change_fill_color(self):
        items = self._get_selected_items()
        if not items:
            return
        color = QColorDialog.getColor(QColor(items[0].bg_color), self, "Seleccionar Color de Relleno")
        if color.isValid():
            for it in items:
                it.set_fill_color(color.name())
            self._push_undo_snapshot()

    def _change_border_color(self):
        items = self._get_selected_items()
        if not items:
            return
        color = QColorDialog.getColor(QColor(items[0].border_color), self, "Seleccionar Color de Borde")
        if color.isValid():
            for it in items:
                it.set_border_color(color.name())
            self._push_undo_snapshot()

    def _apply_quick_style(self, bg_hex: str, border_hex: str):
        items = self._get_selected_items()
        if not items:
            return
        for it in items:
            it.set_fill_color(bg_hex)
            it.set_border_color(border_hex)
        self._push_undo_snapshot()

    def _resize_selected_dialog(self):
        item = self._get_selected_item()
        if not item:
            return
        w, ok1 = QInputDialog.getInt(self, "Ancho del Bloque", "Ancho en píxeles:", int(item.item_width), 44, 800)
        if ok1:
            h, ok2 = QInputDialog.getInt(self, "Alto del Bloque", "Alto en píxeles:", int(item.item_height), 40, 600)
            if ok2:
                for it in self._get_selected_items():
                    it.set_size(w, h)
                self._push_undo_snapshot()

    def _align_selected_x(self):
        items = self._get_selected_items()
        if len(items) < 2:
            return
        avg_x = round((sum(it.pos().x() for it in items) / len(items)) / 20.0) * 20.0
        for it in items:
            it.setPos(avg_x, it.pos().y())
        self.scene.update_arrows()
        self._push_undo_snapshot()

    def _align_selected_y(self):
        items = self._get_selected_items()
        if len(items) < 2:
            return
        avg_y = round((sum(it.pos().y() for it in items) / len(items)) / 20.0) * 20.0
        for it in items:
            it.setPos(it.pos().x(), avg_y)
        self.scene.update_arrows()
        self._push_undo_snapshot()

    def _apply_auto_flow_layout(self, vertical: bool = True):
        """Organiza automáticamente los bloques por niveles topológicos (Vertical u Horizontal)."""
        if not self.scene.items_dict:
            return

        # Calcular grado de entrada para hallar raíces
        in_deg = {iid: 0 for iid in self.scene.items_dict}
        adj = {iid: [] for iid in self.scene.items_dict}
        for s, t, _l in self.scene.connections:
            if s in adj and t in in_deg:
                adj[s].append(t)
                in_deg[t] += 1

        roots = [iid for iid, d in in_deg.items() if d == 0]
        if not roots:
            roots = [next(iter(self.scene.items_dict.keys()))]

        levels = {}
        visited = set()
        queue = [(r, 0) for r in roots]
        while queue:
            curr, lvl = queue.pop(0)
            if curr in visited:
                continue
            visited.add(curr)
            levels.setdefault(lvl, []).append(curr)
            for nxt in adj.get(curr, []):
                if nxt not in visited:
                    queue.append((nxt, lvl + 1))

        # Añadir nodos desconectados
        max_lvl = max(levels.keys(), default=0)
        for iid in self.scene.items_dict:
            if iid not in visited:
                max_lvl += 1
                levels.setdefault(max_lvl, []).append(iid)

        step_primary = 120.0 if vertical else 200.0
        step_secondary = 190.0 if vertical else 110.0

        for lvl, id_list in sorted(levels.items()):
            count = len(id_list)
            for idx, iid in enumerate(id_list):
                item = self.scene.items_dict[iid]
                sec_offset = (idx - (count - 1) / 2.0) * step_secondary
                prim_offset = -160.0 + lvl * step_primary
                item._suppress_move = True
                if vertical:
                    item.setPos(sec_offset, prim_offset)
                else:
                    item.setPos(prim_offset, sec_offset)
                item._suppress_move = False

        self.scene.update_arrows()
        self._center_diagram()
        self._push_undo_snapshot()

    def _on_edge_style_changed(self, label: str):
        code = self.EDGE_STYLE_LABELS.get(label, "orthogonal")
        self.scene.edge_style = code
        self.scene.update_arrows()
        self._push_undo_snapshot()

    def _on_theme_changed(self, theme_name: str):
        if theme_name in FLOW_THEMES:
            self.scene.theme_name = theme_name
            self.scene.update_arrows()
            self.scene.update()
            self._push_undo_snapshot()

    def _center_diagram(self):
        if not self.scene.items_dict:
            return
        bounds = QRectF()
        for it in self.scene.items_dict.values():
            bounds = bounds.united(it.sceneBoundingRect())
        bounds.adjust(-80, -80, 80, 80)
        self.view.centerOn(bounds.center())

    def _toggle_snap_grid(self):
        self.scene.snap_to_grid = self.btn_snap.isChecked()

    def _toggle_grid(self):
        self.scene.show_grid = self.btn_grid.isChecked()
        self.scene.update()

    def _toggle_palette_panel(self):
        self._palette_visible = self.btn_palette_panel.isChecked()
        self.side_panel.setVisible(self._palette_visible)

    def _on_view_zoom_changed(self, percent: int):
        self.zoom_slider.blockSignals(True)
        self.zoom_slider.setValue(percent)
        self.zoom_slider.blockSignals(False)
        self.lbl_zoom_val.setText(f"{percent}%")

    def _show_context_menu(self, pos: QPoint):
        scene_pos = self.view.mapToScene(pos)
        item = self.scene.itemAt(scene_pos, self.view.transform())
        while item and not isinstance(item, FlowchartItem):
            item = item.parentItem()

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; font-size: 11px; }
            QMenu::item { padding: 5px 16px; }
            QMenu::item:selected { background-color: #DBEAFE; color: #1D4ED8; }
        """)

        if isinstance(item, FlowchartItem):
            if not item.isSelected():
                self.scene.clearSelection()
                item.setSelected(True)
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["edit_text"], 14), "Editar Texto (F2)", self._edit_selected)
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["duplicate"], 14), "Duplicar Bloque (Ctrl+D)", self._duplicate_selected)
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["palette"], 14), "Color de Relleno...", self._change_fill_color)
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["border_color"], 14), "Color de Borde...", self._change_border_color)
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["dimensions"], 14), "Dimensiones Exactas...", self._resize_selected_dialog)
            menu.addSeparator()
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["delete"], 14), "Eliminar (Supr)", self._delete_selected)
        else:
            add_menu = menu.addMenu("Insertar Forma Draw.io")
            for stype, sname, _stip, ico_key, *_ in FLOW_SHAPES_CATALOG:
                add_menu.addAction(
                    make_flowchart_svg_icon(FLOWCHART_SVG_ICONS[ico_key], 14),
                    sname,
                    lambda s=stype, n=sname: self._add_shape(s, n)
                )
            menu.addSeparator()
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["auto_layout_v"], 14), "Auto-organizar Verticalmente", lambda: self._apply_auto_flow_layout(True))
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["auto_layout_h"], 14), "Auto-organizar Horizontalmente", lambda: self._apply_auto_flow_layout(False))
            menu.addAction(make_flowchart_svg_icon(FLOWCHART_SVG_ICONS["center_view"], 14), "Centrar Diagrama", self._center_diagram)

        menu.exec(self.view.viewport().mapToGlobal(pos))

    # =========================================================================
    # EXPORTACIÓN A PNG / PDF Y COMPATIBILIDAD NATIVA DRAW.IO (.drawio / .xml)
    # =========================================================================

    def _export_image_or_pdf(self):
        self._ensure_storage_dir()
        safe_name = "".join([c for c in self.item_calc.get("name", "diagrama") if c.isalnum() or c in (" ", "_", "-")]).strip().replace(" ", "_") or "diagrama"
        default_path = os.path.join(self.storage_dir, f"{safe_name}.png")
        filepath, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Exportar Diagrama de Flujo",
            default_path,
            "Imagen PNG (*.png);;Documento PDF (*.pdf)"
        )
        if not filepath:
            return

        try:
            bounds = QRectF()
            for it in self.scene.items_dict.values():
                bounds = bounds.united(it.sceneBoundingRect())
            if bounds.isEmpty():
                bounds = QRectF(-400, -300, 800, 600)
            else:
                bounds.adjust(-60, -60, 60, 60)

            self.scene.clearSelection()

            if filepath.lower().endswith(".pdf") or "PDF" in selected_filter:
                if not filepath.lower().endswith(".pdf"):
                    filepath += ".pdf"
                printer = QPrinter(QPrinter.PrinterMode.HighResolution)
                printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                printer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.Letter), QPageLayout.Orientation.Portrait, QMarginsF(10, 10, 10, 10)))
                printer.setOutputFileName(filepath)
                painter = QPainter(printer)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                self.scene.render(painter, QRectF(), bounds)
                painter.end()
            else:
                if not filepath.lower().endswith(".png"):
                    filepath += ".png"
                scale = 2.0
                img = QImage(int(bounds.width() * scale), int(bounds.height() * scale), QImage.Format.Format_ARGB32)
                theme = FLOW_THEMES.get(self.scene.theme_name, FLOW_THEMES["Draw.io Oscuro"])
                img.fill(QColor(theme["bg"]))
                painter = QPainter(img)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                self.scene.render(painter, QRectF(0, 0, img.width(), img.height()), bounds)
                painter.end()
                img.save(filepath, "PNG")

            QMessageBox.information(self, "Diagrama Exportado", f"Diagrama exportado exitosamente en:\n{filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Error al Exportar", f"No se pudo exportar el diagrama:\n{e}")

    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir, exist_ok=True)

    def _load_content(self):
        if not os.path.exists(self.storage_dir):
            self._create_default_flowchart()
            return

        file_path = os.path.join(self.storage_dir, "diagram.drawio")
        if os.path.exists(file_path):
            self._parse_drawio_xml(file_path)
        else:
            self._create_default_flowchart()

    def _create_default_flowchart(self):
        self.scene.clear_all()
        self.scene.add_flow_item("i1", "start", "Inicio", -60, -140)
        self.scene.add_flow_item("i2", "process", "Procesar Datos", -60, -20)
        self.scene.add_flow_item("i3", "decision", "¿Es Válido?", -60, 100)
        self.scene.add_flow_item("i4", "start", "Fin", -60, 230)
        self.scene.connect_items("i1", "i2")
        self.scene.connect_items("i2", "i3")
        self.scene.connect_items("i3", "i4", "Sí")
        self._refresh_status_and_connections()

    def _save_content(self):
        self._ensure_storage_dir()
        try:
            file_path = os.path.join(self.storage_dir, "diagram.drawio")
            xml_str = self._generate_drawio_xml()
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(xml_str)

            QMessageBox.information(self, "Éxito", "Diagrama de flujo (Draw.io) guardado correctamente.")
            self.saved.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el diagrama:\n{str(e)}")

    def _shape_to_drawio_style(self, item: FlowchartItem) -> str:
        st_map = {
            "start": "ellipse;whiteSpace=wrap;html=1;",
            "decision": "rhombus;whiteSpace=wrap;html=1;",
            "input": "shape=parallelogram;perimeter=parallelogramPerimeter;whiteSpace=wrap;html=1;",
            "subroutine": "shape=process;whiteSpace=wrap;html=1;backgroundOutline=1;",
            "database": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;",
            "document": "shape=document;whiteSpace=wrap;html=1;boundedLbl=1;",
            "delay": "shape=delay;whiteSpace=wrap;html=1;",
            "manual": "shape=manualInput;whiteSpace=wrap;html=1;",
            "connector": "ellipse;whiteSpace=wrap;html=1;aspect=fixed;",
            "note": "shape=note;whiteSpace=wrap;html=1;backgroundOutline=1;",
            "process": "rounded=1;whiteSpace=wrap;html=1;",
        }
        base = st_map.get(item.shape_type, "rounded=1;whiteSpace=wrap;html=1;")
        return f"{base}vitoShape={item.shape_type};fillColor={item.bg_color};strokeColor={item.border_color};"

    def _drawio_style_to_shape(self, style: str) -> tuple:
        m_shape = re.search(r"vitoShape=([a-z_]+)", style)
        m_fill = re.search(r"fillColor=(#[0-9a-fA-F]{6})", style)
        m_stroke = re.search(r"strokeColor=(#[0-9a-fA-F]{6})", style)

        if m_shape:
            stype = m_shape.group(1)
        elif "cylinder" in style:
            stype = "database"
        elif "shape=process" in style:
            stype = "subroutine"
        elif "shape=document" in style:
            stype = "document"
        elif "shape=delay" in style:
            stype = "delay"
        elif "shape=manualInput" in style:
            stype = "manual"
        elif "shape=note" in style:
            stype = "note"
        elif "aspect=fixed" in style and "ellipse" in style:
            stype = "connector"
        elif "ellipse" in style:
            stype = "start"
        elif "rhombus" in style:
            stype = "decision"
        elif "parallelogram" in style:
            stype = "input"
        else:
            stype = "process"

        return stype, (m_fill.group(1) if m_fill else None), (m_stroke.group(1) if m_stroke else None)

    def _generate_drawio_xml(self) -> str:
        """Genera el XML en formato compatible con Draw.io (.drawio) conservando estilos y medidas."""
        root = ET.Element("mxfile")
        diagram = ET.SubElement(
            root,
            "diagram",
            name="Flowchart",
            theme=self.scene.theme_name,
            edgeStyle=self.scene.edge_style,
        )
        graph = ET.SubElement(diagram, "mxGraphModel")
        root_cell = ET.SubElement(graph, "root")

        ET.SubElement(root_cell, "mxCell", id="0")
        ET.SubElement(root_cell, "mxCell", id="1", parent="0")

        for iid, item in self.scene.items_dict.items():
            pos = item.pos()
            shape_style = self._shape_to_drawio_style(item)
            cell = ET.SubElement(
                root_cell, "mxCell",
                id=iid, value=item.text, style=shape_style, vertex="1", parent="1"
            )
            ET.SubElement(
                cell, "mxGeometry",
                x=str(round(pos.x(), 2)),
                y=str(round(pos.y(), 2)),
                width=str(int(item.item_width)),
                height=str(int(item.item_height)),
                **{"as": "geometry"}
            )

        for idx, (sid, tid, lbl) in enumerate(self.scene.connections):
            cid = f"edge_{idx + 1}"
            cell = ET.SubElement(
                root_cell, "mxCell",
                id=cid,
                value=lbl,
                style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;",
                edge="1",
                parent="1",
                source=sid,
                target=tid,
            )
            ET.SubElement(cell, "mxGeometry", **{"relative": "1", "as": "geometry"})

        return ET.tostring(root, encoding="unicode")

    def _parse_drawio_xml(self, file_path: str):
        """Parsea un archivo .drawio / XML e importa todos los nodos, estilos y conectores."""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            self.scene.clear_all()

            diag = root.find("diagram")
            if diag is not None:
                saved_theme = diag.get("theme", "")
                if saved_theme in FLOW_THEMES:
                    self.scene.theme_name = saved_theme
                    self.cb_theme.blockSignals(True)
                    self.cb_theme.setCurrentText(saved_theme)
                    self.cb_theme.blockSignals(False)
                saved_edge = diag.get("edgeStyle", "")
                if saved_edge in self.EDGE_TO_LABEL:
                    self.scene.edge_style = saved_edge
                    self.cb_edge_style.blockSignals(True)
                    self.cb_edge_style.setCurrentText(self.EDGE_TO_LABEL[saved_edge])
                    self.cb_edge_style.blockSignals(False)

            for cell in root.iter("mxCell"):
                cid = cell.get("id")
                if cid in ("0", "1"):
                    continue

                is_vertex = cell.get("vertex") == "1"
                is_edge = cell.get("edge") == "1"
                val = cell.get("value", "")

                if is_vertex:
                    geom = cell.find("mxGeometry")
                    x = float(geom.get("x", 0)) if geom is not None else 0.0
                    y = float(geom.get("y", 0)) if geom is not None else 0.0
                    w = float(geom.get("width", 136)) if geom is not None else 136.0
                    h = float(geom.get("height", 60)) if geom is not None else 60.0
                    style = cell.get("style", "")
                    stype, fill_c, stroke_c = self._drawio_style_to_shape(style)
                    self.scene.add_flow_item(
                        item_id=cid,
                        shape_type=stype,
                        text=val or "Bloque",
                        x=x,
                        y=y,
                        color=fill_c,
                        border_color=stroke_c,
                        width=w,
                        height=h,
                    )
                elif is_edge:
                    sid = cell.get("source")
                    tid = cell.get("target")
                    if sid and tid:
                        self.scene.connect_items(sid, tid, val)

            self.scene.update()
            self._refresh_status_and_connections()
        except Exception as e:
            print(f"Error parsing drawio xml: {e}")
            self._create_default_flowchart()

    def _export_drawio(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Exportar Diagrama Draw.io", "diagrama.drawio", "Draw.io Files (*.drawio *.xml)"
        )
        if file_path:
            try:
                xml_str = self._generate_drawio_xml()
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(xml_str)
                QMessageBox.information(self, "Exportado", f"Diagrama Draw.io exportado correctamente a:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al exportar:\n{str(e)}")

    def _import_drawio(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Importar Diagrama Draw.io", "", "Draw.io Files (*.drawio *.xml)"
        )
        if file_path:
            self._parse_drawio_xml(file_path)
            self._push_undo_snapshot()
            QMessageBox.information(self, "Importado", "Diagrama Draw.io importado correctamente.")
