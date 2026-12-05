# =============================================================================
# Vito Organizer - Suite de Editor de Mapas Mentales (Estilo XMind / MindMeister)
# Diseño coherente con WordDocumentProcessorWidget y CodeEditorWidget (sin emojis, iconos SVG)
# =============================================================================

import os
import json
import math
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
    QInputDialog, QColorDialog, QSpinBox, QSlider, QGraphicsView,
    QGraphicsScene, QGraphicsItem, QGraphicsRectItem, QGraphicsTextItem,
    QGraphicsPathItem, QTreeWidget, QTreeWidgetItem, QMenu, QFormLayout, QTextEdit
)
from PyQt6.QtPrintSupport import QPrinter


def make_mindmap_svg_icon(svg_xml: str, size: int = 18) -> QIcon:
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


# Catálogo de iconos SVG vectoriales limpios para el Editor de Mapas Mentales
MINDMAP_SVG_ICONS = {
    "undo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg>""",
    "redo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3l3 2.7"/></svg>""",
    "add_child": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="9" width="7" height="6" rx="1.5"/><rect x="15" y="5" width="7" height="6" rx="1.5"/><path d="M9 12h3V8h3"/><line x1="18.5" y1="15" x2="18.5" y2="21"/><line x1="15.5" y1="18" x2="21.5" y2="18"/></svg>""",
    "add_sibling": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="3" width="8" height="6" rx="1.5"/><rect x="8" y="15" width="8" height="6" rx="1.5"/><line x1="12" y1="9" x2="12" y2="15"/></svg>""",
    "edit_text": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg>""",
    "note": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>""",
    "palette": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="13.5" cy="6.5" r="1.5" fill="#EF4444"/><circle cx="17.5" cy="10.5" r="1.5" fill="#F59E0B"/><circle cx="8.5" cy="7.5" r="1.5" fill="#10B981"/><circle cx="6.5" cy="12.5" r="1.5" fill="#3B82F6"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></svg>""",
    "text_color": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 16 6-12 6 12"/><path d="M8 12h8"/><rect x="4" y="19" width="16" height="3" rx="1" fill="#0284C7" stroke="none"/></svg>""",
    "size_plus": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>""",
    "size_minus": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>""",
    "dimensions": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/></svg>""",
    "delete": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>""",
    "layout_tree_h": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#7C3AED" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="9" width="6" height="6" rx="1"/><rect x="16" y="3" width="6" height="5" rx="1"/><rect x="16" y="10" width="6" height="5" rx="1"/><rect x="16" y="17" width="6" height="5" rx="1"/><path d="M8 12h4"/><path d="M12 5.5v13"/><path d="M12 5.5h4"/><path d="M12 12.5h4"/><path d="M12 19.5h4"/></svg>""",
    "layout_radial": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><circle cx="19" cy="5" r="2"/><circle cx="5" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><circle cx="5" cy="19" r="2"/><line x1="14.2" y1="9.8" x2="17.5" y2="6.5"/><line x1="9.8" y1="9.8" x2="6.5" y2="6.5"/><line x1="14.2" y1="14.2" x2="17.5" y2="17.5"/><line x1="9.8" y1="14.2" x2="6.5" y2="17.5"/></svg>""",
    "layout_org": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="2" width="6" height="5" rx="1"/><rect x="2" y="16" width="6" height="5" rx="1"/><rect x="9" y="16" width="6" height="5" rx="1"/><rect x="16" y="16" width="6" height="5" rx="1"/><path d="M12 7v5"/><path d="M5 12h14"/><path d="M5 12v4"/><path d="M12 12v4"/><path d="M19 12v4"/></svg>""",
    "center_view": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/></svg>""",
    "grid": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/><path d="M9 3v18"/><path d="M15 3v18"/></svg>""",
    "outline": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/><line x1="13" y1="8" x2="18" y2="8"/><line x1="13" y1="12" x2="18" y2="12"/><line x1="13" y1="16" x2="18" y2="16"/></svg>""",
    "export_img": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>""",
    "search": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>""",
}


MINDMAP_THEMES = {
    " Pizarra Oscura": {
        "bg": "#181825",
        "grid_dot": "#313244",
        "grid_major": "#252637",
        "line_default": "#89B4FA",
        "selection": "#F9E2AF",
    },
    "Papel Técnico Claro": {
        "bg": "#F8FAFC",
        "grid_dot": "#CBD5E1",
        "grid_major": "#E2E8F0",
        "line_default": "#2563EB",
        "selection": "#0284C7",
    },
    "Blueprint Ingeniería": {
        "bg": "#0F172A",
        "grid_dot": "#1E3A8A",
        "grid_major": "#1D4ED8",
        "line_default": "#38BDF8",
        "selection": "#FACC15",
    },
    "Crema Clásico": {
        "bg": "#FDFBF7",
        "grid_dot": "#D6D3CD",
        "grid_major": "#E7E5E0",
        "line_default": "#475569",
        "selection": "#D97706",
    },
}

PALETTE_COLORS = [
    "#89B4FA", "#A6E3A1", "#F9E2AF", "#CBA6F7",
    "#F38BA8", "#89DCEB", "#FAB387", "#94E2D5",
    "#3B82F6", "#10B981", "#F59E0B", "#EC4899",
]


# =============================================================================
# 1. NODO GRÁFICO INTELIGENTE (MindMapNodeItem)
# =============================================================================

class MindMapNodeItem(QGraphicsRectItem):
    """
    Nodo gráfico profesional para Mapa Mental con soporte para:
    - Formas configurables: 'rounded' (Redondeado), 'pill' (Cápsula), 'rect' (Rectángulo),
      'ellipse' (Óvalo), 'diamond' (Rombo), 'hexagon' (Hexágono)
    - Sombra proyectada, insignia de prioridad/estado y nota técnica emergente (tooltip)
    - Doble clic para edición rápida de título y menú contextual
    """
    def __init__(
        self,
        node_id: str,
        title: str,
        x: float,
        y: float,
        color: str = "#89B4FA",
        parent_id: str = None,
        width: float = 150,
        height: float = 52,
        shape: str = "rounded",
        text_color: str = "#11111B",
        font_size: int = 10,
        note: str = "",
        badge: str = ""
    ):
        self.node_width = max(70, float(width))
        self.node_height = max(34, float(height))
        super().__init__(-self.node_width / 2, -self.node_height / 2, self.node_width, self.node_height)

        self.node_id = node_id
        self.title = title
        self.node_color = color
        self.parent_id = parent_id
        self.shape = shape if shape in ("rounded", "pill", "rect", "ellipse", "diamond", "hexagon") else "rounded"
        self.text_color = text_color or "#11111B"
        self.font_size = max(8, min(24, int(font_size)))
        self.note = note or ""
        self.badge = badge or ""
        self._suppress_move_notify = False

        self.setPos(x, y)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setCursor(Qt.CursorShape.OpenHandCursor)

        self.text_item = QGraphicsTextItem(title, self)
        self._apply_font_and_color()
        self._recalculate_size()
        self._update_tooltip()

    def _apply_font_and_color(self):
        is_root = self.parent_id is None
        f = QFont("Segoe UI", self.font_size + (1 if is_root else 0), QFont.Weight.Bold)
        self.text_item.setFont(f)
        self.text_item.setDefaultTextColor(QColor(self.text_color))

    def _update_tooltip(self):
        tip = f"<b>{self.title}</b>"
        if self.badge:
            tip = f"[{self.badge}] " + tip
        if self.note.strip():
            escaped_note = self.note.strip().replace("\n", "<br>")
            tip += f"<hr><span style='font-size:11px;'>{escaped_note}</span>"
        self.setToolTip(tip)

    def _recalculate_size(self):
        self._apply_font_and_color()
        display_text = f"[{self.badge}] {self.title}" if self.badge else self.title
        self.text_item.setPlainText(display_text)
        txt_rect = self.text_item.boundingRect()
        pad_x = 34 if self.shape in ("diamond", "hexagon") else 26
        pad_y = 20 if self.shape == "diamond" else 16
        w = max(self.node_width, txt_rect.width() + pad_x)
        h = max(self.node_height, txt_rect.height() + pad_y)
        self.prepareGeometryChange()
        self.setRect(-w / 2, -h / 2, w, h)
        self.text_item.setPos(-txt_rect.width() / 2, -txt_rect.height() / 2)
        self.update()

    def boundingRect(self) -> QRectF:
        return self.rect().adjusted(-8, -8, 8, 8)

    def set_size(self, width: float, height: float):
        self.node_width = max(70, float(width))
        self.node_height = max(34, float(height))
        self._recalculate_size()
        scene = self.scene()
        if scene and hasattr(scene, "update_connections"):
            scene.update_connections()

    def set_title(self, new_title: str):
        self.title = new_title
        self._recalculate_size()
        self._update_tooltip()
        scene = self.scene()
        if scene and hasattr(scene, "update_connections"):
            scene.update_connections()

    def set_color(self, hex_color: str):
        self.node_color = hex_color
        # Ajustar automáticamente contraste de texto si el color de fondo es muy oscuro o claro
        c = QColor(hex_color)
        lum = 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()
        self.text_color = "#FFFFFF" if lum < 128 else "#11111B"
        self._apply_font_and_color()
        self.update()
        scene = self.scene()
        if scene and hasattr(scene, "update_connections"):
            scene.update_connections()

    def set_text_color(self, hex_color: str):
        self.text_color = hex_color
        self._apply_font_and_color()
        self.update()

    def set_shape(self, shape_name: str):
        if shape_name in ("rounded", "pill", "rect", "ellipse", "diamond", "hexagon"):
            self.shape = shape_name
            self._recalculate_size()
            scene = self.scene()
            if scene and hasattr(scene, "update_connections"):
                scene.update_connections()

    def set_font_size(self, pt: int):
        self.font_size = max(8, min(24, int(pt)))
        self._recalculate_size()

    def set_note(self, note_str: str):
        self.note = note_str or ""
        self._update_tooltip()
        self.update()

    def set_badge(self, badge_str: str):
        self.badge = badge_str or ""
        self._recalculate_size()
        self._update_tooltip()

    def _build_shape_path(self, r: QRectF) -> QPainterPath:
        path = QPainterPath()
        if self.shape == "pill":
            radius = min(r.width(), r.height()) / 2.0
            path.addRoundedRect(r, radius, radius)
        elif self.shape == "rect":
            path.addRoundedRect(r, 3, 3)
        elif self.shape == "ellipse":
            path.addEllipse(r)
        elif self.shape == "diamond":
            poly = QPolygonF([
                QPointF(r.center().x(), r.top()),
                QPointF(r.right(), r.center().y()),
                QPointF(r.center().x(), r.bottom()),
                QPointF(r.left(), r.center().y()),
            ])
            path.addPolygon(poly)
            path.closeSubpath()
        elif self.shape == "hexagon":
            dx = min(20.0, r.width() * 0.2)
            poly = QPolygonF([
                QPointF(r.left() + dx, r.top()),
                QPointF(r.right() - dx, r.top()),
                QPointF(r.right(), r.center().y()),
                QPointF(r.right() - dx, r.bottom()),
                QPointF(r.left() + dx, r.bottom()),
                QPointF(r.left(), r.center().y()),
            ])
            path.addPolygon(poly)
            path.closeSubpath()
        else:
            path.addRoundedRect(r, 10, 10)
        return path

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = self.rect()

        # 1. Sombra proyectada sutil
        shadow_rect = r.translated(2.5, 3.5)
        shadow_path = self._build_shape_path(shadow_rect)
        painter.fillPath(shadow_path, QBrush(QColor(0, 0, 0, 65)))

        # 2. Cuerpo del nodo
        body_path = self._build_shape_path(r)
        base_col = QColor(self.node_color)
        painter.fillPath(body_path, QBrush(base_col))

        # 3. Borde (resaltado si está seleccionado o si es el nodo raíz)
        if self.isSelected():
            pen = QPen(QColor("#38BDF8"), 3.0)
        elif self.parent_id is None:
            pen = QPen(base_col.darker(145), 2.5)
        else:
            pen = QPen(base_col.darker(135), 1.8)
        painter.setPen(pen)
        painter.drawPath(body_path)

        # 4. Indicador esquina superior derecha si el nodo contiene Notas Técnicas
        if self.note.strip():
            note_rect = QRectF(r.right() - 16, r.top() + 4, 11, 11)
            painter.setBrush(QBrush(QColor("#0F172A")))
            painter.setPen(QPen(QColor("#F8FAFC"), 1))
            painter.drawEllipse(note_rect)
            painter.setFont(QFont("Segoe UI", 6, QFont.Weight.Bold))
            painter.setPen(QColor("#38BDF8"))
            painter.drawText(note_rect, Qt.AlignmentFlag.AlignCenter, "i")

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged and not self._suppress_move_notify:
            scene = self.scene()
            if scene and hasattr(scene, "update_connections"):
                scene.update_connections()
        return super().itemChange(change, value)


# =============================================================================
# 2. ESCENA Y VISTA INTERACTIVA DE MAPA MENTAL (MindMapScene / MindMapView)
# =============================================================================

class MindMapScene(QGraphicsScene):
    """Escena interactiva de Mapa Mental con curvas Bézier, cuadrícula y estilos de conector."""
    node_double_clicked = pyqtSignal(str)
    scene_modified = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.nodes = {}  # node_id: MindMapNodeItem
        self.connection_items = []
        self.connector_style = "bezier"  # 'bezier', 'orthogonal', 'straight', 'dashed'
        self.theme_name = " Pizarra Oscura"
        self.show_grid = True

    def clear_all(self):
        self.clear()
        self.nodes.clear()
        self.connection_items.clear()

    def add_node(
        self,
        node_id: str,
        title: str,
        x: float,
        y: float,
        color: str = "#89B4FA",
        parent_id: str = None,
        width: float = 150,
        height: float = 52,
        shape: str = "rounded",
        text_color: str = "#11111B",
        font_size: int = 10,
        note: str = "",
        badge: str = ""
    ) -> MindMapNodeItem:
        item = MindMapNodeItem(
            node_id=node_id,
            title=title,
            x=x,
            y=y,
            color=color,
            parent_id=parent_id,
            width=width,
            height=height,
            shape=shape,
            text_color=text_color,
            font_size=font_size,
            note=note,
            badge=badge,
        )
        self.addItem(item)
        self.nodes[node_id] = item
        self.update_connections()
        return item

    def remove_node(self, node_id: str):
        if node_id in self.nodes:
            item = self.nodes.pop(node_id)
            children = [nid for nid, n in list(self.nodes.items()) if n.parent_id == node_id]
            for cid in children:
                self.remove_node(cid)
            self.removeItem(item)
            self.update_connections()

    def update_connections(self):
        for conn in self.connection_items:
            self.removeItem(conn)
        self.connection_items.clear()

        for nid, node in self.nodes.items():
            if node.parent_id and node.parent_id in self.nodes:
                parent = self.nodes[node.parent_id]
                p1 = parent.pos()
                p2 = node.pos()

                # Puntos de anclaje laterales o verticales según disposición relativa
                pr = parent.rect()
                nr = node.rect()
                dx = p2.x() - p1.x()
                dy = p2.y() - p1.y()

                if abs(dx) > abs(dy) * 0.65:
                    start_pt = QPointF(p1.x() + (pr.width() / 2 if dx >= 0 else -pr.width() / 2), p1.y())
                    end_pt = QPointF(p2.x() - (nr.width() / 2 if dx >= 0 else -nr.width() / 2), p2.y())
                    horiz_anchor = True
                else:
                    start_pt = QPointF(p1.x(), p1.y() + (pr.height() / 2 if dy >= 0 else -pr.height() / 2))
                    end_pt = QPointF(p2.x(), p2.y() - (nr.height() / 2 if dy >= 0 else -nr.height() / 2))
                    horiz_anchor = False

                path = QPainterPath(start_pt)
                if self.connector_style == "bezier":
                    if horiz_anchor:
                        ctrl_dx = (end_pt.x() - start_pt.x()) * 0.5
                        c1 = QPointF(start_pt.x() + ctrl_dx, start_pt.y())
                        c2 = QPointF(end_pt.x() - ctrl_dx, end_pt.y())
                    else:
                        ctrl_dy = (end_pt.y() - start_pt.y()) * 0.5
                        c1 = QPointF(start_pt.x(), start_pt.y() + ctrl_dy)
                        c2 = QPointF(end_pt.x(), end_pt.y() - ctrl_dy)
                    path.cubicTo(c1, c2, end_pt)
                elif self.connector_style == "orthogonal":
                    if horiz_anchor:
                        mid_x = (start_pt.x() + end_pt.x()) / 2.0
                        path.lineTo(QPointF(mid_x, start_pt.y()))
                        path.lineTo(QPointF(mid_x, end_pt.y()))
                        path.lineTo(end_pt)
                    else:
                        mid_y = (start_pt.y() + end_pt.y()) / 2.0
                        path.lineTo(QPointF(start_pt.x(), mid_y))
                        path.lineTo(QPointF(end_pt.x(), mid_y))
                        path.lineTo(end_pt)
                else:
                    path.lineTo(end_pt)

                branch_col = QColor(node.node_color)
                pen_style = Qt.PenStyle.DashLine if self.connector_style == "dashed" else Qt.PenStyle.SolidLine
                pen = QPen(branch_col, 2.4, pen_style, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

                path_item = QGraphicsPathItem(path)
                path_item.setPen(pen)
                path_item.setZValue(-1)
                self.addItem(path_item)
                self.connection_items.append(path_item)

    def drawBackground(self, painter: QPainter, rect: QRectF):
        theme = MINDMAP_THEMES.get(self.theme_name, MINDMAP_THEMES[" Pizarra Oscura"])
        painter.fillRect(rect, QColor(theme["bg"]))

        if not self.show_grid:
            return

        step = 28
        left = int(rect.left()) - (int(rect.left()) % step)
        top = int(rect.top()) - (int(rect.top()) % step)

        pen_dot = QPen(QColor(theme["grid_dot"]), 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_dot)

        points = []
        x = left
        while x < rect.right():
            y = top
            while y < rect.bottom():
                points.append(QPointF(x, y))
                y += step
            x += step
        if points:
            painter.drawPoints(points)

    def mouseDoubleClickEvent(self, event):
        item = self.itemAt(event.scenePos(), QPainter().transform())
        while item and not isinstance(item, MindMapNodeItem):
            item = item.parentItem()
        if isinstance(item, MindMapNodeItem):
            self.node_double_clicked.emit(item.node_id)
            event.accept()
            return
        super().mouseDoubleClickEvent(event)


class MindMapCanvasView(QGraphicsView):
    """Vista de lienzo con soporte de Zoom (Ctrl+Rueda) y paneo con botón central o clic derecho."""
    zoom_changed = pyqtSignal(int)

    def __init__(self, scene: MindMapScene, parent=None):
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
# 3. DIÁLOGO DE NOTAS Y DETALLES DE NODO
# =============================================================================

class MindMapNodeNoteDialog(QDialog):
    """Diálogo para editar título, insignia (badge) y nota técnica enriquecida de un nodo."""
    def __init__(self, node: MindMapNodeItem, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Propiedades y Nota del Nodo: {node.title}")
        self.setMinimumWidth(460)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel { color: #CDD6F4; font-weight: bold; font-size: 11px; }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #181825; color: #CDD6F4;
                border: 1px solid #45475A; border-radius: 4px;
                padding: 5px 8px; font-size: 12px;
            }
            QPushButton {
                background-color: #313244; color: #CDD6F4;
                border: 1px solid #45475A; border-radius: 4px;
                padding: 6px 14px; font-weight: bold;
            }
            QPushButton:hover { background-color: #45475A; }
            QPushButton#btnAccept { background-color: #2E7D32; color: #FFFFFF; border: none; }
            QPushButton#btnAccept:hover { background-color: #1B5E20; }
        """)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.txt_title = QLineEdit(node.title)
        form.addRow("Título del Nodo:", self.txt_title)

        self.cb_badge = QComboBox()
        self.cb_badge.setEditable(True)
        self.cb_badge.addItems(["", "P1", "P2", "P3", "OK", "IDEA", "PENDIENTE", "CRÍTICO", "REV", "1", "2", "3"])
        self.cb_badge.setCurrentText(node.badge)
        form.addRow("Etiqueta / Prioridad:", self.cb_badge)

        layout.addLayout(form)
        layout.addWidget(QLabel("Nota Técnica / Descripción Detallada:"))
        self.txt_note = QTextEdit()
        self.txt_note.setPlainText(node.note)
        self.txt_note.setPlaceholderText("Escribe especificaciones, enlaces o detalles asociados a este nodo...")
        self.txt_note.setMinimumHeight(140)
        layout.addWidget(self.txt_note)

        btns = QHBoxLayout()
        btns.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_cancel)

        btn_ok = QPushButton("Aplicar")
        btn_ok.setObjectName("btnAccept")
        btn_ok.clicked.connect(self.accept)
        btns.addWidget(btn_ok)
        layout.addLayout(btns)


# =============================================================================
# 4. SUITE DE MAPA MENTAL COMPLETA (MindMapEditorWidget)
# =============================================================================

class MindMapEditorWidget(QWidget):
    """
    Editor interactivo de Mapas Mentales con estética unificada a WordDocumentProcessorWidget
    y CodeEditorWidget:
    - Barra superior oscura (#181825) con botones Volver, Exportar PNG/PDF y Guardar Mapa
    - Cinta de herramientas (Ribbon) de 2 filas con botones cuadrados (28x26 px) e iconos SVG
    - Auto-Layouts inteligentes: Árbol Horizontal, Mapa Radial 360° y Organigrama Vertical
    - Formas de nodo (Redondeado, Cápsula, Rectángulo, Óvalo, Rombo, Hexágono) y estilos de conector
    - Panel lateral de Esquema Jerárquico (QTreeWidget) sincronizado y barra de búsqueda
    - Historial Deshacer / Rehacer (Ctrl+Z / Ctrl+Y) y atajos rápidos (Tab = Subnodo, Enter = Hermano)
    """
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    SHAPE_LABELS = {
        "Redondeado": "rounded",
        "Cápsula": "pill",
        "Rectángulo": "rect",
        "Óvalo": "ellipse",
        "Rombo": "diamond",
        "Hexágono": "hexagon",
    }
    SHAPE_TO_LABEL = {v: k for k, v in SHAPE_LABELS.items()}

    CONN_LABELS = {
        "Curva Bézier": "bezier",
        "Ortogonal": "orthogonal",
        "Línea Recta": "straight",
        "Segmentada": "dashed",
    }
    CONN_TO_LABEL = {v: k for k, v in CONN_LABELS.items()}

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
        self._restoring_snapshot = False
        self._updating_ui_from_selection = False
        self._outline_visible = True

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
        # 1. BARRA SUPERIOR OSCURA (Idéntica al Editor de Texto y Editor de Código)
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
            f"<span style='font-size:12px; color:#A6E3A1;'>(Mapa Mental)</span>"
        )
        title_lbl.setStyleSheet("font-size: 14px; color: #CDD6F4; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(title_lbl, 1)

        self.btn_export_png = QPushButton(" Exportar PNG / PDF")
        self.btn_export_png.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["export_img"].replace("#1E293B", "#FFFFFF"), 14))
        self.btn_export_png.setIconSize(QSize(14, 14))
        self.btn_export_png.setToolTip("Exportar el mapa mental completo como imagen PNG de alta resolución o documento PDF")
        self.btn_export_png.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; "
            "background-color: #0284C7; color: #FFFFFF; border: none; } "
            "QPushButton:hover { background-color: #0369A1; }"
        )
        self.btn_export_png.clicked.connect(self._export_map_dialog)
        top_bar.addWidget(self.btn_export_png)

        self.btn_save = QPushButton(" Guardar Mapa")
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
        self.ribbon_frame.setObjectName("mindmapRibbon")
        self.ribbon_frame.setStyleSheet("""
            QFrame#mindmapRibbon {
                background-color: #F1F5F9;
                border-bottom: 1px solid #CBD5E1;
            }
            QFrame#mindmapRibbon QLabel {
                color: #334155;
                font-size: 11px;
                background: transparent;
            }
            QFrame#mindmapRibbon QPushButton {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px;
                font-size: 11px;
                font-weight: bold;
            }
            QFrame#mindmapRibbon QPushButton:hover {
                background-color: #E2E8F0;
                border-color: #94A3B8;
            }
            QFrame#mindmapRibbon QPushButton:checked {
                background-color: #BFDBFE;
                color: #1D4ED8;
                border-color: #3B82F6;
            }
            QFrame#mindmapRibbon QComboBox {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 11px;
                font-weight: 600;
                min-height: 22px;
            }
            QFrame#mindmapRibbon QComboBox:hover {
                border-color: #64748B;
            }
            QFrame#mindmapRibbon QComboBox QAbstractItemView {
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

        # --- FILA 1: Deshacer/Rehacer | Nodos (Hijo, Hermano, Editar, Nota, Eliminar) | Forma | Conector | Tema ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)

        self.btn_undo = QPushButton()
        self.btn_undo.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["undo"], 16))
        self.btn_undo.setIconSize(QSize(16, 16))
        self.btn_undo.setFixedSize(28, 26)
        self.btn_undo.setToolTip("Deshacer cambio en el mapa (Ctrl+Z)")
        self.btn_undo.clicked.connect(self._undo)
        row1.addWidget(self.btn_undo)

        self.btn_redo = QPushButton()
        self.btn_redo.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["redo"], 16))
        self.btn_redo.setIconSize(QSize(16, 16))
        self.btn_redo.setFixedSize(28, 26)
        self.btn_redo.setToolTip("Rehacer cambio en el mapa (Ctrl+Y)")
        self.btn_redo.clicked.connect(self._redo)
        row1.addWidget(self.btn_redo)

        row1.addWidget(self._make_vsep())

        self.btn_add_child = QPushButton()
        self.btn_add_child.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["add_child"], 16))
        self.btn_add_child.setIconSize(QSize(16, 16))
        self.btn_add_child.setFixedSize(28, 26)
        self.btn_add_child.setToolTip("Agregar subnodo / rama hija al nodo seleccionado (Tab)")
        self.btn_add_child.clicked.connect(self._add_child_node)
        row1.addWidget(self.btn_add_child)

        self.btn_add_sibling = QPushButton()
        self.btn_add_sibling.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["add_sibling"], 16))
        self.btn_add_sibling.setIconSize(QSize(16, 16))
        self.btn_add_sibling.setFixedSize(28, 26)
        self.btn_add_sibling.setToolTip("Agregar nodo hermano al mismo nivel (Enter)")
        self.btn_add_sibling.clicked.connect(self._add_sibling_node)
        row1.addWidget(self.btn_add_sibling)

        self.btn_edit_text = QPushButton()
        self.btn_edit_text.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["edit_text"], 16))
        self.btn_edit_text.setIconSize(QSize(16, 16))
        self.btn_edit_text.setFixedSize(28, 26)
        self.btn_edit_text.setToolTip("Editar texto del nodo seleccionado (F2 o Doble Clic)")
        self.btn_edit_text.clicked.connect(self._edit_node_text)
        row1.addWidget(self.btn_edit_text)

        self.btn_node_note = QPushButton()
        self.btn_node_note.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["note"], 16))
        self.btn_node_note.setIconSize(QSize(16, 16))
        self.btn_node_note.setFixedSize(28, 26)
        self.btn_node_note.setToolTip("Editar nota técnica e insignia de prioridad del nodo")
        self.btn_node_note.clicked.connect(self._edit_node_note_dialog)
        row1.addWidget(self.btn_node_note)

        self.btn_delete = QPushButton()
        self.btn_delete.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["delete"], 16))
        self.btn_delete.setIconSize(QSize(16, 16))
        self.btn_delete.setFixedSize(28, 26)
        self.btn_delete.setToolTip("Eliminar nodo seleccionado y sus subramas (Supr)")
        self.btn_delete.clicked.connect(self._delete_node)
        row1.addWidget(self.btn_delete)

        row1.addWidget(self._make_vsep())

        row1.addWidget(QLabel("<b>Forma:</b>"))
        self.cb_shape = QComboBox()
        self.cb_shape.addItems(list(self.SHAPE_LABELS.keys()))
        self.cb_shape.setFixedWidth(108)
        self.cb_shape.setToolTip("Forma geométrica del nodo seleccionado")
        self.cb_shape.currentTextChanged.connect(self._on_shape_combo_changed)
        row1.addWidget(self.cb_shape)

        row1.addWidget(QLabel("<b>Línea:</b>"))
        self.cb_connector = QComboBox()
        self.cb_connector.addItems(list(self.CONN_LABELS.keys()))
        self.cb_connector.setFixedWidth(114)
        self.cb_connector.setToolTip("Estilo de líneas conectoras entre nodos")
        self.cb_connector.currentTextChanged.connect(self._on_connector_combo_changed)
        row1.addWidget(self.cb_connector)

        row1.addWidget(QLabel("<b>Lienzo:</b>"))
        self.cb_theme = QComboBox()
        self.cb_theme.addItems(list(MINDMAP_THEMES.keys()))
        self.cb_theme.setFixedWidth(142)
        self.cb_theme.setToolTip("Tema visual del lienzo del mapa mental")
        self.cb_theme.currentTextChanged.connect(self._on_theme_combo_changed)
        row1.addWidget(self.cb_theme)

        row1.addStretch()
        ribbon_layout.addLayout(row1)

        # --- FILA 2: Colores y Fuente | Tamaño Nodo | Auto-Layouts (Árbol, Radial, Organigrama) | Vista y Buscar ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)

        self.btn_fill_color = QPushButton()
        self.btn_fill_color.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["palette"], 16))
        self.btn_fill_color.setIconSize(QSize(16, 16))
        self.btn_fill_color.setFixedSize(28, 26)
        self.btn_fill_color.setToolTip("Cambiar color de relleno del nodo")
        self.btn_fill_color.clicked.connect(self._change_node_color)
        row2.addWidget(self.btn_fill_color)

        self.btn_text_color = QPushButton()
        self.btn_text_color.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["text_color"], 16))
        self.btn_text_color.setIconSize(QSize(16, 16))
        self.btn_text_color.setFixedSize(28, 26)
        self.btn_text_color.setToolTip("Cambiar color de texto del nodo")
        self.btn_text_color.clicked.connect(self._change_node_text_color)
        row2.addWidget(self.btn_text_color)

        # Mini muestras rápidas de color pastel/técnico
        for hex_c in ("#89B4FA", "#A6E3A1", "#F9E2AF", "#CBA6F7", "#F38BA8", "#FAB387"):
            swatch = QPushButton()
            swatch.setFixedSize(18, 18)
            swatch.setToolTip(f"Aplicar color {hex_c}")
            swatch.setStyleSheet(
                f"QPushButton {{ background-color: {hex_c}; border: 1px solid #64748B; border-radius: 3px; }} "
                f"QPushButton:hover {{ border: 2px solid #0F172A; }}"
            )
            swatch.clicked.connect(lambda _, col=hex_c: self._apply_quick_color(col))
            row2.addWidget(swatch)

        self.cb_font_size = QComboBox()
        self.cb_font_size.addItems(["8 pt", "9 pt", "10 pt", "11 pt", "12 pt", "14 pt", "16 pt", "18 pt", "20 pt"])
        self.cb_font_size.setCurrentText("10 pt")
        self.cb_font_size.setFixedWidth(64)
        self.cb_font_size.setToolTip("Tamaño de letra del nodo seleccionado")
        self.cb_font_size.currentTextChanged.connect(self._on_font_size_combo_changed)
        row2.addWidget(self.cb_font_size)

        row2.addWidget(self._make_vsep())

        self.btn_size_inc = QPushButton()
        self.btn_size_inc.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["size_plus"], 16))
        self.btn_size_inc.setIconSize(QSize(16, 16))
        self.btn_size_inc.setFixedSize(28, 26)
        self.btn_size_inc.setToolTip("Aumentar dimensiones del nodo (+)")
        self.btn_size_inc.clicked.connect(self._resize_node_increase)
        row2.addWidget(self.btn_size_inc)

        self.btn_size_dec = QPushButton()
        self.btn_size_dec.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["size_minus"], 16))
        self.btn_size_dec.setIconSize(QSize(16, 16))
        self.btn_size_dec.setFixedSize(28, 26)
        self.btn_size_dec.setToolTip("Reducir dimensiones del nodo (-)")
        self.btn_size_dec.clicked.connect(self._resize_node_decrease)
        row2.addWidget(self.btn_size_dec)

        self.btn_dimensions = QPushButton()
        self.btn_dimensions.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["dimensions"], 16))
        self.btn_dimensions.setIconSize(QSize(16, 16))
        self.btn_dimensions.setFixedSize(28, 26)
        self.btn_dimensions.setToolTip("Definir medidas exactas (Ancho × Alto en píxeles)")
        self.btn_dimensions.clicked.connect(self._resize_node_dialog)
        row2.addWidget(self.btn_dimensions)

        row2.addWidget(self._make_vsep())

        # Botones de Auto-Layout inteligente
        self.btn_layout_tree = QPushButton()
        self.btn_layout_tree.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["layout_tree_h"], 16))
        self.btn_layout_tree.setIconSize(QSize(16, 16))
        self.btn_layout_tree.setFixedSize(28, 26)
        self.btn_layout_tree.setToolTip("Auto-organizar en Árbol Jerárquico Horizontal (Izquierda a Derecha)")
        self.btn_layout_tree.clicked.connect(self._apply_horizontal_tree_layout)
        row2.addWidget(self.btn_layout_tree)

        self.btn_layout_radial = QPushButton()
        self.btn_layout_radial.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["layout_radial"], 16))
        self.btn_layout_radial.setIconSize(QSize(16, 16))
        self.btn_layout_radial.setFixedSize(28, 26)
        self.btn_layout_radial.setToolTip("Auto-organizar en Mapa Mental Radial (360° alrededor del centro)")
        self.btn_layout_radial.clicked.connect(self._apply_radial_layout)
        row2.addWidget(self.btn_layout_radial)

        self.btn_layout_org = QPushButton()
        self.btn_layout_org.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["layout_org"], 16))
        self.btn_layout_org.setIconSize(QSize(16, 16))
        self.btn_layout_org.setFixedSize(28, 26)
        self.btn_layout_org.setToolTip("Auto-organizar en Organigrama Vertical (Arriba hacia Abajo)")
        self.btn_layout_org.clicked.connect(self._apply_org_chart_layout)
        row2.addWidget(self.btn_layout_org)

        row2.addWidget(self._make_vsep())

        self.btn_center_fit = QPushButton()
        self.btn_center_fit.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["center_view"], 16))
        self.btn_center_fit.setIconSize(QSize(16, 16))
        self.btn_center_fit.setFixedSize(28, 26)
        self.btn_center_fit.setToolTip("Centrar y encuadrar todo el mapa mental en pantalla")
        self.btn_center_fit.clicked.connect(self._center_and_fit_map)
        row2.addWidget(self.btn_center_fit)

        self.btn_grid = QPushButton()
        self.btn_grid.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["grid"], 16))
        self.btn_grid.setIconSize(QSize(16, 16))
        self.btn_grid.setFixedSize(28, 26)
        self.btn_grid.setCheckable(True)
        self.btn_grid.setChecked(True)
        self.btn_grid.setToolTip("Mostrar / ocultar cuadrícula de puntos de referencia")
        self.btn_grid.clicked.connect(self._toggle_grid)
        row2.addWidget(self.btn_grid)

        self.btn_outline = QPushButton()
        self.btn_outline.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["outline"], 16))
        self.btn_outline.setIconSize(QSize(16, 16))
        self.btn_outline.setFixedSize(28, 26)
        self.btn_outline.setCheckable(True)
        self.btn_outline.setChecked(self._outline_visible)
        self.btn_outline.setToolTip("Mostrar / ocultar panel lateral de Esquema Jerárquico")
        self.btn_outline.clicked.connect(self._toggle_outline_panel)
        row2.addWidget(self.btn_outline)

        row2.addStretch()

        self.btn_search = QPushButton()
        self.btn_search.setIcon(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["search"], 16))
        self.btn_search.setIconSize(QSize(16, 16))
        self.btn_search.setFixedSize(28, 26)
        self.btn_search.setCheckable(True)
        self.btn_search.setToolTip("Buscar nodo en el mapa mental (Ctrl+F)")
        self.btn_search.clicked.connect(self._toggle_search_bar)
        row2.addWidget(self.btn_search)

        ribbon_layout.addLayout(row2)
        layout.addWidget(self.ribbon_frame)

        # ─────────────────────────────────────────────────────────────────────
        # 3. BARRA DE BÚSQUEDA DE NODOS (Oculta por defecto)
        # ─────────────────────────────────────────────────────────────────────
        self.search_bar = QFrame()
        self.search_bar.setVisible(False)
        self.search_bar.setStyleSheet("""
            QFrame { background-color: #E2E8F0; border-bottom: 1px solid #CBD5E1; padding: 3px 8px; }
            QLabel { color: #1E293B; font-size: 11px; }
            QLineEdit { background-color: #FFFFFF; color: #1E293B; border: 1px solid #94A3B8; border-radius: 4px; padding: 3px 8px; font-size: 11px; }
            QPushButton { background-color: #FFFFFF; color: #1E293B; border: 1px solid #94A3B8; border-radius: 4px; padding: 3px 10px; font-size: 11px; font-weight: bold; }
            QPushButton:hover { background-color: #DBEAFE; color: #1D4ED8; }
        """)
        sb_layout = QHBoxLayout(self.search_bar)
        sb_layout.setContentsMargins(6, 2, 6, 2)
        sb_layout.setSpacing(6)

        sb_layout.addWidget(QLabel("<b>Buscar Nodo:</b>"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Escribe título o nota del nodo...")
        self.txt_search.setMaximumWidth(260)
        self.txt_search.returnPressed.connect(self._find_next_node)
        sb_layout.addWidget(self.txt_search)

        btn_find_next = QPushButton("Localizar ▶")
        btn_find_next.clicked.connect(self._find_next_node)
        sb_layout.addWidget(btn_find_next)

        self.lbl_search_info = QLabel("")
        self.lbl_search_info.setStyleSheet("color: #475569; font-weight: bold;")
        sb_layout.addWidget(self.lbl_search_info)

        sb_layout.addStretch()
        btn_close_s = QPushButton("✕")
        btn_close_s.setFixedWidth(26)
        btn_close_s.clicked.connect(lambda: self._toggle_search_bar(False))
        sb_layout.addWidget(btn_close_s)
        layout.addWidget(self.search_bar)

        # ─────────────────────────────────────────────────────────────────────
        # 4. ÁREA CENTRAL: ESQUEMA JERÁRQUICO LATERAL + LIENZO DE MAPA MENTAL
        # ─────────────────────────────────────────────────────────────────────
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter.setHandleWidth(2)
        self.main_splitter.setStyleSheet("QSplitter::handle { background-color: #313244; }")

        # 4A. Panel lateral izquierdo de Esquema Jerárquico (Tree Outline)
        self.outline_frame = QFrame()
        self.outline_frame.setMinimumWidth(175)
        self.outline_frame.setMaximumWidth(280)
        self.outline_frame.setStyleSheet("""
            QFrame {
                background-color: #181825;
                border-right: 1px solid #313244;
            }
            QLabel {
                color: #94A3B8;
                font-size: 10px;
                font-weight: bold;
                padding: 6px 8px;
                background-color: #11111B;
                border-bottom: 1px solid #313244;
            }
            QTreeWidget {
                background-color: #181825;
                color: #CDD6F4;
                border: none;
                font-size: 11px;
                outline: none;
            }
            QTreeWidget::item {
                padding: 4px 6px;
            }
            QTreeWidget::item:hover {
                background-color: #252637;
                color: #38BDF8;
            }
            QTreeWidget::item:selected {
                background-color: #313244;
                color: #38BDF8;
                font-weight: bold;
            }
        """)
        out_layout = QVBoxLayout(self.outline_frame)
        out_layout.setContentsMargins(0, 0, 0, 0)
        out_layout.setSpacing(0)

        out_layout.addWidget(QLabel("JERARQUÍA DEL MAPA"))
        self.tree_outline = QTreeWidget()
        self.tree_outline.setHeaderHidden(True)
        self.tree_outline.itemClicked.connect(self._on_outline_item_clicked)
        self.tree_outline.itemDoubleClicked.connect(lambda *_: self._edit_node_text())
        out_layout.addWidget(self.tree_outline, 1)

        self.main_splitter.addWidget(self.outline_frame)

        # 4B. Lienzo Gráfico Interactivo
        self.scene = MindMapScene(self)
        self.scene.setSceneRect(-2200, -1600, 4400, 3200)
        self.scene.selectionChanged.connect(self._on_scene_selection_changed)
        self.scene.node_double_clicked.connect(self._on_node_double_clicked)

        self.view = MindMapCanvasView(self.scene, self)
        self.view.setStyleSheet("QGraphicsView { border: none; }")
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.view.customContextMenuRequested.connect(self._show_canvas_context_menu)
        self.view.zoom_changed.connect(self._on_view_zoom_changed)

        self.main_splitter.addWidget(self.view)
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setSizes([195, 900])

        layout.addWidget(self.main_splitter, 1)

        # ─────────────────────────────────────────────────────────────────────
        # 5. BARRA DE ESTADO INFERIOR (Coherente con Word y Code Editor)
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

        self.lbl_status_nodes = QLabel("Nodos: 1  •  Ramas: 0")
        self.lbl_status_nodes.setStyleSheet("color: #38BDF8; font-weight: bold;")
        st_layout.addWidget(self.lbl_status_nodes)

        st_layout.addWidget(QLabel("|"))

        self.lbl_selected_info = QLabel("Seleccionado: Idea Principal")
        st_layout.addWidget(self.lbl_selected_info)

        st_layout.addStretch()

        self.lbl_hint = QLabel("Tab: Subnodo  •  Enter: Hermano  •  Doble Clic: Editar")
        self.lbl_hint.setStyleSheet("color: #94A3B8;")
        st_layout.addWidget(self.lbl_hint)

        st_layout.addWidget(QLabel("|"))

        btn_zoom_out = QPushButton("−")
        btn_zoom_out.setFixedWidth(22)
        btn_zoom_out.setToolTip("Alejar lienzo")
        btn_zoom_out.clicked.connect(lambda: self.view.set_zoom_percent(self.view._zoom_percent - 10))
        st_layout.addWidget(btn_zoom_out)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(35, 220)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(95)
        self.zoom_slider.setToolTip("Zoom del lienzo (Ctrl + Rueda del ratón)")
        self.zoom_slider.valueChanged.connect(self.view.set_zoom_percent)
        st_layout.addWidget(self.zoom_slider)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedWidth(22)
        btn_zoom_in.setToolTip("Acercar lienzo")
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
        QShortcut(QKeySequence("Ctrl+F"), self, activated=lambda: self._toggle_search_bar(True))
        QShortcut(QKeySequence("Tab"), self.view, activated=self._add_child_node)
        QShortcut(QKeySequence("Return"), self.view, activated=self._add_sibling_node)
        QShortcut(QKeySequence("F2"), self, activated=self._edit_node_text)
        QShortcut(QKeySequence("Delete"), self.view, activated=self._delete_node)

    # =========================================================================
    # HISTORIAL UNDO / REDO Y SINCRONIZACIÓN DE ESTADO
    # =========================================================================

    def _serialize_state(self) -> dict:
        nodes_data = []
        for nid, node in self.scene.nodes.items():
            pos = node.pos()
            nodes_data.append({
                "id": nid,
                "title": node.title,
                "x": round(pos.x(), 2),
                "y": round(pos.y(), 2),
                "color": node.node_color,
                "parent_id": node.parent_id,
                "width": node.node_width,
                "height": node.node_height,
                "shape": node.shape,
                "text_color": node.text_color,
                "font_size": node.font_size,
                "note": node.note,
                "badge": node.badge,
            })
        return {
            "theme": self.scene.theme_name,
            "connector_style": self.scene.connector_style,
            "nodes": nodes_data,
        }

    def _restore_state(self, state: dict):
        self._restoring_snapshot = True
        try:
            self.scene.clear_all()
            theme = state.get("theme", " Pizarra Oscura")
            if theme in MINDMAP_THEMES:
                self.scene.theme_name = theme
                self.cb_theme.blockSignals(True)
                self.cb_theme.setCurrentText(theme)
                self.cb_theme.blockSignals(False)

            conn = state.get("connector_style", "bezier")
            if conn in self.CONN_TO_LABEL:
                self.scene.connector_style = conn
                self.cb_connector.blockSignals(True)
                self.cb_connector.setCurrentText(self.CONN_TO_LABEL[conn])
                self.cb_connector.blockSignals(False)

            for n in state.get("nodes", []):
                self.scene.add_node(
                    node_id=n["id"],
                    title=n.get("title", "Nodo"),
                    x=n.get("x", 0.0),
                    y=n.get("y", 0.0),
                    color=n.get("color", "#89B4FA"),
                    parent_id=n.get("parent_id"),
                    width=n.get("width", 150),
                    height=n.get("height", 52),
                    shape=n.get("shape", "rounded"),
                    text_color=n.get("text_color", "#11111B"),
                    font_size=n.get("font_size", 10),
                    note=n.get("note", ""),
                    badge=n.get("badge", ""),
                )
            self.scene.update()
            self._refresh_outline_and_status()
        finally:
            self._restoring_snapshot = False

    def _push_undo_snapshot(self):
        if self._restoring_snapshot:
            return
        snap = json.dumps(self._serialize_state(), sort_keys=True)
        if self._undo_stack and self._undo_stack[-1] == snap:
            return
        self._undo_stack.append(snap)
        if len(self._undo_stack) > 40:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._refresh_outline_and_status()

    def _undo(self):
        if len(self._undo_stack) <= 1:
            return
        curr = self._undo_stack.pop()
        self._redo_stack.append(curr)
        prev = json.loads(self._undo_stack[-1])
        self._restore_state(prev)

    def _redo(self):
        if not self._redo_stack:
            return
        nxt = self._redo_stack.pop()
        self._undo_stack.append(nxt)
        self._restore_state(json.loads(nxt))

    # =========================================================================
    # SELECCIÓN, ESQUEMA JERÁRQUICO Y BARRA DE ESTADO
    # =========================================================================

    def _get_selected_node(self) -> MindMapNodeItem:
        for it in self.scene.selectedItems():
            if isinstance(it, MindMapNodeItem):
                return it
        return None

    def _on_scene_selection_changed(self):
        node = self._get_selected_node()
        self._updating_ui_from_selection = True
        try:
            if node:
                self.cb_shape.setCurrentText(self.SHAPE_TO_LABEL.get(node.shape, "Redondeado"))
                self.cb_font_size.setCurrentText(f"{node.font_size} pt")
                badge_info = f" [{node.badge}]" if node.badge else ""
                self.lbl_selected_info.setText(f"Seleccionado: {node.title}{badge_info}")
            else:
                self.lbl_selected_info.setText("Seleccionado: Ninguno")
        finally:
            self._updating_ui_from_selection = False

    def _refresh_outline_and_status(self):
        total_nodes = len(self.scene.nodes)
        total_edges = sum(1 for n in self.scene.nodes.values() if n.parent_id and n.parent_id in self.scene.nodes)
        self.lbl_status_nodes.setText(f"Nodos: {total_nodes}  •  Ramas: {total_edges}")

        self.tree_outline.blockSignals(True)
        self.tree_outline.clear()
        tree_items = {}

        # Encontrar raíces (sin parent_id o cuyo parent_id no exista)
        roots = [n for n in self.scene.nodes.values() if not n.parent_id or n.parent_id not in self.scene.nodes]
        children_map = {}
        for n in self.scene.nodes.values():
            if n.parent_id and n.parent_id in self.scene.nodes:
                children_map.setdefault(n.parent_id, []).append(n)

        def build_branch(node_obj: MindMapNodeItem, parent_tree_item):
            label = f"[{node_obj.badge}] {node_obj.title}" if node_obj.badge else node_obj.title
            t_item = QTreeWidgetItem([label])
            t_item.setData(0, Qt.ItemDataRole.UserRole, node_obj.node_id)
            pix = QPixmap(10, 10)
            pix.fill(QColor(node_obj.node_color))
            t_item.setIcon(0, QIcon(pix))
            if parent_tree_item is None:
                self.tree_outline.addTopLevelItem(t_item)
            else:
                parent_tree_item.addChild(t_item)
            tree_items[node_obj.node_id] = t_item
            for ch in children_map.get(node_obj.node_id, []):
                build_branch(ch, t_item)

        for r in roots:
            build_branch(r, None)

        self.tree_outline.expandAll()
        self.tree_outline.blockSignals(False)

    def _on_outline_item_clicked(self, item: QTreeWidgetItem, _col: int):
        nid = item.data(0, Qt.ItemDataRole.UserRole)
        if nid and nid in self.scene.nodes:
            self.scene.clearSelection()
            node = self.scene.nodes[nid]
            node.setSelected(True)
            self.view.centerOn(node)

    def _on_node_double_clicked(self, node_id: str):
        if node_id in self.scene.nodes:
            self.scene.clearSelection()
            self.scene.nodes[node_id].setSelected(True)
            self._edit_node_text()

    # =========================================================================
    # OPERACIONES DE NODOS Y ESTILOS
    # =========================================================================

    def _generate_unique_node_id(self) -> str:
        idx = len(self.scene.nodes) + 1
        while f"node_{idx}" in self.scene.nodes:
            idx += 1
        return f"node_{idx}"

    def _add_child_node(self):
        parent = self._get_selected_node()
        if not parent:
            parent = self.scene.nodes.get("root") or (next(iter(self.scene.nodes.values())) if self.scene.nodes else None)
        parent_id = parent.node_id if parent else None

        text, ok = QInputDialog.getText(self, "Agregar Subnodo / Rama", "Texto para el nuevo nodo hijo:")
        if ok and text.strip():
            node_id = self._generate_unique_node_id()
            if parent:
                existing_children = [n for n in self.scene.nodes.values() if n.parent_id == parent_id]
                pos = parent.pos()
                offset_idx = len(existing_children)
                alt_y = ((offset_idx + 1) // 2) * 78 * (1 if offset_idx % 2 == 0 else -1)
                x = pos.x() + max(190, parent.rect().width() / 2 + 135)
                y = pos.y() + alt_y
            else:
                x, y = 0, 0

            color = PALETTE_COLORS[len(self.scene.nodes) % len(PALETTE_COLORS)]
            new_node = self.scene.add_node(node_id, text.strip(), x, y, color, parent_id)
            self.scene.clearSelection()
            new_node.setSelected(True)
            self._push_undo_snapshot()

    def _add_sibling_node(self):
        selected = self._get_selected_node()
        if not selected or not selected.parent_id or selected.parent_id not in self.scene.nodes:
            self._add_child_node()
            return

        parent_id = selected.parent_id
        text, ok = QInputDialog.getText(self, "Agregar Nodo Hermano", "Texto para el nodo al mismo nivel:")
        if ok and text.strip():
            node_id = self._generate_unique_node_id()
            pos = selected.pos()
            x = pos.x()
            y = pos.y() + 78
            color = selected.node_color
            new_node = self.scene.add_node(node_id, text.strip(), x, y, color, parent_id, shape=selected.shape)
            self.scene.clearSelection()
            new_node.setSelected(True)
            self._push_undo_snapshot()

    def _edit_node_text(self):
        node = self._get_selected_node()
        if not node:
            return
        text, ok = QInputDialog.getText(self, "Editar Texto del Nodo", "Nuevo título:", text=node.title)
        if ok and text.strip():
            node.set_title(text.strip())
            self._push_undo_snapshot()

    def _edit_node_note_dialog(self):
        node = self._get_selected_node()
        if not node:
            QMessageBox.information(self, "Selecciona un Nodo", "Selecciona primero un nodo del mapa para agregarle una nota o etiqueta.")
            return
        dlg = MindMapNodeNoteDialog(node, self)
        if dlg.exec():
            new_title = dlg.txt_title.text().strip()
            if new_title:
                node.set_title(new_title)
            node.set_badge(dlg.cb_badge.currentText().strip())
            node.set_note(dlg.txt_note.toPlainText())
            self._push_undo_snapshot()

    def _change_node_color(self):
        node = self._get_selected_node()
        if not node:
            return
        color = QColorDialog.getColor(QColor(node.node_color), self, "Seleccionar Color del Nodo")
        if color.isValid():
            node.set_color(color.name())
            self._push_undo_snapshot()

    def _change_node_text_color(self):
        node = self._get_selected_node()
        if not node:
            return
        color = QColorDialog.getColor(QColor(node.text_color), self, "Seleccionar Color de Texto")
        if color.isValid():
            node.set_text_color(color.name())
            self._push_undo_snapshot()

    def _apply_quick_color(self, hex_color: str):
        node = self._get_selected_node()
        if node:
            node.set_color(hex_color)
            self._push_undo_snapshot()

    def _on_shape_combo_changed(self, label: str):
        if self._updating_ui_from_selection:
            return
        node = self._get_selected_node()
        shape_code = self.SHAPE_LABELS.get(label, "rounded")
        if node:
            node.set_shape(shape_code)
            self._push_undo_snapshot()

    def _on_connector_combo_changed(self, label: str):
        conn_code = self.CONN_LABELS.get(label, "bezier")
        self.scene.connector_style = conn_code
        self.scene.update_connections()
        self._push_undo_snapshot()

    def _on_theme_combo_changed(self, theme_name: str):
        if theme_name in MINDMAP_THEMES:
            self.scene.theme_name = theme_name
            self.scene.update()
            self._push_undo_snapshot()

    def _on_font_size_combo_changed(self, text: str):
        if self._updating_ui_from_selection:
            return
        node = self._get_selected_node()
        if node:
            try:
                pt = int(text.replace("pt", "").strip())
                node.set_font_size(pt)
                self._push_undo_snapshot()
            except ValueError:
                pass

    def _resize_node_increase(self):
        node = self._get_selected_node()
        if node:
            node.set_size(node.node_width + 24, node.node_height + 12)
            self._push_undo_snapshot()

    def _resize_node_decrease(self):
        node = self._get_selected_node()
        if node:
            node.set_size(max(70, node.node_width - 24), max(34, node.node_height - 12))
            self._push_undo_snapshot()

    def _resize_node_dialog(self):
        node = self._get_selected_node()
        if not node:
            return
        w, ok1 = QInputDialog.getInt(self, "Ancho del Nodo", "Ancho en píxeles:", int(node.node_width), 70, 1000)
        if ok1:
            h, ok2 = QInputDialog.getInt(self, "Alto del Nodo", "Alto en píxeles:", int(node.node_height), 34, 1000)
            if ok2:
                node.set_size(w, h)
                self._push_undo_snapshot()

    def _delete_node(self):
        node = self._get_selected_node()
        if not node:
            return
        if node.node_id == "root" and len(self.scene.nodes) > 1:
            QMessageBox.warning(self, "Aviso", "No puedes eliminar el nodo raíz principal si existen subramas.")
            return
        self.scene.remove_node(node.node_id)
        self._push_undo_snapshot()

    # =========================================================================
    # AUTO-LAYOUTS INTELIGENTES (ÁRBOL HORIZONTAL, RADIAL 360°, ORGANIGRAMA)
    # =========================================================================

    def _get_root_and_children_map(self):
        if not self.scene.nodes:
            return None, {}
        root = self.scene.nodes.get("root")
        if not root:
            roots = [n for n in self.scene.nodes.values() if not n.parent_id or n.parent_id not in self.scene.nodes]
            root = roots[0] if roots else next(iter(self.scene.nodes.values()))
        children_map = {}
        for n in self.scene.nodes.values():
            if n.parent_id and n.parent_id in self.scene.nodes and n.node_id != root.node_id:
                children_map.setdefault(n.parent_id, []).append(n)
        return root, children_map

    def _apply_horizontal_tree_layout(self):
        """Organiza todos los nodos en un árbol limpio de izquierda a derecha sin solapamientos."""
        root, children_map = self._get_root_and_children_map()
        if not root:
            return

        v_gap = 26.0
        h_gap = 90.0

        def subtree_height(nid: str) -> float:
            node = self.scene.nodes[nid]
            ch_list = children_map.get(nid, [])
            if not ch_list:
                return node.rect().height()
            total = sum(subtree_height(c.node_id) for c in ch_list) + v_gap * (len(ch_list) - 1)
            return max(node.rect().height(), total)

        def place_subtree(nid: str, x_center: float, y_center: float):
            node = self.scene.nodes[nid]
            node._suppress_move_notify = True
            node.setPos(x_center, y_center)
            node._suppress_move_notify = False

            ch_list = children_map.get(nid, [])
            if not ch_list:
                return
            total_h = sum(subtree_height(c.node_id) for c in ch_list) + v_gap * (len(ch_list) - 1)
            curr_y = y_center - total_h / 2.0
            for c in ch_list:
                ch_h = subtree_height(c.node_id)
                child_y = curr_y + ch_h / 2.0
                child_x = x_center + node.rect().width() / 2.0 + h_gap + c.rect().width() / 2.0
                place_subtree(c.node_id, child_x, child_y)
                curr_y += ch_h + v_gap

        place_subtree(root.node_id, 0.0, 0.0)
        self.scene.update_connections()
        self._center_and_fit_map()
        self._push_undo_snapshot()

    def _apply_radial_layout(self):
        """Organiza las ramas principales en 360 grados alrededor del nodo central (estilo XMind)."""
        root, children_map = self._get_root_and_children_map()
        if not root:
            return

        root._suppress_move_notify = True
        root.setPos(0.0, 0.0)
        root._suppress_move_notify = False

        lvl1 = children_map.get(root.node_id, [])
        if not lvl1:
            self.scene.update_connections()
            return

        radius_1 = 240.0
        count_1 = len(lvl1)
        for i, ch in enumerate(lvl1):
            angle = (2.0 * math.pi * i) / count_1
            cx = math.cos(angle) * radius_1
            cy = math.sin(angle) * radius_1
            ch._suppress_move_notify = True
            ch.setPos(cx, cy)
            ch._suppress_move_notify = False

            # Subramas hacia afuera según el hemisferio
            direction = 1.0 if cx >= 0 else -1.0
            sub_list = children_map.get(ch.node_id, [])
            for j, sub in enumerate(sub_list):
                offset_y = (j - (len(sub_list) - 1) / 2.0) * 68.0
                sx = cx + direction * 210.0
                sy = cy + offset_y
                sub._suppress_move_notify = True
                sub.setPos(sx, sy)
                sub._suppress_move_notify = False

                for k, leaf in enumerate(children_map.get(sub.node_id, [])):
                    leaf._suppress_move_notify = True
                    leaf.setPos(sx + direction * 190.0, sy + (k - 0.5) * 58.0)
                    leaf._suppress_move_notify = False

        self.scene.update_connections()
        self._center_and_fit_map()
        self._push_undo_snapshot()

    def _apply_org_chart_layout(self):
        """Organiza todos los nodos en formato Organigrama Vertical (de arriba hacia abajo)."""
        root, children_map = self._get_root_and_children_map()
        if not root:
            return

        h_gap = 36.0
        v_gap = 95.0

        def subtree_width(nid: str) -> float:
            node = self.scene.nodes[nid]
            ch_list = children_map.get(nid, [])
            if not ch_list:
                return node.rect().width()
            total = sum(subtree_width(c.node_id) for c in ch_list) + h_gap * (len(ch_list) - 1)
            return max(node.rect().width(), total)

        def place_org(nid: str, x_center: float, y_center: float):
            node = self.scene.nodes[nid]
            node._suppress_move_notify = True
            node.setPos(x_center, y_center)
            node._suppress_move_notify = False

            ch_list = children_map.get(nid, [])
            if not ch_list:
                return
            total_w = sum(subtree_width(c.node_id) for c in ch_list) + h_gap * (len(ch_list) - 1)
            curr_x = x_center - total_w / 2.0
            for c in ch_list:
                cw = subtree_width(c.node_id)
                child_x = curr_x + cw / 2.0
                child_y = y_center + node.rect().height() / 2.0 + v_gap + c.rect().height() / 2.0
                place_org(c.node_id, child_x, child_y)
                curr_x += cw + h_gap

        place_org(root.node_id, 0.0, 0.0)
        self.scene.update_connections()
        self._center_and_fit_map()
        self._push_undo_snapshot()

    # =========================================================================
    # CONTROLES DE VISTA, MENÚ CONTEXTUAL, BÚSQUEDA Y EXPORTACIÓN
    # =========================================================================

    def _center_and_fit_map(self):
        if not self.scene.nodes:
            return
        bounds = QRectF()
        for node in self.scene.nodes.values():
            bounds = bounds.united(node.sceneBoundingRect())
        bounds.adjust(-80, -80, 80, 80)
        self.view.centerOn(bounds.center())

    def _toggle_grid(self):
        self.scene.show_grid = self.btn_grid.isChecked()
        self.scene.update()

    def _toggle_outline_panel(self):
        self._outline_visible = self.btn_outline.isChecked()
        self.outline_frame.setVisible(self._outline_visible)

    def _on_view_zoom_changed(self, percent: int):
        self.zoom_slider.blockSignals(True)
        self.zoom_slider.setValue(percent)
        self.zoom_slider.blockSignals(False)
        self.lbl_zoom_val.setText(f"{percent}%")

    def _toggle_search_bar(self, force_state=None):
        vis = force_state if isinstance(force_state, bool) else not self.search_bar.isVisible()
        self.search_bar.setVisible(vis)
        self.btn_search.setChecked(vis)
        if vis:
            self.txt_search.setFocus()
            self.txt_search.selectAll()

    def _find_next_node(self):
        q = self.txt_search.text().strip().lower()
        if not q:
            return
        matches = [
            n for n in self.scene.nodes.values()
            if q in n.title.lower() or q in n.note.lower() or q in n.badge.lower()
        ]
        if not matches:
            self.lbl_search_info.setText("Sin coincidencias")
            return
        curr = self._get_selected_node()
        idx = (matches.index(curr) + 1) % len(matches) if curr in matches else 0
        target = matches[idx]
        self.scene.clearSelection()
        target.setSelected(True)
        self.view.centerOn(target)
        self.lbl_search_info.setText(f"{idx + 1} de {len(matches)}")

    def _show_canvas_context_menu(self, pos: QPoint):
        scene_pos = self.view.mapToScene(pos)
        item = self.scene.itemAt(scene_pos, self.view.transform())
        while item and not isinstance(item, MindMapNodeItem):
            item = item.parentItem()

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; font-size: 11px; }
            QMenu::item { padding: 5px 16px; }
            QMenu::item:selected { background-color: #DBEAFE; color: #1D4ED8; }
        """)

        if isinstance(item, MindMapNodeItem):
            self.scene.clearSelection()
            item.setSelected(True)
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["add_child"], 14), "Agregar Subnodo / Rama (Tab)", self._add_child_node)
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["add_sibling"], 14), "Agregar Nodo Hermano (Enter)", self._add_sibling_node)
            menu.addSeparator()
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["edit_text"], 14), "Editar Título (F2)", self._edit_node_text)
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["note"], 14), "Nota Técnica e Insignia...", self._edit_node_note_dialog)
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["palette"], 14), "Cambiar Color...", self._change_node_color)
            menu.addSeparator()
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["delete"], 14), "Eliminar Nodo (Supr)", self._delete_node)
        else:
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["add_child"], 14), "Agregar Rama al Mapa", self._add_child_node)
            menu.addSeparator()
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["layout_tree_h"], 14), "Auto-organizar: Árbol Horizontal", self._apply_horizontal_tree_layout)
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["layout_radial"], 14), "Auto-organizar: Mapa Radial 360°", self._apply_radial_layout)
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["layout_org"], 14), "Auto-organizar: Organigrama Vertical", self._apply_org_chart_layout)
            menu.addSeparator()
            menu.addAction(make_mindmap_svg_icon(MINDMAP_SVG_ICONS["center_view"], 14), "Centrar Mapa", self._center_and_fit_map)

        menu.exec(self.view.viewport().mapToGlobal(pos))

    def _export_map_dialog(self):
        self._ensure_storage_dir()
        safe_name = "".join([c for c in self.item_calc.get("name", "mapa_mental") if c.isalnum() or c in (" ", "_", "-")]).strip().replace(" ", "_") or "mapa_mental"
        default_path = os.path.join(self.storage_dir, f"{safe_name}.png")
        filepath, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Exportar Mapa Mental",
            default_path,
            "Imagen PNG (*.png);;Documento PDF (*.pdf)"
        )
        if not filepath:
            return

        try:
            bounds = QRectF()
            for node in self.scene.nodes.values():
                bounds = bounds.united(node.sceneBoundingRect())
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
                printer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.Letter), QPageLayout.Orientation.Landscape, QMarginsF(10, 10, 10, 10)))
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
                theme = MINDMAP_THEMES.get(self.scene.theme_name, MINDMAP_THEMES[" Pizarra Oscura"])
                img.fill(QColor(theme["bg"]))
                painter = QPainter(img)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                self.scene.render(painter, QRectF(0, 0, img.width(), img.height()), bounds)
                painter.end()
                img.save(filepath, "PNG")

            QMessageBox.information(self, "Mapa Exportado", f"Mapa mental exportado exitosamente en:\n{filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Error al Exportar", f"No se pudo exportar el mapa mental:\n{e}")

    # =========================================================================
    # PERSISTENCIA Y COMPATIBILIDAD CON ALMACENAMIENTO EXISTENTE (mindmap.json)
    # =========================================================================

    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir, exist_ok=True)

    def _load_content(self):
        if not os.path.exists(self.storage_dir):
            self._create_default_map()
            return

        file_path = os.path.join(self.storage_dir, "mindmap.json")
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self._restore_state(data)
            except Exception as e:
                print(f"Error loading mindmap: {e}")
                self._create_default_map()
        else:
            self._create_default_map()

    def _create_default_map(self):
        self.scene.clear_all()
        root_title = self.project_item.get("name", "Idea Principal")
        root = self.scene.add_node("root", root_title, 0, 0, "#89B4FA", None, width=165, height=56, shape="rounded")
        root.setSelected(True)
        self._refresh_outline_and_status()

    def _save_content(self):
        self._ensure_storage_dir()
        try:
            file_path = os.path.join(self.storage_dir, "mindmap.json")
            data = self._serialize_state()
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            QMessageBox.information(self, "Éxito", "Mapa mental guardado correctamente.")
            self.saved.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el mapa mental:\n{str(e)}")
