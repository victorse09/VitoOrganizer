# -*- coding: utf-8 -*-
"""
Motor del Editor de Texto Plano Profesional para VitoOrganizer.
Basado en la estética del procesador de documentos (WordDocumentProcessorWidget):
cabecera limpia, cinta de opciones con íconos SVG (28x26 px, sin emojis),
hoja de papel sobre mesa de trabajo neutra, búsqueda/reemplazo, utilidades de
texto plano, numeración de líneas opcional, barra de estado y zoom.
"""

import os
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QToolButton, QLabel,
    QComboBox, QFrame, QSlider, QLineEdit, QPushButton, QFileDialog,
    QScrollArea, QGraphicsDropShadowEffect, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QByteArray, QRect
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QFont, QIcon, QPixmap, QTextCursor,
    QKeySequence, QShortcut, QTextDocument
)
from PyQt6.QtSvg import QSvgRenderer


# =============================================================================
# ICONOS SVG PUROS PARA EL RIBBON (SIN EMOJIS)
# =============================================================================

PLAIN_SVG_ICONS = {
    "open": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7v10a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-6l-2-2H5a2 2 0 0 0-2 2z"/></svg>',
    "export": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    "undo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5v0a5.5 5.5 0 0 1-5.5 5.5H11"/></svg>',
    "redo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 14l5-5-5-5"/><path d="M20 9H9.5A5.5 5.5 0 0 0 4 14.5v0A5.5 5.5 0 0 0 9.5 20H13"/></svg>',
    "cut": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/></svg>',
    "copy": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
    "paste": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect x="8" y="2" width="8" height="4" rx="1"/></svg>',
    "wrap": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><path d="M3 12h15a3 3 0 1 1 0 6h-4"/><polyline points="16 16 14 18 16 20"/><line x1="3" y1="18" x2="10" y2="18"/></svg>',
    "line_nums": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="10" y1="6" x2="21" y2="6"/><line x1="10" y1="12" x2="21" y2="12"/><line x1="10" y1="18" x2="21" y2="18"/><path d="M4 6h1v4"/><path d="M4 10h2"/><path d="M6 18H4c0-1 2-2 2-3s-1-1.5-2-1"/></svg>',
    "upper": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 18L9 6l5 12"/><line x1="5.5" y1="14" x2="12.5" y2="14"/><path d="M16 18l3-7 3 7"/><line x1="17" y1="15.5" x2="21" y2="15.5"/></svg>',
    "lower": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="8" cy="14" r="4"/><line x1="12" y1="10" x2="12" y2="18"/><circle cx="18" cy="14" r="3"/><line x1="21" y1="11" x2="21" y2="17"/></svg>',
    "sort_az": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 5h10M11 9h7M11 13h4"/><path d="M3 17l3 3 3-3M6 4v16"/></svg>',
    "dedupe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="7" x2="14" y2="7"/><line x1="4" y1="12" x2="14" y2="12"/><line x1="4" y1="17" x2="11" y2="17"/><path d="M16 14l4 4m0-4l-4 4"/></svg>',
    "trim": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 7 4 4 20 4 20 7"/><line x1="12" y1="4" x2="12" y2="20"/><line x1="8" y1="20" x2="16" y2="20"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 15"/></svg>',
    "hr": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="12" x2="21" y2="12"/></svg>',
    "find": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
}


def _make_svg_icon(svg_key: str, color: str = "#1e293b", size: int = 18) -> QIcon:
    svg_data = PLAIN_SVG_ICONS.get(svg_key, "")
    if not svg_data:
        return QIcon()
    svg_colored = svg_data.replace("currentColor", color)
    renderer = QSvgRenderer(QByteArray(svg_colored.encode("utf-8")))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


# =============================================================================
# LIENZO DE TEXTO PLANO CON NÚMEROS DE LÍNEA OPCIONALES
# =============================================================================

class _LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)


class PlainPaperTextEdit(QPlainTextEdit):
    """QPlainTextEdit estilizado como hoja de papel con numeración opcional y zoom."""
    zoom_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.show_line_numbers = False
        self._gutter_bg = QColor("#f1f5f9")
        self._gutter_fg = QColor("#64748b")
        self._line_num_area = _LineNumberArea(self)

        self.blockCountChanged.connect(self._update_line_number_area_width)
        self.updateRequest.connect(self._update_line_number_area)
        self._update_line_number_area_width(0)

    def set_line_numbers_visible(self, visible: bool):
        self.show_line_numbers = visible
        self._line_num_area.setVisible(visible)
        self._update_line_number_area_width(0)
        self.viewport().update()

    def set_gutter_colors(self, bg_hex: str, fg_hex: str):
        self._gutter_bg = QColor(bg_hex)
        self._gutter_fg = QColor(fg_hex)
        self._line_num_area.update()

    def line_number_area_width(self) -> int:
        if not self.show_line_numbers:
            return 0
        digits = max(2, len(str(max(1, self.blockCount()))))
        return 14 + self.fontMetrics().horizontalAdvance("9") * digits

    def _update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def _update_line_number_area(self, rect, dy):
        if not self.show_line_numbers:
            return
        if dy:
            self._line_num_area.scroll(0, dy)
        else:
            self._line_num_area.update(0, rect.y(), self._line_num_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self._update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self._line_num_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def line_number_area_paint_event(self, event):
        if not self.show_line_numbers:
            return
        painter = QPainter(self._line_num_area)
        painter.fillRect(event.rect(), self._gutter_bg)
        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        painter.setFont(self.font())

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                painter.setPen(self._gutter_fg)
                painter.drawText(
                    0, top, self._line_num_area.width() - 6, self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight, str(block_number + 1)
                )
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_number += 1

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            self.zoom_requested.emit(10 if delta > 0 else -10)
            event.accept()
            return
        super().wheelEvent(event)


# =============================================================================
# WIDGET PRINCIPAL: PlainTextProcessorWidget
# =============================================================================

class PlainTextProcessorWidget(QWidget):
    """
    Editor de texto plano con la estética de hoja sobre mesa de trabajo y ribbon SVG
    del procesador de documentos, adaptado exclusivamente para texto plano UTF-8.
    """
    save_requested = pyqtSignal()
    textChanged = pyqtSignal()

    PAPER_THEMES = {
        "Papel Blanco": ("#ffffff", "#1e293b", "#f1f5f9", "#64748b"),
        "Crema Suave": ("#fdf6e3", "#2b2b2b", "#eee8d5", "#657b83"),
        "Pizarra Oscura": ("#1e1e2e", "#e2e8f0", "#181825", "#94a3b8"),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._base_font_family = "Consolas"
        self._base_font_size = 11
        self._zoom_pct = 100
        self._paper_mode = "Carta"

        self._setup_ui()
        self._apply_editor_font()
        self._apply_paper_theme("Papel Blanco")
        self._update_status()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        # ---------------------------------------------------------------------
        # 1. CINTA DE OPCIONES (RIBBON) CON BOTONES SVG 28x26 px
        # ---------------------------------------------------------------------
        ribbon = QWidget()
        ribbon.setStyleSheet(
            "QWidget { background-color: #f1f5f9; border-bottom: 1px solid #cbd5e1; color: #1e293b; }"
            "QToolButton { background-color: #ffffff; border: 1px solid #cbd5e1; border-radius: 4px; padding: 2px; }"
            "QToolButton:hover { background-color: #e2e8f0; border-color: #94a3b8; }"
            "QToolButton:checked { background-color: #dbeafe; border-color: #3b82f6; }"
            "QComboBox { background-color: #ffffff; color: #1e293b; border: 1px solid #cbd5e1; border-radius: 4px; padding: 2px 6px; font-size: 11px; }"
            "QLabel { border: none; color: #334155; font-size: 11px; }"
        )
        rib_lay = QVBoxLayout(ribbon)
        rib_lay.setContentsMargins(8, 5, 8, 5)
        rib_lay.setSpacing(4)

        def _svg_btn(icon_key: str, tooltip: str, slot, checkable=False, checked=False):
            btn = QToolButton()
            btn.setFixedSize(28, 26)
            btn.setIcon(_make_svg_icon(icon_key, "#1e293b", 16))
            btn.setIconSize(QSize(16, 16))
            btn.setToolTip(tooltip)
            btn.setCheckable(checkable)
            if checkable:
                btn.setChecked(checked)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(slot)
            return btn

        def _vsep():
            sep = QFrame()
            sep.setFrameShape(QFrame.Shape.VLine)
            sep.setStyleSheet("color: #cbd5e1; margin: 2px 2px;")
            return sep

        # --- Fila 1: Archivo, Historial, Portapapeles, Fuente y Hoja ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)
        row1.addWidget(_svg_btn("open", "Importar archivo de texto (.txt / .log / .csv)", self._import_txt_file))
        row1.addWidget(_svg_btn("export", "Exportar como archivo .txt", self._export_txt_file))
        row1.addWidget(_vsep())

        self.btn_undo = _svg_btn("undo", "Deshacer (Ctrl+Z)", lambda: self.editor.undo())
        self.btn_redo = _svg_btn("redo", "Rehacer (Ctrl+Y)", lambda: self.editor.redo())
        row1.addWidget(self.btn_undo)
        row1.addWidget(self.btn_redo)
        row1.addWidget(_vsep())

        row1.addWidget(_svg_btn("cut", "Cortar (Ctrl+X)", lambda: self.editor.cut()))
        row1.addWidget(_svg_btn("copy", "Copiar (Ctrl+C)", lambda: self.editor.copy()))
        row1.addWidget(_svg_btn("paste", "Pegar texto plano (Ctrl+V)", lambda: self.editor.paste()))
        row1.addWidget(_vsep())

        row1.addWidget(QLabel("Fuente:"))
        self.font_combo = QComboBox()
        self.font_combo.addItems(["Consolas", "Segoe UI", "DejaVu Sans Mono", "Courier New", "Arial"])
        self.font_combo.currentTextChanged.connect(self._on_font_changed)
        row1.addWidget(self.font_combo)

        self.size_combo = QComboBox()
        self.size_combo.addItems(["9", "10", "11", "12", "14", "16", "18", "20", "24"])
        self.size_combo.setCurrentText("11")
        self.size_combo.currentTextChanged.connect(self._on_size_changed)
        row1.addWidget(self.size_combo)
        row1.addWidget(_vsep())

        row1.addWidget(QLabel("Hoja:"))
        self.paper_combo = QComboBox()
        self.paper_combo.addItems(["Carta", "A4", "Ancho Completo"])
        self.paper_combo.currentTextChanged.connect(self._on_paper_size_changed)
        row1.addWidget(self.paper_combo)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(self.PAPER_THEMES.keys()))
        self.theme_combo.currentTextChanged.connect(self._apply_paper_theme)
        row1.addWidget(self.theme_combo)
        row1.addStretch()
        rib_lay.addLayout(row1)

        # --- Fila 2: Utilidades de Texto Plano y Búsqueda ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)
        self.btn_wrap = _svg_btn("wrap", "Ajuste automático de línea (Word Wrap)", self._toggle_wrap, checkable=True, checked=True)
        self.btn_linenums = _svg_btn("line_nums", "Mostrar/Ocultar números de línea", self._toggle_line_numbers, checkable=True, checked=False)
        row2.addWidget(self.btn_wrap)
        row2.addWidget(self.btn_linenums)
        row2.addWidget(_vsep())

        row2.addWidget(_svg_btn("upper", "Convertir selección o texto a MAYÚSCULAS", lambda: self._transform_case("upper")))
        row2.addWidget(_svg_btn("lower", "Convertir selección o texto a minúsculas", lambda: self._transform_case("lower")))
        row2.addWidget(_svg_btn("sort_az", "Ordenar líneas alfabéticamente (A→Z)", self._sort_lines))
        row2.addWidget(_svg_btn("dedupe", "Eliminar líneas duplicadas", self._dedupe_lines))
        row2.addWidget(_svg_btn("trim", "Limpiar espacios al final de cada línea", self._trim_trailing))
        row2.addWidget(_vsep())

        row2.addWidget(_svg_btn("clock", "Insertar Fecha y Hora actual", self._insert_timestamp))
        row2.addWidget(_svg_btn("hr", "Insertar línea separadora de texto (---)", self._insert_separator))
        row2.addWidget(_vsep())

        self.btn_find = _svg_btn("find", "Buscar y Reemplazar (Ctrl+F)", self._toggle_find_bar, checkable=True, checked=False)
        row2.addWidget(self.btn_find)
        row2.addStretch()
        rib_lay.addLayout(row2)

        main_lay.addWidget(ribbon)

        # ---------------------------------------------------------------------
        # 2. BARRA DE BUSCAR Y REEMPLAZAR (OCULTABLE)
        # ---------------------------------------------------------------------
        self.find_bar = QFrame()
        self.find_bar.setVisible(False)
        self.find_bar.setStyleSheet(
            "QFrame { background-color: #e2e8f0; border-bottom: 1px solid #cbd5e1; }"
            "QLineEdit { background-color: #ffffff; color: #1e293b; border: 1px solid #94a3b8; border-radius: 4px; padding: 3px 6px; }"
            "QPushButton { background-color: #2563eb; color: #ffffff; border: none; border-radius: 4px; padding: 4px 10px; font-weight: bold; font-size: 11px; }"
            "QPushButton:hover { background-color: #1d4ed8; }"
        )
        fb_lay = QHBoxLayout(self.find_bar)
        fb_lay.setContentsMargins(10, 4, 10, 4)
        fb_lay.setSpacing(6)
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Buscar texto...")
        self.find_input.returnPressed.connect(self._find_next)
        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Reemplazar por...")
        self.chk_case = QCheckBox("Mayús/Minús")
        self.chk_case.setStyleSheet("color: #1e293b; font-size: 11px;")
        btn_fnext = QPushButton("Siguiente")
        btn_fnext.clicked.connect(self._find_next)
        btn_rep = QPushButton("Reemplazar")
        btn_rep.setStyleSheet("background-color: #0d9488;")
        btn_rep.clicked.connect(self._replace_one)
        btn_rep_all = QPushButton("Reemplazar Todo")
        btn_rep_all.setStyleSheet("background-color: #d97706;")
        btn_rep_all.clicked.connect(self._replace_all)
        btn_fclose = QPushButton("Cerrar")
        btn_fclose.setStyleSheet("background-color: #64748b;")
        btn_fclose.clicked.connect(lambda: self._toggle_find_bar(False))

        fb_lay.addWidget(self.find_input, 1)
        fb_lay.addWidget(self.replace_input, 1)
        fb_lay.addWidget(self.chk_case)
        fb_lay.addWidget(btn_fnext)
        fb_lay.addWidget(btn_rep)
        fb_lay.addWidget(btn_rep_all)
        fb_lay.addWidget(btn_fclose)
        main_lay.addWidget(self.find_bar)

        # ---------------------------------------------------------------------
        # 3. MESA DE TRABAJO GRIS NEUTRA (#525659) CON HOJA CENTRADA
        # ---------------------------------------------------------------------
        self.workspace = QWidget()
        self.workspace.setStyleSheet("background-color: #525659;")
        ws_lay = QHBoxLayout(self.workspace)
        ws_lay.setContentsMargins(24, 18, 24, 18)
        ws_lay.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.paper_frame = QFrame()
        self.paper_frame.setMinimumWidth(680)
        self.paper_frame.setMaximumWidth(860)
        shadow = QGraphicsDropShadowEffect(self.paper_frame)
        shadow.setBlurRadius(18)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 110))
        self.paper_frame.setGraphicsEffect(shadow)

        pf_lay = QVBoxLayout(self.paper_frame)
        pf_lay.setContentsMargins(0, 0, 0, 0)

        self.editor = PlainPaperTextEdit(self.paper_frame)
        self.editor.setPlaceholderText("Escribe aquí el contenido en texto plano (UTF-8)...")
        self.editor.textChanged.connect(self._on_editor_text_changed)
        self.editor.cursorPositionChanged.connect(self._update_status)
        self.editor.zoom_requested.connect(self._adjust_zoom)
        pf_lay.addWidget(self.editor)

        ws_lay.addWidget(self.paper_frame, 1)
        main_lay.addWidget(self.workspace, 1)

        # ---------------------------------------------------------------------
        # 4. BARRA DE ESTADO INFERIOR (#1e1e2e)
        # ---------------------------------------------------------------------
        status_bar = QWidget()
        status_bar.setFixedHeight(26)
        status_bar.setStyleSheet("background-color: #1e1e2e; border-top: 1px solid #313244;")
        sb_lay = QHBoxLayout(status_bar)
        sb_lay.setContentsMargins(12, 2, 12, 2)
        sb_lay.setSpacing(12)

        self.status_lbl = QLabel("Línea: 1 | Columna: 1 | Líneas: 1 | Palabras: 0 | Caracteres: 0 | UTF-8")
        self.status_lbl.setStyleSheet("color: #cbd5e1; font-size: 11px; border: none;")
        sb_lay.addWidget(self.status_lbl, 1)

        self.zoom_lbl = QLabel("100%")
        self.zoom_lbl.setStyleSheet("color: #93c5fd; font-size: 11px; font-weight: bold; border: none;")
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(60, 180)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(110)
        self.zoom_slider.valueChanged.connect(self._on_zoom_slider)

        sb_lay.addWidget(QLabel("Zoom:"))
        sb_lay.addWidget(self.zoom_slider)
        sb_lay.addWidget(self.zoom_lbl)
        main_lay.addWidget(status_bar)

        # Atajos
        QShortcut(QKeySequence("Ctrl+F"), self, activated=lambda: self._toggle_find_bar(True))
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self.save_requested.emit)

    # -------------------------------------------------------------------------
    # API COMPATIBLE CON QTextEdit / QPlainTextEdit
    # -------------------------------------------------------------------------

    def setPlainText(self, text: str):
        self.editor.setPlainText(text or "")
        self._update_status()

    def toPlainText(self) -> str:
        return self.editor.toPlainText()

    def setText(self, text: str):
        self.setPlainText(text)

    def text(self) -> str:
        return self.toPlainText()

    # -------------------------------------------------------------------------
    # CONFIGURACIÓN VISUAL, ZOOM Y TEMAS
    # -------------------------------------------------------------------------

    def _on_editor_text_changed(self):
        self._update_status()
        self.textChanged.emit()

    def _on_font_changed(self, family: str):
        self._base_font_family = family
        self._apply_editor_font()

    def _on_size_changed(self, size_str: str):
        try:
            self._base_font_size = int(size_str)
            self._apply_editor_font()
        except ValueError:
            pass

    def _on_zoom_slider(self, val: int):
        self._zoom_pct = val
        self.zoom_lbl.setText(f"{val}%")
        self._apply_editor_font()

    def _adjust_zoom(self, delta: int):
        new_val = max(60, min(180, self._zoom_pct + delta))
        self.zoom_slider.setValue(new_val)

    def _apply_editor_font(self):
        pt = max(6.0, self._base_font_size * (self._zoom_pct / 100.0))
        f = QFont(self._base_font_family)
        f.setPointSizeF(pt)
        self.editor.setFont(f)
        self.editor._update_line_number_area_width(0)

    def _on_paper_size_changed(self, mode: str):
        self._paper_mode = mode
        if mode == "Carta":
            self.paper_frame.setMinimumWidth(680)
            self.paper_frame.setMaximumWidth(860)
        elif mode == "A4":
            self.paper_frame.setMinimumWidth(650)
            self.paper_frame.setMaximumWidth(794)
        else:
            self.paper_frame.setMinimumWidth(400)
            self.paper_frame.setMaximumWidth(16777215)

    def _apply_paper_theme(self, theme_name: str):
        bg, fg, g_bg, g_fg = self.PAPER_THEMES.get(theme_name, self.PAPER_THEMES["Papel Blanco"])
        self.paper_frame.setStyleSheet(f"QFrame {{ background-color: {bg}; border: 1px solid #334155; border-radius: 4px; }}")
        self.editor.setStyleSheet(
            f"QPlainTextEdit {{ background-color: {bg}; color: {fg}; border: none; padding: 26px 34px; selection-background-color: #3b82f6; selection-color: #ffffff; }}"
        )
        self.editor.set_gutter_colors(g_bg, g_fg)

    def _toggle_wrap(self, checked: bool):
        self.editor.setLineWrapMode(
            QPlainTextEdit.LineWrapMode.WidgetWidth if checked else QPlainTextEdit.LineWrapMode.NoWrap
        )

    def _toggle_line_numbers(self, checked: bool):
        self.editor.set_line_numbers_visible(checked)

    def _update_status(self):
        cur = self.editor.textCursor()
        line = cur.blockNumber() + 1
        col = cur.columnNumber() + 1
        txt = self.editor.toPlainText()
        lines_cnt = max(1, self.editor.blockCount())
        words_cnt = len(txt.split()) if txt.strip() else 0
        chars_cnt = len(txt)
        self.status_lbl.setText(
            f"Línea: {line} | Columna: {col} | Líneas: {lines_cnt:,} | Palabras: {words_cnt:,} | Caracteres: {chars_cnt:,} | UTF-8"
        )

    # -------------------------------------------------------------------------
    # UTILIDADES DE TEXTO PLANO
    # -------------------------------------------------------------------------

    def _transform_case(self, mode: str):
        cur = self.editor.textCursor()
        if cur.hasSelection():
            sel = cur.selectedText().replace("\u2029", "\n")
            cur.insertText(sel.upper() if mode == "upper" else sel.lower())
        else:
            pos = cur.position()
            txt = self.editor.toPlainText()
            new_txt = txt.upper() if mode == "upper" else txt.lower()
            self.editor.setPlainText(new_txt)
            cur.setPosition(min(pos, len(new_txt)))
            self.editor.setTextCursor(cur)

    def _sort_lines(self):
        lines = self.editor.toPlainText().splitlines()
        self.editor.setPlainText("\n".join(sorted(lines, key=lambda s: s.lower())))

    def _dedupe_lines(self):
        lines = self.editor.toPlainText().splitlines()
        seen = set()
        out = []
        for ln in lines:
            if ln not in seen:
                seen.add(ln)
                out.append(ln)
        self.editor.setPlainText("\n".join(out))

    def _trim_trailing(self):
        lines = [ln.rstrip() for ln in self.editor.toPlainText().splitlines()]
        self.editor.setPlainText("\n".join(lines))

    def _insert_timestamp(self):
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.editor.insertPlainText(now_str)

    def _insert_separator(self):
        self.editor.insertPlainText("\n" + ("-" * 60) + "\n")

    # -------------------------------------------------------------------------
    # BUSCAR Y REEMPLAZAR
    # -------------------------------------------------------------------------

    def _toggle_find_bar(self, checked: bool):
        self.find_bar.setVisible(checked)
        self.btn_find.setChecked(checked)
        if checked:
            self.find_input.setFocus()
            self.find_input.selectAll()

    def _find_next(self):
        needle = self.find_input.text()
        if not needle:
            return
        flags = QTextDocument.FindFlag(0)
        if self.chk_case.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if not self.editor.find(needle, flags):
            # Reiniciar desde el inicio
            cur = self.editor.textCursor()
            cur.movePosition(QTextCursor.MoveOperation.Start)
            self.editor.setTextCursor(cur)
            self.editor.find(needle, flags)

    def _replace_one(self):
        needle = self.find_input.text()
        rep = self.replace_input.text()
        if not needle:
            return
        cur = self.editor.textCursor()
        sel = cur.selectedText()
        match = (sel == needle) if self.chk_case.isChecked() else (sel.lower() == needle.lower())
        if match:
            cur.insertText(rep)
        self._find_next()

    def _replace_all(self):
        needle = self.find_input.text()
        rep = self.replace_input.text()
        if not needle:
            return
        txt = self.editor.toPlainText()
        if self.chk_case.isChecked():
            new_txt = txt.replace(needle, rep)
        else:
            import re
            new_txt = re.sub(re.escape(needle), lambda _: rep, txt, flags=re.IGNORECASE)
        self.editor.setPlainText(new_txt)

    # -------------------------------------------------------------------------
    # IMPORTAR / EXPORTAR .TXT
    # -------------------------------------------------------------------------

    def _import_txt_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Importar Archivo de Texto Plano", "",
            "Archivos de Texto (*.txt *.log *.csv *.ini *.md);;Todos (*)"
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    self.editor.setPlainText(f.read())
            except Exception as e:
                print(f"Error importing text file: {e}")

    def _export_txt_file(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar Texto Plano", "documento.txt", "Texto Plano (*.txt)"
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self.editor.toPlainText())
            except Exception as e:
                print(f"Error exporting text file: {e}")
