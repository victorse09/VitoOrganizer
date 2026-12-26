import os
import shutil
import json
import math
import struct
import zipfile
import io
import re
import xml.etree.ElementTree as ET
from PyQt6.QtCore import Qt, pyqtSignal, QPointF, QRectF, QLineF, QRect, QSize, QRegularExpression, QPoint
from PyQt6.QtGui import (
    QIcon, QPixmap, QDesktopServices, QTextCursor, QTextCharFormat, QFont, 
    QColor, QPainter, QPen, QBrush, QPainterPath, QKeySequence, QShortcut,
    QSyntaxHighlighter, QTextDocument, QImage, QPolygonF, QTransform
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
    QTextEdit, QPlainTextEdit, QLineEdit, QFileDialog, QMessageBox, QFrame, QComboBox,
    QTabWidget, QTabBar, QToolButton, QSlider, QCheckBox, QSpinBox, QDoubleSpinBox, QSplitter,
    QGraphicsView, QGraphicsScene, QGraphicsItem, QGraphicsRectItem,
    QGraphicsEllipseItem, QGraphicsPolygonItem, QGraphicsTextItem,
    QGraphicsLineItem, QGraphicsPathItem, QInputDialog, QColorDialog, QApplication, QScrollArea,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QMenu
)
from plugins.plugin_base import open_local_file, load_image_qimage, IMAGE_FILE_FILTER


# =============================================================================
# 1. EDITOR DE CÓDIGO AVANZADO (Motor compartido tools.code_editor)
# =============================================================================
from tools.code_editor import (
    CODE_TEMPLATES, IDE_THEMES, CodeSyntaxHighlighter,
    LineNumberArea, CodeMinimapWidget, CodeTextEdit,
    CodeEditorWidget as _BaseCodeEditorWidget
)

class CodeEditorWidget(_BaseCodeEditorWidget):
    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str, parent=None):
        super().__init__(item_calc, project_item, agenda_path, sub_root="retro", parent=parent)


# =============================================================================
# 2. EDITOR DE MAPAS MENTALES (Motor compartido tools.mindmap_editor)
# =============================================================================
from tools.mindmap_editor import (
    MindMapNodeItem, MindMapScene, MindMapCanvasView,
    MindMapEditorWidget as _BaseMindMapEditorWidget
)

class MindMapEditorWidget(_BaseMindMapEditorWidget):
    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str, parent=None):
        super().__init__(item_calc, project_item, agenda_path, sub_root="retro", parent=parent)


# =============================================================================
# 3. EDITOR DE DIAGRAMAS DE FLUJO DRAW.IO (Motor compartido tools.flowchart_editor)
# =============================================================================
from tools.flowchart_editor import (
    FlowchartItem, FlowchartScene, FlowchartCanvasView,
    FlowchartEditorWidget as _BaseFlowchartEditorWidget
)

class FlowchartEditorWidget(_BaseFlowchartEditorWidget):
    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str, parent=None):
        super().__init__(item_calc, project_item, agenda_path, sub_root="retro", parent=parent)


# =============================================================================
# 4. EDITOR DE DIBUJO ESTILO PAINT / KOLOURPAINT (Motor compartido tools.paint_editor)
# =============================================================================
from tools.paint_editor import (
    PaintCanvas,
    PaintEditorWidget as _BasePaintEditorWidget
)

class PaintEditorWidget(_BasePaintEditorWidget):
    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str, parent=None):
        super().__init__(item_calc, project_item, agenda_path, sub_root="retro", parent=parent)


# =============================================================================
# 5. VISOR Y EDITOR CAD 3D STL Y G-CODE (Motor compartido tools.stl_editor)
# =============================================================================
from tools.stl_editor import (
    STL3DCanvas,
    STL3DViewerWidget as _BaseSTL3DViewerWidget
)

class STL3DViewerWidget(_BaseSTL3DViewerWidget):
    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str, parent=None):
        super().__init__(item_calc, project_item, agenda_path, sub_root="retro", parent=parent)


# =============================================================================
# 6. VISOR Y EDITOR KICAD / GERBER / RAYFORGE BMP (Motor compartido tools.pcb_editor)
# =============================================================================
from tools.pcb_editor import (
    GerberCanvas,
    GerberKiCadViewerWidget as _BaseGerberKiCadViewerWidget
)

class GerberKiCadViewerWidget(_BaseGerberKiCadViewerWidget):
    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str, parent=None):
        super().__init__(item_calc, project_item, agenda_path, sub_root="retro", parent=parent)


# =============================================================================
# 7. LibraryDocViewerWidget - Visor de Documentación desde la Biblioteca
# =============================================================================

class LibraryDocViewerWidget(QFrame):
    """Visor de documentos de la Biblioteca vinculados a un Proyecto o Análisis."""
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    def __init__(self, calc_dict: dict, item_analysis: dict, agenda_path: str, parent=None):
        super().__init__(parent)
        self.calc_dict = calc_dict
        self.item_analysis = item_analysis
        self.agenda_path = agenda_path
        
        self.setStyleSheet("""
            LibraryDocViewerWidget {
                background-color: #1e1e2e;
                border: 1px solid #45475a;
                border-radius: 8px;
            }
            QLabel { color: #cdd6f4; font-family: 'Segoe UI', sans-serif; }
        """)
        self._setup_ui()
        self._load_documents()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(10)

        # Header bar
        hdr = QHBoxLayout()
        hdr.setSpacing(10)

        proj_name = self.item_analysis.get('name', 'Proyecto')
        lbl_title = QLabel(f"📚 <b>Documentación de Biblioteca: {proj_name}</b>")
        lbl_title.setStyleSheet("font-size: 15px; color: #a6e3a1;")
        hdr.addWidget(lbl_title, 1)

        btn_reload = QPushButton("🔄 Actualizar Listado")
        btn_reload.setStyleSheet("QPushButton { background: #89b4fa; color: #111; font-weight: bold; padding: 5px 12px; border-radius: 4px; }")
        btn_reload.clicked.connect(self._load_documents)
        hdr.addWidget(btn_reload)

        btn_close = QPushButton("⬅ Volver")
        btn_close.setStyleSheet("QPushButton { background: #45475a; color: #fff; font-weight: bold; padding: 5px 12px; border-radius: 4px; }")
        btn_close.clicked.connect(self.close_requested.emit)
        hdr.addWidget(btn_close)

        layout.addLayout(hdr)

        # Scroll Area for documents list
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { background-color: #181825; border: 1px solid #313244; border-radius: 6px; }")

        self.scroll_container = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_container)
        self.scroll_layout.setContentsMargins(12, 12, 12, 12)
        self.scroll_layout.setSpacing(10)

        self.scroll_area.setWidget(self.scroll_container)
        layout.addWidget(self.scroll_area, 1)

    def _load_documents(self):
        while self.scroll_layout.count():
            child = self.scroll_layout.takeAt(0)
            if child and child.widget():
                child.widget().deleteLater()

        if not self.agenda_path:
            lbl = QLabel("Sin ruta de agenda válida.")
            lbl.setStyleSheet("color: #f38ba8; font-style: italic;")
            self.scroll_layout.addWidget(lbl)
            return

        from data.data_store import DataStore
        bib_path = DataStore.get_plugin_data_path(self.agenda_path, 'biblioteca')
        bib_data = DataStore.load(bib_path) or {}
        documents = bib_data.get('documents', [])

        target_id = self.item_analysis.get('id')
        target_name = self.item_analysis.get('name')

        matched_docs = []
        for doc in documents:
            assigned_ids = doc.get('assigned_element_ids', [])
            if target_id in assigned_ids or target_name in assigned_ids:
                matched_docs.append(doc)

        if not matched_docs:
            info_frame = QFrame()
            info_frame.setStyleSheet("QFrame { background-color: #313244; border: 1px solid #45475a; border-radius: 6px; padding: 20px; }")
            info_layout = QVBoxLayout(info_frame)
            info_layout.setSpacing(8)

            lbl_empty = QLabel("<b>No hay documentos de la Biblioteca vinculados a este proyecto todavía.</b>")
            lbl_empty.setStyleSheet("color: #f9e2af; font-size: 14px;")
            info_layout.addWidget(lbl_empty)

            lbl_desc = QLabel(
                "Para vincular manuales, datasheets, planos o libros desde la Biblioteca:\n"
                "1. Ve a la sección <b>Biblioteca</b> en Vito Organizer.\n"
                "2. Edita un documento (o sube uno nuevo).\n"
                "3. En <b>Categoría Destino</b> selecciona: <b>'Desarrollo y Proyectos'</b>.\n"
                "4. Marca la casilla correspondiente a este proyecto (<b>" + str(target_name) + "</b>) y guarda."
            )
            lbl_desc.setStyleSheet("color: #cdd6f4; font-size: 12px; line-height: 1.4;")
            info_layout.addWidget(lbl_desc)

            self.scroll_layout.addWidget(info_frame)
        else:
            for doc in matched_docs:
                card = QFrame()
                card.setStyleSheet("QFrame { background-color: #313244; border: 1px solid #45475a; border-radius: 6px; } QFrame:hover { border-color: #89b4fa; }")
                c_layout = QHBoxLayout(card)
                c_layout.setContentsMargins(12, 10, 12, 10)
                c_layout.setSpacing(12)

                lbl_icon = QLabel("📖")
                lbl_icon.setStyleSheet("font-size: 24px;")
                c_layout.addWidget(lbl_icon)

                fname = doc.get('filename', '')
                doc_type = doc.get('type', 'Documento')
                desc = doc.get('description', '')
                
                info_txt = f"<b>{doc.get('name')}</b> ({doc_type})<br>"
                info_txt += f"<span style='color: #a6adc8; font-size: 11px;'>Archivo: <b>{fname}</b></span>"
                if desc:
                    info_txt += f"<br><span style='color: #b4befe; font-size: 11px;'>{desc}</span>"

                lbl_info = QLabel(info_txt)
                lbl_info.setStyleSheet("border: none; background: transparent; color: #cdd6f4;")
                lbl_info.setWordWrap(True)
                c_layout.addWidget(lbl_info, 1)

                subfolder_map = {
                    "Manuales": "Manuales",
                    "Datasheets": "Datasheets",
                    "Libros": "Libros",
                    "Revistas": "Revistas",
                    "Información Técnica": "Informacion_Tecnica",
                    "Hojas de Seguridad": "Hojas_de_Seguridad",
                    "Imágenes": "Imagenes",
                    "Otros Proyectos": "Otros_Proyectos",
                    "Otros Documentos": "Otros_Documentos"
                }
                sf = doc.get('subfolder') or subfolder_map.get(doc_type, "Otros_Documentos")
                rel_p = doc.get('relative_path') or os.path.join('biblioteca', sf, fname)
                full_p = os.path.join(self.agenda_path, rel_p)

                btn_open = QPushButton("📂 Abrir Archivo Físico")
                btn_open.setStyleSheet("QPushButton { background: #a6e3a1; color: #111; font-weight: bold; padding: 6px 12px; border-radius: 4px; } QPushButton:hover { background: #94e2d5; }")
                btn_open.clicked.connect(lambda _, fp=full_p: open_local_file(fp))
                c_layout.addWidget(btn_open)

                self.scroll_layout.addWidget(card)

        self.scroll_layout.addStretch()


# =============================================================================
# =============================================================================
# 8. EDITOR DE DIAGRAMAS ESQUEMÁTICOS (Motor compartido tools.schematic_editor)
# =============================================================================
from tools.schematic_editor import (
    SCHEMATIC_SYMBOLS, SchematicComponentItem, WireHandleItem,
    SchematicWireItem, SchematicNetLabelItem, BOMDialog, NetlistDialog,
    SchematicComponentEditDialog, SnapIndicatorItem, SchematicScene,
    SchematicView, SchematicEditorWidget as _BaseSchematicEditorWidget
)

class SchematicEditorWidget(_BaseSchematicEditorWidget):
    def __init__(self, calc_dict: dict, item_analysis: dict, agenda_path: str, parent=None):
        super().__init__(calc_dict, item_analysis, agenda_path, sub_root="retro", parent=parent)
