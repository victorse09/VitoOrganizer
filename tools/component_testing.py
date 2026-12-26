# -*- coding: utf-8 -*-
"""
Herramienta de Pruebas y Testeos de Componentes Electrónicos para VitoOrganizer.
Permite gestionar elementos de prueba por componente:
  1. Procedimiento y Texto (WordDocumentProcessorWidget en carpeta del componente)
  2. Medidor (selección de Instrumento/Herramienta + editor de tabla Parámetro/Valor/Unidad en JSON)
  3. Prueba Instrumento (completar mediciones de una tabla Medidor con resultado Pasa / Se Rechaza)
  4. Tabla Laboratorio (editor personalizado de tabla Parámetro/Valor/Unidad en JSON)
  5. Prueba de Laboratorio (completar mediciones de una Tabla Laboratorio con resultado Pasa / No Pasa)
Además incluye la vista de Resultados con detalle de cada test y exportación a PDF.
"""

import os
import json
import uuid
from datetime import datetime
from fpdf import FPDF
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QEvent
from PyQt6.QtGui import QIcon, QFont, QColor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QScrollArea, QStackedWidget, QDialog, QFormLayout, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QTextEdit, QFileDialog, QSizePolicy
)
from plugins.laboratorio.dialogs import get_component_dir, ask_spanish_confirmation
from plugins.laboratorio.pdf_export import clean_pdf_text, ChecklistPDF
from plugins.biblioteca.doc_translator import get_themed_svg_icon
from tools.word_editor import WordDocumentProcessorWidget


TEST_ITEM_TYPES = [
    "Procedimiento y Texto",
    "Medidor",
    "Prueba Instrumento",
    "Tabla Laboratorio",
    "Prueba de Laboratorio",
]


def _get_component_tests_dir(agenda_path: str, component: dict) -> str:
    comp_dir = get_component_dir(agenda_path, component)
    if not comp_dir:
        return ""
    tdir = os.path.join(comp_dir, "tests")
    os.makedirs(tdir, exist_ok=True)
    return tdir


def _save_json_file(path: str, data: dict):
    if not path:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def export_test_result_pdf(result_data: dict, component: dict, dest_path: str, agenda_path: str = "", page_format: str = "Letter"):
    """Genera un informe PDF institucional de un resultado de prueba de componente usando ChecklistPDF."""
    pdf = ChecklistPDF(agenda_path)
    pdf.agenda_subtitle = "Informe de Prueba y Medición de Componente"
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # Sección 1: Detalles del Componente y Prueba (estilo institucional)
    pdf.set_y(50)
    pdf.set_font("helvetica", "B", 14)
    pdf.set_text_color(255, 87, 34)
    pdf.cell(0, 10, clean_pdf_text("Detalles del Componente y Prueba"), ln=1, border="B")
    pdf.ln(4)

    y_start = pdf.get_y()
    pdf.set_text_color(50, 50, 50)

    def _draw_kv(k: str, v: str, y_pos: float):
        pdf.set_xy(15, y_pos)
        pdf.set_font("helvetica", "B", 10)
        pdf.cell(44, 6, clean_pdf_text(k))
        pdf.set_font("helvetica", "", 10)
        pdf.cell(90, 6, clean_pdf_text(str(v)))

    passed = bool(result_data.get("passed", False))
    status_txt = result_data.get("status_label", "PASA" if passed else "RECHAZADO")

    rows_kv = [
        ("Componente / Ítem:", component.get("name", "N/A")),
        ("Tipo / Categoría:", f"{component.get('type', '')} ({component.get('category', '')})"),
        ("Prueba:", result_data.get("test_name", "Sin nombre")),
        ("Tipo de Prueba:", result_data.get("test_type", "")),
        ("Fecha:", result_data.get("date", "")),
        ("Resultado:", status_txt),
    ]
    if result_data.get("equipment_name"):
        rows_kv.append(("Equipo / Medidor:", result_data.get("equipment_name", "")))
    if result_data.get("source_table_name"):
        rows_kv.append(("Tabla Base:", result_data.get("source_table_name", "")))

    for idx_kv, (k_txt, v_txt) in enumerate(rows_kv):
        _draw_kv(k_txt, v_txt, y_start + idx_kv * 6)

    # Imagen del componente a la derecha si existe en su carpeta
    img_path = ""
    comp_dir = get_component_dir(agenda_path, component) if agenda_path else ""
    if comp_dir and os.path.isdir(comp_dir):
        for fn in os.listdir(comp_dir):
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")) and not fn.startswith("pinout"):
                img_path = os.path.join(comp_dir, fn)
                break
    if img_path and os.path.isfile(img_path):
        try:
            pdf.image(img_path, x=150, y=y_start, w=45)
        except Exception:
            pass

    pdf.set_y(max(y_start + len(rows_kv) * 6 + 6, y_start + 34))

    # Insignia destacada de resultado
    if passed:
        pdf.set_fill_color(220, 252, 231)
        pdf.set_text_color(22, 101, 52)
    else:
        pdf.set_fill_color(254, 226, 226)
        pdf.set_text_color(153, 27, 27)
    pdf.set_font("helvetica", "B", 11)
    pdf.cell(0, 8, clean_pdf_text(f"  RESULTADO FINAL DE LA PRUEBA: {status_txt.upper()}"), border=1, ln=1, fill=True)
    pdf.ln(5)

    # Sección 2: Tabla de Mediciones
    pdf.set_font("helvetica", "B", 14)
    pdf.set_text_color(255, 87, 34)
    pdf.cell(0, 10, clean_pdf_text("Resultados de Mediciones"), ln=1, border="B")
    pdf.ln(4)

    rows = result_data.get("measurements", [])
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(34, 36, 54)
    pdf.set_font("helvetica", "B", 9)

    usable_w = pdf.w - 24
    col_w = [usable_w * 0.24, usable_w * 0.18, usable_w * 0.14, usable_w * 0.10, usable_w * 0.18, usable_w * 0.16]
    headers = ["Parámetro", "Valor Ref.", "Tolerancia", "Unidad", "Valor Medido", "Obs."]
    for w, h in zip(col_w, headers):
        pdf.cell(w, 8, clean_pdf_text(h), border=1, align="C", fill=True)
    pdf.ln()

    pdf.set_text_color(30, 30, 30)
    pdf.set_font("helvetica", "", 9)
    for idx, r in enumerate(rows):
        fill = (idx % 2 == 1)
        if fill:
            pdf.set_fill_color(245, 247, 250)
        vals = [
            r.get("parameter", ""),
            r.get("reference", ""),
            r.get("tolerance", ""),
            r.get("unit", ""),
            r.get("measured", ""),
            r.get("note", ""),
        ]
        for w, val in zip(col_w, vals):
            pdf.cell(w, 7, clean_pdf_text(str(val))[:40], border=1, fill=fill)
        pdf.ln()

    notes = result_data.get("notes", "").strip()
    if notes:
        pdf.ln(6)
        pdf.set_font("helvetica", "B", 12)
        pdf.set_text_color(255, 87, 34)
        pdf.cell(0, 8, clean_pdf_text("Notas y Observaciones:"), ln=1)
        pdf.set_text_color(50, 50, 50)
        pdf.set_font("helvetica", "", 10)
        pdf.multi_cell(0, 5, clean_pdf_text(notes))

    pdf.output(dest_path)


# =============================================================================
# DIÁLOGOS DE CREACIÓN / EDICIÓN DE ELEMENTOS DE PRUEBA
# =============================================================================

class ComponentTestItemDialog(QDialog):
    """Diálogo para agregar o editar un elemento de prueba de componente."""

    def __init__(self, component: dict, lab_data: dict = None, item_to_edit: dict = None, parent=None):
        super().__init__(parent)
        self.component = component
        self.lab_data = lab_data or {}
        self.item_to_edit = item_to_edit
        self.item_data = None
        self.is_delete = False

        self.setWindowTitle("Editar Elemento de Prueba" if item_to_edit else "Agregar Elemento de Prueba")
        self.setMinimumWidth(440)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Prueba de ganancia hFE, Medición con Multímetro...")
        if self.item_to_edit:
            self.name_input.setText(self.item_to_edit.get("name", ""))
        form.addRow("Nombre:", self.name_input)

        self.type_combo = QComboBox()
        self.type_combo.addItems(TEST_ITEM_TYPES)
        if self.item_to_edit:
            idx = self.type_combo.findText(self.item_to_edit.get("type", ""))
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
            self.type_combo.setEnabled(False)
        self.type_combo.currentTextChanged.connect(self._on_type_changed)
        form.addRow("Tipo de Elemento:", self.type_combo)

        # Equipo desde Instrumentos o Herramientas (para tipo 'Medidor')
        self.lbl_equip = QLabel("Equipo (Inst. / Herram.):")
        self.equip_combo = QComboBox()
        self.equip_combo.setEditable(True)
        equips = []
        for inst in self.lab_data.get("instruments", []):
            equips.append(f"[Instrumento] {inst.get('name', '')} ({inst.get('brand', '')} {inst.get('model', '')})".strip())
        for tool in self.lab_data.get("tools", []):
            equips.append(f"[Herramienta] {tool.get('name', '')} ({tool.get('brand', '')} {tool.get('model', '')})".strip())
        if not equips:
            equips = ["Multímetro Digital", "Probador de Componentes LCR-T4", "Osciloscopio"]
        self.equip_combo.addItems(equips)
        if self.item_to_edit and self.item_to_edit.get("equipment_name"):
            self.equip_combo.setCurrentText(self.item_to_edit.get("equipment_name", ""))
        form.addRow(self.lbl_equip, self.equip_combo)

        # Tabla origen (para 'Prueba Instrumento' y 'Prueba de Laboratorio')
        self.lbl_source_table = QLabel("Tabla Base:")
        self.source_table_combo = QComboBox()
        form.addRow(self.lbl_source_table, self.source_table_combo)

        layout.addLayout(form)

        btn_row = QHBoxLayout()
        if self.item_to_edit:
            btn_del = QPushButton("Eliminar")
            btn_del.setStyleSheet("background-color: #c62828; color: white; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_del.clicked.connect(self._on_delete)
            btn_row.addWidget(btn_del)
        btn_row.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_ok = QPushButton("Guardar")
        btn_ok.setStyleSheet("background-color: #2e7d32; color: white; font-weight: bold; padding: 6px 14px; border-radius: 4px;")
        btn_ok.clicked.connect(self._on_accept)
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_ok)
        layout.addLayout(btn_row)

        self._on_type_changed(self.type_combo.currentText())

    def _on_type_changed(self, t_name: str):
        is_medidor = (t_name == "Medidor")
        is_prueba_inst = (t_name == "Prueba Instrumento")
        is_prueba_lab = (t_name == "Prueba de Laboratorio")

        self.lbl_equip.setVisible(is_medidor)
        self.equip_combo.setVisible(is_medidor)

        show_src = is_prueba_inst or is_prueba_lab
        self.lbl_source_table.setVisible(show_src)
        self.source_table_combo.setVisible(show_src)

        if show_src:
            self.source_table_combo.clear()
            target_kind = "Medidor" if is_prueba_inst else "Tabla Laboratorio"
            test_items = self.component.get("test_items", [])
            for ti in test_items:
                if ti.get("type") == target_kind:
                    lbl = ti.get("name", "Tabla")
                    if ti.get("equipment_name"):
                        lbl += f" — {ti.get('equipment_name')}"
                    self.source_table_combo.addItem(lbl, ti.get("id"))
            if self.item_to_edit and self.item_to_edit.get("source_table_id"):
                idx = self.source_table_combo.findData(self.item_to_edit.get("source_table_id"))
                if idx >= 0:
                    self.source_table_combo.setCurrentIndex(idx)

    def _on_delete(self):
        if ask_spanish_confirmation(self, "Eliminar Elemento", f"¿Eliminar '{self.item_to_edit.get('name', '')}'?"):
            self.is_delete = True
            self.accept()

    def _on_accept(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Validación", "Ingresa un nombre para el elemento de prueba.")
            return
        t_name = self.type_combo.currentText()
        data = dict(self.item_to_edit) if self.item_to_edit else {}
        if not data.get("id"):
            data["id"] = f"tst_{uuid.uuid4().hex[:8]}"
        data["name"] = name
        data["type"] = t_name
        if t_name == "Medidor":
            data["equipment_name"] = self.equip_combo.currentText().strip()
            data.setdefault("table_rows", [])
        elif t_name == "Tabla Laboratorio":
            data.setdefault("table_rows", [])
        elif t_name in ("Prueba Instrumento", "Prueba de Laboratorio"):
            data["source_table_id"] = self.source_table_combo.currentData()
            data["source_table_name"] = self.source_table_combo.currentText()
        self.item_data = data
        self.accept()


# =============================================================================
# EDITOR DE TABLA DE PARÁMETROS (MEDIDOR / TABLA LABORATORIO) -> JSON
# =============================================================================

# =============================================================================
# EDITOR DE TABLA DE PARÁMETROS (MEDIDOR / TABLA LABORATORIO) -> JSON
# =============================================================================

class ParameterTableEditorWidget(QWidget):
    """Editor integrado de campos para crear/editar tablas (Parámetro, Valor, Unidad) guardadas en JSON."""
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    def __init__(self, test_item: dict, component: dict, agenda_path: str = "", lab_data: dict = None, parent=None):
        super().__init__(parent)
        self.test_item = test_item
        self.component = component
        self.agenda_path = agenda_path
        self.lab_data = lab_data or {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")

        # Cabecera oscura unificada
        hdr = QFrame()
        hdr.setFixedHeight(42)
        hdr.setStyleSheet("QFrame { background-color: #181825; border-bottom: 1px solid #313244; }")
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(12, 6, 12, 6)
        hl.setSpacing(10)

        btn_back = QPushButton(" Volver")
        icon_back = os.path.join(icons_dir, "left.svg")
        if os.path.exists(icon_back):
            btn_back.setIcon(QIcon(icon_back))
            btn_back.setIconSize(QSize(14, 14))
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #45475A; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #585B70; }")
        btn_back.clicked.connect(self.close_requested.emit)
        hl.addWidget(btn_back)

        lbl = QLabel(f"{self.test_item.get('type')}: <b>{self.test_item.get('name')}</b> <span style='font-size:12px; color:#94A3B8;'>({self.component.get('name', '')})</span>")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #CDD6F4; font-size: 14px; background: transparent;")
        hl.addWidget(lbl, 1)

        btn_save = QPushButton(" Guardar Tabla (JSON)")
        icon_save = os.path.join(icons_dir, "save.svg")
        if os.path.exists(icon_save):
            btn_save.setIcon(QIcon(icon_save))
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 14px; border-radius: 4px; background-color: #2E7D32; color: white; border: none; } QPushButton:hover { background-color: #1B5E20; }")
        btn_save.clicked.connect(self._save)
        hl.addWidget(btn_save)
        layout.addWidget(hdr)

        body = QWidget()
        body.setStyleSheet("background-color: #FAF8F0; color: #1E293B;")
        b_lay = QVBoxLayout(body)
        b_lay.setContentsMargins(18, 14, 18, 14)
        b_lay.setSpacing(10)

        if self.test_item.get("type") == "Medidor":
            eq_row = QHBoxLayout()
            eq_lbl = QLabel("Equipo de Medición:")
            eq_lbl.setStyleSheet("font-weight: bold; color: #334155;")
            eq_row.addWidget(eq_lbl)
            self.equip_combo = QComboBox()
            self.equip_combo.setEditable(True)
            self.equip_combo.setStyleSheet("QComboBox { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; border-radius: 4px; padding: 5px 8px; }")
            equips = []
            for inst in self.lab_data.get("instruments", []):
                equips.append(f"[Instrumento] {inst.get('name', '')} ({inst.get('brand', '')} {inst.get('model', '')})".strip())
            for tool in self.lab_data.get("tools", []):
                equips.append(f"[Herramienta] {tool.get('name', '')} ({tool.get('brand', '')} {tool.get('model', '')})".strip())
            if equips:
                self.equip_combo.addItems(equips)
            self.equip_combo.setCurrentText(self.test_item.get("equipment_name", ""))
            eq_row.addWidget(self.equip_combo, 1)
            b_lay.addLayout(eq_row)
        else:
            self.equip_combo = None

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Parámetro", "Valor Referencia", "Tolerancia (% / dgt)", "Unidad"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setStyleSheet(
            "QTableWidget { background-color: #FFFFFF; color: #1E293B; gridline-color: #E2E8F0; border: 1px solid #D0C070; border-radius: 6px; }"
            "QHeaderView::section { background-color: #EFE8D0; color: #334155; font-weight: bold; padding: 6px; border: 1px solid #D0C070; }"
        )
        b_lay.addWidget(self.table, 1)

        for r in self.test_item.get("table_rows", []):
            self._append_row(r.get("parameter", ""), r.get("value", ""), r.get("tolerance", ""), r.get("unit", ""))

        if self.table.rowCount() == 0:
            self._append_row("hFE / β", "", "±5%", "—")

        tb = QHBoxLayout()
        btn_add = QPushButton("+ Agregar Campo")
        btn_add.setStyleSheet("background-color: #1976D2; color: white; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
        btn_add.clicked.connect(lambda: self._append_row("", "", "±5%", ""))
        btn_del = QPushButton("Eliminar Fila")
        btn_del.setStyleSheet("background-color: #c62828; color: white; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
        btn_del.clicked.connect(self._remove_row)
        tb.addWidget(btn_add)
        tb.addWidget(btn_del)
        tb.addStretch()
        b_lay.addLayout(tb)

        layout.addWidget(body, 1)

    def _append_row(self, param: str, val: str, tol: str = "", unit: str = ""):
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.table.setItem(r, 0, QTableWidgetItem(param))
        self.table.setItem(r, 1, QTableWidgetItem(val))
        self.table.setItem(r, 2, QTableWidgetItem(tol))
        self.table.setItem(r, 3, QTableWidgetItem(unit))

    def _remove_row(self):
        r = self.table.currentRow()
        if r >= 0:
            self.table.removeRow(r)

    def _save(self):
        rows = []
        for r in range(self.table.rowCount()):
            p = (self.table.item(r, 0).text() if self.table.item(r, 0) else "").strip()
            v = (self.table.item(r, 1).text() if self.table.item(r, 1) else "").strip()
            tol = (self.table.item(r, 2).text() if self.table.item(r, 2) else "").strip()
            u = (self.table.item(r, 3).text() if self.table.item(r, 3) else "").strip()
            if p or v or tol or u:
                rows.append({"parameter": p, "value": v, "tolerance": tol, "unit": u})
        self.test_item["table_rows"] = rows
        if self.equip_combo is not None:
            self.test_item["equipment_name"] = self.equip_combo.currentText().strip()

        tdir = _get_component_tests_dir(self.agenda_path, self.component)
        if tdir:
            _save_json_file(os.path.join(tdir, f"{self.test_item.get('id')}.json"), self.test_item)
        QMessageBox.information(self, "Guardado", "Tabla de parámetros guardada en formato JSON.")
        self.saved.emit()


# =============================================================================
# EJECUCIÓN DE PRUEBA (PRUEBA INSTRUMENTO / PRUEBA DE LABORATORIO)
# =============================================================================

class TestExecutionWidget(QWidget):
    """Widget integrado para completar una tabla Medidor o Tabla Laboratorio y registrar Pasa / Rechaza."""
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    def __init__(self, test_item: dict, component: dict, agenda_path: str = "", parent=None):
        super().__init__(parent)
        self.test_item = test_item
        self.component = component
        self.agenda_path = agenda_path
        self.result_data = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")

        hdr = QFrame()
        hdr.setFixedHeight(42)
        hdr.setStyleSheet("QFrame { background-color: #181825; border-bottom: 1px solid #313244; }")
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(12, 6, 12, 6)
        hl.setSpacing(10)

        btn_back = QPushButton(" Volver")
        icon_back = os.path.join(icons_dir, "left.svg")
        if os.path.exists(icon_back):
            btn_back.setIcon(QIcon(icon_back))
            btn_back.setIconSize(QSize(14, 14))
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #45475A; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #585B70; }")
        btn_back.clicked.connect(self.close_requested.emit)
        hl.addWidget(btn_back)

        lbl = QLabel(f"{self.test_item.get('type')}: <b>{self.test_item.get('name')}</b> <span style='font-size:12px; color:#94A3B8;'>({self.component.get('name', '')})</span>")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #CDD6F4; font-size: 14px; background: transparent;")
        hl.addWidget(lbl, 1)

        btn_save = QPushButton(" Guardar Resultado")
        icon_save = os.path.join(icons_dir, "save.svg")
        if os.path.exists(icon_save):
            btn_save.setIcon(QIcon(icon_save))
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 14px; border-radius: 4px; background-color: #2E7D32; color: white; border: none; } QPushButton:hover { background-color: #1B5E20; }")
        btn_save.clicked.connect(self._save)
        hl.addWidget(btn_save)
        layout.addWidget(hdr)

        body = QWidget()
        body.setStyleSheet("background-color: #FAF8F0; color: #1E293B;")
        b_lay = QVBoxLayout(body)
        b_lay.setContentsMargins(18, 14, 18, 14)
        b_lay.setSpacing(10)

        is_inst = (self.test_item.get("type") == "Prueba Instrumento")
        target_kind = "Medidor" if is_inst else "Tabla Laboratorio"

        top_form = QFormLayout()
        self.table_combo = QComboBox()
        self.table_combo.setStyleSheet("QComboBox { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; border-radius: 4px; padding: 5px 8px; }")
        self.tables_map = {}
        for ti in self.component.get("test_items", []):
            if ti.get("type") == target_kind:
                lbl_t = ti.get("name", "Tabla")
                if ti.get("equipment_name"):
                    lbl_t += f" — {ti.get('equipment_name')}"
                self.table_combo.addItem(lbl_t, ti.get("id"))
                self.tables_map[ti.get("id")] = ti

        src_id = self.test_item.get("source_table_id")
        if src_id and src_id in self.tables_map:
            idx = self.table_combo.findData(src_id)
            if idx >= 0:
                self.table_combo.setCurrentIndex(idx)
        self.table_combo.currentIndexChanged.connect(self._load_selected_table)
        top_form.addRow(f"Seleccionar {target_kind}:", self.table_combo)
        b_lay.addLayout(top_form)

        self.meas_table = QTableWidget(0, 6)
        self.meas_table.setHorizontalHeaderLabels(["Parámetro", "Valor Ref.", "Tolerancia", "Unidad", "Valor Medido", "Observación"])
        self.meas_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.meas_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.meas_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.meas_table.setStyleSheet(
            "QTableWidget { background-color: #FFFFFF; color: #1E293B; gridline-color: #E2E8F0; border: 1px solid #D0C070; border-radius: 6px; }"
            "QHeaderView::section { background-color: #EFE8D0; color: #334155; font-weight: bold; padding: 6px; border: 1px solid #D0C070; }"
        )
        b_lay.addWidget(self.meas_table, 1)

        res_row = QHBoxLayout()
        res_row.addWidget(QLabel("<b>Resultado de la Prueba:</b>"))
        self.result_combo = QComboBox()
        self.result_combo.setStyleSheet("QComboBox { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; border-radius: 4px; padding: 5px 10px; font-weight: bold; }")
        if is_inst:
            self.result_combo.addItems(["Pasa", "Se Rechaza"])
        else:
            self.result_combo.addItems(["Pasa", "No Pasa"])
        res_row.addWidget(self.result_combo)
        res_row.addStretch()
        b_lay.addLayout(res_row)

        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Observaciones adicionales de la prueba...")
        self.notes_edit.setMaximumHeight(80)
        self.notes_edit.setStyleSheet("QTextEdit { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px; }")
        b_lay.addWidget(self.notes_edit)

        layout.addWidget(body, 1)
        self._load_selected_table()

    def _load_selected_table(self):
        self.meas_table.setRowCount(0)
        tid = self.table_combo.currentData()
        src = self.tables_map.get(tid)
        if not src:
            return
        for r_idx, row in enumerate(src.get("table_rows", [])):
            self.meas_table.insertRow(r_idx)
            for c_idx, val in enumerate([
                row.get("parameter", ""),
                row.get("value", ""),
                row.get("tolerance", ""),
                row.get("unit", "")
            ]):
                it = QTableWidgetItem(val)
                it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.meas_table.setItem(r_idx, c_idx, it)
            self.meas_table.setItem(r_idx, 4, QTableWidgetItem(""))
            self.meas_table.setItem(r_idx, 5, QTableWidgetItem(""))

    def _save(self):
        tid = self.table_combo.currentData()
        src = self.tables_map.get(tid, {})
        measurements = []
        for r in range(self.meas_table.rowCount()):
            measurements.append({
                "parameter": self.meas_table.item(r, 0).text() if self.meas_table.item(r, 0) else "",
                "reference": self.meas_table.item(r, 1).text() if self.meas_table.item(r, 1) else "",
                "tolerance": self.meas_table.item(r, 2).text() if self.meas_table.item(r, 2) else "",
                "unit": self.meas_table.item(r, 3).text() if self.meas_table.item(r, 3) else "",
                "measured": (self.meas_table.item(r, 4).text() if self.meas_table.item(r, 4) else "").strip(),
                "note": (self.meas_table.item(r, 5).text() if self.meas_table.item(r, 5) else "").strip(),
            })

        status_label = self.result_combo.currentText()
        passed = (status_label == "Pasa")
        res_id = f"res_{uuid.uuid4().hex[:8]}"
        self.result_data = {
            "id": res_id,
            "test_item_id": self.test_item.get("id"),
            "test_name": self.test_item.get("name"),
            "test_type": self.test_item.get("type"),
            "source_table_id": tid,
            "source_table_name": src.get("name", ""),
            "equipment_name": src.get("equipment_name", ""),
            "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "passed": passed,
            "status_label": status_label,
            "measurements": measurements,
            "notes": self.notes_edit.toPlainText().strip(),
        }
        self.component.setdefault("test_results", []).append(self.result_data)
        tdir = _get_component_tests_dir(self.agenda_path, self.component)
        if tdir:
            _save_json_file(os.path.join(tdir, f"{res_id}.json"), self.result_data)
        QMessageBox.information(self, "Resultado Registrado", f"Prueba guardada con resultado: {status_label}")
        self.saved.emit()


# =============================================================================
# VISOR DE DETALLE DE RESULTADO + EXPORTACIÓN PDF
# =============================================================================

class TestResultDetailWidget(QWidget):
    """Muestra integrado el detalle completo de un resultado de prueba y permite exportarlo a PDF."""
    close_requested = pyqtSignal()

    def __init__(self, result_data: dict, component: dict, agenda_path: str = "", parent=None):
        super().__init__(parent)
        self.result_data = result_data
        self.component = component
        self.agenda_path = agenda_path
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")

        hdr = QFrame()
        hdr.setFixedHeight(42)
        hdr.setStyleSheet("QFrame { background-color: #181825; border-bottom: 1px solid #313244; }")
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(12, 6, 12, 6)
        hl.setSpacing(10)

        btn_back = QPushButton(" Volver")
        icon_back = os.path.join(icons_dir, "left.svg")
        if os.path.exists(icon_back):
            btn_back.setIcon(QIcon(icon_back))
            btn_back.setIconSize(QSize(14, 14))
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #45475A; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #585B70; }")
        btn_back.clicked.connect(self.close_requested.emit)
        hl.addWidget(btn_back)

        lbl = QLabel(f"Resultado de Prueba: <b>{self.result_data.get('test_name', '')}</b> <span style='font-size:12px; color:#94A3B8;'>({self.component.get('name', '')})</span>")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #CDD6F4; font-size: 14px; background: transparent;")
        hl.addWidget(lbl, 1)

        btn_pdf = QPushButton(" Exportar PDF")
        icon_pdf = os.path.join(icons_dir, "document.svg")
        if os.path.exists(icon_pdf):
            btn_pdf.setIcon(QIcon(icon_pdf))
            btn_pdf.setIconSize(QSize(14, 14))
        btn_pdf.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_pdf.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 14px; border-radius: 4px; background-color: #D32F2F; color: white; border: none; } QPushButton:hover { background-color: #B71C1C; }")
        btn_pdf.clicked.connect(self._export_pdf)
        hl.addWidget(btn_pdf)
        layout.addWidget(hdr)

        body = QWidget()
        body.setStyleSheet("background-color: #FAF8F0; color: #1E293B;")
        b_lay = QVBoxLayout(body)
        b_lay.setContentsMargins(18, 14, 18, 14)
        b_lay.setSpacing(10)

        passed = bool(self.result_data.get("passed", False))
        status_txt = self.result_data.get("status_label", "Pasa" if passed else "Rechazado")
        badge_bg = "#dcfce7" if passed else "#fee2e2"
        badge_fg = "#166534" if passed else "#991b1b"

        info = QLabel(
            f"<h3 style='margin:0; color:#1E293B;'>{self.result_data.get('test_name', '')}</h3>"
            f"<b>Componente:</b> {self.component.get('name', '')} | "
            f"<b>Tipo:</b> {self.result_data.get('test_type', '')} | "
            f"<b>Fecha:</b> {self.result_data.get('date', '')}<br>"
            + (f"<b>Equipo:</b> {self.result_data.get('equipment_name', '')}<br>" if self.result_data.get("equipment_name") else "")
            + (f"<b>Tabla:</b> {self.result_data.get('source_table_name', '')}<br>" if self.result_data.get("source_table_name") else "")
        )
        info.setWordWrap(True)
        b_lay.addWidget(info)

        lbl_res = QLabel(f"RESULTADO: {status_txt.upper()}")
        lbl_res.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_res.setStyleSheet(
            f"background-color: {badge_bg}; color: {badge_fg}; font-weight: bold; "
            f"font-size: 13px; padding: 6px; border-radius: 6px; border: 1px solid {badge_fg};"
        )
        b_lay.addWidget(lbl_res)

        table = QTableWidget(0, 6)
        table.setHorizontalHeaderLabels(["Parámetro", "Valor Ref.", "Tolerancia", "Unidad", "Valor Medido", "Observación"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setStyleSheet(
            "QTableWidget { background-color: #FFFFFF; color: #1E293B; gridline-color: #E2E8F0; border: 1px solid #D0C070; border-radius: 6px; }"
            "QHeaderView::section { background-color: #EFE8D0; color: #334155; font-weight: bold; padding: 6px; border: 1px solid #D0C070; }"
        )
        for r_idx, row in enumerate(self.result_data.get("measurements", [])):
            table.insertRow(r_idx)
            for c_idx, k in enumerate(("parameter", "reference", "tolerance", "unit", "measured", "note")):
                table.setItem(r_idx, c_idx, QTableWidgetItem(str(row.get(k, ""))))
        b_lay.addWidget(table, 1)

        if self.result_data.get("notes"):
            lbl_n = QLabel(f"<b>Observaciones:</b> {self.result_data.get('notes')}")
            lbl_n.setWordWrap(True)
            b_lay.addWidget(lbl_n)

        layout.addWidget(body, 1)

    def _export_pdf(self):
        default_name = f"prueba_{self.component.get('name', 'comp').replace(' ', '_')}.pdf"
        path, _ = QFileDialog.getSaveFileName(self, "Exportar Resultado a PDF", default_name, "PDF (*.pdf)")
        if path:
            try:
                export_test_result_pdf(self.result_data, self.component, path, agenda_path=self.agenda_path)
                QMessageBox.information(self, "PDF Exportado", f"Informe guardado en:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Error PDF", str(e))


# =============================================================================
# EDITOR DE PROCEDIMIENTO Y TEXTO ENRIQUECIDO (MISMO DE PROYECTOS)
# =============================================================================

class ComponentProcedureWidget(QWidget):
    """Editor enriquecido integrado en página única (WordDocumentProcessorWidget) para procedimientos del componente."""
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    def __init__(self, test_item: dict, component: dict, agenda_path: str, parent=None):
        super().__init__(parent)
        self.test_item = test_item
        self.component = component
        self.agenda_path = agenda_path
        self.storage_dir = os.path.join(
            _get_component_tests_dir(agenda_path, component),
            str(test_item.get("id", "proc"))
        )
        self._setup_ui()
        self._load_doc()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")

        hdr = QFrame()
        hdr.setFixedHeight(42)
        hdr.setStyleSheet("QFrame { background-color: #181825; border-bottom: 1px solid #313244; }")
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(12, 6, 12, 6)
        hl.setSpacing(10)

        btn_back = QPushButton(" Volver")
        icon_back = os.path.join(icons_dir, "left.svg")
        if os.path.exists(icon_back):
            btn_back.setIcon(QIcon(icon_back))
            btn_back.setIconSize(QSize(14, 14))
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #45475A; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #585B70; }")
        btn_back.clicked.connect(self.close_requested.emit)
        hl.addWidget(btn_back)

        lbl = QLabel(f"Pruebas de Componente: <b>{self.test_item.get('name', '')}</b> <span style='font-size:12px; color:#94A3B8;'>({self.component.get('name', '')})</span>")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #CDD6F4; font-size: 14px; background: transparent;")
        hl.addWidget(lbl, 1)

        btn_pdf = QPushButton(" Exportar PDF")
        icon_pdf = os.path.join(icons_dir, "document.svg")
        if os.path.exists(icon_pdf):
            btn_pdf.setIcon(QIcon(icon_pdf))
            btn_pdf.setIconSize(QSize(14, 14))
        btn_pdf.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_pdf.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #D32F2F; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #B71C1C; }")
        btn_pdf.clicked.connect(self._export_pdf)
        hl.addWidget(btn_pdf)

        btn_save = QPushButton(" Guardar")
        icon_save = os.path.join(icons_dir, "save.svg")
        if os.path.exists(icon_save):
            btn_save.setIcon(QIcon(icon_save))
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 14px; border-radius: 4px; background-color: #2E7D32; color: white; border: none; } QPushButton:hover { background-color: #1B5E20; }")
        btn_save.clicked.connect(self._save_doc)
        hl.addWidget(btn_save)
        lay.addWidget(hdr)

        self.word_processor = WordDocumentProcessorWidget(self)
        self.word_processor.set_storage_dir(self.storage_dir)
        self.word_processor.save_requested.connect(self._save_doc)
        lay.addWidget(self.word_processor, 1)

    def _load_doc(self):
        html_p = os.path.join(self.storage_dir, "content.html")
        ps_p = os.path.join(self.storage_dir, "page_settings.json")
        if os.path.exists(ps_p):
            try:
                with open(ps_p, "r", encoding="utf-8") as f:
                    ps = json.load(f)
                self.word_processor.set_page_settings(
                    page_format=ps.get("page_format", "Carta"),
                    orientation=ps.get("orientation", "portrait"),
                    margin=ps.get("margin", "normal"),
                )
            except Exception:
                pass
        if os.path.exists(html_p):
            with open(html_p, "r", encoding="utf-8") as f:
                self.word_processor.setHtml(f.read())
        else:
            self.word_processor.setHtml(
                f"<h1>{self.test_item.get('name', 'Procedimiento')}</h1>"
                f"<p>Componente: <b>{self.component.get('name', '')}</b></p>"
                "<p>Describe aquí el procedimiento de medición o testeo...</p>"
            )

    def _save_doc(self):
        os.makedirs(self.storage_dir, exist_ok=True)
        html_data = self.word_processor.toHtml()
        with open(os.path.join(self.storage_dir, "content.html"), "w", encoding="utf-8") as f:
            f.write(html_data)
        with open(os.path.join(self.storage_dir, "content.xml"), "w", encoding="utf-8") as f:
            f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<document>\n{html_data}\n</document>')
        with open(os.path.join(self.storage_dir, "content.md"), "w", encoding="utf-8") as f:
            f.write(self.word_processor.toPlainText())
        with open(os.path.join(self.storage_dir, "page_settings.json"), "w", encoding="utf-8") as f:
            json.dump(self.word_processor.get_page_settings(), f, indent=2)
        QMessageBox.information(self, "Guardado", "Procedimiento guardado en la carpeta del componente.")
        self.saved.emit()

    def _export_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "Exportar Procedimiento a PDF", f"{self.test_item.get('name', 'proc')}.pdf", "PDF (*.pdf)")
        if path:
            if not path.lower().endswith('.pdf'):
                path += '.pdf'
            self.word_processor.export_direct_pdf(path)


# =============================================================================
# PANEL DERECHO DE PRUEBAS DE COMPONENTE (ESTILO PROYECTOS)
# =============================================================================

class ComponentTestsRightWidget(QWidget):
    """Página derecha para Pruebas de Componente (lista de elementos y vista de Resultados)."""
    component_modified = pyqtSignal(dict)
    open_procedure_requested = pyqtSignal(dict, dict)
    open_table_editor_requested = pyqtSignal(dict, dict)
    open_test_execution_requested = pyqtSignal(dict, dict)
    open_result_detail_requested = pyqtSignal(dict, dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.component = None
        self.agenda_path = ""
        self.lab_data = {}
        self._showing_results = False
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")

        # Barra de acciones superior (similar a Proyectos)
        top_bar = QHBoxLayout()
        self.lbl_section = QLabel("Pruebas de Componente")
        self.lbl_section.setStyleSheet("font-weight: bold; font-size: 13px; color: #333333;")
        top_bar.addWidget(self.lbl_section, 1)

        self.btn_results = QPushButton(" Resultados")
        self.btn_results.setIcon(QIcon(os.path.join(icons_dir, "chart.svg")))
        self.btn_results.setStyleSheet(
            "QPushButton { background-color: #1976D2; color: white; font-weight: bold; padding: 5px 10px; border-radius: 4px; font-size: 11px; }"
            "QPushButton:hover { background-color: #1565C0; }"
        )
        self.btn_results.clicked.connect(self._toggle_results_view)
        top_bar.addWidget(self.btn_results)

        self.btn_add = QPushButton(" + Agregar Elemento")
        self.btn_add.setStyleSheet(
            "QPushButton { background-color: #2e7d32; color: white; font-weight: bold; padding: 5px 12px; border-radius: 4px; font-size: 11px; }"
            "QPushButton:hover { background-color: #1b5e20; }"
        )
        self.btn_add.clicked.connect(self._on_add_element)
        top_bar.addWidget(self.btn_add)
        layout.addLayout(top_bar)

        # Stack: 0 = Lista de Elementos de Prueba, 1 = Listado de Resultados
        self.stack = QStackedWidget()

        # Página 0: Elementos
        self.scroll_items = QScrollArea()
        self.scroll_items.setWidgetResizable(True)
        self.scroll_items.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_items.setStyleSheet("QScrollArea { background-color: rgba(255,255,255,0.75); border: 1px solid #CCC; border-radius: 6px; }")
        self.items_container = QWidget()
        self.items_container.setMinimumWidth(0)
        self.items_container.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.items_container.setStyleSheet("background: transparent;")
        self.items_layout = QVBoxLayout(self.items_container)
        self.items_layout.setContentsMargins(6, 6, 6, 6)
        self.items_layout.setSpacing(6)
        self.scroll_items.setWidget(self.items_container)
        self.scroll_items.viewport().installEventFilter(self)
        self.stack.addWidget(self.scroll_items)

        # Página 1: Resultados
        self.scroll_results = QScrollArea()
        self.scroll_results.setWidgetResizable(True)
        self.scroll_results.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_results.setStyleSheet("QScrollArea { background-color: rgba(255,255,255,0.75); border: 1px solid #CCC; border-radius: 6px; }")
        self.results_container = QWidget()
        self.results_container.setMinimumWidth(0)
        self.results_container.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.results_container.setStyleSheet("background: transparent;")
        self.results_layout = QVBoxLayout(self.results_container)
        self.results_layout.setContentsMargins(6, 6, 6, 6)
        self.results_layout.setSpacing(6)
        self.scroll_results.setWidget(self.results_container)
        self.scroll_results.viewport().installEventFilter(self)
        self.stack.addWidget(self.scroll_results)

        layout.addWidget(self.stack, 1)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Resize:
            if obj is self.scroll_items.viewport():
                self.items_container.setMaximumWidth(max(100, obj.width()))
            elif obj is self.scroll_results.viewport():
                self.results_container.setMaximumWidth(max(100, obj.width()))
        return super().eventFilter(obj, event)

    def set_component(self, component: dict, agenda_path: str, lab_data: dict = None):
        self.component = component
        self.agenda_path = agenda_path or ""
        self.lab_data = lab_data or {}
        self._showing_results = False
        self.stack.setCurrentIndex(0)
        self.btn_results.setText(" Resultados")
        self.lbl_section.setText("Elementos de Prueba")
        self._refresh_items()

    def _toggle_results_view(self):
        self._showing_results = not self._showing_results
        if self._showing_results:
            self.stack.setCurrentIndex(1)
            self.btn_results.setText(" Volver a Pruebas")
            self.lbl_section.setText("Resultados de Mediciones")
            self._refresh_results()
        else:
            self.stack.setCurrentIndex(0)
            self.btn_results.setText(" Resultados")
            self.lbl_section.setText("Elementos de Prueba")
            self._refresh_items()

    def _refresh_items(self):
        while self.items_layout.count():
            ch = self.items_layout.takeAt(0)
            if ch and ch.widget():
                ch.widget().deleteLater()

        if not self.component:
            return
        items = self.component.get("test_items", [])
        if not items:
            lbl = QLabel("No hay elementos de prueba aún.\nUsa '+ Agregar Elemento' para crear procedimientos, tablas o pruebas.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("color: #666; font-style: italic; padding: 24px;")
            self.items_layout.addWidget(lbl)
        else:
            icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")
            icon_map = {
                "Procedimiento y Texto": "notes_dark.svg",
                "Medidor": "ruler.svg",
                "Prueba Instrumento": "test_probe.svg",
                "Tabla Laboratorio": "table_dark.svg",
                "Prueba de Laboratorio": "check.svg",
            }
            for ti in items:
                row_f = QFrame()
                row_f.setMinimumWidth(0)
                row_f.setCursor(Qt.CursorShape.PointingHandCursor)
                row_f.setStyleSheet(
                    "QFrame { background-color: #ffffff; border: 1px solid #d4d4d8; border-radius: 6px; }"
                    "QFrame:hover { border-color: #1976D2; background-color: #f8fafc; }"
                )
                rl = QHBoxLayout(row_f)
                rl.setContentsMargins(8, 8, 8, 8)
                rl.setSpacing(6)

                ic_lbl = QLabel()
                ic_path = os.path.join(icons_dir, icon_map.get(ti.get("type"), "document.svg"))
                ic_lbl.setPixmap(get_themed_svg_icon(ic_path, color_hex="#1E293B", size=20).pixmap(QSize(20, 20)))
                ic_lbl.setStyleSheet("border: none; background: transparent;")
                rl.addWidget(ic_lbl)

                sub = f"Tipo: {ti.get('type', '')}"
                if ti.get("equipment_name"):
                    sub += f" | {ti.get('equipment_name')}"
                txt_lbl = QLabel(f"<b style='font-size:12px; color:#111;'>{ti.get('name', '')}</b><br><span style='font-size:11px; color:#555;'>{sub}</span>")
                txt_lbl.setWordWrap(True)
                txt_lbl.setMinimumWidth(0)
                txt_lbl.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
                txt_lbl.setStyleSheet("border: none; background: transparent;")
                rl.addWidget(txt_lbl, 1)

                btn_open = QPushButton("Abrir")
                btn_open.setStyleSheet("background-color: #1976D2; color: white; font-weight: bold; padding: 4px 10px; border-radius: 4px; font-size: 11px;")
                btn_open.clicked.connect(lambda _, x=ti: self._open_test_item(x))
                rl.addWidget(btn_open)

                btn_ed = QPushButton("Edita")
                btn_ed.setStyleSheet("background-color: #f1f5f9; color: #1e293b; border: 1px solid #cbd5e1; font-weight: bold; padding: 4px 10px; border-radius: 4px; font-size: 11px;")
                btn_ed.clicked.connect(lambda _, x=ti: self._on_edit_element(x))
                rl.addWidget(btn_ed)

                self.items_layout.addWidget(row_f)
        self.items_layout.addStretch()

    def _refresh_results(self):
        while self.results_layout.count():
            ch = self.results_layout.takeAt(0)
            if ch and ch.widget():
                ch.widget().deleteLater()

        if not self.component:
            return
        results = self.component.get("test_results", [])
        if not results:
            lbl = QLabel("No hay resultados de mediciones registrados aún.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("color: #666; font-style: italic; padding: 24px;")
            self.results_layout.addWidget(lbl)
        else:
            for res in reversed(results):
                passed = bool(res.get("passed", False))
                status_txt = res.get("status_label", "Pasa" if passed else "Rechazado")
                col_fg = "#166534" if passed else "#991b1b"
                col_bg = "#dcfce7" if passed else "#fee2e2"

                card = QFrame()
                card.setMinimumWidth(0)
                card.setCursor(Qt.CursorShape.PointingHandCursor)
                card.setStyleSheet(
                    "QFrame { background-color: #ffffff; border: 1px solid #d4d4d8; border-radius: 6px; }"
                    "QFrame:hover { border-color: #1976D2; }"
                )
                cl = QHBoxLayout(card)
                cl.setContentsMargins(8, 8, 8, 8)
                cl.setSpacing(6)

                info = QLabel(
                    f"<b style='font-size:12px; color:#111;'>{res.get('test_name', '')}</b> "
                    f"<span style='color:#64748b; font-size:11px;'>({res.get('date', '')})</span><br>"
                    f"<span style='color:#475569; font-size:11px;'>{res.get('test_type', '')}"
                    + (f" — {res.get('equipment_name', '')}" if res.get("equipment_name") else "")
                    + "</span>"
                )
                info.setWordWrap(True)
                info.setMinimumWidth(0)
                info.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
                info.setStyleSheet("border: none; background: transparent;")
                cl.addWidget(info, 1)

                badge = QLabel(status_txt.upper())
                badge.setStyleSheet(
                    f"background-color: {col_bg}; color: {col_fg}; font-weight: bold; "
                    f"padding: 3px 8px; border-radius: 4px; font-size: 11px; border: 1px solid {col_fg};"
                )
                cl.addWidget(badge)

                btn_view = QPushButton("Ver / PDF")
                btn_view.setStyleSheet("background-color: #334155; color: white; font-weight: bold; padding: 4px 10px; border-radius: 4px; font-size: 11px;")
                btn_view.clicked.connect(lambda _, r=res: self._open_result_detail(r))
                cl.addWidget(btn_view)

                self.results_layout.addWidget(card)
        self.results_layout.addStretch()
        vw_r = self.scroll_results.viewport().width()
        if vw_r > 0:
            self.results_container.setMaximumWidth(vw_r)

    def _on_add_element(self):
        if not self.component:
            return
        dlg = ComponentTestItemDialog(self.component, lab_data=self.lab_data, parent=self)
        if dlg.exec() and dlg.item_data:
            self.component.setdefault("test_items", []).append(dlg.item_data)
            self.component_modified.emit(self.component)
            if self._showing_results:
                self._toggle_results_view()
            else:
                self._refresh_items()
            if dlg.item_data.get("type") in ("Medidor", "Tabla Laboratorio", "Procedimiento y Texto"):
                self._open_test_item(dlg.item_data)

    def _on_edit_element(self, test_item: dict):
        if not self.component:
            return
        dlg = ComponentTestItemDialog(self.component, lab_data=self.lab_data, item_to_edit=test_item, parent=self)
        if dlg.exec():
            items = self.component.get("test_items", [])
            if dlg.is_delete:
                if test_item in items:
                    items.remove(test_item)
            elif dlg.item_data:
                idx = items.index(test_item)
                items[idx] = dlg.item_data
            self.component_modified.emit(self.component)
            self._refresh_items()

    def _open_test_item(self, test_item: dict):
        if not self.component:
            return
        t = test_item.get("type", "")
        if t == "Procedimiento y Texto":
            self.open_procedure_requested.emit(test_item, self.component)
        elif t in ("Medidor", "Tabla Laboratorio"):
            self.open_table_editor_requested.emit(test_item, self.component)
        elif t in ("Prueba Instrumento", "Prueba de Laboratorio"):
            self.open_test_execution_requested.emit(test_item, self.component)

    def _open_result_detail(self, result_data: dict):
        if not self.component:
            return
        self.open_result_detail_requested.emit(result_data, self.component)
