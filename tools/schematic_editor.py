# -*- coding: utf-8 -*-
"""
Vito Organizer — Motor de Diagramas Esquemáticos Electrónicos (KiCad / QElectroTech Style)
Diseñado con estética 100% coherente con el Procesador de Textos (tools/word_editor.py)
para Laboratorio y Retro (Desarrollo y Proyectos).
"""

import os
import re
import json
import math
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QLineEdit, QFrame, QSplitter, QScrollArea, QTreeWidget, QTreeWidgetItem,
    QGraphicsView, QGraphicsScene, QGraphicsItem, QGraphicsPathItem,
    QDialog, QFormLayout, QTableWidget, QTableWidgetItem, QHeaderView,
    QTextEdit, QSlider, QMenu, QFileDialog, QMessageBox, QInputDialog,
    QApplication
)
from PyQt6.QtCore import Qt, QRectF, QPointF, QLineF, QSize, pyqtSignal
from PyQt6.QtGui import (
    QFont, QColor, QPainter, QPen, QBrush, QIcon, QPixmap, QImage,
    QPainterPath, QPolygonF, QTransform, QKeySequence, QShortcut, QPageSize, QPageLayout
)
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtPrintSupport import QPrinter


def make_schematic_svg_icon(svg_body: str, size: int = 16) -> QIcon:
    """Renderiza un fragmento SVG vectorial a un QIcon nítido libre de emojis."""
    full_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        f'width="{size}" height="{size}">{svg_body}</svg>'
    )
    renderer = QSvgRenderer(full_svg.encode("utf-8"))
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    renderer.render(painter)
    painter.end()
    return QIcon(pix)


SCHEMATIC_SVG_ICONS = {
    "sidebar": '<rect x="3" y="4" width="18" height="16" rx="2" fill="none" stroke="#1E293B" stroke-width="2"/><line x1="9" y1="4" x2="9" y2="20" stroke="#0284C7" stroke-width="2"/>',
    "undo": '<path d="M9 14L4 9l5-5" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M20 20v-7a4 4 0 0 0-4-4H4" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"/>',
    "redo": '<path d="M15 14l5-5-5-5" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 20v-7a4 4 0 0 1 4-4h12" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"/>',
    "select_mode": '<path d="M5 3l14 8-6 2-2 6z" fill="none" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/>',
    "wire_mode": '<circle cx="5" cy="19" r="2.5" fill="#16A34A"/><circle cx="19" cy="5" r="2.5" fill="#16A34A"/><path d="M5 16.5V12h14V7.5" fill="none" stroke="#1E293B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
    "net_label": '<path d="M4 7h11l5 5-5 5H4V7z" fill="none" stroke="#7C3AED" stroke-width="2" stroke-linejoin="round"/><circle cx="8" cy="12" r="1.5" fill="#7C3AED"/>',
    "gnd": '<line x1="12" y1="4" x2="12" y2="12" stroke="#1E293B" stroke-width="2"/><line x1="5" y1="12" x2="19" y2="12" stroke="#0284C7" stroke-width="2"/><line x1="8" y1="16" x2="16" y2="16" stroke="#0284C7" stroke-width="2"/><line x1="10.5" y1="20" x2="13.5" y2="20" stroke="#0284C7" stroke-width="2"/>',
    "vcc": '<line x1="12" y1="20" x2="12" y2="9" stroke="#1E293B" stroke-width="2"/><polygon points="12,4 6,11 18,11" fill="none" stroke="#DC2626" stroke-width="2" stroke-linejoin="round"/>',
    "rotate_cw": '<path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"/><polyline points="21 3 21 8 16 8" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "rotate_ccw": '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round"/><polyline points="3 3 3 8 8 8" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "flip_h": '<polygon points="4,6 10,12 4,18" fill="none" stroke="#1E293B" stroke-width="1.8"/><polygon points="20,6 14,12 20,18" fill="#0284C7" stroke="#0284C7" stroke-width="1.8"/><line x1="12" y1="3" x2="12" y2="21" stroke="#64748B" stroke-width="1.8" stroke-dasharray="2,2"/>',
    "edit": '<path d="M12 20h9" stroke="#1E293B" stroke-width="2" stroke-linecap="round"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z" fill="none" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/>',
    "duplicate": '<rect x="9" y="9" width="11" height="11" rx="2" fill="none" stroke="#1E293B" stroke-width="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" fill="none" stroke="#0284C7" stroke-width="2"/>',
    "delete": '<polyline points="3 6 5 6 21 6" stroke="#DC2626" stroke-width="2" stroke-linecap="round"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" fill="none" stroke="#DC2626" stroke-width="2" stroke-linejoin="round"/>',
    "align_x": '<line x1="4" y1="12" x2="20" y2="12" stroke="#0284C7" stroke-width="2"/><rect x="6" y="6" width="4" height="12" rx="1" fill="#1E293B"/><rect x="14" y="8" width="4" height="8" rx="1" fill="#1E293B"/>',
    "align_y": '<line x1="12" y1="4" x2="12" y2="20" stroke="#0284C7" stroke-width="2"/><rect x="6" y="6" width="12" height="4" rx="1" fill="#1E293B"/><rect x="8" y="14" width="8" height="4" rx="1" fill="#1E293B"/>',
    "annotate": '<text x="3" y="16" font-family="Segoe UI" font-size="11" font-weight="bold" fill="#1E293B">R?</text><path d="M14 12h6m-2-2l2 2-2 2" fill="none" stroke="#0284C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "bom": '<rect x="4" y="3" width="16" height="18" rx="2" fill="none" stroke="#1E293B" stroke-width="2"/><line x1="8" y1="8" x2="16" y2="8" stroke="#16A34A" stroke-width="2"/><line x1="8" y1="12" x2="16" y2="12" stroke="#1E293B" stroke-width="2"/><line x1="8" y1="16" x2="13" y2="16" stroke="#1E293B" stroke-width="2"/>',
    "netlist": '<polyline points="8 8 4 12 8 16" fill="none" stroke="#D97706" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><polyline points="16 8 20 12 16 16" fill="none" stroke="#D97706" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><line x1="13" y1="6" x2="11" y2="18" stroke="#1E293B" stroke-width="2" stroke-linecap="round"/>',
    "grid": '<rect x="3" y="3" width="18" height="18" fill="none" stroke="#1E293B" stroke-width="1.8"/><line x1="9" y1="3" x2="9" y2="21" stroke="#64748B" stroke-width="1.3"/><line x1="15" y1="3" x2="15" y2="21" stroke="#64748B" stroke-width="1.3"/><line x1="3" y1="9" x2="21" y2="9" stroke="#64748B" stroke-width="1.3"/><line x1="3" y1="15" x2="21" y2="15" stroke="#64748B" stroke-width="1.3"/>',
    "snap": '<path d="M6 4v6a6 6 0 0 0 12 0V4" fill="none" stroke="#1E293B" stroke-width="2"/><line x1="6" y1="4" x2="9" y2="4" stroke="#DC2626" stroke-width="3"/><line x1="15" y1="4" x2="18" y2="4" stroke="#0284C7" stroke-width="3"/>',
    "center": '<circle cx="12" cy="12" r="3" fill="#0284C7"/><circle cx="12" cy="12" r="8" fill="none" stroke="#1E293B" stroke-width="1.8"/><line x1="12" y1="2" x2="12" y2="5" stroke="#1E293B" stroke-width="1.8"/><line x1="12" y1="19" x2="12" y2="22" stroke="#1E293B" stroke-width="1.8"/><line x1="2" y1="12" x2="5" y2="12" stroke="#1E293B" stroke-width="1.8"/><line x1="19" y1="12" x2="22" y2="12" stroke="#1E293B" stroke-width="1.8"/>',
    "search": '<circle cx="11" cy="11" r="6.5" fill="none" stroke="#1E293B" stroke-width="2"/><line x1="16" y1="16" x2="21" y2="21" stroke="#1E293B" stroke-width="2" stroke-linecap="round"/>',
    "export": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/><polyline points="7 10 12 15 17 10" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><line x1="12" y1="15" x2="12" y2="3" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>',
}


# =============================================================================
# CATÁLOGO DE SÍMBOLOS IEEE / IEC Y CATEGORÍAS DE LA LIBRERÍA
# =============================================================================

SCHEMATIC_SYMBOLS = {
    # 1. Pasivos
    'Resistencia (R)': {'ref': 'R', 'val': '10k', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Condensador (C)': {'ref': 'C', 'val': '100nF', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Condensador Pol (C_POL)': {'ref': 'C', 'val': '10uF', 'pins': [(-30, 0, '+'), (30, 0, '-')]},
    'Inductancia (L)': {'ref': 'L', 'val': '10uH', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Potenciómetro (RV)': {'ref': 'RV', 'val': '10k', 'pins': [(-30, 0, '1'), (30, 0, '3'), (0, -25, '2')]},

    # 2. Cristales y Osciladores
    'Cristal Oscilador 2P (Y)': {'ref': 'Y', 'val': '16MHz', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Cristal Oscilador 3P (Y_3P)': {'ref': 'Y', 'val': '16MHz', 'pins': [(-30, 0, '1'), (30, 0, '2'), (0, 25, 'GND')]},
    'Oscilador Módulo 4P (XO)': {'ref': 'Y', 'val': '24MHz', 'pins': [(-45, -15, 'EN'), (-45, 15, 'GND'), (45, 15, 'OUT'), (45, -15, 'VCC')]},

    # 3. Protección
    'Varistor (MOV)': {'ref': 'RV', 'val': 'S10K275', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Descargador de Gas (GDT)': {'ref': 'GDT', 'val': '90V', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Fusible Rearmable (PPTC)': {'ref': 'F', 'val': '500mA', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Diodo TVS Unidireccional': {'ref': 'D', 'val': 'SMBJ5.0A', 'pins': [(-30, 0, 'A'), (30, 0, 'K')]},
    'Diodo TVS Bidireccional': {'ref': 'D', 'val': 'SMBJ5.0CA', 'pins': [(-30, 0, '1'), (30, 0, '2')]},

    # 4. Diodos y Optoelectrónica
    'Diodo (D)': {'ref': 'D', 'val': '1N4148', 'pins': [(-30, 0, 'A'), (30, 0, 'K')]},
    'Diodo Zener (DZ)': {'ref': 'D', 'val': 'BZX55', 'pins': [(-30, 0, 'A'), (30, 0, 'K')]},
    'Diodo Schottky (DS)': {'ref': 'D', 'val': '1N5819', 'pins': [(-30, 0, 'A'), (30, 0, 'K')]},
    'LED': {'ref': 'D', 'val': 'Verde', 'pins': [(-30, 0, 'A'), (30, 0, 'K')]},

    # 5. Transistores y Válvulas
    'Transistor NPN (Q)': {'ref': 'Q', 'val': '2N2222', 'pins': [(-30, 0, 'B'), (20, -25, 'C'), (20, 25, 'E')]},
    'Transistor PNP (Q)': {'ref': 'Q', 'val': '2N3906', 'pins': [(-30, 0, 'B'), (20, -25, 'C'), (20, 25, 'E')]},
    'MOSFET Canal-N (Q_NMOS)': {'ref': 'Q', 'val': 'IRFZ44N', 'pins': [(-30, 10, 'G'), (20, -25, 'D'), (20, 25, 'S')]},
    'Válvula Triodo (V)': {'ref': 'V', 'val': '12AX7', 'pins': [(-35, 0, 'G'), (0, -35, 'P'), (0, 35, 'K')]},

    # 6. Amplificadores y Temporizadores
    'Amplificador Op (OpAmp)': {'ref': 'U', 'val': 'LM358', 'pins': [(-35, -12, '-'), (-35, 12, '+'), (35, 0, 'OUT')]},
    'IC OpAmp/Comp LM736': {'ref': 'U', 'val': 'LM736', 'pins': [(-35, -12, '-'), (-35, 12, '+'), (35, 0, 'OUT')]},
    'Timer NE555': {'ref': 'U', 'val': 'NE555', 'pins': [(-50, -30, 'GND'), (-50, -10, 'TRIG'), (-50, 10, 'OUT'), (-50, 30, 'RST'), (50, -30, 'VCC'), (50, -10, 'DIS'), (50, 10, 'THR'), (50, 30, 'CV')]},

    # 7. Reguladores y Conversores de Potencia
    'Regulador LM7805': {'ref': 'U', 'val': 'LM7805', 'pins': [(-45, -10, 'VI'), (0, 30, 'GND'), (45, -10, 'VO')]},
    'Regulador LM317': {'ref': 'U', 'val': 'LM317', 'pins': [(-45, -10, 'VI'), (0, 30, 'ADJ'), (45, -10, 'VO')]},
    'Regulador LM338K': {'ref': 'U', 'val': 'LM338K', 'pins': [(-45, -10, 'VI'), (0, 30, 'ADJ'), (45, -10, 'VO')]},
    'IC Inversor ICL7660': {'ref': 'U', 'val': 'ICL7660', 'pins': [(-50, -24, 'NC'), (-50, -8, 'CAP+'), (-50, 8, 'GND'), (-50, 24, 'CAP-'), (50, -24, 'VOUT'), (50, -8, 'LV'), (50, 8, 'OSC'), (50, 24, 'V+')]},

    # 8. Conversores ADC e Instrumentación
    'IC ADC ICL7106': {'ref': 'U', 'val': 'ICL7106', 'pins': [(-55, -32, 'V+'), (-55, -16, 'IN+'), (-55, 0, 'IN-'), (-55, 16, 'REF+'), (-55, 32, 'REF-'), (55, -32, 'V-'), (55, -16, 'OSC1'), (55, 0, 'OSC2'), (55, 16, 'OSC3'), (55, 32, 'TEST')]},
    'IC ADC ICL7107': {'ref': 'U', 'val': 'ICL7107', 'pins': [(-55, -32, 'V+'), (-55, -16, 'IN+'), (-55, 0, 'IN-'), (-55, 16, 'REF+'), (-55, 32, 'REF-'), (55, -32, 'V-'), (55, -16, 'GND'), (55, 0, 'OSC1'), (55, 16, 'OSC2'), (55, 32, 'TEST')]},
    'IC ADC ICL7135': {'ref': 'U', 'val': 'ICL7135', 'pins': [(-55, -24, 'V+'), (-55, -8, 'IN+'), (-55, 8, 'IN-'), (-55, 24, 'REF'), (55, -24, 'V-'), (55, -8, 'CLK'), (55, 8, 'BUSY'), (55, 24, 'D1-D4')]},

    # 9. Alimentación, Conmutación y Conectores
    'Tierra (GND)': {'ref': '#GND', 'val': 'GND', 'pins': [(0, -15, '1')]},
    'Alimentación VCC': {'ref': '#VCC', 'val': '+5V', 'pins': [(0, 15, '1')]},
    'Batería (BAT)': {'ref': 'BAT', 'val': '9V', 'pins': [(-30, 0, '+'), (30, 0, '-')]},
    'Interruptor (SW)': {'ref': 'SW', 'val': 'SPST', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Pulsador (SW_PUSH)': {'ref': 'SW', 'val': 'NO', 'pins': [(-30, 0, '1'), (30, 0, '2')]},
    'Terminal Block 2P': {'ref': 'J', 'val': 'CONN_2', 'pins': [(-35, -10, '1'), (-35, 10, '2')]},
}

SCHEMATIC_CATEGORIES = [
    ("Pasivos (R, C, L, RV)", [
        'Resistencia (R)',
        'Condensador (C)',
        'Condensador Pol (C_POL)',
        'Inductancia (L)',
        'Potenciómetro (RV)',
    ]),
    ("Cristales y Osciladores", [
        'Cristal Oscilador 2P (Y)',
        'Cristal Oscilador 3P (Y_3P)',
        'Oscilador Módulo 4P (XO)',
    ]),
    ("Protección (MOV, GDT, PPTC, TVS)", [
        'Varistor (MOV)',
        'Descargador de Gas (GDT)',
        'Fusible Rearmable (PPTC)',
        'Diodo TVS Unidireccional',
        'Diodo TVS Bidireccional',
    ]),
    ("Diodos y Optoelectrónica", [
        'Diodo (D)',
        'Diodo Zener (DZ)',
        'Diodo Schottky (DS)',
        'LED',
    ]),
    ("Transistores y Válvulas", [
        'Transistor NPN (Q)',
        'Transistor PNP (Q)',
        'MOSFET Canal-N (Q_NMOS)',
        'Válvula Triodo (V)',
    ]),
    ("Amplificadores y Temporizadores", [
        'Amplificador Op (OpAmp)',
        'IC OpAmp/Comp LM736',
        'Timer NE555',
    ]),
    ("Reguladores y Conversores", [
        'Regulador LM7805',
        'Regulador LM317',
        'Regulador LM338K',
        'IC Inversor ICL7660',
    ]),
    ("Conversores ADC / Instrumentación", [
        'IC ADC ICL7106',
        'IC ADC ICL7107',
        'IC ADC ICL7135',
    ]),
    ("Alimentación, Llaves y Conectores", [
        'Tierra (GND)',
        'Alimentación VCC',
        'Batería (BAT)',
        'Interruptor (SW)',
        'Pulsador (SW_PUSH)',
        'Terminal Block 2P',
    ]),
]

SCHEMATIC_THEMES = {
    "KiCad Oscuro": {
        "bg": "#181825",
        "grid_minor": "#252638",
        "grid_major": "#313244",
        "symbol_line": "#89DCEB",
        "ic_fill": "#1E2235",
        "ic_border": "#89DCEB",
        "pin_lead": "#94E2D5",
        "pin_pad": "#F38BA8",
        "pin_text": "#CDD6F4",
        "ref_text": "#F9E2AF",
        "val_text": "#A6E3A1",
        "wire": "#A6E3A1",
        "wire_sel": "#F9E2AF",
    },
    "Papel Ingeniería (KiCad Claro)": {
        "bg": "#FAF8F5",
        "grid_minor": "#E2E8F0",
        "grid_major": "#CBD5E1",
        "symbol_line": "#881337",
        "ic_fill": "#FEF9C3",
        "ic_border": "#881337",
        "pin_lead": "#881337",
        "pin_pad": "#DC2626",
        "pin_text": "#1E293B",
        "ref_text": "#0369A1",
        "val_text": "#15803D",
        "wire": "#15803D",
        "wire_sel": "#D97706",
    },
    "Blueprint Azul": {
        "bg": "#0F2942",
        "grid_minor": "#163A5C",
        "grid_major": "#1E4E79",
        "symbol_line": "#E0F2FE",
        "ic_fill": "#153656",
        "ic_border": "#7DD3FC",
        "pin_lead": "#BAE6FD",
        "pin_pad": "#FACC15",
        "pin_text": "#F0F9FF",
        "ref_text": "#FDE047",
        "val_text": "#86EFAC",
        "wire": "#38BDF8",
        "wire_sel": "#FDE047",
    },
}


# =============================================================================
# 1. ELEMENTO COMPONENTE ESQUEMÁTICO MEJORADO (SchematicComponentItem)
# =============================================================================

class SchematicComponentItem(QGraphicsItem):
    """
    Componente electrónico vectorial IEEE / IEC con diseño gráfico mejorado:
    - Cajas de circuitos integrados auto-ajustables que evitan colisiones entre nombres de pines y el valor central
    - Muesca (notch) de orientación en circuitos integrados y relleno sutil del encapsulado
    - Textos de Referencia (R1, U1, V1) y Valor (10k, ICL7107, 12AX7) siempre derechos (no quedan de cabeza al rotar)
    - Terminales de pin con círculo de conexión y resaltado al pasar el cursor
    """
    def __init__(self, sym_name: str, ref: str, val: str, pos_x=0, pos_y=0, rotation=0):
        super().__init__()
        self.sym_name = sym_name
        self.ref = ref
        self.val = val
        self.angle = int(rotation) % 360
        self.mirrored_h = False
        self._hovered = False
        self.setPos(pos_x, pos_y)
        self.setRotation(self.angle)

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)

        default_pins = SCHEMATIC_SYMBOLS.get(sym_name, {}).get('pins', [(-30, 0, '1'), (30, 0, '2')])
        self.pins_def = [tuple(p) for p in default_pins]
        self._recalc_rect()

    def _is_ic_box_symbol(self) -> bool:
        s = self.sym_name
        if any(k in s for k in ('Resistencia', 'Condensador', 'Inductancia', 'Potenciómetro',
                                'Varistor', 'MOV', 'Descargador', 'GDT', 'PPTC', 'Rearmable',
                                'TVS', 'Diodo', 'LED', 'Transistor', 'MOSFET', 'Amplificador Op',
                                'LM736', 'Tierra', 'Alimentación', 'Válvula', 'Tubo',
                                'Batería', 'Interruptor', 'Pulsador')):
            return False
        if 'Cristal' in s and '4P' not in s and 'Módulo' not in s:
            return False
        return True

    def _compute_ic_geometry(self):
        """Calcula las dimensiones óptimas del cuerpo del CI para evitar solapamientos."""
        min_px = min([px for px, py, _ in self.pins_def] + [-30])
        max_px = max([px for px, py, _ in self.pins_def] + [30])
        min_py = min([py for px, py, _ in self.pins_def] + [-20])
        max_py = max([py for px, py, _ in self.pins_def] + [20])

        lead_len = 12
        span_w = max_px - min_px
        span_h = max_py - min_py

        box_w = max(56, span_w - (lead_len * 2))
        box_h = max(46, span_h + 24)
        return box_w, box_h

    def _recalc_rect(self):
        self.prepareGeometryChange()
        min_x, max_x = -48, 48
        min_y, max_y = -38, 38
        for px, py, _ in self.pins_def:
            min_x = min(min_x, px - 18)
            max_x = max(max_x, px + 18)
            min_y = min(min_y, py - 20)
            max_y = max(max_y, py + 20)
        self._rect = QRectF(min_x, min_y - 18, (max_x - min_x), (max_y - min_y) + 36)

    def boundingRect(self):
        return self._rect

    def hoverEnterEvent(self, event):
        self._hovered = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._hovered = False
        self.update()
        super().hoverLeaveEvent(event)

    def get_pin_scene_pos(self, pin_name_or_idx):
        if isinstance(pin_name_or_idx, int) and 0 <= pin_name_or_idx < len(self.pins_def):
            px, py = self.pins_def[pin_name_or_idx][0], self.pins_def[pin_name_or_idx][1]
            return self.mapToScene(QPointF(px, py))
        try:
            idx = int(pin_name_or_idx)
            if 0 <= idx < len(self.pins_def):
                px, py = self.pins_def[idx][0], self.pins_def[idx][1]
                return self.mapToScene(QPointF(px, py))
        except (ValueError, TypeError):
            pass
        key_str = str(pin_name_or_idx)
        for px, py, pname in self.pins_def:
            if str(pname) == key_str:
                return self.mapToScene(QPointF(px, py))
        return self.scenePos()

    def rotate_90(self, ccw: bool = False):
        delta = -90 if ccw else 90
        self.angle = (self.angle + delta) % 360
        self.setRotation(self.angle)
        self.notify_connected_wires()
        self.update()

    def flip_horizontal(self):
        self.pins_def = [(-px, py, pname) for px, py, pname in self.pins_def]
        self.mirrored_h = not self.mirrored_h
        self._recalc_rect()
        self.notify_connected_wires()
        self.update()

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            scene = self.scene()
            if scene and getattr(scene, "snap_to_grid", True):
                return scene.snap(value)
        elif change in (
            QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemRotationHasChanged,
            QGraphicsItem.GraphicsItemChange.ItemTransformHasChanged,
        ):
            self.notify_connected_wires()
        return super().itemChange(change, value)

    def notify_connected_wires(self):
        scene = self.scene()
        if not scene:
            return
        for item in scene.items():
            if isinstance(item, SchematicWireItem):
                item.update_from_component_move(self)

    def _draw_upright_text(self, painter: QPainter, center_pt: QPointF, text: str, color: QColor, font: QFont, bg_pill: bool = False):
        """Dibuja una etiqueta de texto garantizando que nunca quede invertida al rotar el componente."""
        if not text:
            return
        painter.save()
        painter.translate(center_pt)
        if self.angle in (90, 180, 270):
            # Contrarrestar rotación para que el texto sea siempre legible horizontalmente
            painter.rotate(-self.angle)
        painter.setFont(font)
        fm = painter.fontMetrics()
        tw = fm.horizontalAdvance(text) + 8
        th = fm.height() + 2
        t_rect = QRectF(-tw / 2, -th / 2, tw, th)
        if bg_pill:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(24, 24, 37, 185)))
            painter.drawRoundedRect(t_rect, 3, 3)
        painter.setPen(QPen(color))
        painter.drawText(t_rect, Qt.AlignmentFlag.AlignCenter, text)
        painter.restore()

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        scene = self.scene()
        theme = getattr(scene, "theme_colors", SCHEMATIC_THEMES["KiCad Oscuro"])

        # Recuadro de selección o hover
        if self.isSelected():
            pen_sel = QPen(QColor("#38BDF8"), 1.8, Qt.PenStyle.DashLine)
            painter.setPen(pen_sel)
            painter.setBrush(QBrush(QColor(56, 189, 248, 28)))
            painter.drawRoundedRect(self._rect.adjusted(2, 2, -2, -2), 6, 6)
        elif self._hovered:
            pen_hov = QPen(QColor(148, 163, 184, 120), 1.2, Qt.PenStyle.DotLine)
            painter.setPen(pen_hov)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(self._rect.adjusted(4, 4, -4, -4), 5, 5)

        sym_col = QColor(theme["symbol_line"])
        lead_col = QColor(theme["pin_lead"])
        ic_fill_col = QColor(theme["ic_fill"])
        ic_border_col = QColor(theme["ic_border"])

        pen_sym = QPen(sym_col, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        pen_lead = QPen(lead_col, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_sym)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        s = self.sym_name

        # ─────────────────────────────────────────────────────────────────────
        # 1. DIBUJO VECTORIAL DEL SÍMBOLO SEGÚN CATEGORÍA
        # ─────────────────────────────────────────────────────────────────────
        if 'Resistencia (R)' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -16, 0)
            painter.drawLine(16, 0, 30, 0)
            painter.setPen(pen_sym)
            path = QPainterPath()
            path.moveTo(-16, 0)
            for px, py in [(-12, -8), (-6, 8), (0, -8), (6, 8), (12, -8), (16, 0)]:
                path.lineTo(px, py)
            painter.drawPath(path)

        elif 'Condensador' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -5, 0)
            painter.drawLine(5, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.drawLine(-5, -14, -5, 14)
            if 'Pol' in s:
                painter.drawArc(2, -14, 10, 28, 90 * 16, 180 * 16)
                painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                painter.drawText(-18, -6, "+")
            else:
                painter.drawLine(5, -14, 5, 14)

        elif 'Inductancia' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -20, 0)
            painter.drawLine(20, 0, 30, 0)
            painter.setPen(pen_sym)
            path = QPainterPath()
            path.moveTo(-20, 0)
            for i in range(4):
                path.arcTo(-20 + i * 10, -8, 10, 16, 180, -180)
            painter.drawPath(path)

        elif 'Potenciómetro' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -15, 0)
            painter.drawLine(15, 0, 30, 0)
            painter.drawLine(0, -25, 0, -8)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawRect(-15, -7, 30, 14)
            painter.drawLine(0, -7, -4, -13)
            painter.drawLine(0, -7, 4, -13)

        elif 'Cristal' in s and '4P' not in s and 'Módulo' not in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -10, 0)
            painter.drawLine(10, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.drawLine(-10, -13, -10, 13)
            painter.drawLine(10, -13, 10, 13)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawRect(-6, -15, 12, 30)
            if '3P' in s:
                painter.setPen(pen_lead)
                painter.drawLine(0, 15, 0, 25)

        elif 'Varistor' in s or 'MOV' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -15, 0)
            painter.drawLine(15, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawRect(-15, -7, 30, 14)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            path = QPainterPath()
            path.moveTo(-12, 12)
            path.lineTo(12, -12)
            path.lineTo(18, -12)
            painter.drawPath(path)

        elif 'Descargador' in s or 'GDT' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -10, 0)
            painter.drawLine(10, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawEllipse(-15, -15, 30, 30)
            painter.drawLine(-9, -6, -9, 6)
            painter.drawLine(9, -6, 9, 6)

        elif 'PPTC' in s or 'Rearmable' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -15, 0)
            painter.drawLine(15, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawRect(-15, -7, 30, 14)
            path = QPainterPath()
            path.moveTo(-10, 11)
            path.lineTo(-10, -11)
            path.lineTo(10, 11)
            painter.drawPath(path)

        elif 'TVS' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -12, 0)
            painter.drawLine(12, 0, 30, 0)
            painter.setPen(pen_sym)
            if 'Bidireccional' in s or 'Bi' in s:
                p1 = QPainterPath()
                p1.moveTo(-12, -10)
                p1.lineTo(0, 0)
                p1.lineTo(-12, 10)
                p1.closeSubpath()
                painter.drawPath(p1)
                p2 = QPainterPath()
                p2.moveTo(12, -10)
                p2.lineTo(0, 0)
                p2.lineTo(12, 10)
                p2.closeSubpath()
                painter.drawPath(p2)
                painter.drawLine(0, -11, 0, 11)
                painter.drawLine(0, -11, -4, -14)
                painter.drawLine(0, 11, 4, 14)
            else:
                path = QPainterPath()
                path.moveTo(-10, -11)
                path.lineTo(10, 0)
                path.lineTo(-10, 11)
                path.closeSubpath()
                painter.drawPath(path)
                painter.drawLine(10, -11, 10, 11)
                painter.drawLine(10, -11, 6, -14)
                painter.drawLine(10, 11, 14, 14)

        elif 'Diodo' in s or 'LED' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -10, 0)
            painter.drawLine(10, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            path = QPainterPath()
            path.moveTo(-10, -11)
            path.lineTo(10, 0)
            path.lineTo(-10, 11)
            path.closeSubpath()
            painter.drawPath(path)
            painter.drawLine(10, -11, 10, 11)
            if 'Zener' in s:
                painter.drawLine(10, -11, 6, -14)
                painter.drawLine(10, 11, 14, 14)
            elif 'Schottky' in s:
                painter.drawLine(10, -11, 14, -11)
                painter.drawLine(14, -11, 14, -7)
                painter.drawLine(10, 11, 6, 11)
                painter.drawLine(6, 11, 6, 7)
            elif 'LED' in s:
                painter.drawLine(-2, -13, 5, -21)
                painter.drawLine(5, -13, 12, -21)

        elif 'Transistor' in s:
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawEllipse(-18, -22, 44, 44)
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -8, 0)
            painter.setPen(pen_sym)
            painter.drawLine(-8, -14, -8, 14)
            painter.drawLine(-8, -6, 20, -25)
            painter.drawLine(-8, 6, 20, 25)
            if 'NPN' in s:
                painter.drawLine(20, 25, 10, 21)
                painter.drawLine(20, 25, 15, 15)
            else:
                painter.drawLine(-8, 6, 1, 14)
                painter.drawLine(-8, 6, 2, 5)

        elif 'MOSFET' in s:
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawEllipse(-18, -22, 44, 44)
            painter.setPen(pen_lead)
            painter.drawLine(-30, 10, -10, 10)
            painter.setPen(pen_sym)
            painter.drawLine(-10, -12, -10, 12)
            painter.drawLine(-5, -14, -5, -6)
            painter.drawLine(-5, -4, -5, 4)
            painter.drawLine(-5, 6, -5, 14)
            painter.drawLine(-5, -10, 20, -10)
            painter.drawLine(20, -10, 20, -25)
            painter.drawLine(-5, 10, 20, 10)
            painter.drawLine(20, 10, 20, 25)

        elif 'Amplificador Op' in s or 'LM736' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-35, -12, -22, -12)
            painter.drawLine(-35, 12, -22, 12)
            painter.drawLine(24, 0, 35, 0)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            path = QPainterPath()
            path.moveTo(-22, -25)
            path.lineTo(24, 0)
            path.lineTo(-22, 25)
            path.closeSubpath()
            painter.drawPath(path)
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            painter.drawText(-19, -8, "−")
            painter.drawText(-19, 16, "+")

        elif 'Tierra' in s:
            painter.setPen(pen_lead)
            painter.drawLine(0, -15, 0, 0)
            painter.setPen(pen_sym)
            painter.drawLine(-14, 0, 14, 0)
            painter.drawLine(-9, 5, 9, 5)
            painter.drawLine(-4, 10, 4, 10)

        elif 'Alimentación' in s:
            painter.setPen(pen_lead)
            painter.drawLine(0, 15, 0, 2)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(sym_col))
            poly = QPolygonF([QPointF(0, -6), QPointF(-7, 4), QPointF(7, 4)])
            painter.drawPolygon(poly)

        elif 'Batería' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -8, 0)
            painter.drawLine(8, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.drawLine(-8, -14, -8, 14)
            painter.drawLine(-2, -8, -2, 8)
            painter.drawLine(3, -14, 3, 14)
            painter.drawLine(8, -8, 8, 8)

        elif 'Interruptor' in s or 'Pulsador' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-30, 0, -12, 0)
            painter.drawLine(12, 0, 30, 0)
            painter.setPen(pen_sym)
            painter.drawEllipse(-14, -2, 4, 4)
            painter.drawEllipse(10, -2, 4, 4)
            if 'Pulsador' in s:
                painter.drawLine(-14, -10, 14, -10)
                painter.drawLine(0, -10, 0, -17)
            else:
                painter.drawLine(-10, -2, 10, -12)

        elif 'Válvula' in s or 'Tubo' in s:
            painter.setPen(pen_lead)
            painter.drawLine(-35, 0, -14, 0)
            painter.drawLine(0, -35, 0, -12)
            painter.drawLine(0, 12, 0, 35)
            painter.setPen(pen_sym)
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawEllipse(-22, -26, 44, 52)
            painter.drawLine(-12, -12, 12, -12)  # Placa (P)
            for gx in (-12, -4, 4):
                painter.drawLine(gx, 0, gx + 4, 0)  # Rejilla (G)
            path = QPainterPath()  # Cátodo (K)
            path.moveTo(-10, 14)
            path.lineTo(-6, 10)
            path.lineTo(6, 10)
            path.lineTo(10, 14)
            painter.drawPath(path)

        else:
            # ─────────────────────────────────────────────────────────────────
            # ENCAPSULADO DE CIRCUITO INTEGRADO / MÓDULO (NE555, ICL7107, LM338K, etc.)
            # ─────────────────────────────────────────────────────────────────
            box_w, box_h = self._compute_ic_geometry()
            box_rect = QRectF(-box_w / 2, -box_h / 2, box_w, box_h)

            # Patillas (leads) desde el pin exterior hasta el borde del encapsulado
            painter.setPen(pen_lead)
            for px, py, _ in self.pins_def:
                if px < -box_w / 2:
                    painter.drawLine(int(px), int(py), int(-box_w / 2), int(py))
                elif px > box_w / 2:
                    painter.drawLine(int(px), int(py), int(box_w / 2), int(py))
                elif py < -box_h / 2:
                    painter.drawLine(int(px), int(py), int(px), int(-box_h / 2))
                elif py > box_h / 2:
                    painter.drawLine(int(px), int(py), int(px), int(box_h / 2))

            # Cuerpo del encapsulado con relleno sutil y muesca superior (notch)
            painter.setPen(QPen(ic_border_col, 2.0))
            painter.setBrush(QBrush(ic_fill_col))
            painter.drawRoundedRect(box_rect, 4, 4)

            # Muesca semicircular de orientación de CI en el borde superior
            notch_r = 6
            painter.drawArc(int(-notch_r), int(-box_h / 2 - notch_r), notch_r * 2, notch_r * 2, 180 * 16, 180 * 16)

        # ─────────────────────────────────────────────────────────────────────
        # 2. DIBUJO DE PINES (NODOS CIRCULARES) Y SUS ETIQUETAS INTERNAS
        # ─────────────────────────────────────────────────────────────────────
        font_pin = QFont("Segoe UI", 6, QFont.Weight.Bold)
        painter.setFont(font_pin)
        is_ic = self._is_ic_box_symbol()
        box_w, box_h = self._compute_ic_geometry() if is_ic else (40, 40)

        for px, py, pname in self.pins_def:
            # Nodo circular del pin en el extremo exacto de conexión
            painter.setPen(QPen(QColor(theme["pin_pad"]), 1.4))
            painter.setBrush(QBrush(QColor(theme["bg"])))
            painter.drawEllipse(QPointF(px, py), 3.0, 3.0)

            # Mostrar nombre de pin dentro del borde del encapsulado en ICs (evita solaparse con el centro)
            if pname and is_ic:
                painter.setPen(QPen(QColor(theme["pin_text"])))
                if px < -box_w / 2 + 2:
                    # Pin izquierdo: etiqueta pegada al borde izquierdo interno de la caja
                    lbl_rect = QRectF(-box_w / 2 + 4, py - 7, 28, 14)
                    painter.drawText(lbl_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, str(pname))
                elif px > box_w / 2 - 2:
                    # Pin derecho: etiqueta pegada al borde derecho interno de la caja
                    lbl_rect = QRectF(box_w / 2 - 32, py - 7, 28, 14)
                    painter.drawText(lbl_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(pname))
                elif py > box_h / 2 - 2:
                    lbl_rect = QRectF(px - 16, box_h / 2 - 15, 32, 13)
                    painter.drawText(lbl_rect, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, str(pname))
                elif py < -box_h / 2 + 2:
                    lbl_rect = QRectF(px - 16, -box_h / 2 + 2, 32, 13)
                    painter.drawText(lbl_rect, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, str(pname))

        # ─────────────────────────────────────────────────────────────────────
        # 3. ETIQUETAS DE REFERENCIA (R1, U1) Y VALOR (10k, ICL7107) SIEMPRE DERECHAS
        # ─────────────────────────────────────────────────────────────────────
        font_ref = QFont("Segoe UI", 8, QFont.Weight.Bold)
        font_val = QFont("Segoe UI", 8, QFont.Weight.Bold)
        ref_col = QColor(theme["ref_text"])
        val_col = QColor(theme["val_text"])

        if 'Tierra' in s:
            self._draw_upright_text(painter, QPointF(0, 20), self.val, val_col, font_val)
        elif 'Alimentación' in s:
            self._draw_upright_text(painter, QPointF(0, -15), self.val, ref_col, font_ref)
        elif 'Amplificador Op' in s or 'LM736' in s:
            self._draw_upright_text(painter, QPointF(-4, -33), self.ref, ref_col, font_ref)
            self._draw_upright_text(painter, QPointF(-4, 33), self.val, val_col, font_val)
        elif 'Válvula' in s or 'Tubo' in s:
            self._draw_upright_text(painter, QPointF(34, -14), self.ref, ref_col, font_ref)
            self._draw_upright_text(painter, QPointF(36, 14), self.val, val_col, font_val)
        elif is_ic:
            # Referencia arriba de la caja; Valor debajo o en banda central despejada
            self._draw_upright_text(painter, QPointF(0, -box_h / 2 - 12), self.ref, ref_col, font_ref)
            has_bottom_pin = any(py > box_h / 2 - 2 for _, py, _ in self.pins_def)
            if has_bottom_pin:
                # Si tiene pin inferior (ej. LM7805, LM317, LM338K), colocar el nombre en la mitad superior del CI
                self._draw_upright_text(painter, QPointF(0, -box_h / 4 + 2), self.val, val_col, font_val, bg_pill=True)
            else:
                # Colocar en el centro con pastilla o debajo si la caja es muy estrecha
                if box_w >= 72:
                    self._draw_upright_text(painter, QPointF(0, 0), self.val, val_col, font_val, bg_pill=True)
                else:
                    self._draw_upright_text(painter, QPointF(0, box_h / 2 + 12), self.val, val_col, font_val)
        else:
            self._draw_upright_text(painter, QPointF(0, -24), self.ref, ref_col, font_ref)
            self._draw_upright_text(painter, QPointF(0, 24), self.val, val_col, font_val)


# =============================================================================
# 2. CABLES ORTOGONALES, HANDLES Y ETIQUETAS DE RED
# =============================================================================

class WireHandleItem(QGraphicsItem):
    """Handle interactivo para editar los vértices de un cable."""
    def __init__(self, wire_item, pt_index: int):
        super().__init__()
        self.wire_item = wire_item
        self.pt_index = pt_index
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setZValue(20)
        self._rect = QRectF(-5, -5, 10, 10)
        self._updating = False

    def boundingRect(self):
        return self._rect

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#11111B"), 1))
        if self.pt_index == 0 or self.pt_index == len(self.wire_item.pts) - 1:
            painter.setBrush(QBrush(QColor("#F9E2AF")))
        else:
            painter.setBrush(QBrush(QColor("#38BDF8")))
        painter.drawRect(self._rect)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange and not self._updating:
            new_pos = value
            scene = self.scene()
            if scene and hasattr(scene, 'find_snap_point'):
                if self.pt_index == 0 or self.pt_index == len(self.wire_item.pts) - 1:
                    snap_pos, comp, pin_idx = scene.find_snap_point(new_pos, snap_distance=15)
                    new_pos = snap_pos
                    if self.pt_index == 0:
                        self.wire_item.start_comp = comp
                        self.wire_item.start_pin_idx = pin_idx
                    else:
                        self.wire_item.end_comp = comp
                        self.wire_item.end_pin_idx = pin_idx
                else:
                    new_pos = scene.snap(new_pos)

            self.wire_item.update_pt_from_handle(self.pt_index, new_pos)
            return new_pos
        return super().itemChange(change, value)


class SchematicWireItem(QGraphicsPathItem):
    """Conexión ortogonal de cable entre pines o puntos esquemáticos."""
    def __init__(self, pts: list = None, net_name="", start_comp=None, start_pin_idx=None, end_comp=None, end_pin_idx=None):
        super().__init__()
        self.net_name = net_name
        self.pts = pts or []
        self.start_comp = start_comp
        self.start_pin_idx = start_pin_idx
        self.end_comp = end_comp
        self.end_pin_idx = end_pin_idx
        self.handles = []

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setZValue(5)
        self.update_path()

    def update_path(self):
        path = QPainterPath()
        if len(self.pts) >= 2:
            path.moveTo(self.pts[0])
            for pt in self.pts[1:]:
                path.lineTo(pt)
        self.setPath(path)

    def update_from_component_move(self, comp):
        if comp is None:
            return
        changed = False
        if self.start_comp == comp and self.start_pin_idx is not None:
            new_p = comp.get_pin_scene_pos(self.start_pin_idx)
            if self.pts and self.pts[0] != new_p:
                self.pts[0] = new_p
                changed = True
        elif not self.start_comp and self.pts:
            for idx, (px, py, _) in enumerate(comp.pins_def):
                pin_pos = comp.mapToScene(QPointF(px, py))
                if QLineF(self.pts[0], pin_pos).length() < 10:
                    self.start_comp = comp
                    self.start_pin_idx = idx
                    self.pts[0] = pin_pos
                    changed = True
                    break

        if self.end_comp == comp and self.end_pin_idx is not None:
            new_p = comp.get_pin_scene_pos(self.end_pin_idx)
            if self.pts and self.pts[-1] != new_p:
                self.pts[-1] = new_p
                changed = True
        elif not self.end_comp and self.pts:
            for idx, (px, py, _) in enumerate(comp.pins_def):
                pin_pos = comp.mapToScene(QPointF(px, py))
                if QLineF(self.pts[-1], pin_pos).length() < 10:
                    self.end_comp = comp
                    self.end_pin_idx = idx
                    self.pts[-1] = pin_pos
                    changed = True
                    break

        if changed:
            if len(self.pts) == 3:
                self.pts[1] = QPointF(self.pts[2].x(), self.pts[0].y())
            elif len(self.pts) == 2:
                p0, p1 = self.pts[0], self.pts[1]
                if abs(p0.x() - p1.x()) > 2 and abs(p0.y() - p1.y()) > 2:
                    self.pts = [p0, QPointF(p1.x(), p0.y()), p1]
            self.update_path()
            self.update_handles_pos()

    def update_pt_from_handle(self, idx: int, pos: QPointF):
        if 0 <= idx < len(self.pts):
            self.pts[idx] = pos
            self.update_path()

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedHasChanged:
            if value:
                self.show_handles()
            else:
                self.hide_handles()
        return super().itemChange(change, value)

    def show_handles(self):
        self.hide_handles()
        scene = self.scene()
        if not scene:
            return
        for i, pt in enumerate(self.pts):
            h = WireHandleItem(self, i)
            h.setPos(pt)
            scene.addItem(h)
            self.handles.append(h)

    def hide_handles(self):
        for h in self.handles:
            if h.scene():
                h.scene().removeItem(h)
        self.handles.clear()

    def update_handles_pos(self):
        for i, h in enumerate(self.handles):
            if i < len(self.pts):
                h._updating = True
                h.setPos(self.pts[i])
                h._updating = False

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        scene = self.scene()
        theme = getattr(scene, "theme_colors", SCHEMATIC_THEMES["KiCad Oscuro"])
        if self.isSelected():
            pen = QPen(QColor(theme["wire_sel"]), 3.0, Qt.PenStyle.SolidLine)
        else:
            pen = QPen(QColor(theme["wire"]), 2.2, Qt.PenStyle.SolidLine)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.drawPath(self.path())

        # Dibujar puntos de unión en los extremos conectados
        if len(self.pts) >= 2:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(theme["wire"])))
            for pt in (self.pts[0], self.pts[-1]):
                painter.drawEllipse(pt, 2.8, 2.8)


class SchematicNetLabelItem(QGraphicsItem):
    """Etiqueta de red tipo bandera KiCad para conexiones lógicas (ej: VCC, GND, CLK)."""
    def __init__(self, net_name="NET_1", pos_x=0, pos_y=0):
        super().__init__()
        self.net_name = net_name
        self.setPos(pos_x, pos_y)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )

    def boundingRect(self):
        w = max(54, len(self.net_name) * 7 + 20)
        return QRectF(-6, -12, w + 10, 24)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            scene = self.scene()
            if scene and getattr(scene, "snap_to_grid", True):
                return scene.snap(value)
        return super().itemChange(change, value)

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = max(48, len(self.net_name) * 7 + 16)
        if self.isSelected():
            painter.setPen(QPen(QColor("#38BDF8"), 1.5, Qt.PenStyle.DashLine))
            painter.setBrush(QBrush(QColor(56, 189, 248, 35)))
            painter.drawRoundedRect(self.boundingRect(), 4, 4)

        poly = QPolygonF([
            QPointF(0, 0),
            QPointF(8, -9),
            QPointF(w, -9),
            QPointF(w, 9),
            QPointF(8, 9),
        ])
        painter.setPen(QPen(QColor("#CBA6F7"), 1.8))
        painter.setBrush(QBrush(QColor("#313244")))
        painter.drawPolygon(poly)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#F38BA8")))
        painter.drawEllipse(QPointF(0, 0), 3.2, 3.2)

        painter.setPen(QPen(QColor("#CDD6F4")))
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(QRectF(10, -9, w - 12, 18), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.net_name)


# =============================================================================
# 3. DIÁLOGOS DE BOM, NETLIST Y EDICIÓN DE COMPONENTE
# =============================================================================

class BOMDialog(QDialog):
    """Diálogo emergente de Lista de Materiales (BOM)."""
    def __init__(self, components: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Lista de Materiales (BOM) — Esquemático")
        self.setMinimumSize(560, 380)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel { color: #CDD6F4; font-size: 12px; }
            QTableWidget { background-color: #181825; color: #CDD6F4; gridline-color: #313244; border: 1px solid #45475A; border-radius: 4px; }
            QHeaderView::section { background-color: #313244; color: #A6E3A1; font-weight: bold; padding: 5px; border: none; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 6px 14px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        lbl = QLabel("<b>Resumen de Componentes del Circuito (Bill of Materials):</b>")
        lbl.setStyleSheet("color: #A6E3A1; font-size: 13px;")
        layout.addWidget(lbl)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Símbolo IEEE/IEC", "Referencias", "Valor / Modelo", "Cantidad"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        grouped = {}
        for c in components:
            key = (c.sym_name, c.val)
            grouped.setdefault(key, []).append(c.ref)

        self.table.setRowCount(len(grouped))
        for row, ((sym, val), refs) in enumerate(grouped.items()):
            refs_sorted = sorted(refs)
            self.table.setItem(row, 0, QTableWidgetItem(sym))
            self.table.setItem(row, 1, QTableWidgetItem(", ".join(refs_sorted)))
            self.table.setItem(row, 2, QTableWidgetItem(val))
            self.table.setItem(row, 3, QTableWidgetItem(str(len(refs_sorted))))

        layout.addWidget(self.table)

        btn_box = QHBoxLayout()
        btn_copy = QPushButton("Copiar Tabla BOM")
        btn_copy.setStyleSheet("background-color: #0284C7; color: #FFFFFF; border: none;")
        btn_copy.clicked.connect(self._copy_bom)
        btn_close = QPushButton("Cerrar")
        btn_close.clicked.connect(self.accept)
        btn_box.addWidget(btn_copy)
        btn_box.addStretch()
        btn_box.addWidget(btn_close)
        layout.addLayout(btn_box)

    def _copy_bom(self):
        txt = "Símbolo\tReferencia\tValor\tCantidad\n"
        for r in range(self.table.rowCount()):
            row_txt = "\t".join(self.table.item(r, c).text() for c in range(4))
            txt += row_txt + "\n"
        QApplication.clipboard().setText(txt)
        QMessageBox.information(self, "BOM Copiado", "Lista de materiales copiada al portapapeles.")


class NetlistDialog(QDialog):
    """Diálogo emergente para visualización y exportación de Netlist SPICE."""
    def __init__(self, netlist_text: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Netlist SPICE del Circuito Esquemático")
        self.setMinimumSize(520, 360)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel { color: #CDD6F4; font-size: 12px; }
            QTextEdit { background-color: #181825; color: #A6E3A1; font-family: 'Consolas', monospace; border: 1px solid #45475A; border-radius: 4px; padding: 8px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 6px 14px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        lbl = QLabel("<b>Netlist Generado (SPICE / SKiDL):</b>")
        lbl.setStyleSheet("color: #A6E3A1; font-size: 13px;")
        layout.addWidget(lbl)

        self.txt_edit = QTextEdit()
        self.txt_edit.setPlainText(netlist_text)
        self.txt_edit.setReadOnly(True)
        layout.addWidget(self.txt_edit)

        btn_box = QHBoxLayout()
        btn_copy = QPushButton("Copiar Netlist")
        btn_copy.setStyleSheet("background-color: #2E7D32; color: #FFFFFF; border: none;")
        btn_copy.clicked.connect(
            lambda: (
                QApplication.clipboard().setText(self.txt_edit.toPlainText()),
                QMessageBox.information(self, "Éxito", "Netlist copiado al portapapeles."),
            )
        )
        btn_close = QPushButton("Cerrar")
        btn_close.clicked.connect(self.accept)
        btn_box.addWidget(btn_copy)
        btn_box.addStretch()
        btn_box.addWidget(btn_close)
        layout.addLayout(btn_box)


class SchematicComponentEditDialog(QDialog):
    """Diálogo interactivo para editar parámetros, etiquetas y pines de un componente esquemático."""
    def __init__(self, comp_item: SchematicComponentItem, parent=None):
        super().__init__(parent)
        self.comp_item = comp_item
        self.setWindowTitle(f"Editar Componente Esquemático — {comp_item.ref}")
        self.setMinimumSize(600, 440)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; font-family: 'Segoe UI', sans-serif; }
            QLabel { color: #CDD6F4; font-size: 12px; }
            QLineEdit { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 5px; font-weight: bold; }
            QTableWidget { background-color: #181825; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; gridline-color: #313244; }
            QHeaderView::section { background-color: #313244; color: #A6E3A1; font-weight: bold; border: none; padding: 4px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border-radius: 4px; padding: 6px 12px; font-size: 11px; font-weight: bold; border: 1px solid #45475A; }
            QPushButton:hover { background-color: #0284C7; color: #FFFFFF; }
        """)
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(14)

        left_box = QVBoxLayout()
        left_box.setSpacing(10)

        lbl_sym = QLabel(f"<b>Símbolo:</b> <span style='color:#38BDF8;'>{self.comp_item.sym_name}</span>")
        left_box.addWidget(lbl_sym)

        form_layout = QHBoxLayout()
        form_layout.setSpacing(10)

        v_ref = QVBoxLayout()
        v_ref.addWidget(QLabel("Referencia (Designador):"))
        self.txt_ref = QLineEdit(self.comp_item.ref)
        self.txt_ref.textChanged.connect(self._update_preview)
        v_ref.addWidget(self.txt_ref)
        form_layout.addLayout(v_ref)

        v_val = QVBoxLayout()
        v_val.addWidget(QLabel("Valor / Modelo:"))
        self.txt_val = QLineEdit(self.comp_item.val)
        self.txt_val.textChanged.connect(self._update_preview)
        v_val.addWidget(self.txt_val)
        form_layout.addLayout(v_val)

        left_box.addLayout(form_layout)

        lbl_pins = QLabel("<b>Etiquetas / Nombres de Pines:</b>")
        left_box.addWidget(lbl_pins)

        self.table_pins = QTableWidget()
        self.table_pins.setColumnCount(2)
        self.table_pins.setHorizontalHeaderLabels(["Pin #", "Etiqueta / Nombre"])
        self.table_pins.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table_pins.setColumnWidth(0, 65)
        self.table_pins.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        self.table_pins.setRowCount(len(self.comp_item.pins_def))
        for row, (_, _, pname) in enumerate(self.comp_item.pins_def):
            item_num = QTableWidgetItem(f"#{row+1}")
            item_num.setFlags(item_num.flags() ^ Qt.ItemFlag.ItemIsEditable)
            item_num.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table_pins.setItem(row, 0, item_num)

            item_label = QTableWidgetItem(str(pname))
            self.table_pins.setItem(row, 1, item_label)

        self.table_pins.itemChanged.connect(lambda _: self._update_preview())
        left_box.addWidget(self.table_pins, 1)

        btn_box = QHBoxLayout()
        btn_save = QPushButton("Guardar Cambios")
        btn_save.setStyleSheet("background-color: #2E7D32; color: #FFFFFF; border: none;")
        btn_save.clicked.connect(self.accept_changes)
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_box.addWidget(btn_save)
        btn_box.addStretch()
        btn_box.addWidget(btn_cancel)
        left_box.addLayout(btn_box)

        main_layout.addLayout(left_box, 1)

        right_box = QVBoxLayout()
        lbl_prev = QLabel("<b>Vista Previa en Vivo:</b>")
        right_box.addWidget(lbl_prev)

        self.preview_scene = QGraphicsScene()
        self.preview_scene.setBackgroundBrush(QBrush(QColor("#181825")))
        self.preview_view = QGraphicsView(self.preview_scene)
        self.preview_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.preview_view.setFixedSize(230, 290)
        self.preview_view.setStyleSheet("QGraphicsView { border: 1px solid #45475A; border-radius: 6px; }")
        right_box.addWidget(self.preview_view)
        right_box.addStretch()

        main_layout.addLayout(right_box)
        self._update_preview()

    def _update_preview(self):
        self.preview_scene.clear()
        temp_pins = []
        for row in range(self.table_pins.rowCount()):
            px, py, _ = self.comp_item.pins_def[row]
            item_label = self.table_pins.item(row, 1)
            lbl_str = item_label.text().strip() if item_label else str(row + 1)
            temp_pins.append((px, py, lbl_str))

        prev_item = SchematicComponentItem(
            self.comp_item.sym_name,
            self.txt_ref.text().strip() or "U1",
            self.txt_val.text().strip() or "VAL",
            0, 0, self.comp_item.angle,
        )
        prev_item.pins_def = temp_pins
        prev_item._recalc_rect()
        self.preview_scene.addItem(prev_item)
        rect = prev_item.boundingRect().adjusted(-25, -25, 25, 25)
        self.preview_view.setSceneRect(rect)
        self.preview_view.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)

    def accept_changes(self):
        self.comp_item.ref = self.txt_ref.text().strip() or self.comp_item.ref
        self.comp_item.val = self.txt_val.text().strip() or self.comp_item.val

        new_pins = []
        for row in range(self.table_pins.rowCount()):
            px, py, _ = self.comp_item.pins_def[row]
            item_label = self.table_pins.item(row, 1)
            lbl_str = item_label.text().strip() if item_label else str(row + 1)
            new_pins.append((px, py, lbl_str))

        self.comp_item.pins_def = new_pins
        self.comp_item._recalc_rect()
        self.comp_item.update()
        self.accept()


# =============================================================================
# 4. ESCENA Y VISTA CAD 2D (SchematicScene, SchematicView)
# =============================================================================

class SnapIndicatorItem(QGraphicsItem):
    """Indicador magnético visual de fijación a pines o cuadrícula."""
    def __init__(self):
        super().__init__()
        self.setZValue(30)
        self.is_pin = False
        self.setVisible(False)
        self._rect = QRectF(-8, -8, 16, 16)

    def boundingRect(self):
        return self._rect

    def set_snap(self, pos: QPointF, is_pin: bool):
        self.setPos(pos)
        self.is_pin = is_pin
        self.setVisible(True)
        self.update()

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.is_pin:
            painter.setPen(QPen(QColor("#A6E3A1"), 2))
            painter.setBrush(QBrush(QColor(166, 227, 161, 70)))
            painter.drawEllipse(self._rect)
            painter.setBrush(QBrush(QColor("#A6E3A1")))
            painter.drawEllipse(-3, -3, 6, 6)
        else:
            painter.setPen(QPen(QColor("#38BDF8"), 1, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(-5, -5, 10, 10)


def _find_editor_widget(obj):
    while obj:
        if hasattr(obj, '_edit_component'):
            return obj
        obj = obj.parent() if hasattr(obj, 'parent') and callable(obj.parent) else None
    return None


class SchematicScene(QGraphicsScene):
    """Escena 2D con rejilla CAD configurable y enrutamiento ortogonal de cables."""
    cursor_moved = pyqtSignal(int, int)
    structure_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSceneRect(-2200, -2200, 4400, 4400)
        self.grid_size = 10
        self.show_grid = True
        self.snap_to_grid = True
        self.theme_name = "KiCad Oscuro"
        self.theme_colors = SCHEMATIC_THEMES[self.theme_name]

        self.wiring_mode = False
        self.wire_pts = []
        self.start_comp = None
        self.start_pin_idx = None
        self.temp_wire_item = None

        self.snap_indicator = SnapIndicatorItem()
        self.addItem(self.snap_indicator)

    def set_theme(self, theme_name: str):
        if theme_name in SCHEMATIC_THEMES:
            self.theme_name = theme_name
            self.theme_colors = SCHEMATIC_THEMES[theme_name]
            self.update()

    def drawBackground(self, painter: QPainter, rect: QRectF):
        painter.fillRect(rect, QColor(self.theme_colors["bg"]))
        if not self.show_grid:
            return

        step = self.grid_size * 2
        major_step = step * 5

        left = int(rect.left()) - (int(rect.left()) % step)
        top = int(rect.top()) - (int(rect.top()) % step)

        pen_minor = QPen(QColor(self.theme_colors["grid_minor"]), 1, Qt.PenStyle.DotLine)
        pen_major = QPen(QColor(self.theme_colors["grid_major"]), 1, Qt.PenStyle.SolidLine)

        for x in range(left, int(rect.right()), step):
            painter.setPen(pen_major if x % major_step == 0 else pen_minor)
            painter.drawLine(x, int(rect.top()), x, int(rect.bottom()))
        for y in range(top, int(rect.bottom()), step):
            painter.setPen(pen_major if y % major_step == 0 else pen_minor)
            painter.drawLine(int(rect.left()), y, int(rect.right()), y)

    def snap(self, pos: QPointF) -> QPointF:
        if not self.snap_to_grid:
            return pos
        x = round(pos.x() / self.grid_size) * self.grid_size
        y = round(pos.y() / self.grid_size) * self.grid_size
        return QPointF(x, y)

    def find_snap_point(self, pos: QPointF, snap_distance: float = 15.0):
        best_dist = snap_distance
        best_pos = None
        best_comp = None
        best_pin_idx = None

        for item in self.items():
            if isinstance(item, SchematicComponentItem):
                for idx, (px, py, _) in enumerate(item.pins_def):
                    pin_scene_pos = item.mapToScene(QPointF(px, py))
                    dist = QLineF(pos, pin_scene_pos).length()
                    if dist < best_dist:
                        best_dist = dist
                        best_pos = pin_scene_pos
                        best_comp = item
                        best_pin_idx = idx

        if best_pos is not None:
            return best_pos, best_comp, best_pin_idx

        return self.snap(pos), None, None

    def mouseMoveEvent(self, event):
        sp = event.scenePos()
        self.cursor_moved.emit(int(sp.x()), int(sp.y()))

        if self.wiring_mode:
            snap_pos, comp, _ = self.find_snap_point(sp)
            self.snap_indicator.set_snap(snap_pos, is_pin=(comp is not None))

            if self.wire_pts:
                p0 = self.wire_pts[0]
                p2 = snap_pos
                if abs(p0.x() - p2.x()) > 2 and abs(p0.y() - p2.y()) > 2:
                    mid = QPointF(p2.x(), p0.y())
                    pts = [p0, mid, p2]
                else:
                    pts = [p0, p2]

                path = QPainterPath()
                path.moveTo(pts[0])
                for pt in pts[1:]:
                    path.lineTo(pt)

                if not self.temp_wire_item:
                    self.temp_wire_item = QGraphicsPathItem()
                    pen = QPen(QColor("#A6E3A1"), 2, Qt.PenStyle.DashLine)
                    self.temp_wire_item.setPen(pen)
                    self.addItem(self.temp_wire_item)

                self.temp_wire_item.setPath(path)
        else:
            self.snap_indicator.setVisible(False)

        super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        if self.wiring_mode:
            if event.button() == Qt.MouseButton.LeftButton:
                snap_pos, comp, pin_idx = self.find_snap_point(event.scenePos())
                if not self.wire_pts:
                    self.wire_pts = [snap_pos]
                    self.start_comp = comp
                    self.start_pin_idx = pin_idx
                else:
                    p0 = self.wire_pts[0]
                    p2 = snap_pos
                    if abs(p0.x() - p2.x()) > 2 and abs(p0.y() - p2.y()) > 2:
                        mid = QPointF(p2.x(), p0.y())
                        pts = [p0, mid, p2]
                    else:
                        pts = [p0, p2]

                    editor = _find_editor_widget(self)
                    if editor and hasattr(editor, "_push_undo"):
                        editor._push_undo()

                    wire = SchematicWireItem(
                        pts,
                        start_comp=self.start_comp,
                        start_pin_idx=self.start_pin_idx,
                        end_comp=comp,
                        end_pin_idx=pin_idx,
                    )
                    self.addItem(wire)
                    self.structure_changed.emit()

                    if comp is not None:
                        self.clear_wiring_state()
                    else:
                        self.wire_pts = [snap_pos]
                        self.start_comp = None
                        self.start_pin_idx = None
                return
            elif event.button() == Qt.MouseButton.RightButton:
                self.clear_wiring_state()
                return

        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if not self.wiring_mode:
            item = self.itemAt(event.scenePos(), QTransform())
            if isinstance(item, SchematicComponentItem):
                editor = _find_editor_widget(self)
                if editor:
                    editor._edit_component(item)
                    return
            elif isinstance(item, SchematicWireItem):
                new_pt = self.snap(event.scenePos())
                best_idx = 1
                best_d = 99999
                for i in range(len(item.pts) - 1):
                    seg_line = QLineF(item.pts[i], item.pts[i + 1])
                    d = seg_line.length()
                    if d < best_d:
                        best_idx = i + 1
                item.pts.insert(best_idx, new_pt)
                item.update_path()
                item.show_handles()
                return
        super().mouseDoubleClickEvent(event)

    def clear_wiring_state(self):
        self.wire_pts = []
        self.start_comp = None
        self.start_pin_idx = None
        if self.temp_wire_item:
            if self.temp_wire_item.scene():
                self.removeItem(self.temp_wire_item)
            self.temp_wire_item = None
        self.snap_indicator.setVisible(False)


class SchematicView(QGraphicsView):
    """Vista 2D para el editor de diagramas esquemáticos con zoom y menú contextual."""
    zoom_changed = pyqtSignal(int)

    def __init__(self, scene: QGraphicsScene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setMouseTracking(True)

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = 15 if event.angleDelta().y() > 0 else -15
            self.zoom_changed.emit(delta)
            event.accept()
        else:
            super().wheelEvent(event)

    def contextMenuEvent(self, event):
        item = self.itemAt(event.pos())
        scene_pos = self.mapToScene(event.pos())
        editor = _find_editor_widget(self) or _find_editor_widget(self.scene())

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #1E1E2E; color: #CDD6F4; border: 1px solid #45475A; font-family: 'Segoe UI', sans-serif; }
            QMenu::item { padding: 6px 20px; font-weight: bold; }
            QMenu::item:selected { background-color: #0284C7; color: #FFFFFF; }
        """)

        if isinstance(item, SchematicComponentItem):
            action_rotate = menu.addAction("Rotar 90° Horario (R)")
            action_flip = menu.addAction("Espejar Horizontalmente (F)")
            action_dup = menu.addAction("Duplicar Componente (Ctrl+D)")
            action_edit = menu.addAction("Editar Propiedades y Pines...")
            menu.addSeparator()
            action_delete = menu.addAction("Eliminar Componente (Supr)")

            action_rotate.triggered.connect(item.rotate_90)
            action_flip.triggered.connect(item.flip_horizontal)
            if editor:
                action_dup.triggered.connect(lambda: (item.setSelected(True), editor._duplicate_selected()))
                action_edit.triggered.connect(lambda: editor._edit_component(item))
            action_delete.triggered.connect(lambda: (item.setSelected(True), editor._delete_selected() if editor else self.scene().removeItem(item)))
            menu.exec(event.globalPos())
            return

        elif isinstance(item, SchematicWireItem):
            action_net = menu.addAction("Asignar Nombre de Red...")
            action_add_pt = menu.addAction("Agregar Nodo de Esquina")
            menu.addSeparator()
            action_delete = menu.addAction("Eliminar Cable (Supr)")

            def _edit_wire_net():
                text, ok = QInputDialog.getText(self, "Etiqueta de Red", "Nombre de la Red (Net):", text=item.net_name)
                if ok:
                    item.net_name = text.strip()

            def _add_corner():
                new_pt = self.scene().snap(scene_pos)
                best_idx = 1
                best_d = 99999
                for i in range(len(item.pts) - 1):
                    seg_line = QLineF(item.pts[i], item.pts[i + 1])
                    d = seg_line.length()
                    if d < best_d:
                        best_idx = i + 1
                item.pts.insert(best_idx, new_pt)
                item.update_path()
                item.show_handles()

            action_net.triggered.connect(_edit_wire_net)
            action_add_pt.triggered.connect(_add_corner)
            action_delete.triggered.connect(lambda: (item.hide_handles(), self.scene().removeItem(item)))
            menu.exec(event.globalPos())
            return

        elif isinstance(item, SchematicNetLabelItem):
            action_edit = menu.addAction("Editar Nombre de Red...")
            action_delete = menu.addAction("Eliminar Etiqueta (Supr)")

            def _edit_label():
                text, ok = QInputDialog.getText(self, "Editar Etiqueta", "Nombre de la Red:", text=item.net_name)
                if ok and text.strip():
                    item.net_name = text.strip().upper()
                    item.update()

            action_edit.triggered.connect(_edit_label)
            action_delete.triggered.connect(lambda: self.scene().removeItem(item))
            menu.exec(event.globalPos())
            return

        action_wire = menu.addAction("Modo Cableado Ortogonal (W)")
        action_wire.setCheckable(True)
        action_wire.setChecked(self.scene().wiring_mode)
        action_net = menu.addAction("Agregar Etiqueta de Red")
        menu.addSeparator()
        action_bom = menu.addAction("Lista de Materiales (BOM)")
        action_netlist = menu.addAction("Netlist SPICE")

        if editor:
            action_wire.triggered.connect(lambda chk: editor.btn_wire.setChecked(chk))
            action_net.triggered.connect(editor._add_net_label)
            action_bom.triggered.connect(editor._show_bom)
            action_netlist.triggered.connect(editor._show_netlist)

        menu.exec(event.globalPos())


# =============================================================================
# 5. WIDGET PRINCIPAL DEL EDITOR DE ESQUEMÁTICOS (SchematicEditorWidget)
# =============================================================================

class SchematicEditorWidget(QFrame):
    """
    Editor Profesional de Diagramas Esquemáticos Electrónicos con estética coherente con el
    Procesador de Textos (WordDocumentProcessorWidget):
    - Cabecera oscura (#181825) con botones Volver, Exportar PNG / PDF y Guardar
    - Cinta de herramientas (Ribbon) de 2 filas con botones cuadrados (28x26 px) e iconos SVG
    - Botón en la barra de menú para mostrar/ocultar la Librería Lateral de Símbolos IEEE/IEC
    - Librería de Símbolos organizada en 9 Categorías desplegables con filtro de búsqueda en vivo
    - Historial Undo/Redo (Ctrl+Z / Ctrl+Y), Auto-numeración de referencias (R?, U?, C?) y Alineación X/Y
    """
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    def __init__(self, calc_dict: dict, item_analysis: dict, agenda_path: str, sub_root: str = "laboratorio", parent=None):
        super().__init__(parent)
        self.calc_dict = calc_dict
        self.item_analysis = item_analysis
        self.agenda_path = agenda_path
        self.sub_root = sub_root
        self.storage_path = self._get_storage_path()

        self._zoom_percent = 100
        self._undo_stack = []
        self._redo_stack = []
        self._restoring_state = False

        self._setup_ui()
        self._setup_shortcuts()
        self._load_content()
        self._push_undo()

    def _get_storage_dir(self) -> str:
        if not self.agenda_path:
            return ""
        item_name = self.item_analysis.get('name', 'Sin_Nombre').strip()
        safe_name = "".join([c for c in item_name if c.isalnum() or c in (' ', '_', '-', '.')]).strip() or 'Sin_Nombre'
        calc_id = self.calc_dict.get('id', 'sch')
        folder_path = os.path.join(self.agenda_path, self.sub_root, 'desarrollo', safe_name, calc_id)
        os.makedirs(folder_path, exist_ok=True)
        return folder_path

    def _get_storage_path(self) -> str:
        folder = self._get_storage_dir()
        if not folder:
            return ""
        return os.path.join(folder, "schematic.json")

    def _make_icon_btn(self, icon_key: str, tooltip: str, callback=None, checkable: bool = False) -> QPushButton:
        btn = QPushButton("")
        btn.setIcon(make_schematic_svg_icon(SCHEMATIC_SVG_ICONS[icon_key], 16))
        btn.setIconSize(QSize(16, 16))
        btn.setFixedSize(28, 26)
        btn.setToolTip(tooltip)
        if checkable:
            btn.setCheckable(True)
        if callback is not None:
            btn.clicked.connect(callback)
        return btn

    def _vsep(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #CBD5E1; background-color: #CBD5E1; max-width: 1px; margin: 2px 2px;")
        return sep

    def _generate_symbol_preview_icon(self, sym_name: str) -> QIcon:
        """Genera una miniatura vectorial en vivo para cada símbolo de la librería categorizada."""
        pix = QPixmap(38, 24)
        pix.fill(QColor("#181825"))
        temp_scene = QGraphicsScene()
        temp_scene.theme_colors = SCHEMATIC_THEMES["KiCad Oscuro"]
        item = SchematicComponentItem(sym_name, "", "", 0, 0)
        temp_scene.addItem(item)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = item.boundingRect().adjusted(-6, -4, 6, 4)
        temp_scene.render(painter, QRectF(2, 2, 34, 20), rect)
        painter.end()
        return QIcon(pix)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icons")

        # ─────────────────────────────────────────────────────────────────────
        # 1. CABECERA SUPERIOR OSCURA (#181825)
        # ─────────────────────────────────────────────────────────────────────
        header_frame = QFrame()
        header_frame.setStyleSheet("QFrame { background-color: #181825; border-bottom: 1px solid #313244; }")
        top_bar = QHBoxLayout(header_frame)
        top_bar.setContentsMargins(12, 8, 12, 8)
        top_bar.setSpacing(10)

        self.btn_back = QPushButton(" Volver")
        icon_back = os.path.join(icons_dir, "arrow_left.svg")
        if os.path.exists(icon_back):
            self.btn_back.setIcon(QIcon(icon_back))
            self.btn_back.setIconSize(QSize(14, 14))
        self.btn_back.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 14px; border-radius: 4px; "
            "background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; } "
            "QPushButton:hover { background-color: #45475A; }"
        )
        self.btn_back.clicked.connect(self.close_requested.emit)
        top_bar.addWidget(self.btn_back)

        proj_name = self.calc_dict.get("name") or self.item_analysis.get("name", "Circuito")
        title_lbl = QLabel(
            f"Desarrollo y Proyectos: <b>{proj_name}</b> "
            f"<span style='font-size:12px; color:#A6E3A1;'>(Editor de Diagramas Esquemáticos IEEE/IEC)</span>"
        )
        title_lbl.setStyleSheet("font-size: 14px; color: #CDD6F4; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(title_lbl, 1)

        self.btn_export = QPushButton(" Exportar PNG / PDF")
        self.btn_export.setIcon(make_schematic_svg_icon(SCHEMATIC_SVG_ICONS["export"], 14))
        self.btn_export.setIconSize(QSize(14, 14))
        self.btn_export.setToolTip("Exportar diagrama esquemático como imagen PNG de alta resolución o documento PDF")
        self.btn_export.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; "
            "background-color: #0284C7; color: #FFFFFF; border: none; } "
            "QPushButton:hover { background-color: #0369A1; }"
        )
        self.btn_export.clicked.connect(self._export_png_or_pdf)
        top_bar.addWidget(self.btn_export)

        self.btn_save = QPushButton(" Guardar Esquemático")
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
        # 2. CINTA DE OPCIONES (RIBBON) DE 2 FILAS CON ICONOS SVG
        # ─────────────────────────────────────────────────────────────────────
        self.ribbon_frame = QFrame()
        self.ribbon_frame.setObjectName("schRibbon")
        self.ribbon_frame.setStyleSheet("""
            QFrame#schRibbon {
                background-color: #F1F5F9;
                border-bottom: 1px solid #CBD5E1;
            }
            QFrame#schRibbon QLabel {
                color: #334155;
                font-size: 11px;
                background: transparent;
            }
            QFrame#schRibbon QPushButton {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px;
                font-size: 11px;
                font-weight: bold;
            }
            QFrame#schRibbon QPushButton:hover {
                background-color: #E2E8F0;
                border-color: #94A3B8;
            }
            QFrame#schRibbon QPushButton:checked {
                background-color: #BAE6FD;
                color: #0369A1;
                border: 1.5px solid #0284C7;
            }
            QFrame#schRibbon QComboBox, QFrame#schRibbon QLineEdit {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 11px;
                font-weight: bold;
                min-height: 20px;
            }
        """)
        ribbon_layout = QVBoxLayout(self.ribbon_frame)
        ribbon_layout.setContentsMargins(10, 5, 10, 5)
        ribbon_layout.setSpacing(4)

        # --- FILA 1: Librería Ocultable | Deshacer/Rehacer | Selección / Cableado / Etiqueta / GND / VCC | Rotar / Espejar / Editar / Duplicar / Eliminar ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)

        # Botón destacado para Mostrar / Ocultar la Librería Lateral
        self.btn_toggle_library = QPushButton(" Librería IEEE/IEC")
        self.btn_toggle_library.setIcon(make_schematic_svg_icon(SCHEMATIC_SVG_ICONS["sidebar"], 16))
        self.btn_toggle_library.setIconSize(QSize(16, 16))
        self.btn_toggle_library.setFixedHeight(26)
        self.btn_toggle_library.setCheckable(True)
        self.btn_toggle_library.setChecked(True)
        self.btn_toggle_library.setToolTip("Mostrar u ocultar el panel lateral de la Librería de Componentes por Categorías")
        self.btn_toggle_library.setStyleSheet("padding: 2px 8px;")
        self.btn_toggle_library.toggled.connect(self._toggle_library_panel)
        row1.addWidget(self.btn_toggle_library)

        row1.addWidget(self._vsep())

        row1.addWidget(self._make_icon_btn("undo", "Deshacer (Ctrl+Z)", self.undo))
        row1.addWidget(self._make_icon_btn("redo", "Rehacer (Ctrl+Y)", self.redo))

        row1.addWidget(self._vsep())

        self.btn_select = self._make_icon_btn("select_mode", "Modo Selección y Movimiento de Componentes (Esc)", lambda: self.btn_wire.setChecked(False), checkable=True)
        self.btn_select.setChecked(True)
        row1.addWidget(self.btn_select)

        self.btn_wire = self._make_icon_btn("wire_mode", "Modo Cableado Ortogonal Clic-a-Clic (W)", None, checkable=True)
        self.btn_wire.toggled.connect(self._toggle_wire_mode)
        row1.addWidget(self.btn_wire)

        row1.addWidget(self._make_icon_btn("net_label", "Insertar Etiqueta de Red (Net Label: VCC, CLK, IN+)", self._add_net_label))
        row1.addWidget(self._make_icon_btn("gnd", "Insertar Símbolo de Tierra (GND)", lambda: self._add_symbol("Tierra (GND)")))
        row1.addWidget(self._make_icon_btn("vcc", "Insertar Símbolo de Alimentación (+VCC)", lambda: self._add_symbol("Alimentación VCC")))

        row1.addWidget(self._vsep())

        row1.addWidget(self._make_icon_btn("rotate_cw", "Rotar 90° en sentido horario (Tecla R)", lambda: self._rotate_selected(ccw=False)))
        row1.addWidget(self._make_icon_btn("rotate_ccw", "Rotar 90° en sentido antihorario (Shift+R)", lambda: self._rotate_selected(ccw=True)))
        row1.addWidget(self._make_icon_btn("flip_h", "Espejar componente horizontalmente (Tecla F)", self._flip_selected))
        row1.addWidget(self._make_icon_btn("edit", "Editar propiedades, valor y pines del componente (Doble clic / E)", self._edit_selected_component))
        row1.addWidget(self._make_icon_btn("duplicate", "Duplicar componente seleccionado (Ctrl+D)", self._duplicate_selected))
        row1.addWidget(self._make_icon_btn("delete", "Eliminar elementos seleccionados (Supr)", self._delete_selected))

        row1.addWidget(self._vsep())

        row1.addWidget(self._make_icon_btn("align_x", "Alinear componentes seleccionados horizontalmente", lambda: self._align_selected("h")))
        row1.addWidget(self._make_icon_btn("align_y", "Alinear componentes seleccionados verticalmente", lambda: self._align_selected("v")))
        row1.addWidget(self._make_icon_btn("annotate", "Auto-numerar designadores secuencialmente (R1, R2, C1, U1...)", self._auto_annotate_components))

        row1.addStretch()
        ribbon_layout.addLayout(row1)

        # --- FILA 2: Inserción Rápida | BOM y Netlist | Tema Esquemático | Cuadrícula / Snap / Centrar | Buscar en Circuito ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)

        lbl_quick = QLabel("Rápidos:")
        lbl_quick.setStyleSheet("font-weight: bold;")
        row2.addWidget(lbl_quick)

        for short_lbl, sym_key in [("R", "Resistencia (R)"), ("C", "Condensador (C)"), ("L", "Inductancia (L)"), ("D", "Diodo (D)"), ("Q", "Transistor NPN (Q)"), ("OpAmp", "Amplificador Op (OpAmp)"), ("555", "Timer NE555")]:
            b_q = QPushButton(short_lbl)
            b_q.setFixedHeight(26)
            b_q.setStyleSheet("padding: 2px 7px;")
            b_q.setToolTip(f"Insertar {sym_key} en el lienzo")
            b_q.clicked.connect(lambda _, sk=sym_key: self._add_symbol(sk))
            row2.addWidget(b_q)

        row2.addWidget(self._vsep())

        row2.addWidget(self._make_icon_btn("bom", "Generar Lista de Materiales del Circuito (BOM)", self._show_bom))
        row2.addWidget(self._make_icon_btn("netlist", "Generar Netlist SPICE / SKiDL del Circuito", self._show_netlist))

        row2.addWidget(self._vsep())

        lbl_theme = QLabel("Tema:")
        lbl_theme.setStyleSheet("font-weight: bold;")
        row2.addWidget(lbl_theme)

        self.cb_theme = QComboBox()
        self.cb_theme.addItems(list(SCHEMATIC_THEMES.keys()))
        self.cb_theme.setFixedWidth(165)
        self.cb_theme.currentTextChanged.connect(self._on_theme_changed)
        row2.addWidget(self.cb_theme)

        self.btn_grid = self._make_icon_btn("grid", "Mostrar / Ocultar cuadrícula CAD", self._toggle_grid, checkable=True)
        self.btn_grid.setChecked(True)
        row2.addWidget(self.btn_grid)

        self.btn_snap = self._make_icon_btn("snap", "Activar / Desactivar ajuste magnético a cuadrícula (Snap to Grid)", self._toggle_snap, checkable=True)
        self.btn_snap.setChecked(True)
        row2.addWidget(self.btn_snap)

        row2.addWidget(self._make_icon_btn("center", "Centrar y encuadrar todo el circuito en pantalla", self._fit_circuit_in_view))

        row2.addStretch()

        self.search_circuit_input = QLineEdit()
        self.search_circuit_input.setPlaceholderText("Buscar R1, ICL7107...")
        self.search_circuit_input.setFixedWidth(145)
        self.search_circuit_input.returnPressed.connect(self._search_in_circuit)
        row2.addWidget(self.search_circuit_input)

        row2.addWidget(self._make_icon_btn("search", "Buscar y enfocar componente en el diagrama", self._search_in_circuit))

        ribbon_layout.addLayout(row2)
        layout.addWidget(self.ribbon_frame)

        # ─────────────────────────────────────────────────────────────────────
        # 3. CUERPO CENTRAL: LIBRERÍA LATERAL CATEGORIZADA (OCULTABLE) + LIENZO CAD
        # ─────────────────────────────────────────────────────────────────────
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter.setStyleSheet("QSplitter::handle { background-color: #313244; width: 2px; }")

        # Panel Lateral: Librería de Símbolos IEEE / IEC por Categorías
        self.library_panel = QFrame()
        self.library_panel.setMinimumWidth(225)
        self.library_panel.setMaximumWidth(295)
        self.library_panel.setStyleSheet("""
            QFrame { background-color: #1E1E2E; border-right: 1px solid #313244; }
            QLabel { color: #CDD6F4; font-size: 11px; }
            QLineEdit {
                background-color: #181825;
                color: #CDD6F4;
                border: 1px solid #45475A;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
            }
            QTreeWidget {
                background-color: #181825;
                color: #CDD6F4;
                border: 1px solid #313244;
                border-radius: 4px;
                font-size: 11px;
            }
            QTreeWidget::item {
                padding: 4px 4px;
                border-bottom: 1px solid #232433;
            }
            QTreeWidget::item:hover {
                background-color: #313244;
                color: #38BDF8;
            }
            QTreeWidget::item:selected {
                background-color: #0284C7;
                color: #FFFFFF;
                font-weight: bold;
            }
        """)
        lib_layout = QVBoxLayout(self.library_panel)
        lib_layout.setContentsMargins(8, 8, 8, 8)
        lib_layout.setSpacing(6)

        lib_hdr = QHBoxLayout()
        lbl_lib_title = QLabel("<b>Librería IEEE/IEC por Categorías</b>")
        lbl_lib_title.setStyleSheet("color: #38BDF8; font-size: 12px;")
        lib_hdr.addWidget(lbl_lib_title, 1)

        btn_collapse_all = QPushButton("−")
        btn_collapse_all.setFixedSize(20, 20)
        btn_collapse_all.setToolTip("Contraer todas las categorías")
        btn_collapse_all.setStyleSheet("QPushButton { background: #313244; color: #CDD6F4; border-radius: 3px; font-weight: bold; }")
        btn_collapse_all.clicked.connect(lambda: self.lib_tree.collapseAll())
        lib_hdr.addWidget(btn_collapse_all)

        btn_expand_all = QPushButton("+")
        btn_expand_all.setFixedSize(20, 20)
        btn_expand_all.setToolTip("Expandir todas las categorías")
        btn_expand_all.setStyleSheet("QPushButton { background: #313244; color: #CDD6F4; border-radius: 3px; font-weight: bold; }")
        btn_expand_all.clicked.connect(lambda: self.lib_tree.expandAll())
        lib_hdr.addWidget(btn_expand_all)
        lib_layout.addLayout(lib_hdr)

        self.lib_filter_input = QLineEdit()
        self.lib_filter_input.setPlaceholderText("Filtrar símbolo o categoría...")
        self.lib_filter_input.textChanged.connect(self._filter_library_tree)
        lib_layout.addWidget(self.lib_filter_input)

        self.lib_tree = QTreeWidget()
        self.lib_tree.setHeaderHidden(True)
        self.lib_tree.setIconSize(QSize(38, 24))
        self.lib_tree.setIndentation(14)
        self.lib_tree.itemClicked.connect(self._on_library_item_clicked)
        self.lib_tree.itemDoubleClicked.connect(self._on_library_item_double_clicked)
        lib_layout.addWidget(self.lib_tree, 1)

        self.btn_insert_selected_sym = QPushButton("Insertar Componente Seleccionado")
        self.btn_insert_selected_sym.setStyleSheet(
            "QPushButton { background-color: #0284C7; color: #FFFFFF; font-weight: bold; "
            "padding: 6px 10px; border-radius: 4px; border: none; font-size: 11px; } "
            "QPushButton:hover { background-color: #0369A1; }"
        )
        self.btn_insert_selected_sym.clicked.connect(self._insert_currently_selected_tree_symbol)
        lib_layout.addWidget(self.btn_insert_selected_sym)

        self._populate_categorized_library()
        self.main_splitter.addWidget(self.library_panel)

        # Escena y Vista Derecha
        self.scene = SchematicScene(self)
        self.scene.cursor_moved.connect(self._on_cursor_moved)
        self.scene.structure_changed.connect(self._update_status_counts)
        self.scene.selectionChanged.connect(self._update_status_counts)

        self.view = SchematicView(self.scene, self)
        self.view.setStyleSheet("QGraphicsView { border: none; }")
        self.view.zoom_changed.connect(self._change_zoom_delta)
        self.main_splitter.addWidget(self.view)
        self.main_splitter.setSizes([250, 850])

        layout.addWidget(self.main_splitter, 1)

        # ─────────────────────────────────────────────────────────────────────
        # 4. BARRA DE ESTADO INFERIOR (#181825) CON MÉTRICAS Y SLIDER DE ZOOM
        # ─────────────────────────────────────────────────────────────────────
        self.status_frame = QFrame()
        self.status_frame.setStyleSheet("""
            QFrame {
                background-color: #181825;
                border-top: 1px solid #313244;
            }
            QLabel {
                color: #A6ADC8;
                font-size: 11px;
                background: transparent;
            }
            QPushButton {
                background-color: #313244;
                color: #CDD6F4;
                border: 1px solid #45475A;
                border-radius: 3px;
                padding: 1px 6px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #45475A; }
        """)
        st_layout = QHBoxLayout(self.status_frame)
        st_layout.setContentsMargins(10, 2, 10, 2)
        st_layout.setSpacing(8)

        self.lbl_mode_status = QLabel("Modo: Selección")
        self.lbl_mode_status.setStyleSheet("color: #38BDF8; font-weight: bold;")
        st_layout.addWidget(self.lbl_mode_status)

        st_layout.addWidget(QLabel("|"))

        self.lbl_counts = QLabel("Componentes: 0  |  Cables: 0  |  Redes: 0")
        st_layout.addWidget(self.lbl_counts)

        st_layout.addWidget(QLabel("|"))

        self.lbl_coords = QLabel("X: 0, Y: 0")
        st_layout.addWidget(self.lbl_coords)

        st_layout.addStretch()

        btn_zoom_out = QPushButton("−")
        btn_zoom_out.setFixedWidth(22)
        btn_zoom_out.clicked.connect(lambda: self._change_zoom_delta(-15))
        st_layout.addWidget(btn_zoom_out)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(35, 250)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(95)
        self.zoom_slider.valueChanged.connect(self._on_zoom_slider_changed)
        st_layout.addWidget(self.zoom_slider)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedWidth(22)
        btn_zoom_in.clicked.connect(lambda: self._change_zoom_delta(15))
        st_layout.addWidget(btn_zoom_in)

        self.lbl_zoom_val = QLabel("100%")
        self.lbl_zoom_val.setFixedWidth(42)
        self.lbl_zoom_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        st_layout.addWidget(self.lbl_zoom_val)

        btn_zoom_reset = QPushButton("100%")
        btn_zoom_reset.clicked.connect(lambda: self.zoom_slider.setValue(100))
        st_layout.addWidget(btn_zoom_reset)

        layout.addWidget(self.status_frame)

    def _populate_categorized_library(self):
        """Puebla el QTreeWidget separando los símbolos por categorías técnicas desplegables."""
        self.lib_tree.clear()
        cat_font = QFont("Segoe UI", 9, QFont.Weight.Bold)
        for cat_title, sym_list in SCHEMATIC_CATEGORIES:
            cat_item = QTreeWidgetItem(self.lib_tree, [f"{cat_title} ({len(sym_list)})"])
            cat_item.setFont(0, cat_font)
            cat_item.setForeground(0, QBrush(QColor("#F9E2AF")))
            cat_item.setBackground(0, QBrush(QColor("#252638")))
            cat_item.setFlags(Qt.ItemFlag.ItemIsEnabled)

            for sym_name in sym_list:
                if sym_name not in SCHEMATIC_SYMBOLS:
                    continue
                info = SCHEMATIC_SYMBOLS[sym_name]
                child = QTreeWidgetItem(cat_item, [f"{sym_name}  [{info['val']}]"])
                child.setData(0, Qt.ItemDataRole.UserRole, sym_name)
                child.setIcon(0, self._generate_symbol_preview_icon(sym_name))
                child.setToolTip(0, f"Clic o doble clic para insertar '{sym_name}' en el diagrama")

            cat_item.setExpanded(True)

    def _filter_library_tree(self, query: str):
        q = query.strip().lower()
        for i in range(self.lib_tree.topLevelItemCount()):
            cat_item = self.lib_tree.topLevelItem(i)
            cat_match = q in cat_item.text(0).lower()
            visible_children = 0
            for j in range(cat_item.childCount()):
                child = cat_item.child(j)
                sym_name = child.data(0, Qt.ItemDataRole.UserRole) or ""
                match = (not q) or cat_match or (q in sym_name.lower()) or (q in child.text(0).lower())
                child.setHidden(not match)
                if match:
                    visible_children += 1
            cat_item.setHidden(visible_children == 0)
            if q and visible_children > 0:
                cat_item.setExpanded(True)

    def _on_library_item_clicked(self, item: QTreeWidgetItem, column: int):
        sym_name = item.data(0, Qt.ItemDataRole.UserRole)
        if sym_name is None:
            # Es una cabecera de categoría: alternar expansión
            item.setExpanded(not item.isExpanded())
        else:
            # Insertar directamente con un clic como en la paleta anterior
            self._add_symbol(sym_name)

    def _on_library_item_double_clicked(self, item: QTreeWidgetItem, column: int):
        sym_name = item.data(0, Qt.ItemDataRole.UserRole)
        if sym_name:
            self._add_symbol(sym_name)

    def _insert_currently_selected_tree_symbol(self):
        cur = self.lib_tree.currentItem()
        if cur:
            sym_name = cur.data(0, Qt.ItemDataRole.UserRole)
            if sym_name:
                self._add_symbol(sym_name)

    def _toggle_library_panel(self, visible: bool):
        self.library_panel.setVisible(visible)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self._save_content)
        QShortcut(QKeySequence("Ctrl+Z"), self, activated=self.undo)
        QShortcut(QKeySequence("Ctrl+Y"), self, activated=self.redo)
        QShortcut(QKeySequence("Ctrl+D"), self, activated=self._duplicate_selected)
        QShortcut(QKeySequence("W"), self, activated=lambda: self.btn_wire.setChecked(not self.btn_wire.isChecked()))
        QShortcut(QKeySequence("R"), self, activated=lambda: self._rotate_selected(ccw=False))
        QShortcut(QKeySequence("Shift+R"), self, activated=lambda: self._rotate_selected(ccw=True))
        QShortcut(QKeySequence("F"), self, activated=self._flip_selected)
        QShortcut(QKeySequence("E"), self, activated=self._edit_selected_component)
        QShortcut(QKeySequence("Delete"), self, activated=self._delete_selected)
        QShortcut(QKeySequence("Escape"), self, activated=lambda: self.btn_wire.setChecked(False))

    # =========================================================================
    # HISTORIAL UNDO / REDO Y SERIALIZACIÓN
    # =========================================================================

    def _serialize_state(self) -> dict:
        data = {'components': [], 'wires': [], 'net_labels': []}
        for it in self.scene.items():
            if isinstance(it, SchematicComponentItem):
                pins_data = [[px, py, str(pname)] for px, py, pname in it.pins_def]
                data['components'].append({
                    'sym_name': it.sym_name,
                    'ref': it.ref,
                    'val': it.val,
                    'x': it.pos().x(),
                    'y': it.pos().y(),
                    'rot': it.angle,
                    'pins': pins_data,
                })
            elif isinstance(it, SchematicNetLabelItem):
                data['net_labels'].append({
                    'net_name': it.net_name,
                    'x': it.pos().x(),
                    'y': it.pos().y(),
                })
            elif isinstance(it, SchematicWireItem):
                path_pts = [[p.x(), p.y()] for p in it.pts]
                data['wires'].append({
                    'pts': path_pts,
                    'net_name': it.net_name,
                    'start_ref': it.start_comp.ref if it.start_comp else "",
                    'start_pin': it.start_pin_idx,
                    'end_ref': it.end_comp.ref if it.end_comp else "",
                    'end_pin': it.end_pin_idx,
                })
        return data

    def _restore_state(self, data: dict):
        self._restoring_state = True
        try:
            self.scene.clear_wiring_state()
            for it in list(self.scene.items()):
                if isinstance(it, (SchematicComponentItem, SchematicWireItem, SchematicNetLabelItem, WireHandleItem)):
                    self.scene.removeItem(it)

            ref_map = {}
            for c in data.get('components', []):
                item = SchematicComponentItem(c['sym_name'], c['ref'], c['val'], c['x'], c['y'], c.get('rot', 0))
                if 'pins' in c:
                    item.pins_def = [tuple(p) for p in c['pins']]
                    item._recalc_rect()
                self.scene.addItem(item)
                ref_map[c['ref']] = item

            for nl in data.get('net_labels', []):
                item = SchematicNetLabelItem(nl['net_name'], nl['x'], nl['y'])
                self.scene.addItem(item)

            for w in data.get('wires', []):
                pts = [QPointF(p[0], p[1]) for p in w.get('pts', [])]
                start_comp = ref_map.get(w.get('start_ref'))
                end_comp = ref_map.get(w.get('end_ref'))
                wire_item = SchematicWireItem(
                    pts,
                    net_name=w.get('net_name', ''),
                    start_comp=start_comp,
                    start_pin_idx=w.get('start_pin'),
                    end_comp=end_comp,
                    end_pin_idx=w.get('end_pin'),
                )
                self.scene.addItem(wire_item)
                wire_item.update_from_component_move(start_comp)
                wire_item.update_from_component_move(end_comp)
        finally:
            self._restoring_state = False
            self._update_status_counts()

    def _push_undo(self):
        if self._restoring_state:
            return
        snap = json.dumps(self._serialize_state(), sort_keys=True)
        if self._undo_stack and self._undo_stack[-1] == snap:
            return
        self._undo_stack.append(snap)
        if len(self._undo_stack) > 40:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self):
        if len(self._undo_stack) > 1:
            cur = self._undo_stack.pop()
            self._redo_stack.append(cur)
            prev = json.loads(self._undo_stack[-1])
            self._restore_state(prev)

    def redo(self):
        if self._redo_stack:
            nxt = self._redo_stack.pop()
            self._undo_stack.append(nxt)
            self._restore_state(json.loads(nxt))

    # =========================================================================
    # ACCIONES DE COMPONENTES, ALINEACIÓN Y HERRAMIENTAS
    # =========================================================================

    def _toggle_wire_mode(self, enabled: bool):
        self.scene.wiring_mode = enabled
        self.scene.clear_wiring_state()
        self.btn_select.setChecked(not enabled)
        if enabled:
            self.view.setDragMode(QGraphicsView.DragMode.NoDrag)
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.lbl_mode_status.setText("Modo: Cableado Ortogonal (Clic en pines)")
            self.lbl_mode_status.setStyleSheet("color: #A6E3A1; font-weight: bold;")
        else:
            self.view.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.lbl_mode_status.setText("Modo: Selección")
            self.lbl_mode_status.setStyleSheet("color: #38BDF8; font-weight: bold;")

    def _add_symbol(self, sym_name: str):
        self._push_undo()
        sym_info = SCHEMATIC_SYMBOLS.get(sym_name, {})
        ref_prefix = sym_info.get('ref', 'U')
        val_default = sym_info.get('val', '10k')

        existing_refs = {it.ref for it in self.scene.items() if isinstance(it, SchematicComponentItem)}
        if ref_prefix.startswith('#'):
            ref_str = ref_prefix.replace('#', '')
        else:
            idx = 1
            while f"{ref_prefix}{idx}" in existing_refs:
                idx += 1
            ref_str = f"{ref_prefix}{idx}"

        # Escalonar posición ligeramente si ya hay un componente en el origen
        center_pt = self.view.mapToScene(self.view.viewport().rect().center())
        snapped_pt = self.scene.snap(center_pt)
        occupied = {
            (int(it.pos().x()), int(it.pos().y()))
            for it in self.scene.items()
            if isinstance(it, SchematicComponentItem)
        }
        px, py = int(snapped_pt.x()), int(snapped_pt.y())
        while (px, py) in occupied:
            px += 30
            py += 20

        self.scene.clearSelection()
        comp = SchematicComponentItem(sym_name, ref_str, val_default, px, py)
        self.scene.addItem(comp)
        comp.setSelected(True)
        self._push_undo()
        self._update_status_counts()

    def _add_net_label(self):
        name, ok = QInputDialog.getText(self, "Etiqueta de Red", "Nombre de la Red (Net Label):", text="VCC")
        if ok and name.strip():
            self._push_undo()
            center_pt = self.scene.snap(self.view.mapToScene(self.view.viewport().rect().center()))
            item = SchematicNetLabelItem(name.strip().upper(), center_pt.x(), center_pt.y())
            self.scene.addItem(item)
            self._push_undo()
            self._update_status_counts()

    def _rotate_selected(self, ccw: bool = False):
        sel = [it for it in self.scene.selectedItems() if isinstance(it, SchematicComponentItem)]
        if not sel:
            return
        self._push_undo()
        for it in sel:
            it.rotate_90(ccw=ccw)
        self._push_undo()

    def _flip_selected(self):
        sel = [it for it in self.scene.selectedItems() if isinstance(it, SchematicComponentItem)]
        if not sel:
            return
        self._push_undo()
        for it in sel:
            it.flip_horizontal()
        self._push_undo()

    def _edit_selected_component(self):
        sel = [it for it in self.scene.selectedItems() if isinstance(it, SchematicComponentItem)]
        if sel:
            self._edit_component(sel[0])

    def _duplicate_selected(self):
        sel = [it for it in self.scene.selectedItems() if isinstance(it, SchematicComponentItem)]
        if not sel:
            return
        self._push_undo()
        self.scene.clearSelection()
        existing_refs = {it.ref for it in self.scene.items() if isinstance(it, SchematicComponentItem)}
        for orig in sel:
            prefix = re.sub(r'\d+$', '', orig.ref) or "U"
            idx = 1
            while f"{prefix}{idx}" in existing_refs:
                idx += 1
            new_ref = f"{prefix}{idx}" if orig.ref not in ("GND", "+5V", "VCC") else orig.ref
            existing_refs.add(new_ref)
            dup = SchematicComponentItem(orig.sym_name, new_ref, orig.val, orig.pos().x() + 40, orig.pos().y() + 30, orig.angle)
            dup.pins_def = list(orig.pins_def)
            dup._recalc_rect()
            self.scene.addItem(dup)
            dup.setSelected(True)
        self._push_undo()
        self._update_status_counts()

    def _delete_selected(self):
        sel = list(self.scene.selectedItems())
        if not sel:
            return
        self._push_undo()
        for item in sel:
            if isinstance(item, SchematicComponentItem):
                for it in self.scene.items():
                    if isinstance(it, SchematicWireItem):
                        if it.start_comp == item:
                            it.start_comp = None
                            it.start_pin_idx = None
                        if it.end_comp == item:
                            it.end_comp = None
                            it.end_pin_idx = None
            elif isinstance(item, SchematicWireItem):
                item.hide_handles()
            self.scene.removeItem(item)
        self._push_undo()
        self._update_status_counts()

    def _align_selected(self, mode: str):
        sel = [it for it in self.scene.selectedItems() if isinstance(it, SchematicComponentItem)]
        if len(sel) < 2:
            return
        self._push_undo()
        if mode == "h":
            avg_y = round((sum(it.pos().y() for it in sel) / len(sel)) / 10) * 10
            for it in sel:
                it.setPos(it.pos().x(), avg_y)
        else:
            avg_x = round((sum(it.pos().x() for it in sel) / len(sel)) / 10) * 10
            for it in sel:
                it.setPos(avg_x, it.pos().y())
        self._push_undo()

    def _auto_annotate_components(self):
        """Re-numera ordenadamente (de arriba a abajo y de izquierda a derecha) todos los componentes del esquema."""
        comps = [
            it for it in self.scene.items()
            if isinstance(it, SchematicComponentItem) and it.ref not in ("GND", "VCC", "+5V")
        ]
        if not comps:
            return
        self._push_undo()
        comps.sort(key=lambda c: (round(c.pos().y() / 40), c.pos().x()))
        counters = {}
        for comp in comps:
            sym_info = SCHEMATIC_SYMBOLS.get(comp.sym_name, {})
            prefix = sym_info.get("ref", "U").replace("#", "")
            counters[prefix] = counters.get(prefix, 0) + 1
            comp.ref = f"{prefix}{counters[prefix]}"
            comp.update()
        self._push_undo()

    def _on_theme_changed(self, theme_name: str):
        self.scene.set_theme(theme_name)

    def _toggle_grid(self):
        self.scene.show_grid = self.btn_grid.isChecked()
        self.scene.update()

    def _toggle_snap(self):
        self.scene.snap_to_grid = self.btn_snap.isChecked()

    def _fit_circuit_in_view(self):
        items = [it for it in self.scene.items() if isinstance(it, (SchematicComponentItem, SchematicWireItem, SchematicNetLabelItem))]
        if not items:
            return
        rect = items[0].sceneBoundingRect()
        for it in items[1:]:
            rect = rect.united(it.sceneBoundingRect())
        self.view.fitInView(rect.adjusted(-50, -50, 50, 50), Qt.AspectRatioMode.KeepAspectRatio)

    def _search_in_circuit(self):
        q = self.search_circuit_input.text().strip().lower()
        if not q:
            return
        self.scene.clearSelection()
        for it in self.scene.items():
            if isinstance(it, SchematicComponentItem):
                if q in it.ref.lower() or q in it.val.lower() or q in it.sym_name.lower():
                    it.setSelected(True)
                    self.view.centerOn(it)
                    break

    def _on_cursor_moved(self, x: int, y: int):
        self.lbl_coords.setText(f"X: {x}, Y: {y}")

    def _update_status_counts(self):
        n_comps = sum(1 for it in self.scene.items() if isinstance(it, SchematicComponentItem))
        n_wires = sum(1 for it in self.scene.items() if isinstance(it, SchematicWireItem))
        n_nets = sum(1 for it in self.scene.items() if isinstance(it, SchematicNetLabelItem))
        self.lbl_counts.setText(f"Componentes: {n_comps}  |  Cables: {n_wires}  |  Redes: {n_nets}")

    def _change_zoom_delta(self, delta: int):
        self.zoom_slider.setValue(max(35, min(250, self.zoom_slider.value() + delta)))

    def _on_zoom_slider_changed(self, val: int):
        self._zoom_percent = val
        self.lbl_zoom_val.setText(f"{val}%")
        scale = val / 100.0
        tr = QTransform()
        tr.scale(scale, scale)
        self.view.setTransform(tr)

    # =========================================================================
    # BOM, NETLIST, EXPORTACIÓN Y PERSISTENCIA
    # =========================================================================

    def _show_bom(self):
        comps = [
            it for it in self.scene.items()
            if isinstance(it, SchematicComponentItem) and it.ref not in ("GND", "VCC", "+5V")
        ]
        dlg = BOMDialog(comps, self)
        dlg.exec()

    def _show_netlist(self):
        comps = [it for it in self.scene.items() if isinstance(it, SchematicComponentItem)]
        lines = [f"* NETLIST ESQUEMÁTICO SPICE — {self.item_analysis.get('name', 'Proyecto')}", "*"]
        for c in sorted(comps, key=lambda x: x.ref):
            pin_names = " ".join(str(p[2]) for p in c.pins_def)
            lines.append(f"{c.ref}\t[{pin_names}]\t{c.val}\t; {c.sym_name}")
        lines.append("\n.END")
        dlg = NetlistDialog("\n".join(lines), self)
        dlg.exec()

    def _export_png_or_pdf(self):
        safe_proj = re.sub(r'[^a-zA-Z0-9_-]', '_', self.item_analysis.get('name', 'circuito'))
        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Exportar Diagrama Esquemático",
            f"esquematico_{safe_proj}.png",
            "Imagen PNG (*.png);;Documento PDF (*.pdf)",
        )
        if not file_path:
            return

        self.scene.clearSelection()
        self.scene.clear_wiring_state()
        rect = self.scene.itemsBoundingRect().adjusted(-40, -40, 40, 40)
        if rect.isEmpty():
            rect = QRectF(-300, -200, 600, 400)

        bg_col = QColor(self.scene.theme_colors["bg"])
        if file_path.lower().endswith(".pdf") or "PDF" in selected_filter:
            if not file_path.lower().endswith(".pdf"):
                file_path += ".pdf"
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(file_path)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.Letter))
            printer.setPageOrientation(QPageLayout.Orientation.Landscape)
            painter = QPainter(printer)
            painter.fillRect(painter.viewport(), bg_col)
            self.scene.render(painter, QRectF(painter.viewport()), rect)
            painter.end()
        else:
            if not file_path.lower().endswith(".png"):
                file_path += ".png"
            image = QImage(max(100, int(rect.width() * 1.5)), max(100, int(rect.height() * 1.5)), QImage.Format.Format_ARGB32)
            image.fill(bg_col)
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self.scene.render(painter, QRectF(image.rect()), rect)
            painter.end()
            image.save(file_path, "PNG")

        QMessageBox.information(self, "Éxito", f"Esquemático exportado correctamente a:\n{file_path}")

    def _export_png(self):
        self._export_png_or_pdf()

    def _edit_component(self, comp: SchematicComponentItem):
        self._push_undo()
        dlg = SchematicComponentEditDialog(comp, parent=self)
        if dlg.exec():
            comp.update()
            self.scene.update()
            self._push_undo()

    def _load_content(self):
        target_path = self.storage_path
        if not target_path or not os.path.exists(target_path):
            proj_id = self.item_analysis.get('id', 'proj')
            raw_name = self.calc_dict.get('name', 'esquematico')
            clean_name = re.sub(r'[^a-zA-Z0-9_-]', '_', raw_name).strip('_') or 'esquematico'
            calc_id = self.calc_dict.get('id', 'schematic')
            folder_name = f"{clean_name}_{calc_id}"

            misplaced_1 = os.path.join(self.agenda_path, 'desarrollo', proj_id, folder_name, "schematic.json")
            misplaced_2 = os.path.join(self.agenda_path, 'desarrollo', proj_id, f"schematic_{calc_id}.json")
            if os.path.exists(misplaced_1):
                target_path = misplaced_1
            elif os.path.exists(misplaced_2):
                target_path = misplaced_2
            else:
                self._add_symbol("Resistencia (R)")
                self._add_symbol("Condensador (C)")
                self._add_symbol("Tierra (GND)")
                return
        try:
            with open(target_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._restore_state(data)
        except Exception as e:
            print(f"Error loading schematic layout: {e}")

    def _save_content(self):
        if not self.storage_path:
            return
        data = self._serialize_state()
        try:
            folder = self._get_storage_dir()
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            preview_p = os.path.join(folder, "preview.png")
            rect = self.scene.itemsBoundingRect().adjusted(-30, -30, 30, 30)
            if rect.width() > 10 and rect.height() > 10:
                img = QImage(int(rect.width()), int(rect.height()), QImage.Format.Format_ARGB32)
                img.fill(QColor(self.scene.theme_colors["bg"]))
                p = QPainter(img)
                p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                self.scene.render(p, QRectF(img.rect()), rect)
                p.end()
                img.save(preview_p)

            QMessageBox.information(self, "Guardado", f"Diagrama esquemático guardado correctamente en:\n{folder}")
            self.saved.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar el esquemático: {e}")
