# =============================================================================
# Vito Organizer v2.2 - Laboratorio Dialogs
# Diálogos para componentes electrónicos, instrumentos y herramientas
# =============================================================================

from PyQt6.QtCore import Qt, QDate, QTime
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QTextEdit, QPushButton, QComboBox, QSpinBox, QDoubleSpinBox, QCheckBox,
    QFormLayout, QMessageBox, QDateEdit, QTabWidget, QWidget, 
    QListWidget, QInputDialog, QListWidgetItem, QRadioButton, QButtonGroup, QGroupBox,
    QFileDialog, QScrollArea, QFrame, QTableWidget, QTableWidgetItem, QHeaderView
)
import os
import shutil
from plugins.plugin_base import IMAGE_FILE_FILTER, load_image_pixmap

def get_component_dir(agenda_path: str, item: dict) -> str:
    """Devuelve y asegura la existencia del directorio de almacenamiento del componente en laboratorio/componentes/."""
    if not agenda_path or not item:
        return ""
    safe_name = "".join([c for c in item.get('name', 'Componente') if c.isalnum() or c in (' ', '_', '-')]).strip() or 'Componente'
    safe_name = safe_name.replace(" ", "_")
    item_id = item.get('id', 'comp')
    folder_name = f"{item_id}_{safe_name}"
    comp_dir = os.path.join(agenda_path, 'laboratorio', 'componentes', folder_name)
    os.makedirs(comp_dir, exist_ok=True)
    return comp_dir


def ask_spanish_confirmation(parent, title: str, text: str) -> bool:
    """Muestra un mensaje de confirmación con botones en español ('Sí' y 'No')."""
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(text)
    msg.setIcon(QMessageBox.Icon.Question)
    btn_yes = msg.addButton("Sí", QMessageBox.ButtonRole.YesRole)
    btn_no = msg.addButton("No", QMessageBox.ButtonRole.NoRole)
    msg.setDefaultButton(btn_no)
    msg.exec()
    return msg.clickedButton() == btn_yes


def get_extra_storages_stock(item: dict) -> int:
    """Retorna la suma del stock de todos los almacenamientos adicionales de un componente."""
    if not isinstance(item, dict):
        return 0
    total = 0
    for s in item.get('extra_storages', []):
        if isinstance(s, dict):
            try:
                total += max(0, int(s.get('quantity', 0)))
            except (TypeError, ValueError):
                pass
    return total


def get_total_component_stock(item: dict) -> int:
    """Retorna la existencia total (stock principal + almacenamientos adicionales)."""
    if not isinstance(item, dict):
        return 0
    try:
        base = int(item.get('stock_quantity', 0))
    except (TypeError, ValueError):
        base = 0
    return base + get_extra_storages_stock(item)


class ExtraStorageDialog(QDialog):
    """Diálogo integrado para agregar o editar un almacenamiento (principal o adicional) sin editar stock."""

    def __init__(self, storage_data: dict = None, conditions: list = None, is_primary: bool = False, parent=None):
        super().__init__(parent)
        self.storage_data = dict(storage_data) if storage_data else {}
        self.conditions = conditions or []
        self.is_primary = is_primary
        if is_primary:
            self.setWindowTitle("Editar Almacenamiento")
        else:
            self.setWindowTitle("Editar Almacenamiento" if storage_data else "Agregar Almacenamiento")
        self.setMinimumWidth(400)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        self.label_combo = QComboBox()
        self.label_combo.setEditable(True)
        fallback_conditions = [
            "Nuevo (Sin uso)",
            "Reciclado / Desoldado",
            "Usado (Buen estado)",
            "Fake"
        ]
        items_list = list(dict.fromkeys(self.conditions)) if self.conditions else fallback_conditions
        default_lbl = self.storage_data.get('label', items_list[0] if items_list else 'Nuevo (Sin uso)')
        if default_lbl and default_lbl not in items_list:
            items_list = items_list + [default_lbl]
        self.label_combo.addItems(items_list)
        self.label_combo.setCurrentText(default_lbl)
        form.addRow("Condición / Estado:", self.label_combo)

        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("Ej: Cajón 3A, Caja Reciclados #1...")
        self.location_input.setText(self.storage_data.get('location', ''))
        form.addRow("Ubicación:", self.location_input)

        self.qty_spin = QSpinBox()
        self.qty_spin.setRange(0, 999999)
        self.qty_spin.setValue(int(self.storage_data.get('quantity', 0)))
        self.qty_spin.setEnabled(False)
        self.qty_spin.setToolTip("El stock no es editable aquí; se gestiona exclusivamente desde el módulo Bodega.")
        form.addRow("Stock Actual:", self.qty_spin)

        self.tested_combo = QComboBox()
        self.tested_combo.addItems(["Sí", "No"])
        is_tested = bool(self.storage_data.get('tested', True))
        self.tested_combo.setCurrentIndex(0 if is_tested else 1)
        form.addRow("Testeado:", self.tested_combo)

        layout.addLayout(form)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_ok = QPushButton("Aceptar")
        btn_ok.setStyleSheet("background-color: #2e7d32; color: white; font-weight: bold; padding: 6px 14px; border-radius: 4px;")
        btn_ok.clicked.connect(self._on_accept)
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_ok)
        layout.addLayout(btn_row)

    def _on_accept(self):
        lbl = self.label_combo.currentText().strip() or ("Nuevo (Sin uso)" if self.is_primary else "Adicional")
        loc = self.location_input.text().strip()
        if not loc and not self.is_primary:
            QMessageBox.warning(self, "Validación", "Ingresa la ubicación física de este almacenamiento.")
            return
        self.storage_data = {
            'label': lbl,
            'location': loc,
            'quantity': self.qty_spin.value(),
            'tested': (self.tested_combo.currentIndex() == 0)
        }
        self.accept()


class StoragesManagerDialog(QDialog):
    """Diálogo dedicado para editar almacenamientos de un componente desde Bodega."""

    def __init__(self, component_item: dict, conditions: list = None, parent=None):
        super().__init__(parent)
        self.component_item = component_item
        self.conditions = conditions or []
        self.primary_storage = {
            'label': component_item.get('condition', 'Nuevo (Sin uso)'),
            'location': component_item.get('storage_location', ''),
            'quantity': int(component_item.get('stock_quantity', 0)),
            'tested': bool(component_item.get('tested', True)),
        }
        self.extra_storages = [
            {
                'label': s.get('label', 'Adicional'),
                'location': s.get('location', ''),
                'quantity': max(0, int(s.get('quantity', 0))),
                'tested': bool(s.get('tested', True)),
            }
            for s in component_item.get('extra_storages', []) if isinstance(s, dict)
        ]
        self.setWindowTitle(f"Almacenamientos — {component_item.get('name', 'Componente')}")
        self.setMinimumWidth(520)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Condición / Tipo", "Ubicación", "Stock", "Testeado"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemDoubleClicked.connect(lambda _: self._edit_row())
        layout.addWidget(self.table)

        row_btns = QHBoxLayout()
        self.lbl_summary = QLabel()
        self.lbl_summary.setStyleSheet("font-size: 11px; font-weight: bold; color: #94a3b8;")
        row_btns.addWidget(self.lbl_summary, 1)

        btn_add = QPushButton("+ Agregar")
        btn_add.setStyleSheet("background-color: #1976D2; color: white; font-weight: bold; padding: 5px 10px; border-radius: 4px;")
        btn_add.clicked.connect(self._add_row)
        btn_edit = QPushButton("Editar")
        btn_edit.clicked.connect(self._edit_row)
        btn_del = QPushButton("Eliminar")
        btn_del.setStyleSheet("background-color: #c62828; color: white; padding: 5px 10px; border-radius: 4px;")
        btn_del.clicked.connect(self._del_row)
        row_btns.addWidget(btn_add)
        row_btns.addWidget(btn_edit)
        row_btns.addWidget(btn_del)
        layout.addLayout(row_btns)

        bottom = QHBoxLayout()
        bottom.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Almacenamientos")
        btn_save.setStyleSheet("background-color: #2e7d32; color: white; font-weight: bold; padding: 6px 14px; border-radius: 4px;")
        btn_save.clicked.connect(self._save)
        bottom.addWidget(btn_cancel)
        bottom.addWidget(btn_save)
        layout.addLayout(bottom)

        self._refresh_table()

    def _refresh_table(self):
        self.table.setRowCount(0)
        all_rows = [(True, self.primary_storage)] + [(False, s) for s in self.extra_storages]
        total = 0
        for r, (is_p, st) in enumerate(all_rows):
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(st.get('label', '')))
            self.table.setItem(r, 1, QTableWidgetItem(st.get('location', '') or "Sin definir"))
            qty = max(0, int(st.get('quantity', 0)))
            total += qty
            qi = QTableWidgetItem(str(qty))
            qi.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(r, 2, qi)
            ti = QTableWidgetItem("Sí" if st.get('tested', True) else "No")
            ti.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(r, 3, ti)
        self.lbl_summary.setText(f"Stock Total Actual: {total} unidades")

    def _add_row(self):
        dlg = ExtraStorageDialog(conditions=self.conditions, is_primary=False, parent=self)
        if dlg.exec() and dlg.storage_data:
            self.extra_storages.append(dlg.storage_data)
            self._refresh_table()

    def _edit_row(self):
        r = self.table.currentRow()
        if r == 0:
            dlg = ExtraStorageDialog(self.primary_storage, conditions=self.conditions, is_primary=True, parent=self)
            if dlg.exec() and dlg.storage_data:
                self.primary_storage = dlg.storage_data
                self._refresh_table()
        elif 1 <= r <= len(self.extra_storages):
            dlg = ExtraStorageDialog(self.extra_storages[r - 1], conditions=self.conditions, is_primary=False, parent=self)
            if dlg.exec() and dlg.storage_data:
                self.extra_storages[r - 1] = dlg.storage_data
                self._refresh_table()

    def _del_row(self):
        r = self.table.currentRow()
        if r == 0:
            QMessageBox.information(self, "Aviso", "El almacenamiento principal no se puede eliminar.")
            return
        if 1 <= r <= len(self.extra_storages):
            self.extra_storages.pop(r - 1)
            self._refresh_table()

    def _save(self):
        self.component_item['condition'] = self.primary_storage['label']
        self.component_item['storage_location'] = self.primary_storage['location']
        self.component_item['tested'] = self.primary_storage['tested']
        self.component_item['extra_storages'] = self.extra_storages
        self.accept()


class ComponentDialog(QDialog):
    """Diálogo para crear o editar un componente electrónico."""
    def __init__(self, item_to_edit: dict = None, lists: dict = None, parent=None, agenda_path: str = None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.lists = lists or {}
        self.agenda_path = agenda_path
        self.item_data = None
        self.is_delete = False

        self.setWindowTitle("Editar Componente Electrónico" if item_to_edit else "Nuevo Componente Electrónico")
        self.setMinimumWidth(460)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Resistencia 10k 1/4W, ATmega328P, NE555...")
        if self.item_to_edit: self.name_input.setText(self.item_to_edit.get('name', ''))
        form.addRow("Nombre / Valor:", self.name_input)

        self.type_combo = QComboBox()
        self.type_combo.addItems(self.lists.get('component_types', []))
        if self.item_to_edit:
            idx = self.type_combo.findText(self.item_to_edit.get('type', ''))
            if idx >= 0: self.type_combo.setCurrentIndex(idx)
        form.addRow("Tipo:", self.type_combo)

        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        self.category_combo.addItems(self.lists.get('component_categories', []))
        if self.item_to_edit:
            self.category_combo.setCurrentText(self.item_to_edit.get('category', ''))
        else:
            self.category_combo.setCurrentText('')
        form.addRow("Categoría / Encapsulado:", self.category_combo)

        self.min_stock_spin = QSpinBox()
        self.min_stock_spin.setRange(0, 999999)
        if self.item_to_edit: self.min_stock_spin.setValue(self.item_to_edit.get('min_stock_quantity', 0))
        else: self.min_stock_spin.setValue(0)
        form.addRow("Stock Mínimo (Reposición):", self.min_stock_spin)

        self.cost_spin = QDoubleSpinBox()
        self.cost_spin.setRange(0.0, 99999999.0)
        self.cost_spin.setDecimals(2)
        if self.item_to_edit: self.cost_spin.setValue(self.item_to_edit.get('cost_value', 0.0))
        else: self.cost_spin.setValue(0.0)
        from config.settings import Settings
        settings = Settings.load()
        currency = getattr(settings.general, 'cost_currency', 'CLP')
        self.cost_spin.setSuffix(f" {currency}")
        form.addRow("Costo Unitario:", self.cost_spin)

        self.datasheet_input = QLineEdit()
        self.datasheet_input.setPlaceholderText("https://... o ruta a PDF de Datasheet")
        if self.item_to_edit: self.datasheet_input.setText(self.item_to_edit.get('datasheet', ''))
        form.addRow("Datasheet (URL/Ruta):", self.datasheet_input)

        pinout_row_layout = QHBoxLayout()
        pinout_row_layout.setContentsMargins(0, 0, 0, 0)
        pinout_row_layout.setSpacing(6)
        self.pinout_input = QLineEdit()
        self.pinout_input.setPlaceholderText("Ruta a archivo de imagen con el Pinout...")
        if self.item_to_edit:
            self.pinout_input.setText(self.item_to_edit.get('pinout_image', ''))
        pinout_row_layout.addWidget(self.pinout_input, 1)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'resources', 'icons')
        self.btn_browse_pinout = QPushButton("Examinar...")
        self.btn_browse_pinout.setIcon(QIcon(os.path.join(icons_dir, 'open_folder.svg')))
        self.btn_browse_pinout.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_browse_pinout.setToolTip("Seleccionar archivo de imagen con el Pinout del componente")
        self.btn_browse_pinout.clicked.connect(self._browse_pinout_image)
        pinout_row_layout.addWidget(self.btn_browse_pinout)

        form.addRow("Pinout (Imagen):", pinout_row_layout)

        layout.addLayout(form)

        # Herramienta Integrada de Almacenamientos (Principal + Adicionales; Stock solo lectura, gestionado en Bodega)
        if self.item_to_edit:
            self.primary_storage = {
                'label': self.item_to_edit.get('condition', 'Nuevo (Sin uso)'),
                'location': self.item_to_edit.get('storage_location', ''),
                'quantity': int(self.item_to_edit.get('stock_quantity', 0)),
                'tested': bool(self.item_to_edit.get('tested', True)),
            }
            self.extra_storages = [
                {
                    'label': s.get('label', 'Reciclado / Recuperado'),
                    'location': s.get('location', ''),
                    'quantity': max(0, int(s.get('quantity', 0))),
                    'tested': bool(s.get('tested', True)),
                }
                for s in self.item_to_edit.get('extra_storages', []) if isinstance(s, dict)
            ]
        else:
            self.primary_storage = {
                'label': 'Nuevo (Sin uso)',
                'location': '',
                'quantity': 0,
                'tested': True,
            }
            self.extra_storages = []

        gb_extra = QGroupBox("Almacenamientos Integrados (Stock gestionado desde Bodega)")
        gb_lay = QVBoxLayout(gb_extra)
        gb_lay.setSpacing(6)

        self.extra_table = QTableWidget(0, 4)
        self.extra_table.setHorizontalHeaderLabels(["Condición / Tipo", "Ubicación", "Stock", "Testeado"])
        self.extra_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.extra_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.extra_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.extra_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.extra_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.extra_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.extra_table.setMinimumHeight(110)
        self.extra_table.setMaximumHeight(145)
        self.extra_table.itemDoubleClicked.connect(lambda _: self._edit_extra_storage())
        gb_lay.addWidget(self.extra_table)

        extra_btns = QHBoxLayout()
        self.lbl_stock_summary = QLabel()
        self.lbl_stock_summary.setStyleSheet("font-size: 11px; color: #475569; font-weight: bold;")
        extra_btns.addWidget(self.lbl_stock_summary, 1)

        btn_add_extra = QPushButton("+ Agregar")
        btn_add_extra.setStyleSheet("background-color: #1976D2; color: white; font-weight: bold; padding: 4px 10px; border-radius: 4px;")
        btn_add_extra.clicked.connect(self._add_extra_storage)
        btn_edit_extra = QPushButton("Editar")
        btn_edit_extra.clicked.connect(self._edit_extra_storage)
        btn_del_extra = QPushButton("Eliminar")
        btn_del_extra.setStyleSheet("background-color: #c62828; color: white; padding: 4px 10px; border-radius: 4px;")
        btn_del_extra.clicked.connect(self._del_extra_storage)
        extra_btns.addWidget(btn_add_extra)
        extra_btns.addWidget(btn_edit_extra)
        extra_btns.addWidget(btn_del_extra)
        gb_lay.addLayout(extra_btns)

        layout.addWidget(gb_extra)
        self._refresh_extra_storages_table()

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Componente")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Componente")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _browse_pinout_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar Imagen de Pinout del Componente",
            "",
            IMAGE_FILE_FILTER
        )
        if file_path:
            self.pinout_input.setText(file_path)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{self.item_to_edit.get('name')}'?\nEl elemento se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        comp_id = self.item_to_edit.get('id') if self.item_to_edit else f"comp_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}"
        pinout_val = self.pinout_input.text().strip()

        if self.agenda_path and self.item_to_edit:
            old_name = self.item_to_edit.get('name', '')
            if old_name and old_name != name:
                old_safe = "".join([c for c in old_name if c.isalnum() or c in (' ', '_', '-')]).strip().replace(" ", "_") or 'Componente'
                new_safe = "".join([c for c in name if c.isalnum() or c in (' ', '_', '-')]).strip().replace(" ", "_") or 'Componente'
                old_comp_dir = os.path.join(self.agenda_path, 'laboratorio', 'componentes', f"{comp_id}_{old_safe}")
                new_comp_dir = os.path.join(self.agenda_path, 'laboratorio', 'componentes', f"{comp_id}_{new_safe}")
                if os.path.exists(old_comp_dir) and not os.path.exists(new_comp_dir):
                    try:
                        shutil.move(old_comp_dir, new_comp_dir)
                        if pinout_val and not os.path.isabs(pinout_val):
                            old_rel_prefix = os.path.relpath(old_comp_dir, self.agenda_path)
                            new_rel_prefix = os.path.relpath(new_comp_dir, self.agenda_path)
                            if pinout_val.startswith(old_rel_prefix):
                                pinout_val = new_rel_prefix + pinout_val[len(old_rel_prefix):]
                    except Exception:
                        pass

        if pinout_val and self.agenda_path:
            full_candidate = pinout_val if os.path.isabs(pinout_val) else os.path.join(self.agenda_path, pinout_val)
            if os.path.exists(full_candidate) and os.path.isfile(full_candidate):
                comp_dir = get_component_dir(self.agenda_path, {'id': comp_id, 'name': name})
                dest_path = os.path.join(comp_dir, os.path.basename(full_candidate))
                try:
                    if os.path.abspath(full_candidate) != os.path.abspath(dest_path):
                        shutil.copy2(full_candidate, dest_path)
                        # Si provenía de la carpeta temporal antigua laboratorio/pinouts/, limpiar el archivo antiguo
                        old_pinouts_dir = os.path.abspath(os.path.join(self.agenda_path, 'laboratorio', 'pinouts'))
                        try:
                            if os.path.commonpath([os.path.abspath(full_candidate), old_pinouts_dir]) == old_pinouts_dir:
                                os.remove(full_candidate)
                        except Exception:
                            pass
                    pinout_val = os.path.relpath(dest_path, self.agenda_path)
                except Exception:
                    pass

        self.item_data = dict(self.item_to_edit) if self.item_to_edit else {}
        self.item_data.update({
            'id': comp_id,
            'name': name,
            'type': self.type_combo.currentText(),
            'category': self.category_combo.currentText().strip(),
            'storage_location': self.primary_storage.get('location', ''),
            'stock_quantity': self.primary_storage.get('quantity', 0),
            'min_stock_quantity': self.min_stock_spin.value(),
            'cost_value': self.cost_spin.value(),
            'tested': bool(self.primary_storage.get('tested', True)),
            'condition': self.primary_storage.get('label', 'Nuevo (Sin uso)'),
            'datasheet': self.datasheet_input.text().strip(),
            'pinout_image': pinout_val,
            'extra_storages': self.extra_storages,
            'movements': self.item_to_edit.get('movements', []) if self.item_to_edit else []
        })
        self.accept()

    def _refresh_extra_storages_table(self):
        self.extra_table.setRowCount(0)
        all_rows = [(True, self.primary_storage)] + [(False, s) for s in self.extra_storages]
        base_stock = 0
        extra_total = 0
        for row_idx, (is_primary, st) in enumerate(all_rows):
            self.extra_table.insertRow(row_idx)
            self.extra_table.setItem(row_idx, 0, QTableWidgetItem(st.get('label', '')))
            self.extra_table.setItem(row_idx, 1, QTableWidgetItem(st.get('location', '') or "Sin definir"))
            qty = max(0, int(st.get('quantity', 0)))
            if is_primary:
                base_stock = qty
            else:
                extra_total += qty
            q_item = QTableWidgetItem(str(qty))
            q_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.extra_table.setItem(row_idx, 2, q_item)
            t_item = QTableWidgetItem("Sí" if st.get('tested', True) else "No")
            t_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.extra_table.setItem(row_idx, 3, t_item)
        self.lbl_stock_summary.setText(
            f"Stock Total: {base_stock + extra_total} unidades ({len(all_rows)} {'ubicaciones' if len(all_rows) > 1 else 'ubicación'})"
        )

    def _add_extra_storage(self):
        conds = self.lists.get('component_conditions', [])
        dlg = ExtraStorageDialog(conditions=conds, is_primary=False, parent=self)
        if dlg.exec() and dlg.storage_data:
            self.extra_storages.append(dlg.storage_data)
            self._refresh_extra_storages_table()

    def _edit_extra_storage(self):
        row = self.extra_table.currentRow()
        conds = self.lists.get('component_conditions', [])
        if row == 0:
            dlg = ExtraStorageDialog(self.primary_storage, conditions=conds, is_primary=True, parent=self)
            if dlg.exec() and dlg.storage_data:
                self.primary_storage = dlg.storage_data
                self._refresh_extra_storages_table()
        elif 1 <= row <= len(self.extra_storages):
            dlg = ExtraStorageDialog(self.extra_storages[row - 1], conditions=conds, is_primary=False, parent=self)
            if dlg.exec() and dlg.storage_data:
                self.extra_storages[row - 1] = dlg.storage_data
                self._refresh_extra_storages_table()

    def _del_extra_storage(self):
        row = self.extra_table.currentRow()
        if row == 0:
            QMessageBox.information(self, "Aviso", "El almacenamiento principal no se puede eliminar; usa 'Editar' para modificarlo.")
            return
        if 1 <= row <= len(self.extra_storages):
            self.extra_storages.pop(row - 1)
            self._refresh_extra_storages_table()


class PinoutViewerDialog(QDialog):
    """Ventana emergente para visualizar la imagen del Pinout de un componente."""
    def __init__(self, component_name: str, image_path: str, parent=None):
        super().__init__(parent)
        self.component_name = component_name
        self.image_path = image_path
        self._orig_pixmap = load_image_pixmap(image_path)
        self._zoom_factor = 1.0
        self._fit_mode = True

        self.setWindowTitle(f"Pinout de Componente — {component_name}")
        self.setMinimumSize(560, 440)
        self.resize(680, 520)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Cabecera con título y controles de zoom
        hdr_layout = QHBoxLayout()
        lbl_title = QLabel(f"<b style='font-size:14px; color:#cdd6f4;'>Pinout: {self.component_name}</b>")
        lbl_title.setStyleSheet("background: transparent; border: none;")
        hdr_layout.addWidget(lbl_title, 1)

        btn_zoom_out = QPushButton("−")
        btn_zoom_out.setFixedSize(30, 26)
        btn_zoom_out.setToolTip("Alejar imagen")
        btn_zoom_out.clicked.connect(lambda: self._change_zoom(0.8))
        hdr_layout.addWidget(btn_zoom_out)

        btn_fit = QPushButton("Ajustar")
        btn_fit.setFixedHeight(26)
        btn_fit.setToolTip("Ajustar imagen al tamaño de la ventana")
        btn_fit.clicked.connect(self._set_fit_mode)
        hdr_layout.addWidget(btn_fit)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedSize(30, 26)
        btn_zoom_in.setToolTip("Acercar imagen")
        btn_zoom_in.clicked.connect(lambda: self._change_zoom(1.25))
        hdr_layout.addWidget(btn_zoom_in)

        layout.addLayout(hdr_layout)

        # Área de visualización con fondo claro para diagramas con transparencia
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("""
            QScrollArea {
                background-color: #FFFFFF;
                border: 1px solid #45475a;
                border-radius: 6px;
            }
        """)

        self.img_label = QLabel()
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setStyleSheet("background-color: #FFFFFF; color: #333333; padding: 10px;")
        self.scroll.setWidget(self.img_label)
        layout.addWidget(self.scroll, 1)

        # Botón cerrar
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_close = QPushButton("Cerrar")
        btn_close.setObjectName("primaryButton")
        btn_close.setDefault(True)
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)
        layout.addLayout(btn_layout)

        self._render_image()

    def _set_fit_mode(self):
        self._fit_mode = True
        self._zoom_factor = 1.0
        self._render_image()

    def _change_zoom(self, factor: float):
        if self._orig_pixmap.isNull():
            return
        if self._fit_mode:
            vp = self.scroll.viewport().size()
            avail_w = max(100, vp.width() - 24)
            avail_h = max(100, vp.height() - 24)
            ratio_w = avail_w / max(1, self._orig_pixmap.width())
            ratio_h = avail_h / max(1, self._orig_pixmap.height())
            self._zoom_factor = min(ratio_w, ratio_h)
            self._fit_mode = False
        self._zoom_factor = max(0.2, min(5.0, self._zoom_factor * factor))
        self._render_image()

    def _render_image(self):
        if self._orig_pixmap.isNull():
            self.img_label.setText("No se pudo cargar la imagen del Pinout.")
            return
        if self._fit_mode:
            vp = self.scroll.viewport().size()
            avail_w = max(200, vp.width() - 24)
            avail_h = max(160, vp.height() - 24)
            scaled = self._orig_pixmap.scaled(
                avail_w, avail_h,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.img_label.setPixmap(scaled)
        else:
            target_w = max(50, int(self._orig_pixmap.width() * self._zoom_factor))
            target_h = max(50, int(self._orig_pixmap.height() * self._zoom_factor))
            scaled = self._orig_pixmap.scaled(
                target_w, target_h,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.img_label.setPixmap(scaled)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._fit_mode:
            self._render_image()


class InstrumentDialog(QDialog):
    """Diálogo para crear o editar un instrumento de laboratorio."""
    def __init__(self, item_to_edit: dict = None, lists: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.lists = lists or {}
        self.item_data = None
        self.is_delete = False

        self.setWindowTitle("Editar Instrumento de Lab" if item_to_edit else "Nuevo Instrumento de Lab")
        self.setMinimumWidth(440)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Osciloscopio Digital 100MHz, Multímetro True RMS...")
        if self.item_to_edit: self.name_input.setText(self.item_to_edit.get('name', ''))
        form.addRow("Nombre Instrumento:", self.name_input)

        self.type_combo = QComboBox()
        self.type_combo.addItems(self.lists.get('instrument_types', []))
        if self.item_to_edit:
            idx = self.type_combo.findText(self.item_to_edit.get('type', ''))
            if idx >= 0: self.type_combo.setCurrentIndex(idx)
        form.addRow("Tipo de Instrumento:", self.type_combo)

        self.status_combo = QComboBox()
        self.status_combo.addItems(self.lists.get('instrument_statuses', []))
        if self.item_to_edit:
            idx = self.status_combo.findText(self.item_to_edit.get('status', 'Operativo'))
            if idx >= 0: self.status_combo.setCurrentIndex(idx)
        form.addRow("Estado Operativo:", self.status_combo)

        self.brand_input = QLineEdit()
        self.brand_input.setPlaceholderText("Ej: Rigol, Fluke, Tektronix, Korad, Yihua...")
        if self.item_to_edit: self.brand_input.setText(self.item_to_edit.get('brand', ''))
        form.addRow("Marca:", self.brand_input)

        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("Ej: DS1054Z, 87V, KA3005D...")
        if self.item_to_edit: self.model_input.setText(self.item_to_edit.get('model', ''))
        form.addRow("Modelo:", self.model_input)

        self.serial_input = QLineEdit()
        self.serial_input.setPlaceholderText("Número de serie...")
        if self.item_to_edit: self.serial_input.setText(self.item_to_edit.get('serial_number', ''))
        form.addRow("Nº de Serie:", self.serial_input)

        self.manual_input = QLineEdit()
        self.manual_input.setPlaceholderText("https://... o ruta a PDF de Manual de usuario")
        if self.item_to_edit: self.manual_input.setText(self.item_to_edit.get('manual', ''))
        form.addRow("Manual (URL/Ruta):", self.manual_input)

        self.supplies_input = QLineEdit()
        self.supplies_input.setPlaceholderText("Ej: Puntas de prueba 10X, fusibles 500mA, boquillas...")
        if self.item_to_edit: self.supplies_input.setText(self.item_to_edit.get('supplies', ''))
        form.addRow("Insumos / Accesorios:", self.supplies_input)

        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Descripción, notas o rango de operación...")
        self.desc_input.setMaximumHeight(70)
        if self.item_to_edit: self.desc_input.setText(self.item_to_edit.get('description', ''))
        form.addRow("Descripción:", self.desc_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Instrumento")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Instrumento")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{self.item_to_edit.get('name')}'?\nEl elemento se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"inst_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'type': self.type_combo.currentText(),
            'status': self.status_combo.currentText(),
            'brand': self.brand_input.text().strip(),
            'model': self.model_input.text().strip(),
            'serial_number': self.serial_input.text().strip(),
            'manual': self.manual_input.text().strip(),
            'supplies': self.supplies_input.text().strip(),
            'description': self.desc_input.toPlainText().strip(),
            'history': self.item_to_edit.get('history', []) if self.item_to_edit else []
        }
        self.accept()


class ToolDialog(QDialog):
    """Diálogo para crear o editar una herramienta de taller."""
    def __init__(self, item_to_edit: dict = None, lists: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.lists = lists or {}
        self.item_data = None
        self.is_delete = False

        self.setWindowTitle("Editar Herramienta de Taller" if item_to_edit else "Nueva Herramienta de Taller")
        self.setMinimumWidth(420)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Juego Destornilladores Precisión, Alicate Corte Limpio...")
        if self.item_to_edit: self.name_input.setText(self.item_to_edit.get('name', ''))
        form.addRow("Nombre Herramienta:", self.name_input)

        self.type_combo = QComboBox()
        self.type_combo.addItems(self.lists.get('tool_types', []))
        if self.item_to_edit:
            idx = self.type_combo.findText(self.item_to_edit.get('type', ''))
            if idx >= 0: self.type_combo.setCurrentIndex(idx)
        form.addRow("Tipo:", self.type_combo)

        self.brand_input = QLineEdit()
        self.brand_input.setPlaceholderText("Ej: Wiha, Stanley, Pro'sKit, Bosch...")
        if self.item_to_edit: self.brand_input.setText(self.item_to_edit.get('brand', ''))
        form.addRow("Marca:", self.brand_input)

        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("Modelo o especificación...")
        if self.item_to_edit: self.model_input.setText(self.item_to_edit.get('model', ''))
        form.addRow("Modelo / Medida:", self.model_input)

        self.status_combo = QComboBox()
        self.status_combo.addItems(self.lists.get('tool_statuses', []))
        if self.item_to_edit:
            idx = self.status_combo.findText(self.item_to_edit.get('status', 'Excelente'))
            if idx >= 0: self.status_combo.setCurrentIndex(idx)
        form.addRow("Estado Operativo:", self.status_combo)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Herramienta")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Herramienta")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{self.item_to_edit.get('name')}'?\nEl elemento se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"tool_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'type': self.type_combo.currentText(),
            'brand': self.brand_input.text().strip(),
            'model': self.model_input.text().strip(),
            'status': self.status_combo.currentText(),
            'history': self.item_to_edit.get('history', []) if self.item_to_edit else []
        }
        self.accept()


class CalibrationLogDialog(QDialog):
    """Diálogo para registrar una prueba, calibración o chequeo."""
    def __init__(self, lists: dict = None, parent=None):
        super().__init__(parent)
        self.lists = lists or {}
        self.log_data = None
        self.setWindowTitle("Registrar Calibración / Chequeo")
        self.setMinimumWidth(380)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        form = QFormLayout()

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        form.addRow("Fecha:", self.date_edit)

        self.result_combo = QComboBox()
        results = self.lists.get('calibration_results', [
            "Calibrado / Operativo Ok", 
            "Calibrado con Desviación", 
            "Mantenimiento Realizado", 
            "Falla / Requiere Reparación"
        ])
        self.result_combo.addItems(results)
        form.addRow("Resultado / Estado:", self.result_combo)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Notas del ajuste, patrón utilizado o detalles de la revisión...")
        self.notes_input.setMaximumHeight(80)
        form.addRow("Detalles / Notas:", self.notes_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Registro")
        btn_save.setObjectName("primaryButton")
        btn_save.setStyleSheet("background-color: #ff5722; color: #ffffff; border: none; font-weight: bold; padding: 6px 14px; border-radius: 6px;")
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _save(self):
        self.log_data = {
            'date': self.date_edit.date().toString("dd/MM/yyyy"),
            'result': self.result_combo.currentText(),
            'notes': self.notes_input.toPlainText().strip()
        }
        self.accept()


class SupplyDialog(QDialog):
    """Diálogo para crear o editar un insumo de laboratorio/taller."""
    def __init__(self, item_to_edit: dict = None, lists: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.lists = lists or {}
        self.item_data = None
        self.is_delete = False

        self.setWindowTitle("Editar Insumo de Lab" if item_to_edit else "Nuevo Insumo de Lab")
        self.setMinimumWidth(440)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Flux Líquido NC-559, Pasta Térmica MX-4, Alcohol Isopropílico...")
        if self.item_to_edit: self.name_input.setText(self.item_to_edit.get('name', ''))
        form.addRow("Nombre Insumo:", self.name_input)

        self.type_combo = QComboBox()
        self.type_combo.addItems(self.lists.get('supply_types', []))
        if self.item_to_edit:
            idx = self.type_combo.findText(self.item_to_edit.get('type', ''))
            if idx >= 0: self.type_combo.setCurrentIndex(idx)
        form.addRow("Tipo de Insumo:", self.type_combo)

        self.brand_input = QLineEdit()
        self.brand_input.setPlaceholderText("Ej: Amtech, Arctic, Mechanic, Kester...")
        if self.item_to_edit: self.brand_input.setText(self.item_to_edit.get('brand', ''))
        form.addRow("Marca:", self.brand_input)

        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("Ej: NC-559-ASM, MX-4, 99.9%...")
        if self.item_to_edit: self.model_input.setText(self.item_to_edit.get('model', ''))
        form.addRow("Modelo / Especif.:", self.model_input)

        self.container_input = QLineEdit()
        self.container_input.setPlaceholderText("Ej: Jeringa 10cc, Pote 50g, Frasco 500ml, Rollos...")
        if self.item_to_edit: self.container_input.setText(self.item_to_edit.get('container', ''))
        form.addRow("Envase / Presentación:", self.container_input)

        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("Ej: Armario Químicos, Estante 2, Cajón C...")
        if self.item_to_edit: self.location_input.setText(self.item_to_edit.get('storage_location', ''))
        form.addRow("Lugar Almacenado:", self.location_input)

        self.stock_spin = QSpinBox()
        self.stock_spin.setRange(0, 999999)
        if self.item_to_edit: 
            self.stock_spin.setValue(self.item_to_edit.get('stock_quantity', 0))
        else: 
            self.stock_spin.setValue(0)
        self.stock_spin.setEnabled(False)
        self.stock_spin.setToolTip("El stock se gestiona exclusivamente desde el módulo Bodega.")
        form.addRow("Cantidad Stock:", self.stock_spin)

        self.min_stock_spin = QSpinBox()
        self.min_stock_spin.setRange(0, 999999)
        if self.item_to_edit: self.min_stock_spin.setValue(self.item_to_edit.get('min_stock_quantity', 0))
        else: self.min_stock_spin.setValue(0)
        form.addRow("Stock Mínimo (Reposición):", self.min_stock_spin)

        self.cost_spin = QDoubleSpinBox()
        self.cost_spin.setRange(0.0, 99999999.0)
        self.cost_spin.setDecimals(2)
        if self.item_to_edit: self.cost_spin.setValue(self.item_to_edit.get('cost_value', 0.0))
        else: self.cost_spin.setValue(0.0)
        from config.settings import Settings
        settings = Settings.load()
        currency = getattr(settings.general, 'cost_currency', 'CLP')
        self.cost_spin.setSuffix(f" {currency}")
        form.addRow("Costo Unitario:", self.cost_spin)

        self.unit_combo = QComboBox()
        self.unit_combo.addItems(self.lists.get('supply_units', []))
        if self.item_to_edit:
            idx = self.unit_combo.findText(self.item_to_edit.get('unit', 'unidades'))
            if idx >= 0: self.unit_combo.setCurrentIndex(idx)
        form.addRow("Unidad de Medida:", self.unit_combo)

        self.msds_input = QLineEdit()
        self.msds_input.setPlaceholderText("https://... o ruta a PDF de Hoja de Seguridad (MSDS)")
        if self.item_to_edit: self.msds_input.setText(self.item_to_edit.get('msds', ''))
        form.addRow("Hoja Seguridad (MSDS):", self.msds_input)

        self.manual_input = QLineEdit()
        self.manual_input.setPlaceholderText("https://... o ruta a PDF de Ficha Técnica / Manual")
        if self.item_to_edit: self.manual_input.setText(self.item_to_edit.get('manual', ''))
        form.addRow("Datasheet / Ficha:", self.manual_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Insumo")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Insumo")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{self.item_to_edit.get('name')}'?\nEl elemento se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"sup_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'type': self.type_combo.currentText(),
            'brand': self.brand_input.text().strip(),
            'model': self.model_input.text().strip(),
            'container': self.container_input.text().strip(),
            'storage_location': self.location_input.text().strip(),
            'stock_quantity': self.stock_spin.value(),
            'min_stock_quantity': self.min_stock_spin.value(),
            'cost_value': self.cost_spin.value(),
            'unit': self.unit_combo.currentText(),
            'msds': self.msds_input.text().strip(),
            'manual': self.manual_input.text().strip(),
            'history': self.item_to_edit.get('history', []) if self.item_to_edit else [],
            'movements': self.item_to_edit.get('movements', []) if self.item_to_edit else []
        }
        self.accept()


class CalibratorDialog(QDialog):
    """Diálogo para crear o editar un dispositivo de calibración o calibrador patrón."""
    def __init__(self, item_to_edit: dict = None, lists: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.lists = lists or {}
        self.item_data = None
        self.is_delete = False

        self.setWindowTitle("Editar Calibrador / Referencia" if item_to_edit else "Nuevo Calibrador / Dispositivo de Calibración")
        self.setMinimumWidth(460)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Fluke 732B, Placa Ref. Voltaje/Corriente v1, Ref. Resistencia 10k...")
        if self.item_to_edit:
            self.name_input.setText(self.item_to_edit.get('name', ''))
        form.addRow("Nombre del Calibrador:", self.name_input)

        self.type_combo = QComboBox()
        self.type_combo.setEditable(True)
        default_types = [
            "Placa Referencia",
            "Referencia de tensión",
            "Referencia de Corriente",
            "Referencia pasiva",
            "Otro"
        ]
        types_list = self.lists.get('calibrator_types', default_types)
        self.type_combo.addItems(types_list)
        if self.item_to_edit:
            self.type_combo.setCurrentText(self.item_to_edit.get('type', ''))
        form.addRow("Tipo de Dispositivo:", self.type_combo)

        self.origin_combo = QComboBox()
        self.origin_combo.addItems(["Comparada", "Fabricada"])
        if self.item_to_edit:
            idx = self.origin_combo.findText(self.item_to_edit.get('origin', 'Comparada'))
            if idx >= 0:
                self.origin_combo.setCurrentIndex(idx)
        form.addRow("Origen / Clasificación:", self.origin_combo)

        self.date_calib = QDateEdit()
        self.date_calib.setCalendarPopup(True)
        if self.item_to_edit and self.item_to_edit.get('last_calibration_date'):
            self.date_calib.setDate(QDate.fromString(self.item_to_edit.get('last_calibration_date'), Qt.DateFormat.ISODate))
        else:
            self.date_calib.setDate(QDate.currentDate())
        form.addRow("Última Calibración:", self.date_calib)

        self.comments_input = QTextEdit()
        self.comments_input.setPlaceholderText("Notas, especificaciones, condiciones ambientales, trazabilidad...")
        self.comments_input.setMaximumHeight(90)
        if self.item_to_edit:
            self.comments_input.setPlainText(self.item_to_edit.get('comments', ''))
        form.addRow("Comentarios:", self.comments_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Calibrador")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Calibrador")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{self.item_to_edit.get('name')}'?\nEl elemento se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"calib_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'type': self.type_combo.currentText().strip(),
            'origin': self.origin_combo.currentText(),
            'last_calibration_date': self.date_calib.date().toString(Qt.DateFormat.ISODate),
            'comments': self.comments_input.toPlainText().strip(),
            'measurements': self.item_to_edit.get('measurements', []) if self.item_to_edit else [],
            'reference_points': self.item_to_edit.get('reference_points', []) if self.item_to_edit else []
        }
        self.accept()


class LabSettingsDialog(QDialog):
    """Diálogo de configuración del Laboratorio con soporte para edición de listas."""
    def __init__(self, lists: dict = None, plugin_data: dict = None, parent=None):
        super().__init__(parent)
        self.lists = lists if lists is not None else {}
        self.plugin_data = plugin_data if plugin_data is not None else {}
        self.setWindowTitle("Configuración de Laboratorio")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        
        self.list_map = {
            "Componentes: Tipo": "component_types",
            "Componentes: Categoría/Encapsulado": "component_categories",
            "Componentes: Condición Física": "component_conditions",
            "Herramientas: Tipo": "tool_types",
            "Herramientas: Estado Operativo": "tool_statuses",
            "Insumos: Tipo": "supply_types",
            "Insumos: Unidad de Medida": "supply_units",
            "Instrumentos: Tipo de Instrumento": "instrument_types",
            "Instrumentos: Estado Operativo": "instrument_statuses",
            "Calibradores: Tipo de Referencia": "calibrator_types",
            "Chequeos: Resultado / Estado": "calibration_results",
            "Análisis y Pruebas: Categorías": "analysis_categories",
            "Desarrollo y Proyectos: Categorías": "project_categories"
        }
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Tab Widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #45475a;
                border-radius: 4px;
                background-color: #1e1e2e;
            }
            QTabBar::tab {
                background: #181825;
                color: #a6adc8;
                border: 1px solid #45475a;
                border-bottom-color: #45475a;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                min-width: 8ex;
                padding: 6px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #1e1e2e;
                color: #cdd6f4;
                border-bottom-color: #1e1e2e;
                font-weight: bold;
            }
            QTabBar::tab:hover:!selected {
                background: #313244;
            }
        """)
        
        # Tab 1: Info / General
        tab_info = QWidget()
        info_layout = QVBoxLayout(tab_info)
        info_layout.setSpacing(14)
        info_layout.setContentsMargins(15, 15, 15, 15)
        
        lbl_logo = QLabel("<h2>🔬 Laboratorio y Taller</h2>")
        lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_layout.addWidget(lbl_logo)
        
        lbl_info = QLabel(
            "<b>Gestor de Laboratorio y Taller VitoOrganizer v2.3</b><br><br>"
            "Este módulo te permite llevar un control riguroso de inventario:<br>"
            "• Componentes electrónicos y sus encapsulados.<br>"
            "• Instrumentos de precisión con registro de calibraciones.<br>"
            "• Herramientas de taller y su estado de conservación.<br>"
            "• Insumos y materiales con hojas de seguridad MSDS.<br><br>"
            "Usa la pestaña <b>Listas</b> para personalizar las opciones de los menús desplegables."
        )
        lbl_info.setWordWrap(True)
        lbl_info.setStyleSheet("color: #cdd6f4; font-size: 13px;")
        info_layout.addWidget(lbl_info)
        
        # Opciones de visualización
        sort_layout = QHBoxLayout()
        sort_layout.addWidget(QLabel("Orden de elementos por defecto:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Alfabético (A-Z)",
            "Alfabético (Z-A)",
            "Fecha de Ingreso (Más antiguos primero)",
            "Fecha de Ingreso (Más recientes primero)"
        ])
        
        sort_map = {'alpha_asc': 0, 'alpha_desc': 1, 'date_asc': 2, 'date_desc': 3}
        current_sort = self.plugin_data.get('sort_order', 'alpha_asc')
        self.sort_combo.setCurrentIndex(sort_map.get(current_sort, 0))
        self.sort_combo.currentIndexChanged.connect(self._on_sort_changed)
        
        sort_layout.addWidget(self.sort_combo)
        sort_layout.addStretch()
        info_layout.addLayout(sort_layout)

        pinout_layout = QHBoxLayout()
        pinout_layout.addWidget(QLabel("Botón de PINOUT:"))
        self.pinout_mode_combo = QComboBox()
        self.pinout_mode_combo.addItems([
            "Ver en Ficha",
            "En Ventana"
        ])
        pinout_map = {'in_card': 0, 'in_window': 1}
        current_pinout_mode = self.plugin_data.get('pinout_view_mode', 'in_card')
        self.pinout_mode_combo.setCurrentIndex(pinout_map.get(current_pinout_mode, 0))
        self.pinout_mode_combo.currentIndexChanged.connect(self._on_pinout_mode_changed)

        pinout_layout.addWidget(self.pinout_mode_combo)
        pinout_layout.addStretch()
        info_layout.addLayout(pinout_layout)

        pdf_open_layout = QHBoxLayout()
        pdf_open_layout.addWidget(QLabel("Apertura de archivos PDF:"))
        self.pdf_open_combo = QComboBox()
        self.pdf_open_combo.addItems([
            "Visor Integrado",
            "Visor del Sistema"
        ])
        pdf_open_map = {'integrated': 0, 'system': 1}
        current_pdf_mode = self.plugin_data.get('pdf_open_mode', 'integrated')
        self.pdf_open_combo.setCurrentIndex(pdf_open_map.get(current_pdf_mode, 0))
        self.pdf_open_combo.currentIndexChanged.connect(self._on_pdf_open_mode_changed)

        pdf_open_layout.addWidget(self.pdf_open_combo)
        pdf_open_layout.addStretch()
        info_layout.addLayout(pdf_open_layout)
        
        info_layout.addStretch()

        # Tab 2: Listas
        tab_lists = QWidget()
        lists_layout = QVBoxLayout(tab_lists)
        lists_layout.setSpacing(10)
        lists_layout.setContentsMargins(15, 15, 15, 15)

        selector_layout = QHBoxLayout()
        selector_layout.addWidget(QLabel("Lista a modificar:"))
        self.list_selector = QComboBox()
        self.list_selector.addItems(list(self.list_map.keys()))
        self.list_selector.currentIndexChanged.connect(self._on_list_changed)
        selector_layout.addWidget(self.list_selector, 1)
        lists_layout.addLayout(selector_layout)

        self.items_list = QListWidget()
        self.items_list.setStyleSheet("QListWidget { background-color: #1e1e2e; color: #cdd6f4; border: 1px solid #2d314e; border-radius: 4px; padding: 4px; }")
        lists_layout.addWidget(self.items_list, 1)

        # Botones de acción para las listas
        act_btn_layout = QHBoxLayout()
        
        self.btn_add = QPushButton("Agregar...")
        self.btn_add.setStyleSheet("QPushButton { background-color: #a6e3a1; color: #11111b; font-weight: bold; min-height: 28px; border-radius: 4px; } QPushButton:hover { background-color: #94e28f; }")
        self.btn_add.clicked.connect(self._add_item)
        act_btn_layout.addWidget(self.btn_add)

        self.btn_edit = QPushButton("Editar...")
        self.btn_edit.setStyleSheet("QPushButton { background-color: #89b4fa; color: #11111b; font-weight: bold; min-height: 28px; border-radius: 4px; } QPushButton:hover { background-color: #74c7ec; }")
        self.btn_edit.clicked.connect(self._edit_item)
        act_btn_layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("Eliminar")
        self.btn_delete.setStyleSheet("QPushButton { background-color: #f38ba8; color: #11111b; font-weight: bold; min-height: 28px; border-radius: 4px; } QPushButton:hover { background-color: #e78284; }")
        self.btn_delete.clicked.connect(self._delete_item)
        act_btn_layout.addWidget(self.btn_delete)

        lists_layout.addLayout(act_btn_layout)
        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'resources', 'icons')
        self.tabs.addTab(tab_info, QIcon(os.path.join(icons_dir, 'settings.svg')), "General")
        self.tabs.addTab(tab_lists, QIcon(os.path.join(icons_dir, 'notes.svg')), "Listas")

        layout.addWidget(self.tabs, 1)

        # Botón de Aceptar del Diálogo
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_ok = QPushButton("Aceptar")
        btn_ok.setObjectName("primaryButton")
        btn_ok.setDefault(True)
        btn_ok.clicked.connect(self.accept)
        btn_layout.addWidget(btn_ok)
        layout.addLayout(btn_layout)

        # Cargar lista inicial
        self._on_list_changed()

    def _on_sort_changed(self):
        sort_map_rev = {0: 'alpha_asc', 1: 'alpha_desc', 2: 'date_asc', 3: 'date_desc'}
        self.plugin_data['sort_order'] = sort_map_rev.get(self.sort_combo.currentIndex(), 'alpha_asc')

    def _on_pinout_mode_changed(self):
        pinout_map_rev = {0: 'in_card', 1: 'in_window'}
        self.plugin_data['pinout_view_mode'] = pinout_map_rev.get(self.pinout_mode_combo.currentIndex(), 'in_card')

    def _on_pdf_open_mode_changed(self):
        pdf_map_rev = {0: 'integrated', 1: 'system'}
        self.plugin_data['pdf_open_mode'] = pdf_map_rev.get(self.pdf_open_combo.currentIndex(), 'integrated')

    def _on_list_changed(self):
        self.items_list.clear()
        display_name = self.list_selector.currentText()
        list_key = self.list_map.get(display_name)
        if list_key and list_key in self.lists:
            for item in self.lists[list_key]:
                self.items_list.addItem(item)

    def _add_item(self):
        display_name = self.list_selector.currentText()
        list_key = self.list_map.get(display_name)
        if not list_key: return

        text, ok = QInputDialog.getText(self, "Agregar Elemento", f"Nuevo elemento para '{display_name}':")
        if ok and text.strip():
            new_val = text.strip()
            if new_val not in self.lists[list_key]:
                self.lists[list_key].append(new_val)
                self._on_list_changed()
            else:
                QMessageBox.warning(self, "Elemento duplicado", "El elemento ya existe en la lista.")

    def _edit_item(self):
        curr_row = self.items_list.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Atención", "Selecciona un elemento para editar.")
            return

        display_name = self.list_selector.currentText()
        list_key = self.list_map.get(display_name)
        if not list_key: return

        old_val = self.lists[list_key][curr_row]
        text, ok = QInputDialog.getText(self, "Editar Elemento", f"Editar elemento de '{display_name}':", text=old_val)
        if ok and text.strip():
            new_val = text.strip()
            if new_val == old_val: return
            
            if new_val in self.lists[list_key]:
                QMessageBox.warning(self, "Elemento duplicado", "El nuevo nombre ya existe en la lista.")
                return

            # Actualizar en la lista de opciones
            self.lists[list_key][curr_row] = new_val
            
            # Actualizar referencias en el inventario actual
            self._update_inventory_references(list_key, old_val, new_val)
            self._on_list_changed()

    def _delete_item(self):
        curr_row = self.items_list.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Atención", "Selecciona un elemento para eliminar.")
            return

        display_name = self.list_selector.currentText()
        list_key = self.list_map.get(display_name)
        if not list_key: return

        val_to_delete = self.lists[list_key][curr_row]

        # Verificar uso en inventario
        usages = self._get_usage_list(list_key, val_to_delete)
        if usages:
            # Mostrar elementos en uso
            msg = (
                f"El elemento '{val_to_delete}' está en uso en los siguientes registros del taller:\n\n"
                + "\n".join(f"• {u}" for u in usages)
                + "\n\n¿Estás seguro de que deseas eliminarlo de las opciones de selección?"
            )
            ret = QMessageBox.question(
                self, 
                "Confirmar Eliminación", 
                msg, 
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if ret != QMessageBox.StandardButton.Yes:
                return

        # Proceder con la eliminación
        self.lists[list_key].pop(curr_row)
        self._on_list_changed()

    def _get_usage_list(self, list_key, value):
        used_by = []
        if list_key == 'component_types':
            for item in self.plugin_data.get('components', []):
                if item.get('type') == value:
                    used_by.append(f"Componente: {item.get('name')}")
        elif list_key == 'component_categories':
            for item in self.plugin_data.get('components', []):
                if item.get('category') == value:
                    used_by.append(f"Componente: {item.get('name')}")
        elif list_key == 'component_conditions':
            for item in self.plugin_data.get('components', []):
                if item.get('condition') == value or any(
                    s.get('label') == value for s in item.get('extra_storages', []) if isinstance(s, dict)
                ):
                    used_by.append(f"Componente: {item.get('name')}")
        elif list_key == 'tool_types':
            for item in self.plugin_data.get('tools', []):
                if item.get('type') == value:
                    used_by.append(f"Herramienta: {item.get('name')}")
        elif list_key == 'tool_statuses':
            for item in self.plugin_data.get('tools', []):
                if item.get('status') == value:
                    used_by.append(f"Herramienta: {item.get('name')}")
        elif list_key == 'supply_types':
            for item in self.plugin_data.get('supplies', []):
                if item.get('type') == value:
                    used_by.append(f"Insumo: {item.get('name')}")
        elif list_key == 'supply_units':
            for item in self.plugin_data.get('supplies', []):
                if item.get('unit') == value:
                    used_by.append(f"Insumo: {item.get('name')}")
        elif list_key == 'instrument_types':
            for item in self.plugin_data.get('instruments', []):
                if item.get('type') == value:
                    used_by.append(f"Instrumento: {item.get('name')}")
        elif list_key == 'instrument_statuses':
            for item in self.plugin_data.get('instruments', []):
                if item.get('status') == value:
                    used_by.append(f"Instrumento: {item.get('name')}")
        elif list_key == 'analysis_categories':
            for item in self.plugin_data.get('analysis', []):
                if item.get('category') == value:
                    used_by.append(f"Análisis: {item.get('name')}")
        return used_by

    def _update_inventory_references(self, list_key, old_value, new_value):
        """Actualiza el valor en todos los elementos del inventario que lo usan."""
        updated_count = 0
        if list_key == 'component_types':
            for item in self.plugin_data.get('components', []):
                if item.get('type') == old_value:
                    item['type'] = new_value
                    updated_count += 1
        elif list_key == 'component_categories':
            for item in self.plugin_data.get('components', []):
                if item.get('category') == old_value:
                    item['category'] = new_value
                    updated_count += 1
        elif list_key == 'component_conditions':
            for item in self.plugin_data.get('components', []):
                changed = False
                if item.get('condition') == old_value:
                    item['condition'] = new_value
                    changed = True
                for s in item.get('extra_storages', []):
                    if isinstance(s, dict) and s.get('label') == old_value:
                        s['label'] = new_value
                        changed = True
                if changed:
                    updated_count += 1
        elif list_key == 'tool_types':
            for item in self.plugin_data.get('tools', []):
                if item.get('type') == old_value:
                    item['type'] = new_value
                    updated_count += 1
        elif list_key == 'tool_statuses':
            for item in self.plugin_data.get('tools', []):
                if item.get('status') == old_value:
                    item['status'] = new_value
                    updated_count += 1
        elif list_key == 'supply_types':
            for item in self.plugin_data.get('supplies', []):
                if item.get('type') == old_value:
                    item['type'] = new_value
                    updated_count += 1
        elif list_key == 'supply_units':
            for item in self.plugin_data.get('supplies', []):
                if item.get('unit') == old_value:
                    item['unit'] = new_value
                    updated_count += 1
        elif list_key == 'instrument_types':
            for item in self.plugin_data.get('instruments', []):
                if item.get('type') == old_value:
                    item['type'] = new_value
                    updated_count += 1
        elif list_key == 'instrument_statuses':
            for item in self.plugin_data.get('instruments', []):
                if item.get('status') == old_value:
                    item['status'] = new_value
                    updated_count += 1
        elif list_key == 'analysis_categories':
            for item in self.plugin_data.get('analysis', []):
                if item.get('category') == old_value:
                    item['category'] = new_value
                    updated_count += 1
                    
        if updated_count > 0:
            QMessageBox.information(
                self, 
                "Referencias Actualizadas", 
                f"Se han actualizado {updated_count} registros del inventario que usaban este valor."
            )


class CheckListEditDialog(QDialog):
    """Diálogo para crear o editar una lista de chequeo (Checklist) con asignación múltiple."""
    def __init__(self, item_to_edit: dict = None, plugin_data: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.plugin_data = plugin_data or {}
        self.item_data = None
        
        self.setWindowTitle("Editar Lista de Chequeo" if item_to_edit else "Nueva Lista de Chequeo")
        self.setMinimumWidth(500)
        self.setMinimumHeight(450)
        self._setup_ui()
        self._load_values()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Inspección de alicates, Rutina de fuentes...")
        form.addRow("Nombre de Checklist:", self.name_input)

        self.category_combo = QComboBox()
        self.category_combo.addItems([
            "Componentes", "Instrumentos", "Herramientas", "Insumos"
        ])
        self.category_combo.currentIndexChanged.connect(self._on_category_changed)
        form.addRow("Categoría:", self.category_combo)

        # Usar un QListWidget para asignación múltiple
        self.elements_list = QListWidget()
        self.elements_list.setStyleSheet("""
            QListWidget { background-color: #1e1e2e; color: #f5f5f5; border: 1px solid #45475a; border-radius: 6px; padding: 4px; }
            QListWidget::item { padding: 4px 6px; }
        """)
        self.elements_list.setMaximumHeight(130)
        form.addRow("Elementos Asignados:", self.elements_list)

        # Editor de ítems del checklist
        self.items_text = QTextEdit()
        self.items_text.setPlaceholderText(
            "[Grupo 1: Inspección Visual]\n"
            "Verificar que la carcasa no tenga trizaduras\n"
            "Comprobar estado de las puntas de prueba\n\n"
            "[Grupo 2: Funcionalidad]\n"
            "Encender y verificar voltaje de batería\n"
            "Probar continuidad con zumbador"
        )
        form.addRow("Grupos e Ítems:\n(Escriba un grupo entre corchetes [ ]\ny los ítems debajo, uno por línea)", self.items_text)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Checklist")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _on_category_changed(self):
        self.elements_list.clear()
        category_name = self.category_combo.currentText()
        key_map = {
            "Componentes": "components",
            "Instrumentos": "instruments",
            "Herramientas": "tools",
            "Insumos": "supplies"
        }
        key = key_map.get(category_name, "components")
        elements = self.plugin_data.get(key, [])
        
        assigned = []
        if self.item_to_edit:
            assigned = self.item_to_edit.get('assigned_element_ids', [])
            if not assigned and self.item_to_edit.get('assigned_element_id'):
                assigned = [self.item_to_edit.get('assigned_element_id')]

        for el in elements:
            el_name = el.get('name', 'Sin nombre')
            el_id = el.get('id')
            
            item = QListWidgetItem(el_name)
            item.setData(Qt.ItemDataRole.UserRole, el_id)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            
            if el_id in assigned:
                item.setCheckState(Qt.CheckState.Checked)
            else:
                item.setCheckState(Qt.CheckState.Unchecked)
                
            self.elements_list.addItem(item)

    def _load_values(self):
        if self.item_to_edit:
            self.name_input.setText(self.item_to_edit.get('name', ''))
            
            key_map_rev = {
                "components": "Componentes",
                "instruments": "Instrumentos",
                "tools": "Herramientas",
                "supplies": "Insumos"
            }
            cat_val = key_map_rev.get(self.item_to_edit.get('category', ''), "Componentes")
            idx = self.category_combo.findText(cat_val)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
            
            self._on_category_changed()

            # Reconstruir texto
            text = ""
            for g in self.item_to_edit.get('groups', []):
                text += f"[{g.get('name', '')}]\n"
                for item in g.get('items', []):
                    text += f"{item}\n"
                text += "\n"
            self.items_text.setText(text.strip())
        else:
            self._on_category_changed()

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        el_ids = []
        for i in range(self.elements_list.count()):
            item = self.elements_list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                el_ids.append(item.data(Qt.ItemDataRole.UserRole))

        if not el_ids:
            QMessageBox.warning(self, "Atención", "Debe seleccionar al menos un elemento para asignar el checklist.")
            return

        text_content = self.items_text.toPlainText()
        groups = []
        current_group = None

        for line in text_content.split('\n'):
            line = line.strip()
            if not line:
                continue
            if line.startswith('[') and line.endswith(']'):
                current_group = {
                    'name': line[1:-1].strip(),
                    'items': []
                }
                groups.append(current_group)
            else:
                if current_group is None:
                    current_group = {
                        'name': 'General',
                        'items': []
                    }
                    groups.append(current_group)
                current_group['items'].append(line)

        if not groups or not any(g['items'] for g in groups):
            QMessageBox.warning(self, "Atención", "Debe ingresar al menos un ítem de chequeo.")
            return

        category_map = {
            "Componentes": "components",
            "Instrumentos": "instruments",
            "Herramientas": "tools",
            "Insumos": "supplies"
        }

        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"chk_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'category': category_map.get(self.category_combo.currentText(), "components"),
            'assigned_element_ids': el_ids,
            'assigned_element_id': el_ids[0], # Retrocompatibilidad
            'groups': groups
        }
        self.accept()


class CheckListManagerDialog(QDialog):
    """Diálogo para administrar las listas de chequeo."""
    def __init__(self, plugin_data: dict = None, parent=None):
        super().__init__(parent)
        self.plugin_data = plugin_data or {}
        self.checklists = self.plugin_data.setdefault('checklists', [])
        
        self.setWindowTitle("Administrar Listas de Chequeo")
        self.setMinimumWidth(550)
        self.setMinimumHeight(400)
        self._setup_ui()
        self._load_checklists()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel("<b>Listas de Chequeo Definidas</b>")
        title.setStyleSheet("font-size: 13px; color: #f9e2af;")
        layout.addWidget(title)

        h_layout = QHBoxLayout()

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget { background-color: #1e1e2e; color: #f5f5f5; border: 1px solid #45475a; border-radius: 6px; padding: 6px; }
            QListWidget::item { padding: 8px 10px; border-bottom: 1px solid #313244; }
            QListWidget::item:selected { background-color: #45475a; color: #f9e2af; border-radius: 4px; }
        """)
        h_layout.addWidget(self.list_widget, 1)

        btn_box = QVBoxLayout()
        btn_box.setSpacing(8)

        self.btn_new = QPushButton("Nueva Lista")
        self.btn_new.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #a6e3a1; color: #11111b; } QPushButton:hover { background-color: #94e28f; }")
        self.btn_new.clicked.connect(self._new_checklist)
        
        self.btn_edit = QPushButton("Editar...")
        self.btn_edit.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #89b4fa; color: #11111b; } QPushButton:hover { background-color: #74c7ec; }")
        self.btn_edit.clicked.connect(self._edit_checklist)
        
        self.btn_delete = QPushButton("Eliminar")
        self.btn_delete.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #f38ba8; color: #11111b; } QPushButton:hover { background-color: #e78284; }")
        self.btn_delete.clicked.connect(self._delete_checklist)

        btn_box.addWidget(self.btn_new)
        btn_box.addWidget(self.btn_edit)
        btn_box.addWidget(self.btn_delete)
        btn_box.addStretch()
        h_layout.addLayout(btn_box)

        layout.addLayout(h_layout)

        btn_ok = QPushButton("Aceptar")
        btn_ok.setObjectName("primaryButton")
        btn_ok.setFixedWidth(100)
        btn_ok.clicked.connect(self.accept)
        layout.addWidget(btn_ok, alignment=Qt.AlignmentFlag.AlignRight)

    def _load_checklists(self):
        self.list_widget.clear()
        
        category_labels = {
            "components": "Componentes",
            "instruments": "Instrumentos",
            "tools": "Herramientas",
            "supplies": "Insumos"
        }

        for chk in self.checklists:
            cat = chk.get('category', '')
            el_ids = chk.get('assigned_element_ids', [])
            if not el_ids and chk.get('assigned_element_id'):
                el_ids = [chk.get('assigned_element_id')]
            
            el_names = []
            elements = self.plugin_data.get(cat, [])
            for el in elements:
                if el.get('id') in el_ids:
                    el_names.append(el.get('name', 'Sin nombre'))
            
            if len(el_names) == 0:
                el_display = "Ninguno"
            elif len(el_names) <= 3:
                el_display = ", ".join(el_names)
            else:
                el_display = f"{len(el_names)} elementos"

            cat_label = category_labels.get(cat, cat)
            display_text = f"{chk.get('name')}  [{cat_label}: {el_display}]"
            
            item = QListWidgetItem(display_text)
            item.setData(Qt.ItemDataRole.UserRole, chk.get('id'))
            self.list_widget.addItem(item)

    def _new_checklist(self):
        dlg = CheckListEditDialog(plugin_data=self.plugin_data, parent=self)
        if dlg.exec() and dlg.item_data:
            self.checklists.append(dlg.item_data)
            self._load_checklists()

    def _edit_checklist(self):
        curr_row = self.list_widget.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Atención", "Seleccione un checklist para editar.")
            return

        chk_id = self.list_widget.currentItem().data(Qt.ItemDataRole.UserRole)
        chk_item = None
        for c in self.checklists:
            if c.get('id') == chk_id:
                chk_item = c
                break

        if chk_item:
            dlg = CheckListEditDialog(item_to_edit=chk_item, plugin_data=self.plugin_data, parent=self)
            if dlg.exec() and dlg.item_data:
                idx = self.checklists.index(chk_item)
                self.checklists[idx] = dlg.item_data
                self._load_checklists()

    def _delete_checklist(self):
        curr_row = self.list_widget.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Atención", "Seleccione un checklist para eliminar.")
            return

        chk_id = self.list_widget.currentItem().data(Qt.ItemDataRole.UserRole)
        chk_item = None
        for c in self.checklists:
            if c.get('id') == chk_id:
                chk_item = c
                break

        ret = QMessageBox.question(
            self, "Confirmar Eliminación",
            "¿Está seguro de que desea eliminar esta lista de chequeo?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if ret == QMessageBox.StandardButton.Yes:
            if chk_item in self.checklists:
                self.checklists.remove(chk_item)
            self._load_checklists()


class CheckListEventDialog(QDialog):
    """Diálogo para registrar una prueba/mantenimiento completando una lista de chequeo."""
    def __init__(self, checklist: dict, agenda_path: str = None, lists: dict = None, parent=None):
        super().__init__(parent)
        self.checklist = checklist
        self.agenda_path = agenda_path
        self.lists = lists or {}
        self.log_data = None
        
        self.setWindowTitle(f"Chequeo: {checklist.get('name')}")
        self.setMinimumWidth(480)
        self.setMinimumHeight(550)
        self._setup_ui()
        self._update_serial_number()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        self.date_edit.dateChanged.connect(self._update_serial_number)
        form.addRow("Fecha:", self.date_edit)

        self.serial_label = QLabel("——")
        self.serial_label.setStyleSheet("font-weight: bold; color: #f9e2af; font-size: 13px;")
        form.addRow("Número de Chequeo:", self.serial_label)

        self.result_combo = QComboBox()
        results = self.lists.get('calibration_results', [
            "Calibrado / Operativo Ok", 
            "Calibrado con Desviación", 
            "Mantenimiento Realizado", 
            "Falla / Requiere Reparación"
        ])
        self.result_combo.addItems(results)
        form.addRow("Resultado / Estado:", self.result_combo)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Detalles adicionales del mantenimiento...")
        self.notes_input.setMaximumHeight(60)
        form.addRow("Notas:", self.notes_input)

        layout.addLayout(form)

        from PyQt6.QtWidgets import QScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: #1e1e2e; border: 1px solid #45475a; border-radius: 4px; }")

        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(10)
        scroll_layout.setContentsMargins(10, 10, 10, 10)

        self.checkbox_map = {}

        for g in self.checklist.get('groups', []):
            g_name = g.get('name', 'General')
            g_label = QLabel(f"<b>{g_name}</b>")
            g_label.setStyleSheet("color: #a6e3a1; font-size: 12px; margin-top: 5px;")
            scroll_layout.addWidget(g_label)

            for item_text in g.get('items', []):
                cb = QCheckBox(item_text)
                cb.setStyleSheet("QCheckBox { color: #cdd6f4; }")
                scroll_layout.addWidget(cb)
                
                key = f"{g_name}_{item_text}"
                self.checkbox_map[key] = cb

        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar Registro")
        btn_save.setObjectName("primaryButton")
        btn_save.setStyleSheet("background-color: #2e7d32; color: #ffffff; border: none; font-weight: bold; padding: 6px 14px; border-radius: 6px;")
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _get_next_serial_info(self):
        from core.correlativos_manager import CorrelativosManager
        manager = CorrelativosManager(self.agenda_path)
        yymm, count, serial_str = manager.get_next_serial_info("Check List", self.date_edit.date())
        return yymm, count, serial_str

    def _update_serial_number(self):
        _, _, serial_str = self._get_next_serial_info()
        self.serial_label.setText(serial_str)

    def _save(self):
        yymm, count, serial_str = self._get_next_serial_info()
        
        from core.correlativos_manager import CorrelativosManager
        manager = CorrelativosManager(self.agenda_path)
        manager.commit_serial("Check List", yymm, count)

        answers = {}
        for key, cb in self.checkbox_map.items():
            answers[key] = cb.isChecked()

        self.log_data = {
            'date': self.date_edit.date().toString("dd/MM/yyyy"),
            'result': self.result_combo.currentText(),
            'notes': self.notes_input.toPlainText().strip(),
            'check_number': serial_str,
            'checklist_id': self.checklist.get('id'),
            'checklist_answers': answers
        }
        self.accept()


class CheckListViewDialog(QDialog):
    """Diálogo para ver una lista de chequeo completada de forma de sólo lectura."""
    def __init__(self, log_entry: dict, checklist_def: dict, item: dict = None, agenda_path: str = None, parent=None):
        super().__init__(parent)
        self.log_entry = log_entry
        self.checklist_def = checklist_def
        self.item = item or {}
        self.agenda_path = agenda_path
        
        self.setWindowTitle(f"Chequeo Completado: {self.log_entry.get('check_number', '——')}")
        self.setMinimumWidth(480)
        self.setMinimumHeight(500)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        
        lbl_date = QLabel(self.log_entry.get('date', '——'))
        form.addRow("Fecha del Chequeo:", lbl_date)

        lbl_serial = QLabel(self.log_entry.get('check_number', '——'))
        lbl_serial.setStyleSheet("font-weight: bold; color: #f9e2af;")
        form.addRow("Número de Chequeo:", lbl_serial)

        lbl_result = QLabel(self.log_entry.get('result', '——'))
        form.addRow("Resultado / Estado:", lbl_result)

        lbl_notes = QLabel(self.log_entry.get('notes', '——'))
        lbl_notes.setWordWrap(True)
        form.addRow("Notas:", lbl_notes)

        layout.addLayout(form)

        from PyQt6.QtWidgets import QScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: #1e1e2e; border: 1px solid #45475a; border-radius: 4px; }")

        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(10)
        scroll_layout.setContentsMargins(10, 10, 10, 10)

        answers = self.log_entry.get('checklist_answers', {})

        if self.checklist_def:
            for g in self.checklist_def.get('groups', []):
                g_name = g.get('name', 'General')
                g_label = QLabel(f"<b>{g_name}</b>")
                g_label.setStyleSheet("color: #a6e3a1; font-size: 12px; margin-top: 5px;")
                scroll_layout.addWidget(g_label)

                for item_text in g.get('items', []):
                    cb = QCheckBox(item_text)
                    cb.setEnabled(False)
                    cb.setStyleSheet("QCheckBox { color: #cdd6f4; }")
                    
                    key = f"{g_name}_{item_text}"
                    is_checked = answers.get(key, False)
                    cb.setChecked(is_checked)
                    
                    scroll_layout.addWidget(cb)
        else:
            lbl_warning = QLabel("<i>Definición de lista de chequeo original no encontrada. Respuestas:</i>")
            lbl_warning.setStyleSheet("color: #f38ba8;")
            scroll_layout.addWidget(lbl_warning)
            
            for key, val in answers.items():
                parts = key.split('_', 1)
                item_label = parts[1] if len(parts) > 1 else key
                cb = QCheckBox(item_label)
                cb.setEnabled(False)
                cb.setChecked(val)
                cb.setStyleSheet("QCheckBox { color: #cdd6f4; }")
                scroll_layout.addWidget(cb)

        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll, 1)

        btn_layout = QHBoxLayout()
        
        btn_pdf = QPushButton(" Descargar PDF")
        btn_pdf.setIcon(QIcon(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'resources', 'icons', 'document.svg')))
        btn_pdf.setStyleSheet("background-color: #f38ba8; color: #111111; border: none; font-weight: bold; padding: 6px 14px; border-radius: 6px;")
        btn_pdf.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_pdf.clicked.connect(self._export_pdf)
        btn_layout.addWidget(btn_pdf, alignment=Qt.AlignmentFlag.AlignLeft)
        
        btn_layout.addStretch()

        btn_close = QPushButton("Cerrar")
        btn_close.setObjectName("primaryButton")
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addLayout(btn_layout)

    def _export_pdf(self):
        from plugins.laboratorio.pdf_export import generate_checklist_pdf
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar Reporte en PDF",
            f"Informe_{self.log_entry.get('check_number', 'CHK')}.pdf",
            "PDF Files (*.pdf)"
        )
        if filepath:
            try:
                generate_checklist_pdf(filepath, self.log_entry, self.checklist_def, self.item, self.agenda_path)
                QMessageBox.information(self, "PDF Generado", f"El informe fue guardado exitosamente en:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al generar PDF", f"Ocurrió un error al crear el archivo PDF:\n{str(e)}")


class AnalysisDialog(QDialog):
    """Diálogo para crear o editar un Análisis y Pruebas."""
    def __init__(self, item_to_edit: dict = None, lists: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.lists = lists or {}
        self.item_data = None
        self.is_delete = False
        
        self.setWindowTitle("Editar Análisis y Pruebas" if item_to_edit else "Nuevo Análisis y Pruebas")
        self.setMinimumWidth(400)
        self._setup_ui()
        self._load_values()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Pruebas de Disipadores, Test Lote A...")
        form.addRow("Nombre:", self.name_input)
        
        self.category_combo = QComboBox()
        categories = self.lists.get('analysis_categories', ["Otro"])
        self.category_combo.addItems(categories)
        form.addRow("Categoría:", self.category_combo)

        self.comment_input = QTextEdit()
        self.comment_input.setPlaceholderText("Comentario o descripción del análisis...")
        self.comment_input.setMaximumHeight(80)
        form.addRow("Comentario:", self.comment_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Elemento")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{self.item_to_edit.get('name')}'?\nEl elemento se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _load_values(self):
        if self.item_to_edit:
            self.name_input.setText(self.item_to_edit.get('name', ''))
            cat = self.item_to_edit.get('category', '')
            idx = self.category_combo.findText(cat)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
            self.comment_input.setText(self.item_to_edit.get('comment', ''))

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        cat = self.category_combo.currentText()
        
        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"ana_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'category': cat,
            'comment': self.comment_input.toPlainText().strip(),
            'calculations': self.item_to_edit.get('calculations', []) if self.item_to_edit else []
        }
        self.accept()


class CalculationDialog(QDialog):
    """Diálogo para agregar o editar un cálculo o documento a un análisis."""
    def __init__(self, item_to_edit: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.item_data = None
        self.is_delete = False
        
        self.setWindowTitle("Editar Cálculo" if item_to_edit else "Nuevo Cálculo / Documento")
        self.setMinimumWidth(350)
        self._setup_ui()
        self._load_values()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Espectrometría, Resultado visual...")
        form.addRow("Nombre del Cálculo:", self.name_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Texto Enriquecido", "Texto", "Imagen", "Markdown (MD)"])
        form.addRow("Tipo:", self.type_combo)

        self.comment_input = QTextEdit()
        self.comment_input.setPlaceholderText("Comentario breve...")
        self.comment_input.setMaximumHeight(60)
        form.addRow("Comentario:", self.comment_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Cálculo")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar el cálculo '{self.item_to_edit.get('name')}'?\nEl cálculo se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _load_values(self):
        if self.item_to_edit:
            self.name_input.setText(self.item_to_edit.get('name', ''))
            
            t = self.item_to_edit.get('type', 'Texto')
            idx = self.type_combo.findText(t)
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
            self.type_combo.setEnabled(False) # No permitir cambiar tipo una vez creado
            
            self.comment_input.setText(self.item_to_edit.get('comment', ''))

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"calc_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'type': self.type_combo.currentText(),
            'comment': self.comment_input.toPlainText().strip()
        }
        self.accept()


class ProjectDialog(QDialog):
    """Diálogo para crear o editar un Proyecto de Desarrollo."""
    def __init__(self, item_to_edit: dict = None, lists: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.lists = lists or {}
        self.item_data = None
        self.is_delete = False
        
        self.setWindowTitle("Editar Proyecto / Desarrollo" if item_to_edit else "Nuevo Proyecto / Desarrollo")
        self.setMinimumWidth(400)
        self._setup_ui()
        self._load_values()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Sistema de Monitoreo IoT, Firmware PCB...")
        form.addRow("Nombre del Proyecto:", self.name_input)
        
        self.category_combo = QComboBox()
        categories = self.lists.get('project_categories', ["Hardware", "Software / Firmware", "Diseño PCB", "Mecánica / 3D", "Investigación", "Otro"])
        self.category_combo.addItems(categories)
        form.addRow("Categoría:", self.category_combo)

        self.comment_input = QTextEdit()
        self.comment_input.setPlaceholderText("Objetivo, descripción o especificaciones del proyecto...")
        self.comment_input.setMaximumHeight(80)
        form.addRow("Comentario / Notas:", self.comment_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Proyecto")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar el proyecto '{self.item_to_edit.get('name')}'?\nEl proyecto se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _load_values(self):
        if self.item_to_edit:
            self.name_input.setText(self.item_to_edit.get('name', ''))
            cat = self.item_to_edit.get('category', '')
            idx = self.category_combo.findText(cat)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
            self.comment_input.setText(self.item_to_edit.get('comment', ''))

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        cat = self.category_combo.currentText()
        
        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"proj_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'category': cat,
            'comment': self.comment_input.toPlainText().strip(),
            'calculations': self.item_to_edit.get('calculations', []) if self.item_to_edit else []
        }
        self.accept()


class ProjectCalculationDialog(QDialog):
    """Diálogo para agregar o editar un módulo/documento a un Proyecto de Desarrollo."""
    def __init__(self, item_to_edit: dict = None, parent=None):
        super().__init__(parent)
        self.item_to_edit = item_to_edit
        self.item_data = None
        self.is_delete = False
        
        self.setWindowTitle("Editar Elemento de Proyecto" if item_to_edit else "Nuevo Elemento / Documento de Proyecto")
        self.setMinimumWidth(380)
        self._setup_ui()
        self._load_values()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ej: Arquitectura del Sistema, Código Firmware, Diagrama...")
        form.addRow("Nombre del Elemento:", self.name_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "Texto Enriquecido",
            "Editor de Código",
            "Mapa Mental",
            "Diagrama de Flujo (Draw.io)",
            "Dibujo / Paint",
            "Visor 3D STL / G-Code",
            "Visor KiCad / Gerber",
            "Editor de Diagramas Esquemáticos",
            "Documentación Biblioteca",
            "Texto",
            "Imagen"
        ])
        form.addRow("Tipo de Herramienta:", self.type_combo)

        self.comment_input = QTextEdit()
        self.comment_input.setPlaceholderText("Comentario breve...")
        self.comment_input.setMaximumHeight(60)
        form.addRow("Comentario:", self.comment_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        if self.item_to_edit:
            btn_delete = QPushButton("Eliminar Elemento")
            btn_delete.setStyleSheet("background-color: #f38ba8; color: #11111b; font-weight: bold; padding: 6px 12px; border-radius: 4px;")
            btn_delete.clicked.connect(self._delete)
            btn_layout.addWidget(btn_delete)

        btn_layout.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Guardar")
        btn_save.setObjectName("primaryButton")
        btn_save.setDefault(True)
        btn_save.clicked.connect(self._save)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

    def _delete(self):
        if ask_spanish_confirmation(self, "Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{self.item_to_edit.get('name')}'?\nEl elemento se moverá a la Papelera."):
            self.is_delete = True
            self.accept()

    def _load_values(self):
        if self.item_to_edit:
            self.name_input.setText(self.item_to_edit.get('name', ''))
            
            t = self.item_to_edit.get('type', 'Texto Enriquecido')
            idx = self.type_combo.findText(t)
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
            self.type_combo.setEnabled(False) # No cambiar tipo una vez creado
            
            self.comment_input.setText(self.item_to_edit.get('comment', ''))

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setFocus()
            return

        self.item_data = {
            'id': self.item_to_edit.get('id') if self.item_to_edit else f"pcalc_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}",
            'name': name,
            'type': self.type_combo.currentText(),
            'comment': self.comment_input.toPlainText().strip()
        }
        self.accept()


class ComponentPDFExportDialog(QDialog):
    """Diálogo de opciones para generar la ficha técnica en PDF de un componente."""

    def __init__(self, component: dict, datasheets: list = None, parent=None):
        super().__init__(parent)
        self.component = component or {}
        # Normalizar a tuplas (name, doc_type, path) aceptando también (name, path)
        norm_docs = []
        for entry in (datasheets or []):
            if len(entry) == 3:
                norm_docs.append(entry)
            elif len(entry) == 2:
                norm_docs.append((entry[0], "Documento", entry[1]))
        self.datasheets = norm_docs
        self.export_config = None

        self.setWindowTitle("Exportar Ficha de Componente a PDF")
        self.setMinimumWidth(490)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # 1. Cabecera informativa del componente (incluyendo almacenamientos adicionales)
        comp_name = self.component.get('name', 'Componente')
        comp_type = self.component.get('type', 'N/A')
        comp_cat = self.component.get('category', 'N/A')
        stock_main = self.component.get('stock_quantity', 0)
        extra_storages = [s for s in self.component.get('extra_storages', []) if isinstance(s, dict)]
        extra_qty = sum(max(0, int(s.get('quantity', 0))) for s in extra_storages)
        total_stock = stock_main + extra_qty
        loc_info = f" | Almacenes: {1 + len(extra_storages)}" if extra_storages else ""

        info_box = QLabel(
            f"Componente: <b style='color: #FFFFFF;'>{comp_name}</b><br>"
            f"<span style='color: #A0A5C0;'>Tipo: {comp_type} | Encapsulado: {comp_cat} | Stock Total: {total_stock} un.{loc_info}</span>"
        )
        info_box.setStyleSheet(
            "background: rgba(255, 255, 255, 0.06); color: #E0E0E0; font-size: 13px; "
            "padding: 10px; border-radius: 6px; border: 1px solid rgba(255, 255, 255, 0.1);"
        )
        layout.addWidget(info_box)

        form = QFormLayout()
        form.setSpacing(10)

        # 2. Formato de página (por defecto Carta, después Oficio y A4)
        self.format_combo = QComboBox()
        self.format_combo.addItem("Carta (Letter - 215.9 x 279.4 mm)", "letter")
        self.format_combo.addItem("Oficio (Legal - 215.9 x 355.6 mm)", "legal")
        self.format_combo.addItem("A4 (210.0 x 297.0 mm)", "a4")
        self.format_combo.setCurrentIndex(0)  # Carta por defecto
        form.addRow("Formato de Página:", self.format_combo)
        layout.addLayout(form)

        # 3. Secciones de la Ficha (Pinout, Movimientos, Pruebas de Medición)
        sec_box = QGroupBox("Secciones a Incluir en la Ficha")
        sec_box.setStyleSheet("QGroupBox { font-weight: bold; color: #f9e2af; margin-top: 6px; }")
        sec_layout = QVBoxLayout(sec_box)
        sec_layout.setSpacing(6)

        has_pinout = bool(str(self.component.get('pinout_image', '') or '').strip())
        self.chk_pinout = QCheckBox(
            "Incluir diagrama de Pinout del componente" if has_pinout
            else "Incluir diagrama de Pinout (Sin imagen de pinout asignada)"
        )
        self.chk_pinout.setChecked(has_pinout)
        self.chk_pinout.setEnabled(has_pinout)
        sec_layout.addWidget(self.chk_pinout)

        movements = self.component.get('movements', [])
        num_movs = len(movements)
        mov_label = f"Incluir historial de movimientos ({num_movs} registrados)" if num_movs > 0 else "Incluir historial de movimientos (Sin registros)"
        self.chk_movements = QCheckBox(mov_label)
        self.chk_movements.setChecked(num_movs > 0)
        sec_layout.addWidget(self.chk_movements)

        test_items = [t for t in self.component.get('test_items', []) if isinstance(t, dict)]
        test_results = [r for r in self.component.get('test_results', []) if isinstance(r, dict)]
        total_t = len(test_items) + len(test_results)
        tests_label = (
            f"Incluir procedimientos, medidores y resultados ({total_t} disponibles)"
            if total_t > 0 else "Incluir pruebas y resultados de medición (Sin registros)"
        )
        self.chk_tests = QCheckBox(tests_label)
        self.chk_tests.setChecked(total_t > 0)
        self.chk_tests.setEnabled(total_t > 0)
        sec_layout.addWidget(self.chk_tests)

        if total_t > 0:
            self.tests_list = QListWidget()
            self.tests_list.setMaximumHeight(110)
            self.tests_list.setStyleSheet(
                "QListWidget { background-color: #1e1e2e; color: #cdd6f4; border: 1px solid #2d314e; border-radius: 4px; padding: 4px; }"
            )
            for ti in test_items:
                lbl_ti = f"{ti.get('name', 'Elemento')} ({ti.get('type', 'Prueba')})"
                if ti.get('equipment_name'):
                    lbl_ti += f" - {ti.get('equipment_name')}"
                it_w = QListWidgetItem(lbl_ti)
                it_w.setData(Qt.ItemDataRole.UserRole, {"kind": "item", "data": ti})
                it_w.setFlags(it_w.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it_w.setCheckState(Qt.CheckState.Checked)
                self.tests_list.addItem(it_w)
            for tr in test_results:
                st_lbl = tr.get('status_label', 'Pasa' if tr.get('passed') else 'Rechazado')
                lbl_tr = f"[Resultado] {tr.get('test_name', 'Medición')} - {st_lbl} ({tr.get('date', '')})"
                it_w = QListWidgetItem(lbl_tr)
                it_w.setData(Qt.ItemDataRole.UserRole, {"kind": "result", "data": tr})
                it_w.setFlags(it_w.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it_w.setCheckState(Qt.CheckState.Checked)
                self.tests_list.addItem(it_w)
            sec_layout.addWidget(self.tests_list)
            self.chk_tests.toggled.connect(self.tests_list.setEnabled)
        else:
            self.tests_list = None

        layout.addWidget(sec_box)

        # 4. Opciones de Documentos Anexos y Datasheets
        ds_box = QGroupBox("Documentos Anexos y Datasheets")
        ds_box.setStyleSheet("QGroupBox { font-weight: bold; color: #f9e2af; margin-top: 6px; }")
        ds_layout = QVBoxLayout(ds_box)
        ds_layout.setSpacing(8)

        self.chk_datasheet = QCheckBox("Adjuntar documentos anexos seleccionados al PDF")
        has_datasheets = len(self.datasheets) > 0

        if has_datasheets:
            self.chk_datasheet.setChecked(True)
            ds_layout.addWidget(self.chk_datasheet)

            self.docs_list = QListWidget()
            self.docs_list.setMaximumHeight(120)
            self.docs_list.setStyleSheet(
                "QListWidget { background-color: #1e1e2e; color: #cdd6f4; border: 1px solid #2d314e; border-radius: 4px; padding: 4px; }"
            )
            first_pdf_checked = False
            for name, dtype, path in self.datasheets:
                clean_dtype = str(dtype or "Documento").replace("🖼️ ", "").replace("📖 ", "").replace("📄 ", "")
                ext = os.path.splitext(path)[1].upper().lstrip(".") or "ARCHIVO"
                item = QListWidgetItem(f"{name} ({clean_dtype} - {ext})")
                item.setData(Qt.ItemDataRole.UserRole, path)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                # Marcar por defecto el primer PDF; los demás quedan disponibles para seleccionar
                if not first_pdf_checked and path.lower().endswith('.pdf'):
                    item.setCheckState(Qt.CheckState.Checked)
                    first_pdf_checked = True
                else:
                    item.setCheckState(Qt.CheckState.Unchecked)
                self.docs_list.addItem(item)
            if not first_pdf_checked and self.docs_list.count() > 0:
                self.docs_list.item(0).setCheckState(Qt.CheckState.Checked)
            ds_layout.addWidget(self.docs_list)

            # Opciones de páginas para PDFs anexos
            pages_row = QHBoxLayout()
            pages_row.setContentsMargins(10, 0, 0, 0)
            self.radio_ds_1 = QRadioButton("1.ª pág. (PDF)")
            self.radio_ds_2 = QRadioButton("2 primeras págs. (PDF)")
            self.radio_ds_all = QRadioButton("PDF completo")
            self.radio_ds_1.setChecked(True)

            self.ds_page_group = QButtonGroup(self)
            self.ds_page_group.addButton(self.radio_ds_1, 1)
            self.ds_page_group.addButton(self.radio_ds_2, 2)
            self.ds_page_group.addButton(self.radio_ds_all, 3)

            pages_row.addWidget(self.radio_ds_1)
            pages_row.addWidget(self.radio_ds_2)
            pages_row.addWidget(self.radio_ds_all)
            pages_row.addStretch()
            ds_layout.addLayout(pages_row)

            def _toggle_ds_options(checked):
                self.docs_list.setEnabled(checked)
                self.radio_ds_1.setEnabled(checked)
                self.radio_ds_2.setEnabled(checked)
                self.radio_ds_all.setEnabled(checked)

            self.chk_datasheet.toggled.connect(_toggle_ds_options)
        else:
            self.chk_datasheet.setChecked(False)
            self.chk_datasheet.setEnabled(False)
            self.chk_datasheet.setText("Adjuntar documentos anexos (Sin documentos asociados)")
            ds_layout.addWidget(self.chk_datasheet)
            self.docs_list = None
            self.radio_ds_1 = None
            self.radio_ds_2 = None
            self.radio_ds_all = None

        layout.addWidget(ds_box)

        # 5. Botones de acción
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)

        btn_export = QPushButton("Generar PDF")
        btn_export.setStyleSheet(
            "background-color: #ff5722; color: #ffffff; border: none; "
            "font-weight: bold; padding: 6px 16px; border-radius: 6px;"
        )
        btn_export.setDefault(True)
        btn_export.clicked.connect(self._on_export)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_export)
        layout.addLayout(btn_layout)

    def _on_export(self):
        attached_docs = []
        if self.chk_datasheet.isChecked() and self.docs_list is not None:
            for i in range(self.docs_list.count()):
                it = self.docs_list.item(i)
                if it.checkState() == Qt.CheckState.Checked:
                    p = it.data(Qt.ItemDataRole.UserRole)
                    if p:
                        attached_docs.append((it.text(), p))

        first_pdf = next((p for _, p in attached_docs if p.lower().endswith('.pdf')), None)

        ds_pages = 1
        if self.radio_ds_all and self.radio_ds_all.isChecked():
            ds_pages = 'all'
        elif self.radio_ds_2 and self.radio_ds_2.isChecked():
            ds_pages = 2

        selected_test_items = []
        selected_test_results = []
        if self.chk_tests.isChecked() and self.tests_list is not None:
            for i in range(self.tests_list.count()):
                it_w = self.tests_list.item(i)
                if it_w.checkState() == Qt.CheckState.Checked:
                    payload = it_w.data(Qt.ItemDataRole.UserRole) or {}
                    if payload.get("kind") == "item":
                        selected_test_items.append(payload.get("data"))
                    elif payload.get("kind") == "result":
                        selected_test_results.append(payload.get("data"))

        self.export_config = {
            'page_format': self.format_combo.currentData(),
            'include_pinout': self.chk_pinout.isChecked(),
            'include_movements': self.chk_movements.isChecked(),
            'include_tests': self.chk_tests.isChecked() and (len(selected_test_items) + len(selected_test_results) > 0),
            'selected_test_items': selected_test_items,
            'selected_test_results': selected_test_results,
            'include_datasheet': self.chk_datasheet.isChecked() and len(attached_docs) > 0,
            'datasheet_pages': ds_pages,
            'datasheet_path': first_pdf,
            'attached_docs': attached_docs if self.chk_datasheet.isChecked() else [],
        }
        self.accept()


class InstrumentPDFExportDialog(QDialog):
    """Diálogo de opciones para generar la ficha técnica en PDF de un instrumento de laboratorio."""

    def __init__(self, instrument: dict, datasheets: list = None, manuals: list = None, agenda_path: str = None, parent=None):
        super().__init__(parent)
        self.instrument = instrument or {}
        self.datasheets = datasheets or []
        self.manuals = manuals or []
        self.agenda_path = agenda_path
        self.export_config = None

        self.setWindowTitle("Exportar Ficha de Instrumento a PDF")
        self.setMinimumWidth(480)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        # 1. Cabecera informativa del instrumento
        inst_name = self.instrument.get('name', 'Instrumento')
        inst_brand = self.instrument.get('brand', '')
        inst_model = self.instrument.get('model', '')
        inst_type = self.instrument.get('type', 'N/A')
        inst_sn = self.instrument.get('serial_number', 'N/A')
        inst_status = self.instrument.get('status', 'Operativo')

        brand_model_str = f"{inst_brand} {inst_model}".strip() or "N/A"
        info_box = QLabel(
            f"Instrumento: <b style='color: #FFFFFF;'>{inst_name}</b> ({brand_model_str})<br>"
            f"<span style='color: #A0A5C0;'>Tipo: {inst_type} | S/N: {inst_sn} | Estado: {inst_status}</span>"
        )
        info_box.setStyleSheet(
            "background: rgba(255, 255, 255, 0.06); color: #E0E0E0; font-size: 13px; "
            "padding: 10px; border-radius: 6px; border: 1px solid rgba(255, 255, 255, 0.1);"
        )
        layout.addWidget(info_box)

        form = QFormLayout()
        form.setSpacing(10)

        # 2. Formato de página (por defecto Carta, después Oficio y A4)
        self.format_combo = QComboBox()
        self.format_combo.addItem("Carta (Letter - 215.9 x 279.4 mm)", "letter")
        self.format_combo.addItem("Oficio (Legal - 215.9 x 355.6 mm)", "legal")
        self.format_combo.addItem("A4 (210.0 x 297.0 mm)", "a4")
        self.format_combo.setCurrentIndex(0)  # Carta por defecto
        form.addRow("Formato de Página:", self.format_combo)
        layout.addLayout(form)

        # 3. Secciones del Documento
        sec_box = QGroupBox("Secciones de la Ficha Técnica")
        sec_box.setStyleSheet("QGroupBox { font-weight: bold; color: #f9e2af; margin-top: 6px; }")
        sec_layout = QVBoxLayout(sec_box)
        sec_layout.setSpacing(8)

        chk_base = QCheckBox("Ficha Principal (Portada e Identificación General — Incluida al inicio)")
        chk_base.setChecked(True)
        chk_base.setEnabled(False)
        sec_layout.addWidget(chk_base)

        self.chk_specs = QCheckBox("Incluir Especificaciones Técnicas y Rangos de Medición")
        self.chk_specs.setChecked(True)
        sec_layout.addWidget(self.chk_specs)

        self.chk_desc = QCheckBox("Incluir Descripción Técnica (HTML / Texto Enriquecido)")
        self.chk_desc.setChecked(True)
        sec_layout.addWidget(self.chk_desc)

        n_chk = len(self.instrument.get('history', []))
        lbl_chk = f"Incluir Historial de Check Lists y Mantenimientos ({n_chk} registrados)" if n_chk > 0 else "Incluir Historial de Check Lists y Mantenimientos (Sin registros)"
        self.chk_checklist = QCheckBox(lbl_chk)
        self.chk_checklist.setChecked(n_chk > 0)
        sec_layout.addWidget(self.chk_checklist)

        layout.addWidget(sec_box)

        # 4. Documentación Adjunta (Datasheet y Manual)
        doc_box = QGroupBox("Documentación Adjunta (Datasheet y Manual)")
        doc_box.setStyleSheet("QGroupBox { font-weight: bold; color: #f9e2af; margin-top: 6px; }")
        doc_layout = QVBoxLayout(doc_box)
        doc_layout.setSpacing(10)

        # Subsección Datasheet
        self.chk_datasheet = QCheckBox("Adjuntar páginas del Datasheet")
        has_ds = len(self.datasheets) > 0
        if has_ds:
            self.chk_datasheet.setChecked(True)
            doc_layout.addWidget(self.chk_datasheet)

            if len(self.datasheets) > 1:
                ds_row = QHBoxLayout()
                ds_row.addWidget(QLabel("Archivo Datasheet:"))
                self.ds_combo = QComboBox()
                for name, path in self.datasheets:
                    self.ds_combo.addItem(name, path)
                ds_row.addWidget(self.ds_combo, 1)
                doc_layout.addLayout(ds_row)
            else:
                self.ds_combo = None

            ds_pages_row = QHBoxLayout()
            ds_pages_row.setContentsMargins(20, 0, 0, 0)
            self.radio_ds_1 = QRadioButton("Primera página (Pág. 1)")
            self.radio_ds_2 = QRadioButton("Dos primeras páginas (Págs. 1 y 2)")
            self.radio_ds_all = QRadioButton("Datasheet completo")
            self.radio_ds_1.setChecked(True)

            self.ds_page_group = QButtonGroup(self)
            self.ds_page_group.addButton(self.radio_ds_1, 1)
            self.ds_page_group.addButton(self.radio_ds_2, 2)
            self.ds_page_group.addButton(self.radio_ds_all, 3)

            ds_pages_row.addWidget(self.radio_ds_1)
            ds_pages_row.addWidget(self.radio_ds_2)
            ds_pages_row.addWidget(self.radio_ds_all)
            ds_pages_row.addStretch()
            doc_layout.addLayout(ds_pages_row)

            def _toggle_ds(checked):
                self.radio_ds_1.setEnabled(checked)
                self.radio_ds_2.setEnabled(checked)
                self.radio_ds_all.setEnabled(checked)
                if self.ds_combo:
                    self.ds_combo.setEnabled(checked)

            self.chk_datasheet.toggled.connect(_toggle_ds)
        else:
            self.chk_datasheet.setChecked(False)
            self.chk_datasheet.setEnabled(False)
            self.chk_datasheet.setText("Adjuntar páginas del Datasheet (Sin datasheets asociados)")
            doc_layout.addWidget(self.chk_datasheet)
            self.ds_combo = None
            self.radio_ds_1 = None
            self.radio_ds_2 = None
            self.radio_ds_all = None

        # Subsección Manual
        self.chk_manual = QCheckBox("Adjuntar páginas del Manual de Usuario")
        has_man = len(self.manuals) > 0
        if has_man:
            self.chk_manual.setChecked(True)
            doc_layout.addWidget(self.chk_manual)

            if len(self.manuals) > 1:
                man_row = QHBoxLayout()
                man_row.addWidget(QLabel("Archivo Manual:"))
                self.man_combo = QComboBox()
                for name, path in self.manuals:
                    self.man_combo.addItem(name, path)
                man_row.addWidget(self.man_combo, 1)
                doc_layout.addLayout(man_row)
            else:
                self.man_combo = None

            man_pages_row = QHBoxLayout()
            man_pages_row.setContentsMargins(20, 0, 0, 0)
            self.radio_man_1 = QRadioButton("Primera página (Pág. 1)")
            self.radio_man_2 = QRadioButton("Dos primeras páginas (Págs. 1 y 2)")
            self.radio_man_all = QRadioButton("Manual completo")
            self.radio_man_1.setChecked(True)

            self.man_page_group = QButtonGroup(self)
            self.man_page_group.addButton(self.radio_man_1, 1)
            self.man_page_group.addButton(self.radio_man_2, 2)
            self.man_page_group.addButton(self.radio_man_all, 3)

            man_pages_row.addWidget(self.radio_man_1)
            man_pages_row.addWidget(self.radio_man_2)
            man_pages_row.addWidget(self.radio_man_all)
            man_pages_row.addStretch()
            doc_layout.addLayout(man_pages_row)

            def _toggle_man(checked):
                self.radio_man_1.setEnabled(checked)
                self.radio_man_2.setEnabled(checked)
                self.radio_man_all.setEnabled(checked)
                if self.man_combo:
                    self.man_combo.setEnabled(checked)

            self.chk_manual.toggled.connect(_toggle_man)
        else:
            self.chk_manual.setChecked(False)
            self.chk_manual.setEnabled(False)
            self.chk_manual.setText("Adjuntar páginas del Manual de Usuario (Sin manuales asociados)")
            doc_layout.addWidget(self.chk_manual)
            self.man_combo = None
            self.radio_man_1 = None
            self.radio_man_2 = None
            self.radio_man_all = None

        layout.addWidget(doc_box)

        # 5. Botones de acción
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)

        btn_export = QPushButton("Generar PDF")
        btn_export.setStyleSheet(
            "background-color: #ff5722; color: #ffffff; border: none; "
            "font-weight: bold; padding: 6px 16px; border-radius: 6px;"
        )
        btn_export.setDefault(True)
        btn_export.clicked.connect(self._on_export)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_export)
        layout.addLayout(btn_layout)

    def _on_export(self):
        ds_path = None
        if self.chk_datasheet.isChecked() and self.datasheets:
            if self.ds_combo:
                ds_path = self.ds_combo.currentData()
            else:
                ds_path = self.datasheets[0][1]

        ds_pages = 1
        if self.radio_ds_all and self.radio_ds_all.isChecked():
            ds_pages = 'all'
        elif self.radio_ds_2 and self.radio_ds_2.isChecked():
            ds_pages = 2

        man_path = None
        if self.chk_manual.isChecked() and self.manuals:
            if self.man_combo:
                man_path = self.man_combo.currentData()
            else:
                man_path = self.manuals[0][1]

        man_pages = 1
        if self.radio_man_all and self.radio_man_all.isChecked():
            man_pages = 'all'
        elif self.radio_man_2 and self.radio_man_2.isChecked():
            man_pages = 2

        self.export_config = {
            'page_format': self.format_combo.currentData(),
            'include_specs': self.chk_specs.isChecked(),
            'include_desc': self.chk_desc.isChecked(),
            'include_checklist': self.chk_checklist.isChecked(),
            'include_datasheet': self.chk_datasheet.isChecked() and bool(ds_path),
            'datasheet_pages': ds_pages,
            'datasheet_path': ds_path,
            'include_manual': self.chk_manual.isChecked() and bool(man_path),
            'manual_pages': man_pages,
            'manual_path': man_path
        }
        self.accept()


class ToolPDFExportDialog(QDialog):
    """Diálogo de opciones para generar la ficha técnica en PDF de una herramienta de taller."""

    def __init__(self, tool: dict, documents: list = None, agenda_path: str = None, parent=None):
        super().__init__(parent)
        self.tool = tool or {}
        self.documents = documents or []
        self.agenda_path = agenda_path
        self.export_config = None

        self.setWindowTitle("Exportar Ficha de Herramienta a PDF")
        self.setMinimumWidth(480)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        # 1. Cabecera informativa de la herramienta
        t_name = self.tool.get('name', 'Herramienta')
        t_brand = self.tool.get('brand', '')
        t_model = self.tool.get('model', '')
        t_type = self.tool.get('type', 'Taller')
        t_status = self.tool.get('status', 'Excelente') or 'Excelente'

        brand_model_str = f"{t_brand} {t_model}".strip() or "N/A"
        info_box = QLabel(
            f"Herramienta: <b style='color: #FFFFFF;'>{t_name}</b> ({brand_model_str})<br>"
            f"<span style='color: #A0A5C0;'>Tipo: {t_type} | Estado: {t_status}</span>"
        )
        info_box.setStyleSheet(
            "background: rgba(255, 255, 255, 0.06); color: #E0E0E0; font-size: 13px; "
            "padding: 10px; border-radius: 6px; border: 1px solid rgba(255, 255, 255, 0.1);"
        )
        layout.addWidget(info_box)

        form = QFormLayout()
        form.setSpacing(10)

        # 2. Formato de página (por defecto Carta, después Oficio y A4)
        self.format_combo = QComboBox()
        self.format_combo.addItem("Carta (Letter - 215.9 x 279.4 mm)", "letter")
        self.format_combo.addItem("Oficio (Legal - 215.9 x 355.6 mm)", "legal")
        self.format_combo.addItem("A4 (210.0 x 297.0 mm)", "a4")
        self.format_combo.setCurrentIndex(0)  # Carta por defecto
        form.addRow("Formato de Página:", self.format_combo)
        layout.addLayout(form)

        # 3. Secciones del Documento
        sec_box = QGroupBox("Secciones de la Ficha Técnica")
        sec_box.setStyleSheet("QGroupBox { font-weight: bold; color: #f9e2af; margin-top: 6px; }")
        sec_layout = QVBoxLayout(sec_box)
        sec_layout.setSpacing(8)

        chk_base = QCheckBox("Ficha Principal (Portada e Identificación General — Incluida al inicio)")
        chk_base.setChecked(True)
        chk_base.setEnabled(False)
        sec_layout.addWidget(chk_base)

        n_chk = len(self.tool.get('history', []))
        lbl_chk = f"Incluir Historial de Chequeos y Mantenimientos ({n_chk} registrados)" if n_chk > 0 else "Incluir Historial de Chequeos y Mantenimientos (Sin registros)"
        self.chk_history = QCheckBox(lbl_chk)
        self.chk_history.setChecked(n_chk > 0)
        sec_layout.addWidget(self.chk_history)

        layout.addWidget(sec_box)

        # 4. Documentación Adjunta (Manuales y Hojas Técnicas)
        doc_box = QGroupBox("Documentación Adjunta (Manuales y Hojas Técnicas)")
        doc_box.setStyleSheet("QGroupBox { font-weight: bold; color: #f9e2af; margin-top: 6px; }")
        doc_layout = QVBoxLayout(doc_box)
        doc_layout.setSpacing(10)

        self.chk_doc = QCheckBox("Adjuntar páginas de la documentación técnica")
        has_docs = len(self.documents) > 0
        if has_docs:
            self.chk_doc.setChecked(True)
            doc_layout.addWidget(self.chk_doc)

            if len(self.documents) > 1:
                doc_sel_layout = QHBoxLayout()
                doc_sel_layout.addWidget(QLabel("Archivo Documento:"))
                self.doc_combo = QComboBox()
                for name, path in self.documents:
                    self.doc_combo.addItem(name, path)
                doc_sel_layout.addWidget(self.doc_combo, 1)
                doc_layout.addLayout(doc_sel_layout)
            else:
                self.doc_combo = None

            pages_row = QHBoxLayout()
            pages_row.setContentsMargins(20, 0, 0, 0)
            self.radio_doc_1 = QRadioButton("Primera página (Pág. 1)")
            self.radio_doc_2 = QRadioButton("Dos primeras páginas (Págs. 1 y 2)")
            self.radio_doc_all = QRadioButton("Documento completo")
            self.radio_doc_1.setChecked(True)

            self.doc_page_group = QButtonGroup(self)
            self.doc_page_group.addButton(self.radio_doc_1, 1)
            self.doc_page_group.addButton(self.radio_doc_2, 2)
            self.doc_page_group.addButton(self.radio_doc_all, 3)

            pages_row.addWidget(self.radio_doc_1)
            pages_row.addWidget(self.radio_doc_2)
            pages_row.addWidget(self.radio_doc_all)
            pages_row.addStretch()
            doc_layout.addLayout(pages_row)

            def _toggle_doc_options(checked):
                self.radio_doc_1.setEnabled(checked)
                self.radio_doc_2.setEnabled(checked)
                self.radio_doc_all.setEnabled(checked)
                if self.doc_combo:
                    self.doc_combo.setEnabled(checked)

            self.chk_doc.toggled.connect(_toggle_doc_options)
        else:
            self.chk_doc.setChecked(False)
            self.chk_doc.setEnabled(False)
            self.chk_doc.setText("Adjuntar páginas de documentación (Sin documentos asociados)")
            doc_layout.addWidget(self.chk_doc)
            self.doc_combo = None
            self.radio_doc_1 = None
            self.radio_doc_2 = None
            self.radio_doc_all = None

        layout.addWidget(doc_box)

        # 5. Botones de acción
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)

        btn_export = QPushButton("Generar PDF")
        btn_export.setStyleSheet(
            "background-color: #ff5722; color: #ffffff; border: none; "
            "font-weight: bold; padding: 6px 16px; border-radius: 6px;"
        )
        btn_export.setDefault(True)
        btn_export.clicked.connect(self._on_export)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_export)
        layout.addLayout(btn_layout)

    def _on_export(self):
        doc_path = None
        if self.chk_doc.isChecked() and self.documents:
            if self.doc_combo:
                doc_path = self.doc_combo.currentData()
            else:
                doc_path = self.documents[0][1]

        doc_pages = 1
        if self.radio_doc_all and self.radio_doc_all.isChecked():
            doc_pages = 'all'
        elif self.radio_doc_2 and self.radio_doc_2.isChecked():
            doc_pages = 2

        self.export_config = {
            'page_format': self.format_combo.currentData(),
            'include_history': self.chk_history.isChecked(),
            'include_document': self.chk_doc.isChecked() and bool(doc_path),
            'document_pages': doc_pages,
            'document_path': doc_path
        }
        self.accept()



