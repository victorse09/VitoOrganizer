# =============================================================================
# Vito Organizer - Suite de Procesador de Textos Enriquecido (Estilo MS Word / LibreOffice Writer)
# Motor compartido para Laboratorio (Análisis y Proyectos) y Documentos Doki
# =============================================================================

import os
import re
import math
import html
import base64
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QRect, QRectF, QEvent, QPoint, QMarginsF, QTimer, QByteArray
from PyQt6.QtGui import (
    QFont, QColor, QIcon, QPixmap, QPainter, QPen, QBrush, QPalette,
    QTextCharFormat, QTextBlockFormat, QTextCursor, QTextListFormat,
    QTextTableFormat, QTextFrameFormat, QTextLength, QImage, QTextImageFormat,
    QTextDocument, QPageSize, QPageLayout, QGuiApplication, QKeySequence,
    QShortcut, QFontDatabase
)
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextEdit,
    QLineEdit, QComboBox, QSplitter, QMessageBox, QFileDialog, QFrame,
    QDialog, QInputDialog, QColorDialog, QSpinBox, QScrollArea, QToolButton,
    QMenu, QApplication, QButtonGroup, QSlider, QCheckBox, QFormLayout
)
from PyQt6.QtPrintSupport import QPrinter

from tools.math_renderer import (
    MathRichTextEdit, FormulaDialog, latex_to_base64_img_tag,
    convert_math_to_rendered_html, has_math_formulas
)


def make_svg_icon(svg_xml: str, size: int = 18) -> QIcon:
    """Renderiza una cadena XML SVG nítida en un QIcon sin usar emojis."""
    try:
        renderer = QSvgRenderer(QByteArray(svg_xml.encode('utf-8')))
        pix = QPixmap(size, size)
        pix.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        renderer.render(painter)
        painter.end()
        return QIcon(pix)
    except Exception:
        return QIcon()


def make_file_svg_icon(icon_path: str, color_hex: str = "#1E293B", size: int = 18) -> QIcon:
    """Carga un archivo SVG de resources/icons y aplica el color especificado."""
    if not os.path.exists(icon_path):
        return QIcon()
    try:
        with open(icon_path, 'r', encoding='utf-8') as f:
            content = f.read()
        content = re.sub(r'stroke="(?!none)[^"]+"', f'stroke="{color_hex}"', content, flags=re.IGNORECASE)
        content = re.sub(r'stroke:\s*(?!none)[^;"]+', f'stroke:{color_hex}', content, flags=re.IGNORECASE)
        content = re.sub(r'fill="(?!none)[^"]+"', f'fill="{color_hex}"', content, flags=re.IGNORECASE)
        content = re.sub(r'fill:\s*(?!none)[^;"]+', f'fill:{color_hex}', content, flags=re.IGNORECASE)
        return make_svg_icon(content, size=size)
    except Exception:
        return QIcon(icon_path)


# Catálogo de iconos SVG vectoriales limpios para la barra de herramientas Word/Writer
WORD_SVG_ICONS = {
    "undo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg>""",
    "redo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3l3 2.7"/></svg>""",
    "highlight": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 11-6 6v3h9l3-3"/><path d="m22 12-4.6 4.6a2 2 0 0 1-2.8 0l-5.2-5.2a2 2 0 0 1 0-2.8L14 4"/><rect x="3" y="20" width="18" height="3" rx="1" fill="#FACC15" stroke="none"/></svg>""",
    "clear_format": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7V4h16v3"/><path d="M5 20h6"/><path d="M13 4 8 20"/><path d="m15 15 5 5"/><path d="m20 15-5 5"/></svg>""",
    "align_left": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="15" y2="12"/><line x1="3" y1="18" x2="18" y2="18"/></svg>""",
    "align_center": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="6" y1="12" x2="18" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/></svg>""",
    "align_right": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="9" y1="12" x2="21" y2="12"/><line x1="6" y1="18" x2="21" y2="18"/></svg>""",
    "align_justify": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>""",
    "bullet_list": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><circle cx="4" cy="6" r="1.5" fill="#1E293B"/><circle cx="4" cy="12" r="1.5" fill="#1E293B"/><circle cx="4" cy="18" r="1.5" fill="#1E293B"/><line x1="9" y1="6" x2="21" y2="6"/><line x1="9" y1="12" x2="21" y2="12"/><line x1="9" y1="18" x2="21" y2="18"/></svg>""",
    "number_list": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="10" y1="6" x2="21" y2="6"/><line x1="10" y1="12" x2="21" y2="12"/><line x1="10" y1="18" x2="21" y2="18"/><path d="M4 6h1v4"/><path d="M4 10h2"/><path d="M6 18H4c0-1 2-2 2-3s-1-1.5-2-1"/></svg>""",
    "checklist": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="6" height="6" rx="1"/><path d="m4.5 7 1.5 1.5 2.5-2.5"/><line x1="13" y1="7" x2="21" y2="7"/><rect x="3" y="14" width="6" height="6" rx="1"/><line x1="13" y1="17" x2="21" y2="17"/></svg>""",
    "outdent": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="7 8 3 12 7 16"/><line x1="21" y1="6" x2="11" y2="6"/><line x1="21" y1="12" x2="11" y2="12"/><line x1="21" y1="18" x2="11" y2="18"/></svg>""",
    "indent": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 8 7 12 3 16"/><line x1="21" y1="6" x2="11" y2="6"/><line x1="21" y1="12" x2="11" y2="12"/><line x1="21" y1="18" x2="11" y2="18"/></svg>""",
    "table": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="3" y1="15" x2="21" y2="15"/><line x1="9" y1="3" x2="9" y2="21"/><line x1="15" y1="3" x2="15" y2="21"/></svg>""",
    "image": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>""",
    "equation": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 4H6l6 8-6 8h12"/></svg>""",
    "render_math": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h3l2 7 4-14h7"/><path d="m16 12 4 4"/><path d="m20 12-4 4"/></svg>""",
    "code": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/><line x1="14" y1="4" x2="10" y2="20"/></svg>""",
    "callout": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><line x1="12" y1="8" x2="12" y2="11"/><line x1="12" y1="14" x2="12.01" y2="14"/></svg>""",
    "hr": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"><line x1="4" y1="6" x2="20" y2="6" stroke="#94A3B8" stroke-dasharray="2 2"/><line x1="2" y1="12" x2="22" y2="12" stroke-width="2.5"/><line x1="4" y1="18" x2="20" y2="18" stroke="#94A3B8" stroke-dasharray="2 2"/></svg>""",
    "page_break": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9V3h12v6"/><path d="M6 15v6h12v-6"/><line x1="2" y1="12" x2="22" y2="12" stroke="#2563EB" stroke-dasharray="3 3"/></svg>""",
    "search": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>""",
}


# =============================================================================
# 1. REGLA HORIZONTAL INTERACTIVA (WordHorizontalRuler)
# =============================================================================

class WordHorizontalRuler(QWidget):
    """
    Regla horizontal estilo MS Word / LibreOffice Writer con marcas en centímetros,
    zonas de margen grises e indicadores de margen izquierdo y derecho.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(24)
        self.page_width_px = 794
        self.margin_left_px = 75
        self.margin_right_px = 75
        self.zoom_factor = 1.0

    def set_metrics(self, page_width_px: int, margin_left_px: int, margin_right_px: int, zoom: float = 1.0):
        self.page_width_px = max(200, int(page_width_px))
        self.margin_left_px = max(10, int(margin_left_px))
        self.margin_right_px = max(10, int(margin_right_px))
        self.zoom_factor = max(0.5, min(2.0, zoom))
        self.setFixedWidth(int(self.page_width_px * self.zoom_factor))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        w = self.width()
        h = self.height()
        ml = int(self.margin_left_px * self.zoom_factor)
        mr = int(self.margin_right_px * self.zoom_factor)

        # Fondo general (zona de márgenes en gris estilo Word)
        painter.fillRect(0, 0, w, h, QColor("#CFD8DC"))

        # Zona activa de escritura en blanco
        active_w = max(20, w - ml - mr)
        painter.fillRect(ml, 3, active_w, h - 6, QColor("#FFFFFF"))

        # Borde inferior de la regla
        painter.setPen(QPen(QColor("#90A4AE"), 1))
        painter.drawLine(0, h - 1, w, h - 1)
        painter.drawLine(ml, 0, ml, h)
        painter.drawLine(w - mr, 0, w - mr, h)

        # Marcas en centímetros (aprox 37.8 px por cm a 96 DPI * zoom)
        px_per_cm = 37.795 * self.zoom_factor
        px_per_mm = px_per_cm / 10.0

        font = QFont("Segoe UI", 7, QFont.Weight.Bold)
        painter.setFont(font)

        # Dibujar desde el margen izquierdo hacia la derecha
        max_cm = int(w / px_per_cm) + 2
        for cm in range(-5, max_cm):
            x_cm = ml + int(cm * px_per_cm)
            if 0 <= x_cm <= w:
                # Marca de centímetro
                painter.setPen(QPen(QColor("#455A64"), 1))
                painter.drawLine(x_cm, h - 7, x_cm, h - 1)
                if cm != 0 and 10 <= x_cm <= w - 12:
                    txt = str(abs(cm))
                    painter.setPen(QColor("#37474F"))
                    painter.drawText(x_cm - 6, 2, 12, 11, Qt.AlignmentFlag.AlignCenter, txt)

            # Sub-marcas de milímetros (2.5mm y 5mm)
            for mm in range(1, 10):
                x_mm = ml + int((cm * 10 + mm) * px_per_mm)
                if 0 <= x_mm <= w:
                    painter.setPen(QPen(QColor("#78909C"), 1))
                    if mm == 5:
                        painter.drawLine(x_mm, h - 5, x_mm, h - 1)
                    elif mm in (2, 8):
                        painter.drawLine(x_mm, h - 3, x_mm, h - 1)

        # Triángulos indicadores de sangría/margen (estilo Word)
        painter.setBrush(QBrush(QColor("#546E7A")))
        painter.setPen(QPen(QColor("#263238"), 1))
        # Indicador izquierdo
        from PyQt6.QtGui import QPolygon
        poly_left = QPolygon([QPoint(ml - 4, 2), QPoint(ml + 4, 2), QPoint(ml, 8)])
        painter.drawPolygon(poly_left)
        poly_left_bot = QPolygon([QPoint(ml - 4, h - 2), QPoint(ml + 4, h - 2), QPoint(ml, h - 8)])
        painter.drawPolygon(poly_left_bot)

        # Indicador derecho
        rx = w - mr
        poly_right = QPolygon([QPoint(rx - 4, h - 2), QPoint(rx + 4, h - 2), QPoint(rx, h - 8)])
        painter.drawPolygon(poly_right)

        painter.end()


# =============================================================================
# 2. LIENZO DE HOJA DE PAPEL FÍSICA (WordPaperTextEdit)
# =============================================================================

class WordPaperTextEdit(MathRichTextEdit):
    """
    Lienzo de edición de documentos que hereda de MathRichTextEdit (pegado inteligente
    de fórmulas LaTeX) y simula hojas físicas de papel al estilo MS Word / LibreOffice Writer,
    con sombra proyectada, saltos de página visuales, encabezados de paginación y alto rendimiento.
    """
    zoom_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.page_height = 1056
        self.page_width = 816
        self.margin_px = 75
        self.zoom_factor = 1.0
        self.total_pages = 1

    def scrollContentsBy(self, dx: int, dy: int):
        # Mantener siempre el origen vertical del documento en 0 dentro del QTextEdit
        # para que todo el desplazamiento ocurra en el QScrollArea externo y las divisiones
        # de página coincidan exactamente con las hojas físicas.
        if self.verticalScrollBar().value() != 0:
            self.verticalScrollBar().setValue(0)
        super().scrollContentsBy(dx, 0)

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = 10 if event.angleDelta().y() > 0 else -10
            self.zoom_requested.emit(delta)
            event.accept()
            return
        # Delegar el scroll vertical al QScrollArea contenedor para desplazamiento fluido
        event.ignore()

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.page_height <= 0:
            return
        scaled_page_h = max(200, int(self.page_height * self.zoom_factor))
        scaled_m = max(16, int(self.margin_px * self.zoom_factor))

        total_pages = max(self.total_pages, math.ceil(self.height() / scaled_page_h))

        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        vp_width = self.viewport().width()

        # Marcas sutiles de esquina de margen (estilo LibreOffice Writer / Word) en cada hoja
        crop_len = 10
        crop_pen = QPen(QColor("#CBD5E1"), 1)

        for p_i in range(total_pages):
            page_top = p_i * scaled_page_h
            page_bot = (p_i + 1) * scaled_page_h
            painter.setPen(crop_pen)

            # Esquina superior izquierda
            painter.drawLine(scaled_m - crop_len, page_top + scaled_m, scaled_m, page_top + scaled_m)
            painter.drawLine(scaled_m, page_top + scaled_m - crop_len, scaled_m, page_top + scaled_m)
            # Esquina superior derecha
            rx = vp_width - scaled_m
            painter.drawLine(rx, page_top + scaled_m, rx + crop_len, page_top + scaled_m)
            painter.drawLine(rx, page_top + scaled_m - crop_len, rx, page_top + scaled_m)
            # Esquina inferior izquierda
            by_m = page_bot - scaled_m
            painter.drawLine(scaled_m - crop_len, by_m, scaled_m, by_m)
            painter.drawLine(scaled_m, by_m, scaled_m, by_m + crop_len)
            # Esquina inferior derecha
            painter.drawLine(rx, by_m, rx + crop_len, by_m)
            painter.drawLine(rx, by_m, rx, by_m + crop_len)

            # Etiqueta de numeración de hoja en la esquina superior derecha
            if total_pages > 1:
                badge_w, badge_h = 98, 18
                bx = vp_width - badge_w - 14
                by = page_top + (14 if p_i > 0 else 8)
                painter.setBrush(QBrush(QColor("#F1F5F9")))
                painter.setPen(QPen(QColor("#CBD5E1"), 1))
                painter.drawRoundedRect(bx, by, badge_w, badge_h, 4, 4)

                font = QFont("Segoe UI", 8, QFont.Weight.Bold)
                painter.setFont(font)
                painter.setPen(QColor("#475569"))
                painter.drawText(
                    bx, by, badge_w, badge_h,
                    Qt.AlignmentFlag.AlignCenter,
                    f"Página {p_i + 1} de {total_pages}"
                )

        # Dibujar las separaciones físicas entre páginas contiguas (brecha gris de escritorio)
        if total_pages > 1:
            band_h = 22
            half_b = band_h // 2
            for page_idx in range(1, total_pages):
                y = page_idx * scaled_page_h

                # Banda de escritorio gris oscuro de ancho completo entre la hoja N y N+1
                painter.fillRect(0, y - half_b, vp_width, band_h, QColor("#525659"))

                # Sombra inferior proyectada por la hoja superior
                painter.fillRect(0, y - half_b, vp_width, 4, QColor(0, 0, 0, 75))
                painter.fillRect(0, y - half_b + 4, vp_width, 2, QColor(0, 0, 0, 30))

                # Sombra sutil sobre el borde superior de la nueva hoja
                painter.fillRect(0, y + half_b - 2, vp_width, 2, QColor(0, 0, 0, 35))

                # Bordes físicos superior e inferior de cada hoja
                painter.setPen(QPen(QColor("#334155"), 1))
                painter.drawLine(0, y - half_b, vp_width, y - half_b)
                painter.drawLine(0, y + half_b, vp_width, y + half_b)

        painter.end()


# =============================================================================
# 3. DIÁLOGOS AUXILIARES DE PROCESADOR DE TEXTO
# =============================================================================

class WordCodeSnippetDialog(QDialog):
    """Diálogo interactivo para insertar fragmentos de código con estilo de bloque técnico."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Insertar Bloque de Código")
        self.setMinimumWidth(560)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel { color: #CDD6F4; font-weight: bold; font-size: 12px; }
            QLineEdit, QComboBox { background-color: #181825; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 4px 8px; font-size: 11px; }
            QTextEdit { background-color: #181825; color: #A6E3A1; font-family: 'Consolas', 'Fira Code', 'Courier New', monospace; font-size: 12px; border: 1px solid #45475A; border-radius: 4px; padding: 8px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 6px 14px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; color: #FFFFFF; }
            QPushButton#btnInsert { background-color: #2E7D32; color: #FFFFFF; border: none; }
            QPushButton#btnInsert:hover { background-color: #1B5E20; }
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        top_row = QHBoxLayout()
        top_row.addWidget(QLabel("Lenguaje:"))
        self.cb_lang = QComboBox()
        self.cb_lang.setEditable(True)
        self.cb_lang.addItems(["Python", "C / C++", "Arduino", "JavaScript", "HTML / CSS", "Bash / Shell", "SQL", "JSON", "Pascal", "BASIC", "Texto Plano"])
        self.cb_lang.setMinimumWidth(160)
        top_row.addWidget(self.cb_lang)
        top_row.addStretch()
        layout.addLayout(top_row)

        layout.addWidget(QLabel("Código:"))
        self.txt_code = QTextEdit()
        self.txt_code.setPlaceholderText("// Pega o escribe aquí el código...")
        self.txt_code.setMinimumHeight(220)
        layout.addWidget(self.txt_code)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_insert = QPushButton("Insertar Código")
        btn_insert.setObjectName("btnInsert")
        btn_insert.clicked.connect(self._validate_and_accept)
        btn_row.addWidget(btn_insert)
        layout.addLayout(btn_row)

    def _validate_and_accept(self):
        if not self.txt_code.toPlainText().strip():
            QMessageBox.warning(self, "Código Vacío", "Por favor ingresa o pega el código a insertar.")
            return
        self.accept()

    def get_html(self) -> str:
        lang = self.cb_lang.currentText().strip()
        code_text = self.txt_code.toPlainText()
        escaped_code = html.escape(code_text).replace("\n", "<br>").replace("  ", "&nbsp;&nbsp;")

        header_row = ""
        if lang and lang != "Texto Plano":
            header_row = (
                f'<tr><td style="background-color: #181825; color: #CBA6F7; font-family: \'Segoe UI\', sans-serif; '
                f'font-size: 9pt; font-weight: bold; padding: 4px 12px; border-bottom: 1px solid #313244;">'
                f'Código ({html.escape(lang)})</td></tr>'
            )

        return (
            f'<table width="100%" cellspacing="0" cellpadding="0" style="border-collapse: collapse; margin: 10px 0; border: 1px solid #313244;">'
            f'{header_row}'
            f'<tr><td style="background-color: #1E1E2E; color: #A6E3A1; font-family: \'Consolas\', \'Courier New\', monospace; '
            f'font-size: 10pt; padding: 10px 14px; line-height: 1.4;">{escaped_code}</td></tr>'
            f'</table><p><br></p>'
        )


class WordImagePropertiesDialog(QDialog):
    """Diálogo para configurar tamaño, alineación y leyenda de una imagen en el documento."""
    def __init__(self, current_width=450, current_align="center", max_allowed_width=700, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Propiedades y Tamaño de Imagen")
        self.setMinimumWidth(420)
        self.max_allowed_width = max_allowed_width
        self.selected_width = int(current_width) if current_width and current_width > 0 else 450
        self.selected_align = current_align or "center"

        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel { color: #CDD6F4; font-size: 12px; }
            QSpinBox, QComboBox, QLineEdit { background-color: #181825; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 4px 8px; font-size: 11px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 5px 12px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; color: #FFFFFF; }
            QPushButton#btnApply { background-color: #1565C0; color: #FFFFFF; border: none; }
            QPushButton#btnApply:hover { background-color: #0D47A1; }
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        align_layout = QHBoxLayout()
        align_layout.addWidget(QLabel("<b>Alineación en la hoja:</b>"))
        self.cb_align = QComboBox()
        self.cb_align.addItem("Izquierda", "left")
        self.cb_align.addItem("Centro", "center")
        self.cb_align.addItem("Derecha", "right")
        idx = self.cb_align.findData(self.selected_align)
        if idx >= 0:
            self.cb_align.setCurrentIndex(idx)
        align_layout.addWidget(self.cb_align)
        layout.addLayout(align_layout)

        size_box = QFrame()
        size_box.setStyleSheet("QFrame { background-color: #181825; border: 1px solid #313244; border-radius: 6px; padding: 10px; }")
        sb_layout = QVBoxLayout(size_box)
        sb_layout.setSpacing(8)
        sb_layout.addWidget(QLabel("<b>Tamaño / Escala de Imagen:</b>"))

        btn_preset_row = QHBoxLayout()
        btn_preset_row.setSpacing(6)
        presets = [
            ("25%", int(self.max_allowed_width * 0.25)),
            ("50%", int(self.max_allowed_width * 0.50)),
            ("75%", int(self.max_allowed_width * 0.75)),
            ("100%", int(self.max_allowed_width))
        ]
        for label, px in presets:
            btn = QPushButton(label)
            btn.clicked.connect(lambda _, p=px: self.spn_width.setValue(p))
            btn_preset_row.addWidget(btn)
        sb_layout.addLayout(btn_preset_row)

        manual_row = QHBoxLayout()
        manual_row.addWidget(QLabel("Ancho en píxeles (px):"))
        self.spn_width = QSpinBox()
        self.spn_width.setRange(50, 1400)
        self.spn_width.setSingleStep(25)
        self.spn_width.setValue(min(self.selected_width, self.max_allowed_width))
        manual_row.addWidget(self.spn_width)
        manual_row.addStretch()
        sb_layout.addLayout(manual_row)
        layout.addWidget(size_box)

        cap_row = QHBoxLayout()
        cap_row.addWidget(QLabel("<b>Pie de figura (opcional):</b>"))
        self.txt_caption = QLineEdit()
        self.txt_caption.setPlaceholderText("Ej: Figura 1. Diagrama o resultado experimental...")
        cap_row.addWidget(self.txt_caption, 1)
        layout.addLayout(cap_row)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_apply = QPushButton("Aplicar")
        btn_apply.setObjectName("btnApply")
        btn_apply.clicked.connect(self.accept)
        btn_row.addWidget(btn_apply)
        layout.addLayout(btn_row)

    def get_settings(self) -> tuple:
        return self.spn_width.value(), self.cb_align.currentData(), self.txt_caption.text().strip()


class WordInsertTableDialog(QDialog):
    """Diálogo estilo MS Word / Writer para insertar tablas con configuración de encabezados y estilo."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Insertar Tabla")
        self.setMinimumWidth(360)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel, QCheckBox { color: #CDD6F4; font-size: 12px; }
            QSpinBox, QComboBox { background-color: #181825; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 4px 8px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 6px 14px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; color: #FFFFFF; }
            QPushButton#btnOk { background-color: #1565C0; color: #FFFFFF; border: none; }
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        form = QFormLayout()
        self.spn_rows = QSpinBox()
        self.spn_rows.setRange(1, 60)
        self.spn_rows.setValue(4)
        form.addRow("Número de filas:", self.spn_rows)

        self.spn_cols = QSpinBox()
        self.spn_cols.setRange(1, 15)
        self.spn_cols.setValue(3)
        form.addRow("Número de columnas:", self.spn_cols)

        self.cb_style = QComboBox()
        self.cb_style.addItems([
            "Profesional Azul (Encabezado Azul)",
            "Clásica Gris (Encabezado Gris)",
            "Científica Verde (Encabezado Verde)",
            "Cuadrícula Simple (Blanco y Negro)"
        ])
        form.addRow("Estilo de tabla:", self.cb_style)
        layout.addLayout(form)

        self.chk_header = QCheckBox("Incluir fila de encabezado destacada")
        self.chk_header.setChecked(True)
        layout.addWidget(self.chk_header)

        btn_box = QHBoxLayout()
        btn_box.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_ok = QPushButton("Insertar Tabla")
        btn_ok.setObjectName("btnOk")
        btn_ok.clicked.connect(self.accept)
        btn_box.addWidget(btn_cancel)
        btn_box.addWidget(btn_ok)
        layout.addLayout(btn_box)


# =============================================================================
# 4. WIDGET PRINCIPAL DE PROCESADOR DE DOCUMENTOS (WordDocumentProcessorWidget)
# =============================================================================

class WordDocumentProcessorWidget(QWidget):
    """
    Procesador de documentos enriquecidos estilo MS Word / LibreOffice Writer.
    Incluye:
    - Cinta de opciones (Ribbon) de alta densidad y claridad visual
    - Regla horizontal interactiva graduada en centímetros
    - Lienzo de hoja física real (Carta, Oficio, A4, A3, A5) sobre escritorio con sombra
    - Selector de estilos rápidos (Normal, Título 1, Título 2, Título 3, Subtítulo, Cita, Código)
    - Selector de familias tipográficas reales, tamaños, colores, resaltado, subíndice/superíndice
    - Alineación, interlineado, sangrías, listas con viñetas/numeradas
    - Gestión avanzada de tablas (insertar/eliminar filas y columnas con clic derecho), imágenes, cajas de aviso, fórmulas LaTeX y bloques de código
    - Panel de Buscar y Reemplazar (Ctrl+F)
    - Barra de estado inferior con contador de páginas, palabras, caracteres y control de Zoom (50% - 200%)
    - Alto rendimiento con debounce en el cálculo de paginación.
    """
    content_changed = pyqtSignal()
    save_requested = pyqtSignal()

    def __init__(self, parent=None, compact_mode: bool = False):
        super().__init__(parent)
        self.compact_mode = compact_mode
        self.icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'resources', 'icons')
        self.images_cache = {}  # { 'images/filename.png': bytes } para contenedores Doki
        self.local_storage_dir = None  # Directorio opcional en disco para guardar imágenes

        self._base_page_w = 816
        self._base_page_h = 1056
        self._margin_px = 75
        self._zoom_percent = 100
        self._total_pages = 1
        self._current_page = 1
        self._updating_format_ui = False

        # Timer con debounce para evitar bloqueos al escribir documentos largos
        self._pagination_timer = QTimer(self)
        self._pagination_timer.setSingleShot(True)
        self._pagination_timer.setInterval(120)
        self._pagination_timer.timeout.connect(self._recalculate_pages_and_status)

        self._setup_ui()
        self._setup_shortcuts()
        self._update_paper_geometry()

    def set_storage_dir(self, directory_path: str):
        """Establece el directorio local para copiar imágenes adjuntas si aplica."""
        self.local_storage_dir = directory_path

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ─────────────────────────────────────────────────────────────────────
        # 1. CINTA DE HERRAMIENTAS ESTILO MS WORD / LIBREOFFICE WRITER (Ribbon)
        # ─────────────────────────────────────────────────────────────────────
        self.ribbon_frame = QFrame()
        self.ribbon_frame.setObjectName("wordRibbonFrame")
        self.ribbon_frame.setStyleSheet("""
            QFrame#wordRibbonFrame {
                background-color: #F3F4F6;
                border-bottom: 1px solid #CBD5E1;
            }
            QLabel {
                color: #334155;
                font-size: 11px;
                background: transparent;
                border: none;
            }
            QToolButton, QPushButton {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 3px 7px;
                font-size: 11px;
                font-weight: 600;
            }
            QToolButton:hover, QPushButton:hover {
                background-color: #E2E8F0;
                border-color: #94A3B8;
            }
            QToolButton:checked, QPushButton:checked {
                background-color: #DBEAFE;
                color: #1D4ED8;
                border-color: #3B82F6;
            }
            QComboBox {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 11px;
                font-weight: 600;
            }
            QComboBox:hover {
                border-color: #64748B;
            }
            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #1E293B;
                selection-background-color: #DBEAFE;
                selection-color: #1D4ED8;
                border: 1px solid #CBD5E1;
            }
        """)
        ribbon_layout = QVBoxLayout(self.ribbon_frame)
        ribbon_layout.setContentsMargins(8, 5, 8, 5)
        ribbon_layout.setSpacing(4)

        # --- FILA 1 DE LA CINTA: Portapapeles, Deshacer/Rehacer, Estilos, Fuente, Tamaño, Formato ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)

        # Deshacer / Rehacer con iconos SVG
        self.btn_undo = QPushButton()
        self.btn_undo.setIcon(make_svg_icon(WORD_SVG_ICONS["undo"], 16))
        self.btn_undo.setIconSize(QSize(16, 16))
        self.btn_undo.setToolTip("Deshacer (Ctrl+Z)")
        self.btn_undo.setFixedSize(28, 26)
        self.btn_undo.clicked.connect(lambda: self.editor.undo())
        row1.addWidget(self.btn_undo)

        self.btn_redo = QPushButton()
        self.btn_redo.setIcon(make_svg_icon(WORD_SVG_ICONS["redo"], 16))
        self.btn_redo.setIconSize(QSize(16, 16))
        self.btn_redo.setToolTip("Rehacer (Ctrl+Y)")
        self.btn_redo.setFixedSize(28, 26)
        self.btn_redo.clicked.connect(lambda: self.editor.redo())
        row1.addWidget(self.btn_redo)

        row1.addWidget(self._make_vsep())

        # Selector de Estilo de Párrafo (Normal, Título 1, Título 2, Título 3, Cita...)
        self.cb_style = QComboBox()
        self.cb_style.setToolTip("Estilo de párrafo rápido (MS Word / Writer)")
        self.cb_style.addItems([
            "Párrafo Normal",
            "Título 1 (Principal)",
            "Título 2 (Sección)",
            "Título 3 (Subsección)",
            "Subtítulo Técnico",
            "Cita / Nota Destacada",
            "Párrafo de Código"
        ])
        self.cb_style.setFixedWidth(145)
        self.cb_style.activated.connect(self._on_paragraph_style_selected)
        row1.addWidget(self.cb_style)

        # Familia de Fuente
        self.cb_font_family = QComboBox()
        self.cb_font_family.setToolTip("Familia tipográfica")
        common_fonts = [
            "Segoe UI", "Arial", "Calibri", "Liberation Sans", "Times New Roman",
            "Liberation Serif", "Georgia", "Verdana", "Tahoma", "Trebuchet MS",
            "Consolas", "Courier New", "Ubuntu", "DejaVu Sans"
        ]
        self.cb_font_family.addItems(common_fonts)
        self.cb_font_family.setCurrentText("Segoe UI")
        self.cb_font_family.setFixedWidth(132)
        self.cb_font_family.textActivated.connect(self._on_font_family_changed)
        row1.addWidget(self.cb_font_family)

        # Tamaño de Fuente
        self.cb_font_size = QComboBox()
        self.cb_font_size.setEditable(True)
        self.cb_font_size.setToolTip("Tamaño de fuente (pt)")
        for sz in [8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 22, 24, 28, 32, 36, 48]:
            self.cb_font_size.addItem(f"{sz} pt", sz)
        self.cb_font_size.setCurrentText("11 pt")
        self.cb_font_size.setFixedWidth(66)
        self.cb_font_size.textActivated.connect(self._on_font_size_changed)
        row1.addWidget(self.cb_font_size)

        row1.addWidget(self._make_vsep())

        # Botones de Formato de Carácter: B, I, U, S, Sub, Sup
        self.btn_bold = QPushButton("N")
        self.btn_bold.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.btn_bold.setCheckable(True)
        self.btn_bold.setFixedSize(26, 26)
        self.btn_bold.setToolTip("Negrita (Ctrl+B)")
        self.btn_bold.clicked.connect(self._toggle_bold)
        row1.addWidget(self.btn_bold)

        self.btn_italic = QPushButton("K")
        self.btn_italic.setFont(QFont("Georgia", 10, QFont.Weight.Bold, italic=True))
        self.btn_italic.setCheckable(True)
        self.btn_italic.setFixedSize(26, 26)
        self.btn_italic.setToolTip("Cursiva (Ctrl+I)")
        self.btn_italic.clicked.connect(self._toggle_italic)
        row1.addWidget(self.btn_italic)

        self.btn_underline = QPushButton("S")
        f_und = QFont("Segoe UI", 10, QFont.Weight.Bold)
        f_und.setUnderline(True)
        self.btn_underline.setFont(f_und)
        self.btn_underline.setCheckable(True)
        self.btn_underline.setFixedSize(26, 26)
        self.btn_underline.setToolTip("Subrayado (Ctrl+U)")
        self.btn_underline.clicked.connect(self._toggle_underline)
        row1.addWidget(self.btn_underline)

        self.btn_strike = QPushButton("ab")
        f_str = QFont("Segoe UI", 9, QFont.Weight.Bold)
        f_str.setStrikeOut(True)
        self.btn_strike.setFont(f_str)
        self.btn_strike.setCheckable(True)
        self.btn_strike.setFixedSize(28, 26)
        self.btn_strike.setToolTip("Tachado")
        self.btn_strike.clicked.connect(self._toggle_strikeout)
        row1.addWidget(self.btn_strike)

        self.btn_sub = QPushButton("X₂")
        self.btn_sub.setCheckable(True)
        self.btn_sub.setFixedSize(28, 26)
        self.btn_sub.setToolTip("Subíndice")
        self.btn_sub.clicked.connect(self._toggle_subscript)
        row1.addWidget(self.btn_sub)

        self.btn_sup = QPushButton("X²")
        self.btn_sup.setCheckable(True)
        self.btn_sup.setFixedSize(28, 26)
        self.btn_sup.setToolTip("Superíndice")
        self.btn_sup.clicked.connect(self._toggle_superscript)
        row1.addWidget(self.btn_sup)

        row1.addWidget(self._make_vsep())

        # Color de Fuente, Resaltado y Limpiar formato
        self.btn_text_color = QPushButton("A")
        self.btn_text_color.setFixedSize(28, 26)
        self.btn_text_color.setStyleSheet("QPushButton { font-weight: bold; color: #D32F2F; border-bottom: 3px solid #D32F2F; }")
        self.btn_text_color.setToolTip("Color de fuente")
        self.btn_text_color.clicked.connect(self._choose_text_color)
        row1.addWidget(self.btn_text_color)

        self.btn_highlight = QPushButton()
        self.btn_highlight.setIcon(make_svg_icon(WORD_SVG_ICONS["highlight"], 16))
        self.btn_highlight.setIconSize(QSize(16, 16))
        self.btn_highlight.setFixedSize(28, 26)
        self.btn_highlight.setToolTip("Color de resaltado de texto")
        self.btn_highlight.clicked.connect(self._choose_highlight_color)
        row1.addWidget(self.btn_highlight)

        self.btn_clear_fmt = QPushButton()
        self.btn_clear_fmt.setIcon(make_svg_icon(WORD_SVG_ICONS["clear_format"], 16))
        self.btn_clear_fmt.setIconSize(QSize(16, 16))
        self.btn_clear_fmt.setFixedSize(28, 26)
        self.btn_clear_fmt.setToolTip("Limpiar formato de selección")
        self.btn_clear_fmt.clicked.connect(self._clear_formatting)
        row1.addWidget(self.btn_clear_fmt)

        row1.addWidget(self._make_vsep())

        # Alineación de Párrafo con iconos SVG
        self.btn_align_left = QPushButton()
        self.btn_align_left.setIcon(make_svg_icon(WORD_SVG_ICONS["align_left"], 16))
        self.btn_align_left.setIconSize(QSize(16, 16))
        self.btn_align_left.setCheckable(True)
        self.btn_align_left.setFixedSize(28, 26)
        self.btn_align_left.setToolTip("Alinear a la izquierda (Ctrl+L)")
        self.btn_align_left.clicked.connect(lambda: self._set_alignment(Qt.AlignmentFlag.AlignLeft))
        row1.addWidget(self.btn_align_left)

        self.btn_align_center = QPushButton()
        self.btn_align_center.setIcon(make_svg_icon(WORD_SVG_ICONS["align_center"], 16))
        self.btn_align_center.setIconSize(QSize(16, 16))
        self.btn_align_center.setCheckable(True)
        self.btn_align_center.setFixedSize(28, 26)
        self.btn_align_center.setToolTip("Centrar en la hoja (Ctrl+E)")
        self.btn_align_center.clicked.connect(lambda: self._set_alignment(Qt.AlignmentFlag.AlignHCenter))
        row1.addWidget(self.btn_align_center)

        self.btn_align_right = QPushButton()
        self.btn_align_right.setIcon(make_svg_icon(WORD_SVG_ICONS["align_right"], 16))
        self.btn_align_right.setIconSize(QSize(16, 16))
        self.btn_align_right.setCheckable(True)
        self.btn_align_right.setFixedSize(28, 26)
        self.btn_align_right.setToolTip("Alinear a la derecha (Ctrl+R)")
        self.btn_align_right.clicked.connect(lambda: self._set_alignment(Qt.AlignmentFlag.AlignRight))
        row1.addWidget(self.btn_align_right)

        self.btn_align_justify = QPushButton()
        self.btn_align_justify.setIcon(make_svg_icon(WORD_SVG_ICONS["align_justify"], 16))
        self.btn_align_justify.setIconSize(QSize(16, 16))
        self.btn_align_justify.setCheckable(True)
        self.btn_align_justify.setFixedSize(28, 26)
        self.btn_align_justify.setToolTip("Justificar texto (Ctrl+J)")
        self.btn_align_justify.clicked.connect(lambda: self._set_alignment(Qt.AlignmentFlag.AlignJustify))
        row1.addWidget(self.btn_align_justify)

        # Interlineado
        self.cb_line_spacing = QComboBox()
        self.cb_line_spacing.setToolTip("Interlineado de párrafo")
        self.cb_line_spacing.addItem("1.0", 100)
        self.cb_line_spacing.addItem("1.15", 115)
        self.cb_line_spacing.addItem("1.5", 150)
        self.cb_line_spacing.addItem("2.0", 200)
        self.cb_line_spacing.setCurrentIndex(1)
        self.cb_line_spacing.setFixedWidth(58)
        self.cb_line_spacing.currentIndexChanged.connect(self._on_line_spacing_changed)
        row1.addWidget(self.cb_line_spacing)

        row1.addStretch()
        ribbon_layout.addLayout(row1)

        # --- FILA 2 DE LA CINTA: Botones cuadrados con Iconos SVG (Listas, Sangrías, Insertar, Hoja, Buscar) ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)

        # Listas y Sangrías (Solo Iconos SVG, cuadrados 28x26 para alineación perfecta)
        self.btn_bullet = QPushButton()
        self.btn_bullet.setIcon(make_svg_icon(WORD_SVG_ICONS["bullet_list"], 16))
        self.btn_bullet.setIconSize(QSize(16, 16))
        self.btn_bullet.setFixedSize(28, 26)
        self.btn_bullet.setToolTip("Lista con viñetas")
        self.btn_bullet.clicked.connect(self._insert_bullet_list)
        row2.addWidget(self.btn_bullet)

        self.btn_numbered = QPushButton()
        self.btn_numbered.setIcon(make_svg_icon(WORD_SVG_ICONS["number_list"], 16))
        self.btn_numbered.setIconSize(QSize(16, 16))
        self.btn_numbered.setFixedSize(28, 26)
        self.btn_numbered.setToolTip("Lista numerada")
        self.btn_numbered.clicked.connect(self._insert_numbered_list)
        row2.addWidget(self.btn_numbered)

        self.btn_Checklist = QPushButton()
        self.btn_Checklist.setIcon(make_svg_icon(WORD_SVG_ICONS["checklist"], 16))
        self.btn_Checklist.setIconSize(QSize(16, 16))
        self.btn_Checklist.setFixedSize(28, 26)
        self.btn_Checklist.setToolTip("Insertar ítem de lista de verificación (Checklist)")
        self.btn_Checklist.clicked.connect(self._insert_checklist_item)
        row2.addWidget(self.btn_Checklist)

        self.btn_indent_less = QPushButton()
        self.btn_indent_less.setIcon(make_svg_icon(WORD_SVG_ICONS["outdent"], 16))
        self.btn_indent_less.setIconSize(QSize(16, 16))
        self.btn_indent_less.setFixedSize(28, 26)
        self.btn_indent_less.setToolTip("Disminuir sangría")
        self.btn_indent_less.clicked.connect(lambda: self._modify_indent(-1))
        row2.addWidget(self.btn_indent_less)

        self.btn_indent_more = QPushButton()
        self.btn_indent_more.setIcon(make_svg_icon(WORD_SVG_ICONS["indent"], 16))
        self.btn_indent_more.setIconSize(QSize(16, 16))
        self.btn_indent_more.setFixedSize(28, 26)
        self.btn_indent_more.setToolTip("Aumentar sangría")
        self.btn_indent_more.clicked.connect(lambda: self._modify_indent(1))
        row2.addWidget(self.btn_indent_more)

        row2.addWidget(self._make_vsep())

        # Inserción de objetos ricos (Solo Iconos SVG con Tooltips descriptivos)
        self.btn_table = QPushButton()
        self.btn_table.setIcon(make_svg_icon(WORD_SVG_ICONS["table"], 16))
        self.btn_table.setIconSize(QSize(16, 16))
        self.btn_table.setFixedSize(28, 26)
        self.btn_table.setToolTip("Insertar tabla formateada")
        self.btn_table.clicked.connect(self._insert_table_dialog)
        row2.addWidget(self.btn_table)

        self.btn_image = QPushButton()
        self.btn_image.setIcon(make_svg_icon(WORD_SVG_ICONS["image"], 16))
        self.btn_image.setIconSize(QSize(16, 16))
        self.btn_image.setFixedSize(28, 26)
        self.btn_image.setToolTip("Insertar imagen con control de tamaño y pie de figura")
        self.btn_image.clicked.connect(self._insert_image)
        row2.addWidget(self.btn_image)

        self.btn_formula = QPushButton()
        self.btn_formula.setIcon(make_svg_icon(WORD_SVG_ICONS["equation"], 16))
        self.btn_formula.setIconSize(QSize(16, 16))
        self.btn_formula.setFixedSize(28, 26)
        self.btn_formula.setToolTip("Insertar o editar ecuación matemática LaTeX")
        self.btn_formula.clicked.connect(self._insert_formula)
        row2.addWidget(self.btn_formula)

        self.btn_render_math = QPushButton()
        self.btn_render_math.setIcon(make_svg_icon(WORD_SVG_ICONS["render_math"], 16))
        self.btn_render_math.setIconSize(QSize(16, 16))
        self.btn_render_math.setFixedSize(28, 26)
        self.btn_render_math.setToolTip("Convertir fórmulas $...$ o $$...$$ escritas en el documento a gráficos")
        self.btn_render_math.clicked.connect(self._render_all_math)
        row2.addWidget(self.btn_render_math)

        self.btn_code = QPushButton()
        self.btn_code.setIcon(make_svg_icon(WORD_SVG_ICONS["code"], 16))
        self.btn_code.setIconSize(QSize(16, 16))
        self.btn_code.setFixedSize(28, 26)
        self.btn_code.setToolTip("Insertar bloque de código formateado")
        self.btn_code.clicked.connect(self._insert_code_snippet)
        row2.addWidget(self.btn_code)

        # Menú desplegable de Cajas Técnicas / Callouts (Nota, Advertencia, Importante, Tip)
        self.btn_callout = QPushButton()
        self.btn_callout.setIcon(make_svg_icon(WORD_SVG_ICONS["callout"], 16))
        self.btn_callout.setIconSize(QSize(16, 16))
        self.btn_callout.setFixedSize(36, 26)
        self.btn_callout.setToolTip("Insertar caja de nota técnica, consejo o advertencia")
        callout_menu = QMenu(self)
        callout_menu.setStyleSheet("QMenu { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; font-size: 11px; } QMenu::item { padding: 5px 14px; } QMenu::item:selected { background-color: #DBEAFE; color: #1D4ED8; }")
        callout_menu.addAction("Nota Informativa (Azul)", lambda: self._insert_callout("info"))
        callout_menu.addAction("Consejo / Tip Técnico (Verde)", lambda: self._insert_callout("tip"))
        callout_menu.addAction("Advertencia / Precaución (Ámbar)", lambda: self._insert_callout("warning"))
        callout_menu.addAction("Peligro / Crítico (Rojo)", lambda: self._insert_callout("danger"))
        self.btn_callout.setMenu(callout_menu)
        row2.addWidget(self.btn_callout)

        self.btn_hr = QPushButton()
        self.btn_hr.setIcon(make_svg_icon(WORD_SVG_ICONS["hr"], 16))
        self.btn_hr.setIconSize(QSize(16, 16))
        self.btn_hr.setFixedSize(28, 26)
        self.btn_hr.setToolTip("Insertar línea divisoria horizontal")
        self.btn_hr.clicked.connect(self._insert_horizontal_rule)
        row2.addWidget(self.btn_hr)

        self.btn_page_break = QPushButton()
        self.btn_page_break.setIcon(make_svg_icon(WORD_SVG_ICONS["page_break"], 16))
        self.btn_page_break.setIconSize(QSize(16, 16))
        self.btn_page_break.setFixedSize(28, 26)
        self.btn_page_break.setToolTip("Insertar salto de página formal (Ctrl+Enter)")
        self.btn_page_break.clicked.connect(self._insert_page_break)
        row2.addWidget(self.btn_page_break)

        row2.addWidget(self._make_vsep())

        # Configuración física de la hoja (Formato, Orientación, Márgenes con ancho holgado para que no se corte el texto)
        if not self.compact_mode:
            row2.addWidget(QLabel("<b>Hoja:</b>"))
            self.cb_page_format = QComboBox()
            self.cb_page_format.addItems(["Carta", "Oficio", "A4", "A3", "A5"])
            self.cb_page_format.setCurrentText("Carta")
            self.cb_page_format.setFixedWidth(78)
            self.cb_page_format.setToolTip("Tamaño de papel de la hoja")
            self.cb_page_format.currentTextChanged.connect(self._update_paper_geometry)
            row2.addWidget(self.cb_page_format)

            self.cb_orientation = QComboBox()
            self.cb_orientation.addItems(["Vertical", "Horizontal"])
            self.cb_orientation.setFixedWidth(96)
            self.cb_orientation.setToolTip("Orientación de la hoja")
            self.cb_orientation.currentTextChanged.connect(self._update_paper_geometry)
            row2.addWidget(self.cb_orientation)

            self.cb_margins = QComboBox()
            self.cb_margins.addItems(["Margen Normal", "Margen Estrecho", "Margen Ancho"])
            self.cb_margins.setFixedWidth(134)
            self.cb_margins.setToolTip("Márgenes de la hoja")
            self.cb_margins.currentTextChanged.connect(self._update_paper_geometry)
            row2.addWidget(self.cb_margins)
        else:
            self.cb_page_format = QComboBox()
            self.cb_page_format.addItems(["Carta", "Oficio", "A4", "A3", "A5"])
            self.cb_orientation = QComboBox()
            self.cb_orientation.addItems(["Vertical", "Horizontal"])
            self.cb_margins = QComboBox()
            self.cb_margins.addItems(["Margen Normal", "Margen Estrecho", "Margen Ancho"])

        row2.addStretch()

        # Botón Buscar y Reemplazar (Solo Icono SVG)
        self.btn_find = QPushButton()
        self.btn_find.setIcon(make_svg_icon(WORD_SVG_ICONS["search"], 16))
        self.btn_find.setIconSize(QSize(16, 16))
        self.btn_find.setFixedSize(28, 26)
        self.btn_find.setCheckable(True)
        self.btn_find.setToolTip("Buscar y reemplazar en el documento (Ctrl+F)")
        self.btn_find.clicked.connect(self._toggle_search_bar)
        row2.addWidget(self.btn_find)

        ribbon_layout.addLayout(row2)
        main_layout.addWidget(self.ribbon_frame)

        # ─────────────────────────────────────────────────────────────────────
        # 2. BARRA DE BÚSQUEDA Y REEMPLAZO (Oculta por defecto)
        # ─────────────────────────────────────────────────────────────────────
        self.search_bar = QFrame()
        self.search_bar.setVisible(False)
        self.search_bar.setStyleSheet("""
            QFrame { background-color: #E2E8F0; border-bottom: 1px solid #CBD5E1; padding: 3px 8px; }
            QLineEdit { background-color: #FFFFFF; color: #1E293B; border: 1px solid #94A3B8; border-radius: 4px; padding: 3px 8px; font-size: 11px; }
            QPushButton { background-color: #FFFFFF; color: #1E293B; border: 1px solid #94A3B8; border-radius: 4px; padding: 3px 10px; font-size: 11px; font-weight: bold; }
            QPushButton:hover { background-color: #DBEAFE; color: #1D4ED8; }
        """)
        sb_layout = QHBoxLayout(self.search_bar)
        sb_layout.setContentsMargins(6, 2, 6, 2)
        sb_layout.setSpacing(6)

        sb_layout.addWidget(QLabel("<b>Buscar:</b>"))
        self.txt_find = QLineEdit()
        self.txt_find.setPlaceholderText("Texto a buscar...")
        self.txt_find.setMaximumWidth(220)
        self.txt_find.returnPressed.connect(self._find_next)
        sb_layout.addWidget(self.txt_find)

        btn_f_prev = QPushButton("◀ Ant.")
        btn_f_prev.clicked.connect(self._find_prev)
        sb_layout.addWidget(btn_f_prev)

        btn_f_next = QPushButton("Sig. ▶")
        btn_f_next.clicked.connect(self._find_next)
        sb_layout.addWidget(btn_f_next)

        sb_layout.addWidget(QLabel("<b>Reemplazar:</b>"))
        self.txt_replace = QLineEdit()
        self.txt_replace.setPlaceholderText("Reemplazar con...")
        self.txt_replace.setMaximumWidth(200)
        sb_layout.addWidget(self.txt_replace)

        btn_rep_one = QPushButton("Reemplazar")
        btn_rep_one.clicked.connect(self._replace_one)
        sb_layout.addWidget(btn_rep_one)

        btn_rep_all = QPushButton("Reemplazar Todo")
        btn_rep_all.clicked.connect(self._replace_all)
        sb_layout.addWidget(btn_rep_all)

        self.lbl_search_status = QLabel("")
        self.lbl_search_status.setStyleSheet("color: #475569; font-weight: bold;")
        sb_layout.addWidget(self.lbl_search_status)

        sb_layout.addStretch()
        btn_close_s = QPushButton("✕")
        btn_close_s.setFixedWidth(26)
        btn_close_s.clicked.connect(lambda: self._toggle_search_bar(False))
        sb_layout.addWidget(btn_close_s)
        main_layout.addWidget(self.search_bar)

        # ─────────────────────────────────────────────────────────────────────
        # 3. ÁREA DE ESCRITORIO Y HOJA DE PAPEL CON REGLA SUPERIOR
        # ─────────────────────────────────────────────────────────────────────
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        # Fondo gris neutro clásico de procesador de textos (MS Word / LibreOffice Writer)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #525659;
                border: none;
            }
            QScrollBar:vertical {
                background: #3B3E41;
                width: 12px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #90A4AE;
                min-height: 30px;
                border-radius: 5px;
                margin: 2px;
            }
            QScrollBar::handle:vertical:hover {
                background: #B0BEC5;
            }
        """)

        self.desk_container = QWidget()
        self.desk_container.setStyleSheet("background-color: #525659;")
        self.desk_layout = QVBoxLayout(self.desk_container)
        self.desk_layout.setContentsMargins(24, 14, 24, 30)
        self.desk_layout.setSpacing(0)
        self.desk_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        # Regla horizontal graduada sobre la hoja
        self.ruler = WordHorizontalRuler()
        self.desk_layout.addWidget(self.ruler, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.desk_layout.addSpacing(6)

        # Hoja de papel física
        self.editor = WordPaperTextEdit()
        self.editor.setObjectName("wordPaperEditor")
        self.editor.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.editor.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.editor.zoom_requested.connect(self._change_zoom_delta)

        # Paleta clara forzada para garantizar contraste perfecto en temas oscuros
        pal = self.editor.palette()
        pal.setColor(QPalette.ColorRole.Base, QColor("#FFFFFF"))
        pal.setColor(QPalette.ColorRole.Text, QColor("#111111"))
        pal.setColor(QPalette.ColorRole.Window, QColor("#FFFFFF"))
        pal.setColor(QPalette.ColorRole.WindowText, QColor("#111111"))
        pal.setColor(QPalette.ColorRole.Highlight, QColor("#90CAF9"))
        pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#000000"))
        self.editor.setPalette(pal)
        self.editor.viewport().setPalette(pal)

        # Hoja de estilos CSS predeterminada del documento
        self._apply_default_document_stylesheet()

        self.editor.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.editor.customContextMenuRequested.connect(self._show_context_menu)
        self.editor.viewport().installEventFilter(self)

        # Conexiones con debounce para rendimiento fluido
        self.editor.textChanged.connect(self._on_text_changed_debounced)
        self.editor.document().documentLayout().documentSizeChanged.connect(lambda _: self._pagination_timer.start())
        self.editor.cursorPositionChanged.connect(self._on_cursor_position_changed)
        self.scroll_area.verticalScrollBar().valueChanged.connect(self._update_current_page_indicator)

        self.desk_layout.addWidget(self.editor, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.scroll_area.setWidget(self.desk_container)
        main_layout.addWidget(self.scroll_area, 1)

        # ─────────────────────────────────────────────────────────────────────
        # 4. BARRA DE ESTADO INFERIOR (Páginas, Palabras, Caracteres, Zoom)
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

        self.lbl_page_status = QLabel("Página 1 de 1")
        self.lbl_page_status.setStyleSheet("color: #38BDF8; font-weight: bold;")
        st_layout.addWidget(self.lbl_page_status)

        st_layout.addWidget(QLabel("|"))

        self.lbl_word_count = QLabel("Palabras: 0  •  Caracteres: 0")
        st_layout.addWidget(self.lbl_word_count)

        st_layout.addStretch()

        # Controles de vista y zoom
        btn_zoom_out = QPushButton("−")
        btn_zoom_out.setFixedWidth(22)
        btn_zoom_out.setToolTip("Alejar hoja")
        btn_zoom_out.clicked.connect(lambda: self._change_zoom_delta(-10))
        st_layout.addWidget(btn_zoom_out)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(60, 180)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(100)
        self.zoom_slider.setToolTip("Nivel de zoom de la hoja")
        self.zoom_slider.valueChanged.connect(self._on_zoom_slider_changed)
        st_layout.addWidget(self.zoom_slider)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedWidth(22)
        btn_zoom_in.setToolTip("Acercar hoja")
        btn_zoom_in.clicked.connect(lambda: self._change_zoom_delta(10))
        st_layout.addWidget(btn_zoom_in)

        self.lbl_zoom_val = QLabel("100%")
        self.lbl_zoom_val.setFixedWidth(44)
        self.lbl_zoom_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        st_layout.addWidget(self.lbl_zoom_val)

        btn_zoom_reset = QPushButton("100%")
        btn_zoom_reset.setToolTip("Restablecer zoom a 100%")
        btn_zoom_reset.clicked.connect(lambda: self.zoom_slider.setValue(100))
        st_layout.addWidget(btn_zoom_reset)

        main_layout.addWidget(self.status_frame)

    def _make_vsep(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("background-color: #CBD5E1; max-width: 1px; margin: 2px 3px;")
        return sep

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+B"), self.editor, activated=self._toggle_bold)
        QShortcut(QKeySequence("Ctrl+I"), self.editor, activated=self._toggle_italic)
        QShortcut(QKeySequence("Ctrl+U"), self.editor, activated=self._toggle_underline)
        QShortcut(QKeySequence("Ctrl+F"), self, activated=lambda: self._toggle_search_bar(True))
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self.save_requested.emit)
        QShortcut(QKeySequence("Ctrl+Return"), self.editor, activated=self._insert_page_break)

    def _apply_default_document_stylesheet(self):
        self.editor.document().setDefaultStyleSheet("""
            body {
                background-color: #FFFFFF;
                color: #111111;
                font-family: 'Segoe UI', 'Liberation Sans', Arial, sans-serif;
                font-size: 11pt;
                line-height: 1.45;
            }
            h1 {
                color: #0F172A;
                border-bottom: 2px solid #1E88E5;
                padding-bottom: 4px;
                font-size: 18pt;
                font-weight: bold;
                margin-top: 16pt;
                margin-bottom: 8pt;
            }
            h2 {
                color: #1E3A8A;
                font-size: 14pt;
                font-weight: bold;
                margin-top: 14pt;
                margin-bottom: 6pt;
            }
            h3 {
                color: #0F766E;
                font-size: 12pt;
                font-weight: bold;
                margin-top: 10pt;
                margin-bottom: 4pt;
            }
            p {
                margin-top: 0pt;
                margin-bottom: 8pt;
                line-height: 1.45;
                color: #111111;
            }
            blockquote {
                border-left: 4px solid #3B82F6;
                background-color: #F8FAFC;
                color: #334155;
                font-style: italic;
                margin: 10pt 0;
                padding: 8pt 12pt;
            }
            table {
                border-collapse: collapse;
                width: 100%;
                margin: 10pt 0;
            }
            th, td {
                border: 1px solid #94A3B8;
                padding: 6px 10px;
                color: #111111;
            }
            th {
                background-color: #E2E8F0;
                color: #0F172A;
                font-weight: bold;
            }
        """)

    # =========================================================================
    # GEOMETRÍA DE LA HOJA, PAGINACIÓN Y RENDIMIENTO
    # =========================================================================

    def _apply_document_margins(self):
        """Aplica los márgenes físicos de la hoja directamente al rootFrame del QTextDocument.
        Esto permite que viewport() abarque el 100% del ancho de la hoja (para dibujar las
        divisiones de página de borde a borde) y fuerza el cálculo inmediato del alto del documento.
        """
        zoom = self._zoom_percent / 100.0
        scaled_w = max(250, int(self._base_page_w * zoom))
        scaled_m = max(16, int(self._margin_px * zoom))

        doc = self.editor.document()
        doc.setDocumentMargin(0)
        rf = doc.rootFrame()
        fmt = rf.frameFormat()
        if (
            fmt.leftMargin() != scaled_m
            or fmt.rightMargin() != scaled_m
            or fmt.topMargin() != scaled_m
            or fmt.bottomMargin() != scaled_m
        ):
            fmt.setLeftMargin(scaled_m)
            fmt.setRightMargin(scaled_m)
            fmt.setTopMargin(scaled_m)
            fmt.setBottomMargin(scaled_m)
            rf.setFrameFormat(fmt)
        doc.setTextWidth(scaled_w - 2)

    def _update_paper_geometry(self):
        fmt_text = self.cb_page_format.currentText()
        is_landscape = self.cb_orientation.currentText() == "Horizontal"
        marg_text = self.cb_margins.currentText()

        # Dimensiones reales de papel a 96 DPI (aprox.)
        if "Carta" in fmt_text:
            w, h = (1056, 816) if is_landscape else (816, 1056)
        elif "Oficio" in fmt_text:
            w, h = (1248, 816) if is_landscape else (816, 1248)
        elif "A4" in fmt_text:
            w, h = (1123, 794) if is_landscape else (794, 1123)
        elif "A3" in fmt_text:
            w, h = (1587, 1123) if is_landscape else (1123, 1587)
        elif "A5" in fmt_text:
            w, h = (794, 559) if is_landscape else (559, 794)
        else:
            w, h = (816, 1056)

        if "Estrecho" in marg_text:
            margin_px = 42  # ~11mm
        elif "Ancho" in marg_text:
            margin_px = 105  # ~28mm
        else:
            margin_px = 75  # ~20mm (Normal Word/Writer)

        self._base_page_w = w
        self._base_page_h = h
        self._margin_px = margin_px

        zoom = self._zoom_percent / 100.0
        scaled_w = int(w * zoom)

        self.editor.page_width = w
        self.editor.page_height = h
        self.editor.margin_px = margin_px
        self.editor.zoom_factor = zoom

        self.editor.setFixedWidth(scaled_w)
        self.editor.setStyleSheet(f"""
            QTextEdit#wordPaperEditor {{
                background-color: #FFFFFF;
                color: #111111;
                border: 1px solid #334155;
                padding: 0px;
                font-family: 'Segoe UI', 'Liberation Sans', Arial, sans-serif;
                font-size: {max(8, int(11 * zoom))}pt;
                selection-background-color: #90CAF9;
                selection-color: #000000;
            }}
        """)

        self._apply_document_margins()
        self.ruler.set_metrics(w, margin_px, margin_px, zoom)
        self._recalculate_pages_and_status()

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self._update_paper_geometry)

    def _on_text_changed_debounced(self):
        self.content_changed.emit()
        self._pagination_timer.start()

    def _recalculate_pages_and_status(self):
        if self._base_page_h <= 0:
            return
        self._apply_document_margins()

        zoom = self._zoom_percent / 100.0
        scaled_page_h = max(200, int(self._base_page_h * zoom))

        doc_height = self.editor.document().size().height()
        plain_txt = self.editor.toPlainText()
        explicit_breaks = plain_txt.count("--- SALTO DE PÁGINA ---")

        # Altura total considerando el flujo del documento y saltos de página explícitos
        effective_h = max(doc_height + 24, (explicit_breaks + 1) * (scaled_page_h * 0.85))
        calculated_pages = max(1, explicit_breaks + 1, math.ceil(effective_h / scaled_page_h))
        self._total_pages = calculated_pages
        self.editor.total_pages = calculated_pages

        target_h = scaled_page_h * calculated_pages
        if self.editor.height() != target_h:
            self.editor.setFixedHeight(target_h)
        self.editor.viewport().update()

        # Actualizar conteo de palabras y caracteres en la barra de estado
        plain = plain_txt.strip()
        words = len(plain.split()) if plain else 0
        chars = len(plain)
        self.lbl_word_count.setText(f"Palabras: {words:,}  •  Caracteres: {chars:,}")

        self._update_current_page_indicator()

    def _on_cursor_position_changed(self):
        self._update_current_page_indicator()
        self._sync_toolbar_with_cursor()

        # Mantener visible el cursor en el QScrollArea externo mientras se escribe
        cursor = self.editor.textCursor()
        c_rect = self.editor.cursorRect(cursor)
        y_in_desk = self.editor.y() + c_rect.center().y()
        x_in_desk = self.editor.x() + c_rect.center().x()
        self.scroll_area.ensureVisible(x_in_desk, y_in_desk, 40, 80)

    def _update_current_page_indicator(self):
        zoom = self._zoom_percent / 100.0
        scaled_page_h = max(200, int(self._base_page_h * zoom))
        total = max(1, self._total_pages)

        cursor = self.editor.textCursor()
        c_rect = self.editor.cursorRect(cursor)
        cy = c_rect.center().y()

        if cy >= 0:
            curr = int(cy // scaled_page_h) + 1
        else:
            scroll_val = self.scroll_area.verticalScrollBar().value()
            curr = int(scroll_val // scaled_page_h) + 1

        curr = max(1, min(curr, total))
        self._current_page = curr
        self.lbl_page_status.setText(f"Página {curr} de {total}")

    def _sync_toolbar_with_cursor(self):
        """Sincroniza el estado de los botones de la cinta con el formato bajo el cursor."""
        self._updating_format_ui = True
        try:
            cursor = self.editor.textCursor()
            cf = cursor.charFormat()
            bf = cursor.blockFormat()

            self.btn_bold.setChecked(cf.fontWeight() >= QFont.Weight.Bold)
            self.btn_italic.setChecked(cf.fontItalic())
            self.btn_underline.setChecked(cf.fontUnderline())
            self.btn_strike.setChecked(cf.fontStrikeOut())
            self.btn_sub.setChecked(cf.verticalAlignment() == QTextCharFormat.VerticalAlignment.AlignSubScript)
            self.btn_sup.setChecked(cf.verticalAlignment() == QTextCharFormat.VerticalAlignment.AlignSuperScript)

            align = bf.alignment()
            self.btn_align_left.setChecked(bool(align & Qt.AlignmentFlag.AlignLeft) or not (align & (Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignJustify)))
            self.btn_align_center.setChecked(bool(align & Qt.AlignmentFlag.AlignHCenter))
            self.btn_align_right.setChecked(bool(align & Qt.AlignmentFlag.AlignRight))
            self.btn_align_justify.setChecked(bool(align & Qt.AlignmentFlag.AlignJustify))

            fam = cf.fontFamilies()
            if fam and isinstance(fam, list) and fam[0]:
                self.cb_font_family.setCurrentText(fam[0])

            pt = int(cf.fontPointSize())
            if pt > 0:
                self.cb_font_size.setCurrentText(f"{pt} pt")
        finally:
            self._updating_format_ui = False

    # =========================================================================
    # ACCIONES DE FORMATO Y ESTILOS (ESTILO WORD / WRITER)
    # =========================================================================

    def _on_paragraph_style_selected(self, index: int):
        if self._updating_format_ui:
            return
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()

        bf = QTextBlockFormat()
        cf = QTextCharFormat()
        cf.setFontFamilies([self.cb_font_family.currentText()])

        if index == 0:  # Párrafo Normal
            bf.setTopMargin(0)
            bf.setBottomMargin(8)
            cf.setFontPointSize(11)
            cf.setFontWeight(QFont.Weight.Normal)
            cf.setFontItalic(False)
            cf.setForeground(QColor("#111111"))
            cf.setBackground(Qt.GlobalColor.transparent)
        elif index == 1:  # Título 1
            bf.setTopMargin(16)
            bf.setBottomMargin(8)
            cf.setFontPointSize(18)
            cf.setFontWeight(QFont.Weight.Bold)
            cf.setForeground(QColor("#0F172A"))
        elif index == 2:  # Título 2
            bf.setTopMargin(14)
            bf.setBottomMargin(6)
            cf.setFontPointSize(14)
            cf.setFontWeight(QFont.Weight.Bold)
            cf.setForeground(QColor("#1E3A8A"))
        elif index == 3:  # Título 3
            bf.setTopMargin(10)
            bf.setBottomMargin(4)
            cf.setFontPointSize(12)
            cf.setFontWeight(QFont.Weight.Bold)
            cf.setForeground(QColor("#0F766E"))
        elif index == 4:  # Subtítulo Técnico
            bf.setTopMargin(4)
            bf.setBottomMargin(10)
            cf.setFontPointSize(11)
            cf.setFontItalic(True)
            cf.setForeground(QColor("#475569"))
        elif index == 5:  # Cita / Nota Destacada
            bf.setLeftMargin(24)
            bf.setRightMargin(24)
            bf.setTopMargin(8)
            bf.setBottomMargin(8)
            bf.setBackground(QColor("#F1F5F9"))
            cf.setFontPointSize(11)
            cf.setFontItalic(True)
            cf.setForeground(QColor("#1E293B"))
        elif index == 6:  # Párrafo de Código
            bf.setLeftMargin(12)
            bf.setTopMargin(6)
            bf.setBottomMargin(6)
            bf.setBackground(QColor("#1E293B"))
            cf.setFontFamilies(["Consolas", "Courier New", "monospace"])
            cf.setFontPointSize(10)
            cf.setForeground(QColor("#A6E3A1"))

        cursor.setBlockFormat(bf)
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
        cursor.mergeCharFormat(cf)
        cursor.clearSelection()
        cursor.endEditBlock()
        self.editor.setTextCursor(cursor)
        self.editor.setFocus()

    def _on_font_family_changed(self, family: str):
        if self._updating_format_ui or not family:
            return
        fmt = QTextCharFormat()
        fmt.setFontFamilies([family])
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _on_font_size_changed(self, text: str):
        if self._updating_format_ui:
            return
        clean = text.replace("pt", "").strip()
        try:
            sz = float(clean)
            if 6 <= sz <= 96:
                fmt = QTextCharFormat()
                fmt.setFontPointSize(sz)
                self.editor.mergeCurrentCharFormat(fmt)
                self.editor.setFocus()
        except ValueError:
            pass

    def _toggle_bold(self):
        fmt = QTextCharFormat()
        is_b = self.editor.fontWeight() >= QFont.Weight.Bold
        fmt.setFontWeight(QFont.Weight.Normal if is_b else QFont.Weight.Bold)
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _toggle_italic(self):
        fmt = QTextCharFormat()
        fmt.setFontItalic(not self.editor.fontItalic())
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _toggle_underline(self):
        fmt = QTextCharFormat()
        fmt.setFontUnderline(not self.editor.fontUnderline())
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _toggle_strikeout(self):
        cursor = self.editor.textCursor()
        fmt = QTextCharFormat()
        fmt.setFontStrikeOut(not cursor.charFormat().fontStrikeOut())
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _toggle_subscript(self):
        cursor = self.editor.textCursor()
        curr = cursor.charFormat().verticalAlignment()
        fmt = QTextCharFormat()
        fmt.setVerticalAlignment(
            QTextCharFormat.VerticalAlignment.AlignNormal
            if curr == QTextCharFormat.VerticalAlignment.AlignSubScript
            else QTextCharFormat.VerticalAlignment.AlignSubScript
        )
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _toggle_superscript(self):
        cursor = self.editor.textCursor()
        curr = cursor.charFormat().verticalAlignment()
        fmt = QTextCharFormat()
        fmt.setVerticalAlignment(
            QTextCharFormat.VerticalAlignment.AlignNormal
            if curr == QTextCharFormat.VerticalAlignment.AlignSuperScript
            else QTextCharFormat.VerticalAlignment.AlignSuperScript
        )
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _choose_text_color(self):
        col = QColorDialog.getColor(self.editor.textColor(), self, "Seleccionar Color de Fuente")
        if col.isValid():
            fmt = QTextCharFormat()
            fmt.setForeground(col)
            self.editor.mergeCurrentCharFormat(fmt)
            self.btn_text_color.setStyleSheet(f"QPushButton {{ font-weight: bold; color: {col.name()}; border-bottom: 3px solid {col.name()}; }}")
            self.editor.setFocus()

    def _choose_highlight_color(self):
        col = QColorDialog.getColor(QColor("#FEF08A"), self, "Seleccionar Color de Resaltado")
        if col.isValid():
            fmt = QTextCharFormat()
            fmt.setBackground(col)
            self.editor.mergeCurrentCharFormat(fmt)
            self.editor.setFocus()

    def _clear_formatting(self):
        cursor = self.editor.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.WordUnderCursor)
        fmt = QTextCharFormat()
        fmt.setFontFamilies(["Segoe UI"])
        fmt.setFontPointSize(11)
        fmt.setFontWeight(QFont.Weight.Normal)
        fmt.setFontItalic(False)
        fmt.setFontUnderline(False)
        fmt.setFontStrikeOut(False)
        fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignNormal)
        fmt.setForeground(QColor("#111111"))
        fmt.setBackground(Qt.GlobalColor.transparent)
        cursor.setCharFormat(fmt)
        self.editor.setTextCursor(cursor)
        self.editor.setFocus()

    def _set_alignment(self, align_flag: Qt.AlignmentFlag):
        self.editor.setAlignment(align_flag)
        self._sync_toolbar_with_cursor()
        self.editor.setFocus()

    def _on_line_spacing_changed(self, index: int):
        percent = self.cb_line_spacing.currentData()
        if not percent:
            return
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        if not cursor.hasSelection():
            bf = cursor.blockFormat()
            bf.setLineHeight(percent, QTextBlockFormat.LineHeightTypes.ProportionalHeight.value)
            cursor.setBlockFormat(bf)
        else:
            start_pos = cursor.selectionStart()
            end_pos = cursor.selectionEnd()
            c = QTextCursor(cursor)
            c.setPosition(start_pos)
            while c.position() <= end_pos:
                bf = c.blockFormat()
                bf.setLineHeight(percent, QTextBlockFormat.LineHeightTypes.ProportionalHeight.value)
                c.setBlockFormat(bf)
                if not c.movePosition(QTextCursor.MoveOperation.NextBlock) or c.position() > end_pos:
                    break
        cursor.endEditBlock()
        self.editor.setFocus()

    def _modify_indent(self, delta: int):
        cursor = self.editor.textCursor()
        bf = cursor.blockFormat()
        new_indent = max(0, bf.indent() + delta)
        bf.setIndent(new_indent)
        cursor.setBlockFormat(bf)
        self.editor.setFocus()

    def _insert_bullet_list(self):
        cursor = self.editor.textCursor()
        cursor.insertList(QTextListFormat.Style.ListDisc)
        self.editor.setFocus()

    def _insert_numbered_list(self):
        cursor = self.editor.textCursor()
        cursor.insertList(QTextListFormat.Style.ListDecimal)
        self.editor.setFocus()

    def _insert_checklist_item(self):
        cursor = self.editor.textCursor()
        cursor.insertHtml('<p style="margin: 4px 0;">☐ <b>Ítem de verificación:</b> Escribe aquí el detalle...</p>')
        self.editor.setFocus()

    # =========================================================================
    # INSERCIÓN DE OBJETOS AVANZADOS (TABLAS, IMÁGENES, ECUACIONES, CALLOUTS)
    # =========================================================================

    def _insert_table_dialog(self):
        dlg = WordInsertTableDialog(self)
        if dlg.exec():
            rows = dlg.spn_rows.value()
            cols = dlg.spn_cols.value()
            style_idx = dlg.cb_style.currentIndex()
            has_hdr = dlg.chk_header.isChecked()

            palettes = [
                ("#1E3A8A", "#FFFFFF", "#F8FAFC", "#94A3B8"),  # Azul
                ("#334155", "#FFFFFF", "#F8FAFC", "#94A3B8"),  # Gris
                ("#14532D", "#FFFFFF", "#F0FDF4", "#86EFAC"),  # Verde
                ("#E2E8F0", "#0F172A", "#FFFFFF", "#64748B"),  # Simple
            ]
            hdr_bg, hdr_fg, alt_bg, border_col = palettes[min(style_idx, len(palettes) - 1)]

            rows_html = []
            for r in range(rows):
                cells = []
                for c in range(cols):
                    if r == 0 and has_hdr:
                        cells.append(
                            f'<td style="background-color: {hdr_bg}; color: {hdr_fg}; font-weight: bold; '
                            f'border: 1px solid {border_col}; padding: 7px 10px;">Encabezado {c + 1}</td>'
                        )
                    else:
                        bg = alt_bg if (r % 2 == 1 and style_idx != 3) else "#FFFFFF"
                        cells.append(
                            f'<td style="background-color: {bg}; color: #111111; '
                            f'border: 1px solid {border_col}; padding: 6px 10px;">Dato {r},{c + 1}</td>'
                        )
                rows_html.append(f"<tr>{''.join(cells)}</tr>")

            table_html = (
                f'<table width="100%" cellspacing="0" cellpadding="6" '
                f'style="border-collapse: collapse; border: 1px solid {border_col}; margin: 10px 0;">'
                f'{"".join(rows_html)}</table><p><br></p>'
            )
            cursor = self.editor.textCursor()
            cursor.insertHtml(table_html)
            self.editor.setFocus()

    def _insert_callout(self, kind: str):
        styles = {
            "info": ("NOTA TÉCNICA", "#EFF6FF", "#1D4ED8", "#3B82F6"),
            "tip": ("RECOMENDACIÓN / BUENA PRÁCTICA", "#F0FDF4", "#15803D", "#22C55E"),
            "warning": ("PRECAUCIÓN OPERATIVA", "#FFFBEB", "#B45309", "#F59E0B"),
            "danger": ("ADVERTENCIA DE SEGURIDAD", "#FEF2F2", "#B91C1C", "#EF4444"),
        }
        title, bg, fg, border = styles.get(kind, styles["info"])
        html_box = (
            f'<table width="100%" cellspacing="0" cellpadding="10" '
            f'style="border-collapse: collapse; margin: 10px 0; background-color: {bg}; border-left: 5px solid {border}; border-top: 1px solid {border}; border-right: 1px solid {border}; border-bottom: 1px solid {border};">'
            f'<tr><td style="background-color: {bg}; color: #1E293B; border: none; padding: 8px 12px;">'
            f'<p style="margin: 0 0 4px 0; color: {fg}; font-weight: bold; font-size: 10pt;">{title}</p>'
            f'<p style="margin: 0; color: #1E293B; font-size: 10.5pt;">Escribe aquí el contenido importante del bloque...</p>'
            f'</td></tr></table><p><br></p>'
        )
        cursor = self.editor.textCursor()
        cursor.insertHtml(html_box)
        self.editor.setFocus()

    def _insert_horizontal_rule(self):
        cursor = self.editor.textCursor()
        cursor.insertHtml('<hr style="border: none; border-top: 2px solid #CBD5E1; margin: 14px 0;" /><p><br></p>')
        self.editor.setFocus()

    def _insert_page_break(self):
        zoom = self._zoom_percent / 100.0
        scaled_page_h = max(200, int(self._base_page_h * zoom))
        scaled_m = max(16, int(self._margin_px * zoom))

        cursor = self.editor.textCursor()
        c_rect = self.editor.cursorRect(cursor)
        cy = max(0, c_rect.bottom())
        rem_in_page = scaled_page_h - (cy % scaled_page_h)
        spacer_top = max(24, rem_in_page + scaled_m - 20)

        cursor.insertHtml(
            f'<p style="page-break-before: always; border-top: 2px dashed #1E88E5; '
            f'padding-top: 8px; margin-top: {spacer_top}px; margin-bottom: 18px; color: #1565C0; font-size: 10pt; '
            f'font-weight: bold; text-align: center;">--- SALTO DE PÁGINA ---</p><p><br></p>'
        )
        self.editor.setTextCursor(cursor)
        self._recalculate_pages_and_status()
        self.editor.setFocus()

    def _insert_code_snippet(self):
        dlg = WordCodeSnippetDialog(self)
        if dlg.exec():
            snippet_html = dlg.get_html()
            if snippet_html:
                cursor = self.editor.textCursor()
                cursor.insertHtml(snippet_html)
                self.editor.ensureCursorVisible()
                self.editor.setFocus()

    def _insert_formula(self):
        cursor = self.editor.textCursor()
        selected_text = cursor.selectedText().strip()
        dlg = FormulaDialog(parent=self, initial_latex=selected_text)
        if dlg.exec():
            html_img = dlg.get_formula_html()
            if html_img:
                cursor.insertHtml(html_img)
                self.editor.setFocus()

    def _render_all_math(self):
        converted = self.editor.render_all_unrendered_formulas()
        if converted:
            QMessageBox.information(self, "Fórmulas Renderizadas", "Se han convertido todas las expresiones LaTeX del documento en ecuaciones gráficas.")
        else:
            QMessageBox.information(self, "Sin Fórmulas Pendientes", "No se encontraron expresiones LaTeX ($...$ o $$...$$) pendientes por convertir.")

    def _insert_image(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Insertar Imagen en Documento", "",
            "Imágenes (*.png *.jpg *.jpeg *.webp *.avif *.svg *.bmp)"
        )
        if not filepath:
            return

        try:
            with open(filepath, 'rb') as f:
                img_bytes = f.read()

            qimg = QImage.fromData(img_bytes)
            orig_w = qimg.width() if not qimg.isNull() else 550

            page_max_w = max(250, self._base_page_w - (self._margin_px * 2) - 20)
            initial_w = min(orig_w, page_max_w, 520)

            prop_dlg = WordImagePropertiesDialog(
                current_width=initial_w,
                current_align="center",
                max_allowed_width=page_max_w,
                parent=self
            )
            if not prop_dlg.exec():
                return

            chosen_w, chosen_align, caption_text = prop_dlg.get_settings()

            from PyQt6.QtCore import QTime
            img_filename = f"img_{QTime.currentTime().toString('hhmmsszzz')}_{os.path.basename(filepath)}"
            self.images_cache[f"images/{img_filename}"] = img_bytes

            # Si tenemos directorio local (ej. Laboratorio), guardar también copia física
            if self.local_storage_dir:
                os.makedirs(self.local_storage_dir, exist_ok=True)
                try:
                    with open(os.path.join(self.local_storage_dir, img_filename), 'wb') as out_f:
                        out_f.write(img_bytes)
                except Exception:
                    pass

            ext = os.path.splitext(filepath)[1].lower().replace('.', '')
            if ext == 'jpg':
                ext = 'jpeg'
            b64 = base64.b64encode(img_bytes).decode('utf-8')
            data_uri = f"data:image/{ext};base64,{b64}"

            align_val = chosen_align if chosen_align in ("left", "center", "right") else "center"
            cap_html = ""
            if caption_text:
                cap_html = f'<br><span style="color: #475569; font-size: 9.5pt; font-style: italic;">{html.escape(caption_text)}</span>'

            img_html = (
                f'<p align="{align_val}" style="margin: 10px 0;">'
                f'<img src="{data_uri}" width="{chosen_w}" />'
                f'{cap_html}</p><p><br></p>'
            )
            cursor = self.editor.textCursor()
            cursor.insertHtml(img_html)
            self.editor.ensureCursorVisible()
            self.editor.setFocus()
        except Exception as e:
            QMessageBox.critical(self, "Error al Insertar Imagen", f"No se pudo cargar la imagen:\n{e}")

    # =========================================================================
    # MENÚ CONTEXTUAL INTELIGENTE (TABLAS, IMÁGENES Y FORMATO)
    # =========================================================================

    def _find_image_at_cursor(self, cursor: QTextCursor) -> tuple:
        for move_op in (QTextCursor.MoveOperation.NoMove, QTextCursor.MoveOperation.PreviousCharacter, QTextCursor.MoveOperation.NextCharacter):
            c = QTextCursor(cursor)
            if move_op != QTextCursor.MoveOperation.NoMove:
                c.movePosition(move_op)
            c.movePosition(QTextCursor.MoveOperation.NextCharacter, QTextCursor.MoveMode.KeepAnchor)
            fmt = c.charFormat()
            if fmt.isImageFormat():
                block_align = "left"
                align_flag = c.blockFormat().alignment()
                if align_flag & Qt.AlignmentFlag.AlignHCenter:
                    block_align = "center"
                elif align_flag & Qt.AlignmentFlag.AlignRight:
                    block_align = "right"
                return c, fmt.toImageFormat(), block_align
        return None, None, None

    def _open_image_properties(self, cursor: QTextCursor, img_fmt: QTextImageFormat, current_align: str):
        page_max_w = max(250, self._base_page_w - (self._margin_px * 2) - 20)
        curr_w = int(img_fmt.width()) if img_fmt.width() > 0 else 450

        dlg = WordImagePropertiesDialog(
            current_width=curr_w,
            current_align=current_align,
            max_allowed_width=page_max_w,
            parent=self
        )
        if dlg.exec():
            new_w, new_align, caption = dlg.get_settings()
            cursor.beginEditBlock()
            new_img_fmt = QTextImageFormat(img_fmt)
            new_img_fmt.setWidth(new_w)
            cursor.setCharFormat(new_img_fmt)

            bf = cursor.blockFormat()
            if new_align == "center":
                bf.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            elif new_align == "right":
                bf.setAlignment(Qt.AlignmentFlag.AlignRight)
            else:
                bf.setAlignment(Qt.AlignmentFlag.AlignLeft)
            cursor.setBlockFormat(bf)
            cursor.endEditBlock()

    def _show_context_menu(self, pos):
        cursor = self.editor.cursorForPosition(pos)
        target_c, img_fmt, current_align = self._find_image_at_cursor(cursor)
        current_table = cursor.currentTable()

        menu = self.editor.createStandardContextMenu()
        menu.setStyleSheet("""
            QMenu { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; font-size: 11px; }
            QMenu::item { padding: 5px 18px; }
            QMenu::item:selected { background-color: #DBEAFE; color: #1D4ED8; }
        """)

        # Opciones contextuales si el cursor está dentro de una Tabla
        if current_table is not None:
            menu.addSeparator()
            tbl_menu = menu.addMenu(make_svg_icon(WORD_SVG_ICONS["table"], 14), "Herramientas de Tabla")
            cell = current_table.cellAt(cursor)
            r_idx = cell.row() if cell.isValid() else 0
            c_idx = cell.column() if cell.isValid() else 0

            tbl_menu.addAction("Insertar fila arriba", lambda: current_table.insertRows(r_idx, 1))
            tbl_menu.addAction("Insertar fila abajo", lambda: current_table.insertRows(r_idx + 1, 1))
            tbl_menu.addSeparator()
            tbl_menu.addAction("Insertar columna a la izquierda", lambda: current_table.insertColumns(c_idx, 1))
            tbl_menu.addAction("Insertar columna a la derecha", lambda: current_table.insertColumns(c_idx + 1, 1))
            tbl_menu.addSeparator()
            if current_table.rows() > 1:
                tbl_menu.addAction("Eliminar fila actual", lambda: current_table.removeRows(r_idx, 1))
            if current_table.columns() > 1:
                tbl_menu.addAction("Eliminar columna actual", lambda: current_table.removeColumns(c_idx, 1))

        # Opciones contextuales si se hace clic sobre una Imagen
        if img_fmt is not None:
            menu.addSeparator()
            act_prop = menu.addAction(make_svg_icon(WORD_SVG_ICONS["image"], 14), "Propiedades y Tamaño de Imagen...")
            act_prop.triggered.connect(lambda: self._open_image_properties(target_c, img_fmt, current_align))

        menu.exec(self.editor.viewport().mapToGlobal(pos))

    def eventFilter(self, obj, event):
        if obj == self.editor.viewport() and event.type() == QEvent.Type.MouseButtonDblClick:
            cursor = self.editor.cursorForPosition(event.pos())
            target_c, img_fmt, current_align = self._find_image_at_cursor(cursor)
            if img_fmt is not None:
                self._open_image_properties(target_c, img_fmt, current_align)
                return True
        return super().eventFilter(obj, event)

    # =========================================================================
    # BÚSQUEDA, REEMPLAZO Y ZOOM
    # =========================================================================

    def _toggle_search_bar(self, force_state=None):
        vis = force_state if isinstance(force_state, bool) else not self.search_bar.isVisible()
        self.search_bar.setVisible(vis)
        self.btn_find.setChecked(vis)
        if vis:
            self.txt_find.setFocus()
            self.txt_find.selectAll()

    def _find_next(self):
        q = self.txt_find.text()
        if not q:
            return
        found = self.editor.find(q)
        if not found:
            c = self.editor.textCursor()
            c.movePosition(QTextCursor.MoveOperation.Start)
            self.editor.setTextCursor(c)
            found = self.editor.find(q)
        self.lbl_search_status.setText("Encontrado" if found else "Sin coincidencias")

    def _find_prev(self):
        q = self.txt_find.text()
        if not q:
            return
        found = self.editor.find(q, QTextDocument.FindFlag.FindBackward)
        if not found:
            c = self.editor.textCursor()
            c.movePosition(QTextCursor.MoveOperation.End)
            self.editor.setTextCursor(c)
            found = self.editor.find(q, QTextDocument.FindFlag.FindBackward)
        self.lbl_search_status.setText("Encontrado" if found else "Sin coincidencias")

    def _replace_one(self):
        q = self.txt_find.text()
        rep = self.txt_replace.text()
        if not q:
            return
        c = self.editor.textCursor()
        if c.hasSelection() and c.selectedText().lower() == q.lower():
            c.insertText(rep)
        self._find_next()

    def _replace_all(self):
        q = self.txt_find.text()
        rep = self.txt_replace.text()
        if not q:
            return
        c = self.editor.textCursor()
        c.beginEditBlock()
        c.movePosition(QTextCursor.MoveOperation.Start)
        self.editor.setTextCursor(c)
        count = 0
        while self.editor.find(q):
            tc = self.editor.textCursor()
            tc.insertText(rep)
            count += 1
        c.endEditBlock()
        self.lbl_search_status.setText(f"{count} reemplazados")

    def _change_zoom_delta(self, delta: int):
        new_val = max(60, min(180, self.zoom_slider.value() + delta))
        self.zoom_slider.setValue(new_val)

    def _on_zoom_slider_changed(self, val: int):
        self._zoom_percent = val
        self.lbl_zoom_val.setText(f"{val}%")
        self._update_paper_geometry()

    # =========================================================================
    # API PÚBLICA PARA LECTURA / ESCRITURA Y CONFIGURACIÓN DE PÁGINA
    # =========================================================================

    def toHtml(self) -> str:
        return self.editor.toHtml()

    def setHtml(self, html_str: str):
        self.editor.blockSignals(True)
        self.editor.setHtml(html_str or "")
        self.editor.blockSignals(False)
        self._recalculate_pages_and_status()
        QTimer.singleShot(0, self._recalculate_pages_and_status)

    def toPlainText(self) -> str:
        return self.editor.toPlainText()

    def setPlainText(self, text: str):
        self.editor.blockSignals(True)
        self.editor.setPlainText(text or "")
        self.editor.blockSignals(False)
        self._recalculate_pages_and_status()
        QTimer.singleShot(0, self._recalculate_pages_and_status)

    def toMarkdown(self) -> str:
        return self.editor.toMarkdown()

    def setMarkdown(self, md_str: str):
        self.editor.blockSignals(True)
        self.editor.setMarkdown(md_str or "")
        self.editor.blockSignals(False)
        self._recalculate_pages_and_status()
        QTimer.singleShot(0, self._recalculate_pages_and_status)

    def get_page_settings(self) -> dict:
        fmt = self.cb_page_format.currentText()
        ori = "landscape" if self.cb_orientation.currentText() == "Horizontal" else "portrait"
        m_txt = self.cb_margins.currentText()
        marg = "narrow" if "Estrecho" in m_txt else ("wide" if "Ancho" in m_txt else "normal")
        return {
            "page_format": fmt,
            "orientation": ori,
            "margin": marg
        }

    def set_page_settings(self, page_format: str = "Carta", orientation: str = "portrait", margin: str = "normal"):
        self.cb_page_format.blockSignals(True)
        self.cb_orientation.blockSignals(True)
        self.cb_margins.blockSignals(True)

        clean_fmt = "Carta" if "Carta" in str(page_format) else str(page_format)
        if clean_fmt in ("Carta", "Oficio", "A4", "A3", "A5"):
            self.cb_page_format.setCurrentText(clean_fmt)

        self.cb_orientation.setCurrentText("Horizontal" if str(orientation).lower() in ("landscape", "horizontal") else "Vertical")

        m_low = str(margin).lower()
        if m_low in ("narrow", "estrecho"):
            self.cb_margins.setCurrentText("Margen Estrecho")
        elif m_low in ("wide", "ancho"):
            self.cb_margins.setCurrentText("Margen Ancho")
        else:
            self.cb_margins.setCurrentText("Margen Normal")

        self.cb_page_format.blockSignals(False)
        self.cb_orientation.blockSignals(False)
        self.cb_margins.blockSignals(False)
        self._update_paper_geometry()

    def export_direct_pdf(self, output_pdf_path: str):
        """Exporta el documento actual a PDF respetando las medidas exactas de página y saltos."""
        settings = self.get_page_settings()
        size_map = {
            'carta': QPageSize.PageSizeId.Letter,
            'oficio': QPageSize.PageSizeId.Legal,
            'a4': QPageSize.PageSizeId.A4,
            'a3': QPageSize.PageSizeId.A3,
            'a5': QPageSize.PageSizeId.A5,
        }
        q_size_id = size_map.get(settings['page_format'].lower(), QPageSize.PageSizeId.Letter)
        q_orient = QPageLayout.Orientation.Landscape if settings['orientation'] == 'landscape' else QPageLayout.Orientation.Portrait
        m_val = 10.0 if settings['margin'] == 'narrow' else (30.0 if settings['margin'] == 'wide' else 20.0)

        page_layout = QPageLayout(QPageSize(q_size_id), q_orient, QMarginsF(m_val, m_val, m_val, m_val), QPageLayout.Unit.Millimeter)

        html_src = self.toHtml()
        html_src = re.sub(r'<p[^>]*>.*?--- SALTO DE PÁGINA ---.*?</p>', r'<p style="page-break-before: always;"></p>', html_src, flags=re.IGNORECASE)

        doc = QTextDocument()
        doc.setDefaultStyleSheet("""
            body { background-color: #FFFFFF; color: #111111; font-family: 'Segoe UI', Arial, sans-serif; font-size: 11pt; }
            h1 { color: #0F172A; border-bottom: 2px solid #1E88E5; padding-bottom: 4px; font-size: 18pt; }
            h2 { color: #1E3A8A; font-size: 14pt; }
            h3 { color: #0F766E; font-size: 12pt; }
            table { border-collapse: collapse; width: 100%; margin: 10pt 0; }
            th, td { border: 1px solid #94A3B8; padding: 6px 10px; color: #111111; }
        """)
        doc.setHtml(html_src)
        doc.setDocumentMargin(0)

        printer = QPrinter(QPrinter.PrinterMode.ScreenResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setPageLayout(page_layout)
        printer.setOutputFileName(output_pdf_path)
        doc.print(printer)
        return output_pdf_path
