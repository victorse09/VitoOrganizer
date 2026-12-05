# -*- coding: utf-8 -*-
"""
Motor compartido del Visor y Editor Multicapa KiCad / Gerber PCB para VitoOrganizer.
Incluye estética unificada (header oscuro + ribbon SVG de 2 filas + paneles ocultables),
parser RS-274X Gerber / Excellon / KiCad PCB, herramientas de edición, escalamiento y
división de placas, y generador de imágenes BMP 1:1 para grabado láser en Rayforge.
"""

import os
import re
import json
import math
import shutil
import zipfile
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox,
    QFileDialog, QMessageBox, QSplitter, QToolButton, QFrame, QCheckBox,
    QTabWidget, QFormLayout, QGroupBox, QDoubleSpinBox, QSpinBox,
    QScrollArea, QGraphicsView, QGraphicsScene, QGraphicsTextItem,
    QGraphicsItem, QInputDialog, QSlider, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QPointF, QRectF, QLineF, QSize, QByteArray
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QIcon, QPixmap, QImage,
    QKeySequence, QShortcut
)
from PyQt6.QtSvg import QSvgRenderer


# =============================================================================
# ICONOS SVG PUROS PARA EL RIBBON (SIN EMOJIS)
# =============================================================================

PCB_SVG_ICONS = {
    "open": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7v10a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-6l-2-2H5a2 2 0 0 0-2 2z"/></svg>',
    "new_pcb": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1.5"/><circle cx="16" cy="16" r="1.5"/><path d="M8 9.5V14h6.5"/></svg>',
    "undo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5v0a5.5 5.5 0 0 1-5.5 5.5H11"/></svg>',
    "redo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 14l5-5-5-5"/><path d="M20 9H9.5A5.5 5.5 0 0 0 4 14.5v0A5.5 5.5 0 0 0 9.5 20H13"/></svg>',
    "panel_left": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/></svg>',
    "panel_right": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="15" y1="3" x2="15" y2="21"/></svg>',
    "measure": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.3 8.7L8.7 21.3c-1 1-2.5 1-3.4 0l-2.6-2.6c-1-1-1-2.5 0-3.4L15.3 2.7c1-1 2.5-1 3.4 0l2.6 2.6c1 1 1 2.5 0 3.4z"/><path d="M7.5 10.5l2 2M10.5 7.5l2 2M13.5 4.5l2 2"/></svg>',
    "zoom_in": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/><line x1="11" y1="8" x2="11" y2="14"/><line x1="8" y1="11" x2="14" y2="11"/></svg>',
    "zoom_out": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/><line x1="8" y1="11" x2="14" y2="11"/></svg>',
    "center": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M3 12h4m10 0h4M12 3v4m0 10v4"/></svg>',
    "grid": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3h18v18H3zM3 9h18M3 15h18M9 3v18M15 3v18"/></svg>',
    "select": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4l7 17 2.5-6.5L20 12 4 4z"/></svg>',
    "trace": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="5" r="2.5"/><polyline points="6.8 17.2 12 12 17.2 6.8"/></svg>',
    "pad": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.5"/></svg>',
    "drill": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="3" x2="12" y2="21"/><line x1="3" y1="12" x2="21" y2="12"/></svg>',
    "rect_edge": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="1"/></svg>',
    "text": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 7 4 4 20 4 20 7"/><line x1="9" y1="20" x2="15" y2="20"/><line x1="12" y1="4" x2="12" y2="20"/></svg>',
    "scale": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
    "rotate": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><polyline points="21 3 21 8 16 8"/></svg>',
    "mirror": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="3" x2="12" y2="21" stroke-dasharray="3 2"/><polygon points="3 7 9 12 3 17"/><polygon points="21 7 15 12 21 17"/></svg>',
    "split": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="2" x2="12" y2="22" stroke-dasharray="3 2"/><rect x="3" y="6" width="6" height="12" rx="1"/><rect x="15" y="6" width="6" height="12" rx="1"/></svg>',
    "laser_bmp": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v6m0 0l-2-2m2 2l2-2"/><rect x="3" y="10" width="18" height="11" rx="2"/><path d="M7 15h4l2-2 2 4 2-2h1"/></svg>',
    "save": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>',
    "back": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>',
}


def _make_svg_icon(svg_key: str, color: str = "#1e293b", size: int = 18) -> QIcon:
    svg_data = PCB_SVG_ICONS.get(svg_key, "")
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
# MODELO DE DATOS VECTORIAL Y OPERACIONES GEOMÉTRICAS DE PCB
# =============================================================================

DEFAULT_LAYER_COLORS = {
    "Top Copper (F.Cu)": "#d4af37",
    "Bottom Copper (B.Cu)": "#e06c4c",
    "Top Silk (F.SilkS)": "#f8fafc",
    "Bottom Silk (B.SilkS)": "#94a3b8",
    "Top Mask (F.Mask)": "#22c55e",
    "Bottom Mask (B.Mask)": "#10b981",
    "Edge Cuts (Borde)": "#facc15",
    "Drill Holes (Perforaciones)": "#38bdf8",
}


def compute_layers_bbox(layers_data: dict, include_layers=None):
    """Calcula (min_x, max_x, min_y, max_y) en mm de las capas indicadas."""
    min_x = min_y = float("inf")
    max_x = max_y = float("-inf")
    has_any = False

    for lname, prims in layers_data.items():
        if include_layers is not None and lname not in include_layers:
            continue
        for p in prims:
            t = p.get("type")
            if t == "line":
                hw = p.get("w", 0.2) * 0.5
                for x, y in ((p["x1"], p["y1"]), (p["x2"], p["y2"])):
                    min_x, max_x = min(min_x, x - hw), max(max_x, x + hw)
                    min_y, max_y = min(min_y, y - hw), max(max_y, y + hw)
                has_any = True
            elif t == "circle":
                r = p.get("d", 1.0) * 0.5
                cx, cy = p["cx"], p["cy"]
                min_x, max_x = min(min_x, cx - r), max(max_x, cx + r)
                min_y, max_y = min(min_y, cy - r), max(max_y, cy + r)
                has_any = True
            elif t == "rect":
                hw, hh = p.get("w", 1.0) * 0.5, p.get("h", 1.0) * 0.5
                cx, cy = p["cx"], p["cy"]
                min_x, max_x = min(min_x, cx - hw), max(max_x, cx + hw)
                min_y, max_y = min(min_y, cy - hh), max(max_y, cy + hh)
                has_any = True
            elif t == "text":
                x, y = p["x"], p["y"]
                sz = p.get("size", 1.5)
                min_x, max_x = min(min_x, x), max(max_x, x + sz * len(p.get("text", "")) * 0.6)
                min_y, max_y = min(min_y, y - sz), max(max_y, y + sz)
                has_any = True

    if not has_any:
        return (0.0, 0.0, 0.0, 0.0)
    return (min_x, max_x, min_y, max_y)


def scale_layers_data(layers_data: dict, target_w: float, target_h: float):
    """Escala todas las primitivas de todas las capas al tamaño exacto (target_w x target_h mm) desde (0, 0)."""
    min_x, max_x, min_y, max_y = compute_layers_bbox(layers_data)
    cur_w = max(1e-4, max_x - min_x)
    cur_h = max(1e-4, max_y - min_y)
    sx = target_w / cur_w
    sy = target_h / cur_h
    s_avg = (sx + sy) * 0.5

    out = {}
    for lname, prims in layers_data.items():
        new_prims = []
        for p in prims:
            np = dict(p)
            t = np["type"]
            if t == "line":
                np["x1"] = (np["x1"] - min_x) * sx
                np["y1"] = (np["y1"] - min_y) * sy
                np["x2"] = (np["x2"] - min_x) * sx
                np["y2"] = (np["y2"] - min_y) * sy
                np["w"] = max(0.05, np.get("w", 0.25) * s_avg)
            elif t == "circle":
                np["cx"] = (np["cx"] - min_x) * sx
                np["cy"] = (np["cy"] - min_y) * sy
                np["d"] = max(0.1, np.get("d", 1.0) * s_avg)
                if "hole" in np and np["hole"] > 0:
                    np["hole"] = np["hole"] * s_avg
            elif t == "rect":
                np["cx"] = (np["cx"] - min_x) * sx
                np["cy"] = (np["cy"] - min_y) * sy
                np["w"] = max(0.1, np.get("w", 1.0) * sx)
                np["h"] = max(0.1, np.get("h", 1.0) * sy)
            elif t == "text":
                np["x"] = (np["x"] - min_x) * sx
                np["y"] = (np["y"] - min_y) * sy
                np["size"] = max(0.4, np.get("size", 1.5) * s_avg)
            new_prims.append(np)
        out[lname] = new_prims
    return out


def normalize_layers_origin(layers_data: dict):
    """Mueve todas las capas para que su esquina superior izquierda quede en (0, 0) mm."""
    min_x, max_x, min_y, max_y = compute_layers_bbox(layers_data)
    if max_x <= min_x and max_y <= min_y:
        return layers_data
    out = {}
    for lname, prims in layers_data.items():
        new_prims = []
        for p in prims:
            np = dict(p)
            t = np["type"]
            if t == "line":
                np["x1"] -= min_x; np["y1"] -= min_y
                np["x2"] -= min_x; np["y2"] -= min_y
            elif t in ("circle", "rect"):
                np["cx"] -= min_x; np["cy"] -= min_y
            elif t == "text":
                np["x"] -= min_x; np["y"] -= min_y
            new_prims.append(np)
        out[lname] = new_prims
    return out


def rotate_layers_90(layers_data: dict):
    """Rota todas las capas 90 grados en sentido horario y normaliza a (0, 0)."""
    out = {}
    for lname, prims in layers_data.items():
        new_prims = []
        for p in prims:
            np = dict(p)
            t = np["type"]
            if t == "line":
                np["x1"], np["y1"] = -p["y1"], p["x1"]
                np["x2"], np["y2"] = -p["y2"], p["x2"]
            elif t == "circle":
                np["cx"], np["cy"] = -p["cy"], p["cx"]
            elif t == "rect":
                np["cx"], np["cy"] = -p["cy"], p["cx"]
                np["w"], np["h"] = p["h"], p["w"]
            elif t == "text":
                np["x"], np["y"] = -p["y"], p["x"]
            new_prims.append(np)
        out[lname] = new_prims
    return normalize_layers_origin(out)


def mirror_layers_x(layers_data: dict):
    """Espeja horizontalmente todas las capas respecto al eje X de la placa."""
    min_x, max_x, _, _ = compute_layers_bbox(layers_data)
    sum_x = min_x + max_x
    out = {}
    for lname, prims in layers_data.items():
        new_prims = []
        for p in prims:
            np = dict(p)
            t = np["type"]
            if t == "line":
                np["x1"] = sum_x - p["x1"]
                np["x2"] = sum_x - p["x2"]
            elif t in ("circle", "rect"):
                np["cx"] = sum_x - p["cx"]
            elif t == "text":
                np["x"] = sum_x - p["x"]
            new_prims.append(np)
        out[lname] = new_prims
    return out


def _clip_segment_by_halfplane(x1, y1, x2, y2, axis: str, cut_pos: float, keep_less: bool):
    """Recorta un segmento 2D contra x <= cut_pos (o >=) / y <= cut_pos (o >=)."""
    v1 = x1 if axis == "x" else y1
    v2 = x2 if axis == "x" else y2
    d1 = (cut_pos - v1) if keep_less else (v1 - cut_pos)
    d2 = (cut_pos - v2) if keep_less else (v2 - cut_pos)
    eps = 1e-6

    if d1 >= -eps and d2 >= -eps:
        return (x1, y1, x2, y2)
    if d1 < -eps and d2 < -eps:
        return None

    denom = d1 - d2
    if abs(denom) < 1e-9:
        return None
    t = d1 / denom
    ix = x1 + (x2 - x1) * t
    iy = y1 + (y2 - y1) * t
    if d1 >= -eps:
        return (x1, y1, ix, iy)
    return (ix, iy, x2, y2)


def split_layers_by_line(layers_data: dict, axis: str, cut_pos: float):
    """
    Divide todas las capas del PCB por una línea vertical (axis='x') u horizontal (axis='y').
    Retorna (part_a, part_b).
    """
    part_a = {}
    part_b = {}

    for lname, prims in layers_data.items():
        pa, pb = [], []
        for p in prims:
            t = p["type"]
            if t == "line":
                sa = _clip_segment_by_halfplane(p["x1"], p["y1"], p["x2"], p["y2"], axis, cut_pos, True)
                sb = _clip_segment_by_halfplane(p["x1"], p["y1"], p["x2"], p["y2"], axis, cut_pos, False)
                if sa:
                    na = dict(p); na["x1"], na["y1"], na["x2"], na["y2"] = sa; pa.append(na)
                if sb:
                    nb = dict(p); nb["x1"], nb["y1"], nb["x2"], nb["y2"] = sb; pb.append(nb)
            elif t in ("circle", "rect"):
                coord = p["cx"] if axis == "x" else p["cy"]
                if coord <= cut_pos:
                    pa.append(dict(p))
                else:
                    pb.append(dict(p))
            elif t == "text":
                coord = p["x"] if axis == "x" else p["y"]
                if coord <= cut_pos:
                    pa.append(dict(p))
                else:
                    pb.append(dict(p))
        part_a[lname] = pa
        part_b[lname] = pb

    return part_a, part_b


# =============================================================================
# GENERADOR DE IMAGEN BMP 1:1 PARA GRABADO LÁSER EN RAYFORGE
# =============================================================================

def render_pcb_to_rayforge_bmp(
    layers_data: dict,
    selected_layers: list,
    dpi: int = 600,
    invert_for_laser: bool = True,
    mirror_x: bool = False,
    margin_mm: float = 2.0,
    kerf_comp_mm: float = 0.0,
    mark_drill_centers: bool = True,
    drill_mark_diam_mm: float = 0.4,
) -> tuple:
    """
    Renderiza las capas seleccionadas de la PCB a un QImage en escala de grises 1:1
    con metadatos exactos de DPI (dotsPerMeter) para Rayforge.
    Retorna (QImage, width_mm, height_mm).
    """
    active = [l for l in selected_layers if layers_data.get(l)]
    if not active:
        return None, 0.0, 0.0

    min_x, max_x, min_y, max_y = compute_layers_bbox(layers_data, include_layers=active)
    w_mm = max(1.0, (max_x - min_x) + 2.0 * margin_mm)
    h_mm = max(1.0, (max_y - min_y) + 2.0 * margin_mm)

    px_per_mm = dpi / 25.4
    w_px = max(16, int(round(w_mm * px_per_mm)))
    h_px = max(16, int(round(h_mm * px_per_mm)))

    # Limitar a tamaño razonable para evitar OOM en placas gigantes a 1200 DPI
    max_dim = 16000
    if w_px > max_dim or h_px > max_dim:
        factor = min(max_dim / w_px, max_dim / h_px)
        w_px = int(w_px * factor)
        h_px = int(h_px * factor)
        px_per_mm *= factor

    img = QImage(w_px, h_px, QImage.Format.Format_Grayscale8)
    dpm = int(round(dpi / 0.0254))
    img.setDotsPerMeterX(dpm)
    img.setDotsPerMeterY(dpm)

    # Polaridad:
    # - invert_for_laser=True (Pintura/Resina en Rayforge): Fondo NEGRO (0 = quemar pintura), Pistas BLANCAS (255 = proteger cobre).
    # - invert_for_laser=False (Positivo/Fotolito): Fondo BLANCO (255), Pistas NEGRAS (0).
    bg_color = QColor(0, 0, 0) if invert_for_laser else QColor(255, 255, 255)
    fg_color = QColor(255, 255, 255) if invert_for_laser else QColor(0, 0, 0)
    hole_color = bg_color

    img.fill(bg_color)
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

    # Transformación a píxeles
    painter.translate(margin_mm * px_per_mm, margin_mm * px_per_mm)
    if mirror_x:
        painter.translate((max_x - min_x) * px_per_mm, 0.0)
        painter.scale(-px_per_mm, px_per_mm)
    else:
        painter.scale(px_per_mm, px_per_mm)
    painter.translate(-min_x, -min_y)

    # 1. Dibujar capas de cobre / serigrafía / bordes primero
    drill_centers = []
    for lname in active:
        is_drill_layer = ("drill" in lname.lower()) or ("perforac" in lname.lower())
        prims = layers_data.get(lname, [])
        if is_drill_layer:
            for p in prims:
                if p["type"] == "circle":
                    drill_centers.append((p["cx"], p["cy"], p.get("d", 0.8)))
            continue

        for p in prims:
            t = p["type"]
            if t == "line":
                w = max(0.05, p.get("w", 0.25) + kerf_comp_mm)
                pen = QPen(fg_color, w, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                painter.setPen(pen)
                painter.drawLine(QPointF(p["x1"], p["y1"]), QPointF(p["x2"], p["y2"]))
            elif t == "circle":
                d = max(0.1, p.get("d", 1.0) + kerf_comp_mm)
                r = d * 0.5
                if p.get("filled", True):
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QBrush(fg_color))
                else:
                    painter.setPen(QPen(fg_color, max(0.1, 0.2 + kerf_comp_mm)))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(QPointF(p["cx"], p["cy"]), r, r)
                hole = p.get("hole", 0.0)
                if hole > 0:
                    drill_centers.append((p["cx"], p["cy"], hole))
            elif t == "rect":
                w = max(0.1, p.get("w", 1.0) + kerf_comp_mm)
                h = max(0.1, p.get("h", 1.0) + kerf_comp_mm)
                if p.get("filled", True):
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QBrush(fg_color))
                else:
                    painter.setPen(QPen(fg_color, max(0.1, 0.2 + kerf_comp_mm)))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(QRectF(p["cx"] - w * 0.5, p["cy"] - h * 0.5, w, h))
            elif t == "text":
                painter.setPen(fg_color)
                f = QFont("Sans Serif", 1)
                f.setPointSizeF(max(0.5, p.get("size", 1.5)))
                painter.setFont(f)
                painter.drawText(QPointF(p["x"], p["y"]), p.get("text", ""))

    # 2. Marcar centros de taladros / vías en color opuesto (guía de taladrado láser)
    if mark_drill_centers and drill_centers:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(hole_color))
        for cx, cy, hd in drill_centers:
            r_mark = min(hd * 0.5, drill_mark_diam_mm * 0.5)
            r_mark = max(0.1, r_mark)
            painter.drawEllipse(QPointF(cx, cy), r_mark, r_mark)

    painter.end()
    return img, w_mm, h_mm


# =============================================================================
# LIENZO VECTORIAL DE PCB (GerberCanvas)
# =============================================================================

class GerberCanvas(QGraphicsView):
    """Lienzo vectorial interactivo en mm para capas PCB Gerber, KiCad y edición."""
    mouse_coords_changed = pyqtSignal(float, float)
    tool_action_triggered = pyqtSignal(float, float)
    item_deleted = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setStyleSheet("QGraphicsView { background-color: #0f3b23; border: 1px solid #313244; }")
        self.setMouseTracking(True)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)

        self.active_tool = "select"   # 'select', 'measure', 'trace', 'pad', 'drill', 'rect_edge', 'text'
        self.show_grid = True
        self.measure_points = []
        self.measure_line = None
        self.measure_text = None

        self.draw_start = None
        self.temp_preview_item = None
        self.split_guide_line = None

    def set_tool(self, tool_name: str):
        self.active_tool = tool_name
        self.measure_points.clear()
        self.draw_start = None
        self._clear_measure_overlays()
        self._clear_temp_preview()
        if tool_name == "select":
            self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
            self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)
            self.setCursor(Qt.CursorShape.CrossCursor)

    def _clear_measure_overlays(self):
        if self.measure_line:
            self.scene.removeItem(self.measure_line)
            self.measure_line = None
        if self.measure_text:
            self.scene.removeItem(self.measure_text)
            self.measure_text = None

    def _clear_temp_preview(self):
        if self.temp_preview_item:
            self.scene.removeItem(self.temp_preview_item)
            self.temp_preview_item = None

    def show_split_guide(self, axis: str, pos: float, bbox: tuple):
        self.clear_split_guide()
        min_x, max_x, min_y, max_y = bbox
        pad = 10.0
        pen = QPen(QColor("#38bdf8"), 0.4, Qt.PenStyle.DashLine)
        if axis == "x":
            self.split_guide_line = self.scene.addLine(pos, min_y - pad, pos, max_y + pad, pen)
        else:
            self.split_guide_line = self.scene.addLine(min_x - pad, pos, max_x + pad, pos, pen)
        self.split_guide_line.setZValue(900)

    def clear_split_guide(self):
        if self.split_guide_line:
            self.scene.removeItem(self.split_guide_line)
            self.split_guide_line = None

    def drawBackground(self, painter: QPainter, rect: QRectF):
        super().drawBackground(painter, rect)
        if not self.show_grid:
            return
        # Cuadrícula métrica adaptativa (1 mm o 5 mm)
        step = 5.0
        left = math.floor(rect.left() / step) * step
        top = math.floor(rect.top() / step) * step

        minor_pen = QPen(QColor(255, 255, 255, 22), 0)
        major_pen = QPen(QColor(255, 255, 255, 48), 0)

        x = left
        while x <= rect.right():
            painter.setPen(major_pen if abs(round(x / 10.0) * 10.0 - x) < 1e-4 else minor_pen)
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            x += step

        y = top
        while y <= rect.bottom():
            painter.setPen(major_pen if abs(round(y / 10.0) * 10.0 - y) < 1e-4 else minor_pen)
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            y += step

    def mousePressEvent(self, event):
        scene_pos = self.mapToScene(event.pos())
        if self.active_tool == "measure" and event.button() == Qt.MouseButton.LeftButton:
            self.measure_points.append(scene_pos)
            if len(self.measure_points) == 2:
                p1, p2 = self.measure_points
                dist_mm = math.hypot(p2.x() - p1.x(), p2.y() - p1.y())
                dist_in = dist_mm / 25.4
                self._clear_measure_overlays()
                pen = QPen(QColor("#f9e2af"), 0.25, Qt.PenStyle.DashLine)
                self.measure_line = self.scene.addLine(QLineF(p1, p2), pen)
                self.measure_line.setZValue(1000)
                self.measure_text = QGraphicsTextItem(f"{dist_mm:.2f} mm ({dist_in:.3f} in)")
                self.measure_text.setDefaultTextColor(QColor("#f9e2af"))
                self.measure_text.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
                self.measure_text.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                self.measure_text.setPos((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
                self.measure_text.setZValue(1001)
                self.scene.addItem(self.measure_text)
                self.measure_points.clear()
            return

        if self.active_tool in ("trace", "rect_edge") and event.button() == Qt.MouseButton.LeftButton:
            if self.draw_start is None:
                self.draw_start = scene_pos
            else:
                self.tool_action_triggered.emit(scene_pos.x(), scene_pos.y())
            return

        if self.active_tool in ("pad", "drill", "text") and event.button() == Qt.MouseButton.LeftButton:
            self.tool_action_triggered.emit(scene_pos.x(), scene_pos.y())
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        scene_pos = self.mapToScene(event.pos())
        self.mouse_coords_changed.emit(scene_pos.x(), scene_pos.y())
        if self.draw_start is not None and self.active_tool in ("trace", "rect_edge"):
            self._clear_temp_preview()
            pen = QPen(QColor("#38bdf8"), 0.3, Qt.PenStyle.DashLine)
            if self.active_tool == "trace":
                self.temp_preview_item = self.scene.addLine(QLineF(self.draw_start, scene_pos), pen)
            else:
                r = QRectF(self.draw_start, scene_pos).normalized()
                self.temp_preview_item = self.scene.addRect(r, pen)
            self.temp_preview_item.setZValue(950)
        super().mouseMoveEvent(event)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        factor = 1.15 if delta > 0 else 1.0 / 1.15
        self.scale(factor, factor)


# =============================================================================
# WIDGET PRINCIPAL: GerberKiCadViewerWidget
# =============================================================================

class GerberKiCadViewerWidget(QWidget):
    """Visor y Editor multicapa completo para KiCad, Gerber y Exportación BMP Rayforge."""
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    LAYER_COLORS = DEFAULT_LAYER_COLORS

    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str,
                 sub_root: str = "laboratorio", parent=None):
        super().__init__(parent)
        self.item_calc = item_calc
        self.project_item = project_item
        self.agenda_path = agenda_path
        self.sub_root = sub_root

        self.calc_id = str(item_calc.get("id", "unknown"))
        item_name = project_item.get("name", "Sin_Nombre").strip()
        safe_name = "".join([c for c in item_name if c.isalnum() or c in (" ", "_", "-", ".")]).strip() or "Sin_Nombre"
        sub_folder = "desarrollo" if sub_root == "laboratorio" else "proyectos"
        self.storage_dir = os.path.join(self.agenda_path, sub_root, sub_folder, safe_name, self.calc_id)

        self.layers_data = {}      # layer_name -> list of primitive dicts
        self.layer_colors = dict(DEFAULT_LAYER_COLORS)
        self.layer_visibility = {} # layer_name -> bool
        self.loaded_layers = {}    # layer_name -> list of QGraphicsItem

        self.undo_stack = []
        self.redo_stack = []
        self._updating_scale = False

        self._setup_ui()
        self._load_content()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ---------------------------------------------------------------------
        # 1. CABECERA OSCURA UNIFICADA (#181825)
        # ---------------------------------------------------------------------
        header_bar = QWidget()
        header_bar.setFixedHeight(44)
        header_bar.setStyleSheet("background-color: #181825; border-bottom: 1px solid #313244;")
        h_lay = QHBoxLayout(header_bar)
        h_lay.setContentsMargins(10, 4, 10, 4)
        h_lay.setSpacing(10)

        btn_back = QPushButton(" Volver")
        btn_back.setIcon(_make_svg_icon("back", "#e2e8f0", 16))
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.setStyleSheet(
            "QPushButton { background-color: #313244; color: #f8fafc; border: 1px solid #45475a; "
            "border-radius: 6px; padding: 5px 12px; font-weight: bold; font-size: 12px; }"
            "QPushButton:hover { background-color: #45475a; }"
        )
        btn_back.clicked.connect(self.close_requested.emit)
        h_lay.addWidget(btn_back)

        title = self.item_calc.get("name", "Sin nombre")
        lbl_title = QLabel(f"Visor y Editor PCB KiCad / Gerber: <b>{title}</b>")
        lbl_title.setStyleSheet("color: #f8fafc; font-size: 13px; border: none;")
        h_lay.addWidget(lbl_title, 1)

        btn_rayforge = QPushButton(" Exportar BMP (Rayforge)")
        btn_rayforge.setIcon(_make_svg_icon("laser_bmp", "#ffffff", 16))
        btn_rayforge.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_rayforge.setStyleSheet(
            "QPushButton { background-color: #d97706; color: #ffffff; border: none; "
            "border-radius: 6px; padding: 6px 12px; font-weight: bold; font-size: 12px; }"
            "QPushButton:hover { background-color: #b45309; }"
        )
        btn_rayforge.clicked.connect(self._export_rayforge_bmp_dialog)
        h_lay.addWidget(btn_rayforge)

        btn_save = QPushButton(" Guardar")
        btn_save.setIcon(_make_svg_icon("save", "#ffffff", 16))
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet(
            "QPushButton { background-color: #27ae60; color: #ffffff; border: none; "
            "border-radius: 6px; padding: 6px 14px; font-weight: bold; font-size: 12px; }"
            "QPushButton:hover { background-color: #219150; }"
        )
        btn_save.clicked.connect(self._save_content)
        h_lay.addWidget(btn_save)
        layout.addWidget(header_bar)

        # ---------------------------------------------------------------------
        # 2. RIBBON DE 2 FILAS CON BOTONES SVG 28x26 px (ESTÉTICA WORD EDITOR)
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
        rib_lay.setContentsMargins(8, 4, 8, 4)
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

        # --- Fila 1: Archivo, Historial, Paneles, Tema, Medir, Zoom ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)
        row1.addWidget(_svg_btn("open", "Cargar Gerber / KiCad (.kicad_pcb) / Excellon (.drl) / ZIP", self._open_file_dialog))
        row1.addWidget(_svg_btn("new_pcb", "Crear Placa PCB Base de Prueba (50×40 mm)", self._create_sample_pcb))
        row1.addWidget(_vsep())

        row1.addWidget(_svg_btn("undo", "Deshacer (Ctrl+Z)", self._undo))
        row1.addWidget(_svg_btn("redo", "Rehacer (Ctrl+Y)", self._redo))
        row1.addWidget(_vsep())

        self.btn_toggle_left = _svg_btn("panel_left", "Mostrar/Ocultar Panel de Capas y Edición", self._toggle_left_panel, checkable=True, checked=True)
        self.btn_toggle_right = _svg_btn("panel_right", "Mostrar/Ocultar Generador BMP Rayforge y Métricas", self._toggle_right_panel, checkable=True, checked=True)
        row1.addWidget(self.btn_toggle_left)
        row1.addWidget(self.btn_toggle_right)
        row1.addWidget(_vsep())

        row1.addWidget(QLabel("Tema PCB:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Verde Clásico (FR4)", "Azul Elegante", "Negro Mate Pro", "Rojo PCB"])
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        row1.addWidget(self.theme_combo)
        row1.addWidget(_vsep())

        row1.addWidget(_svg_btn("zoom_in", "Acercar (Zoom +)", lambda: self.canvas.scale(1.25, 1.25)))
        row1.addWidget(_svg_btn("zoom_out", "Alejar (Zoom -)", lambda: self.canvas.scale(0.8, 0.8)))
        row1.addWidget(_svg_btn("center", "Centrar PCB en Vista", self._fit_pcb_in_view))
        self.btn_grid = _svg_btn("grid", "Mostrar/Ocultar Cuadrícula Métrica", self._toggle_grid, checkable=True, checked=True)
        row1.addWidget(self.btn_grid)
        row1.addStretch()
        rib_lay.addLayout(row1)

        # --- Fila 2: Herramientas de Edición, Escalamiento, División y Rayforge ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)
        self.tool_buttons = {}
        tools_def = [
            ("select", "select", "Seleccionar / Mover Lienzo"),
            ("measure", "measure", "Medir Distancia entre 2 puntos (mm / in)"),
            ("trace", "trace", "Dibujar Pista (clic inicio y fin)"),
            ("pad", "pad", "Agregar Pad Circular"),
            ("drill", "drill", "Agregar Taladro (Perforación)"),
            ("rect_edge", "rect_edge", "Dibujar Borde Rectangular (Edge.Cuts)"),
            ("text", "text", "Agregar Texto en Placa"),
        ]
        for key, icon_k, tip in tools_def:
            b = _svg_btn(icon_k, tip, lambda _, t=key: self._select_tool(t), checkable=True, checked=(key == "select"))
            self.tool_buttons[key] = b
            row2.addWidget(b)

        row2.addWidget(_vsep())
        row2.addWidget(_svg_btn("scale", "Escalar PCB (mm / %)", lambda: self._focus_left_tab(1)))
        row2.addWidget(_svg_btn("rotate", "Rotar PCB 90° Horario", self._apply_rotate_90))
        row2.addWidget(_svg_btn("mirror", "Espejar Horizontalmente (Mirror X)", self._apply_mirror_x))
        row2.addWidget(_svg_btn("split", "Dividir PCB por Línea de Corte", lambda: self._focus_left_tab(2)))
        row2.addWidget(_vsep())

        row2.addWidget(QLabel("Capa Activa:"))
        self.combo_active_layer = QComboBox()
        self.combo_active_layer.addItems(list(DEFAULT_LAYER_COLORS.keys()))
        self.combo_active_layer.setCurrentText("Bottom Copper (B.Cu)")
        row2.addWidget(self.combo_active_layer)
        row2.addStretch()
        rib_lay.addLayout(row2)

        layout.addWidget(ribbon)

        # ---------------------------------------------------------------------
        # 3. ÁREA CENTRAL: [CAPAS / EDICIÓN] | [LIENZO PCB] | [RAYFORGE BMP]
        # ---------------------------------------------------------------------
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)

        self.left_panel = self._build_left_panel()
        self.main_splitter.addWidget(self.left_panel)

        self.canvas = GerberCanvas(self)
        self.canvas.mouse_coords_changed.connect(self._on_mouse_coords)
        self.canvas.tool_action_triggered.connect(self._on_canvas_tool_action)
        self.main_splitter.addWidget(self.canvas)

        self.right_panel = self._build_right_panel()
        self.main_splitter.addWidget(self.right_panel)

        self.main_splitter.setSizes([260, 620, 270])
        layout.addWidget(self.main_splitter, 1)

        # ---------------------------------------------------------------------
        # 4. BARRA DE ESTADO INFERIOR
        # ---------------------------------------------------------------------
        status_bar = QWidget()
        status_bar.setFixedHeight(26)
        status_bar.setStyleSheet("background-color: #1e1e2e; border-top: 1px solid #313244;")
        sb_lay = QHBoxLayout(status_bar)
        sb_lay.setContentsMargins(10, 2, 10, 2)
        self.status_lbl = QLabel("Herramienta: Seleccionar | Listo.")
        self.status_lbl.setStyleSheet("color: #94a3b8; font-size: 11px; border: none;")
        sb_lay.addWidget(self.status_lbl, 1)
        self.coords_lbl = QLabel("X: 0.00 mm  Y: 0.00 mm")
        self.coords_lbl.setStyleSheet("color: #cbd5e1; font-size: 11px; font-weight: bold; border: none;")
        sb_lay.addWidget(self.coords_lbl)
        layout.addWidget(status_bar)

        QShortcut(QKeySequence("Ctrl+Z"), self, activated=self._undo)
        QShortcut(QKeySequence("Ctrl+Y"), self, activated=self._redo)

    def _build_left_panel(self) -> QWidget:
        panel = QWidget()
        panel.setMinimumWidth(235)
        panel.setMaximumWidth(310)
        panel.setStyleSheet(
            "QWidget { background-color: #181825; color: #e2e8f0; font-size: 11px; }"
            "QGroupBox { border: 1px solid #313244; border-radius: 6px; margin-top: 8px; padding-top: 10px; font-weight: bold; color: #93c5fd; }"
            "QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }"
            "QDoubleSpinBox, QSpinBox, QComboBox { background-color: #1e293b; color: #f8fafc; border: 1px solid #475569; border-radius: 4px; padding: 3px 6px; }"
            "QPushButton { background-color: #2563eb; color: #ffffff; border: none; border-radius: 5px; padding: 6px 10px; font-weight: bold; }"
            "QPushButton:hover { background-color: #1d4ed8; }"
            "QTabWidget::pane { border: 1px solid #313244; border-radius: 4px; }"
            "QTabBar::tab { background: #1e1e2e; color: #94a3b8; padding: 6px 8px; border-top-left-radius: 4px; border-top-right-radius: 4px; }"
            "QTabBar::tab:selected { background: #313244; color: #f8fafc; font-weight: bold; }"
        )
        vlay = QVBoxLayout(panel)
        vlay.setContentsMargins(6, 6, 6, 6)

        self.left_tabs = QTabWidget()
        self.left_tabs.currentChanged.connect(self._on_left_tab_changed)

        # --- TAB 0: CAPAS Y PARÁMETROS DE DIBUJO ---
        tab_layers = QWidget()
        tl_lay = QVBoxLayout(tab_layers)
        tl_lay.addWidget(QLabel("<b>Capas del PCB (Visibilidad):</b>"))
        self.layer_checks_container = QWidget()
        self.layer_checks_layout = QVBoxLayout(self.layer_checks_container)
        self.layer_checks_layout.setContentsMargins(2, 2, 2, 2)
        self.layer_checks_layout.setSpacing(4)
        tl_lay.addWidget(self.layer_checks_container)

        gb_draw = QGroupBox("Parámetros de Edición")
        f_draw = QFormLayout(gb_draw)
        self.spin_trace_w = QDoubleSpinBox(); self.spin_trace_w.setRange(0.1, 10.0); self.spin_trace_w.setValue(0.6); self.spin_trace_w.setSingleStep(0.1)
        self.spin_pad_d = QDoubleSpinBox(); self.spin_pad_d.setRange(0.3, 15.0); self.spin_pad_d.setValue(2.0); self.spin_pad_d.setSingleStep(0.2)
        self.spin_drill_d = QDoubleSpinBox(); self.spin_drill_d.setRange(0.2, 10.0); self.spin_drill_d.setValue(0.9); self.spin_drill_d.setSingleStep(0.1)
        f_draw.addRow("Ancho pista (mm):", self.spin_trace_w)
        f_draw.addRow("Diám. pad (mm):", self.spin_pad_d)
        f_draw.addRow("Diám. taladro (mm):", self.spin_drill_d)
        tl_lay.addWidget(gb_draw)
        tl_lay.addStretch()

        # --- TAB 1: ESCALAMIENTO Y TRANSFORMACIÓN ---
        tab_scale = QWidget()
        ts_lay = QVBoxLayout(tab_scale)
        gb_scale = QGroupBox("Escalamiento de PCB")
        f_sc = QFormLayout(gb_scale)
        self.spin_pcb_w = QDoubleSpinBox(); self.spin_pcb_w.setRange(1.0, 2000.0); self.spin_pcb_w.setValue(50.0)
        self.spin_pcb_h = QDoubleSpinBox(); self.spin_pcb_h.setRange(1.0, 2000.0); self.spin_pcb_h.setValue(40.0)
        self.chk_pcb_prop = QCheckBox("Mantener proporción"); self.chk_pcb_prop.setChecked(True)
        self.spin_pcb_w.valueChanged.connect(lambda v: self._on_pcb_dim_edited("w", v))
        self.spin_pcb_h.valueChanged.connect(lambda v: self._on_pcb_dim_edited("h", v))
        self.spin_scale_pct = QDoubleSpinBox(); self.spin_scale_pct.setRange(10.0, 1000.0); self.spin_scale_pct.setValue(100.0)

        btn_apply_dim = QPushButton("Aplicar Medidas (mm)")
        btn_apply_dim.clicked.connect(self._apply_scale_dims)
        btn_apply_pct = QPushButton("Escalar por Porcentaje (%)")
        btn_apply_pct.setStyleSheet("background-color: #0d9488;")
        btn_apply_pct.clicked.connect(self._apply_scale_percent)
        btn_norm_orig = QPushButton("Normalizar Origen a (0, 0)")
        btn_norm_orig.setStyleSheet("background-color: #475569;")
        btn_norm_orig.clicked.connect(self._apply_normalize_origin)

        f_sc.addRow("Ancho X (mm):", self.spin_pcb_w)
        f_sc.addRow("Alto Y (mm):", self.spin_pcb_h)
        f_sc.addRow(self.chk_pcb_prop)
        f_sc.addRow(btn_apply_dim)
        f_sc.addRow("Factor (%):", self.spin_scale_pct)
        f_sc.addRow(btn_apply_pct)
        f_sc.addRow(btn_norm_orig)
        ts_lay.addWidget(gb_scale)
        ts_lay.addStretch()

        # --- TAB 2: DIVISIÓN DE PCB ---
        tab_split = QWidget()
        td_lay = QVBoxLayout(tab_split)
        gb_sp = QGroupBox("Dividir PCB para Grabado / Corte")
        f_sp = QFormLayout(gb_sp)
        self.combo_pcb_split_axis = QComboBox()
        self.combo_pcb_split_axis.addItems(["Corte Vertical (Eje X)", "Corte Horizontal (Eje Y)"])
        self.combo_pcb_split_axis.currentIndexChanged.connect(self._sync_split_range)

        self.spin_pcb_split_pos = QDoubleSpinBox()
        self.spin_pcb_split_pos.setRange(-1000.0, 1000.0)
        self.spin_pcb_split_pos.valueChanged.connect(self._update_split_guide)

        self.spin_pcb_split_gap = QDoubleSpinBox(); self.spin_pcb_split_gap.setRange(0.0, 50.0); self.spin_pcb_split_gap.setValue(6.0)
        self.chk_pcb_split_guide = QCheckBox("Mostrar línea de corte"); self.chk_pcb_split_guide.setChecked(True)
        self.chk_pcb_split_guide.toggled.connect(self._update_split_guide)

        btn_sp_sep = QPushButton("Dividir y Separar Mitades")
        btn_sp_sep.clicked.connect(lambda: self._apply_split_pcb("both"))
        btn_sp_a = QPushButton("Conservar Mitad A (-)")
        btn_sp_a.setStyleSheet("background-color: #475569;")
        btn_sp_a.clicked.connect(lambda: self._apply_split_pcb("keep_a"))
        btn_sp_b = QPushButton("Conservar Mitad B (+)")
        btn_sp_b.setStyleSheet("background-color: #475569;")
        btn_sp_b.clicked.connect(lambda: self._apply_split_pcb("keep_b"))
        btn_sp_bmp = QPushButton("Exportar Mitad A y B (.bmp)")
        btn_sp_bmp.setStyleSheet("background-color: #d97706;")
        btn_sp_bmp.clicked.connect(self._export_split_bmps)

        f_sp.addRow("Dirección:", self.combo_pcb_split_axis)
        f_sp.addRow("Posición (mm):", self.spin_pcb_split_pos)
        f_sp.addRow("Separación (mm):", self.spin_pcb_split_gap)
        f_sp.addRow(self.chk_pcb_split_guide)
        f_sp.addRow(btn_sp_sep)
        f_sp.addRow(btn_sp_a)
        f_sp.addRow(btn_sp_b)
        f_sp.addRow(btn_sp_bmp)
        td_lay.addWidget(gb_sp)
        td_lay.addStretch()

        self.left_tabs.addTab(tab_layers, "Capas")
        self.left_tabs.addTab(tab_scale, "Escalar")
        self.left_tabs.addTab(tab_split, "Dividir")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(self.left_tabs)
        vlay.addWidget(scroll, 1)
        return panel

    def _build_right_panel(self) -> QWidget:
        panel = QWidget()
        panel.setMinimumWidth(240)
        panel.setMaximumWidth(320)
        panel.setStyleSheet(
            "QWidget { background-color: #181825; color: #e2e8f0; font-size: 11px; }"
            "QGroupBox { border: 1px solid #313244; border-radius: 6px; margin-top: 8px; padding-top: 10px; font-weight: bold; color: #fbbf24; }"
            "QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }"
            "QDoubleSpinBox, QSpinBox, QComboBox { background-color: #1e293b; color: #f8fafc; border: 1px solid #475569; border-radius: 4px; padding: 3px 6px; }"
            "QPushButton { background-color: #d97706; color: #ffffff; border: none; border-radius: 5px; padding: 6px 10px; font-weight: bold; }"
            "QPushButton:hover { background-color: #b45309; }"
        )
        vlay = QVBoxLayout(panel)
        vlay.setContentsMargins(8, 8, 8, 8)
        vlay.setSpacing(8)

        # --- Generador BMP Rayforge ---
        gb_rf = QGroupBox("Grabado Láser Rayforge (.BMP 1:1)")
        f_rf = QFormLayout(gb_rf)

        self.combo_rf_dpi = QComboBox()
        self.combo_rf_dpi.addItems(["600 DPI (Estándar)", "1000 DPI (Alta Precisión)", "1200 DPI (SMD Fino)", "300 DPI (Rápido)"])
        self.combo_rf_polarity = QComboBox()
        self.combo_rf_polarity.addItems([
            "Negativo (Pintura: Fondo Negro / Pistas Blancas)",
            "Positivo (Directo: Pistas Negras / Fondo Blanco)"
        ])
        self.chk_rf_mirror = QCheckBox("Espejar X (para cara inferior B.Cu)")
        self.chk_rf_drills = QCheckBox("Marcar centros de taladro con láser"); self.chk_rf_drills.setChecked(True)
        self.spin_rf_margin = QDoubleSpinBox(); self.spin_rf_margin.setRange(0.0, 20.0); self.spin_rf_margin.setValue(2.0)
        self.spin_rf_kerf = QDoubleSpinBox(); self.spin_rf_kerf.setRange(-0.20, 0.50); self.spin_rf_kerf.setValue(0.05); self.spin_rf_kerf.setSingleStep(0.01)

        f_rf.addRow("Resolución:", self.combo_rf_dpi)
        f_rf.addRow("Polaridad:", self.combo_rf_polarity)
        f_rf.addRow(self.chk_rf_mirror)
        f_rf.addRow(self.chk_rf_drills)
        f_rf.addRow("Margen (mm):", self.spin_rf_margin)
        f_rf.addRow("Comp. Kerf (mm):", self.spin_rf_kerf)

        self.lbl_rf_info = QLabel("Salida BMP: —")
        self.lbl_rf_info.setWordWrap(True)
        self.lbl_rf_info.setStyleSheet("color: #93c5fd; font-size: 11px;")
        f_rf.addRow(self.lbl_rf_info)

        btn_preview_bmp = QPushButton("Vista Previa BMP Rayforge")
        btn_preview_bmp.setStyleSheet("background-color: #2563eb;")
        btn_preview_bmp.clicked.connect(self._preview_rayforge_bmp)
        btn_export_bmp = QPushButton("Generar y Guardar .BMP")
        btn_export_bmp.clicked.connect(self._export_rayforge_bmp_dialog)
        f_rf.addRow(btn_preview_bmp)
        f_rf.addRow(btn_export_bmp)
        vlay.addWidget(gb_rf)

        # --- Métricas del PCB ---
        vlay.addWidget(QLabel("<b>Métricas del PCB:</b>"))
        self.pcb_info_lbl = QLabel("Dimensiones: —\nCapas Cargadas: 0\nElementos: 0")
        self.pcb_info_lbl.setWordWrap(True)
        self.pcb_info_lbl.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; padding: 8px; border-radius: 6px;")
        vlay.addWidget(self.pcb_info_lbl)
        vlay.addStretch()

        for w in (self.combo_rf_dpi, self.spin_rf_margin):
            if isinstance(w, QComboBox):
                w.currentIndexChanged.connect(self._update_rayforge_estimate)
            else:
                w.valueChanged.connect(self._update_rayforge_estimate)

        return panel

    # -------------------------------------------------------------------------
    # RENDERIZADO DE CAPAS EN LA ESCENA
    # -------------------------------------------------------------------------

    def _rebuild_scene(self, fit_view: bool = False):
        self.canvas.scene.clear()
        self.canvas.measure_line = None
        self.canvas.measure_text = None
        self.canvas.temp_preview_item = None
        self.canvas.split_guide_line = None
        self.loaded_layers.clear()

        for lname, prims in self.layers_data.items():
            color_hex = self.layer_colors.get(lname, "#a6e3a1")
            qcol = QColor(color_hex)
            visible = self.layer_visibility.get(lname, True)
            items = []

            for p in prims:
                t = p["type"]
                if t == "line":
                    pen = QPen(qcol, max(0.08, p.get("w", 0.25)), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
                    it = self.canvas.scene.addLine(p["x1"], p["y1"], p["x2"], p["y2"], pen)
                elif t == "circle":
                    d = max(0.1, p.get("d", 1.0))
                    r = d * 0.5
                    pen = QPen(qcol, 0.08) if not p.get("filled", True) else QPen(Qt.PenStyle.NoPen)
                    brush = QBrush(qcol) if p.get("filled", True) else QBrush(Qt.BrushStyle.NoBrush)
                    it = self.canvas.scene.addEllipse(p["cx"] - r, p["cy"] - r, d, d, pen, brush)
                elif t == "rect":
                    w, h = max(0.1, p.get("w", 1.0)), max(0.1, p.get("h", 1.0))
                    pen = QPen(qcol, 0.12) if not p.get("filled", True) else QPen(Qt.PenStyle.NoPen)
                    brush = QBrush(qcol) if p.get("filled", True) else QBrush(Qt.BrushStyle.NoBrush)
                    it = self.canvas.scene.addRect(p["cx"] - w * 0.5, p["cy"] - h * 0.5, w, h, pen, brush)
                elif t == "text":
                    it = QGraphicsTextItem(p.get("text", ""))
                    it.setDefaultTextColor(qcol)
                    f = QFont("Sans Serif", 1)
                    f.setPointSizeF(max(0.6, p.get("size", 1.5)))
                    it.setFont(f)
                    it.setPos(p["x"], p["y"])
                    self.canvas.scene.addItem(it)
                else:
                    continue
                it.setVisible(visible)
                items.append(it)

            self.loaded_layers[lname] = items

        self._rebuild_layer_checkboxes()
        self._sync_scale_fields()
        self._sync_split_range()
        self._update_metrics()
        self._update_rayforge_estimate()
        if fit_view:
            self._fit_pcb_in_view()

    def _rebuild_layer_checkboxes(self):
        while self.layer_checks_layout.count():
            child = self.layer_checks_layout.takeAt(0)
            if child and child.widget():
                child.widget().deleteLater()

        for lname in self.layers_data.keys():
            color_hex = self.layer_colors.get(lname, "#a6e3a1")
            chk = QCheckBox(f"{lname} ({len(self.layers_data[lname])})")
            chk.setChecked(self.layer_visibility.get(lname, True))
            chk.setStyleSheet(f"QCheckBox {{ color: {color_hex}; font-weight: bold; }}")
            chk.toggled.connect(lambda vis, ln=lname: self._toggle_layer_visibility(ln, vis))
            self.layer_checks_layout.addWidget(chk)

    def _toggle_layer_visibility(self, layer_name: str, visible: bool):
        self.layer_visibility[layer_name] = visible
        for item in self.loaded_layers.get(layer_name, []):
            item.setVisible(visible)
        self._update_rayforge_estimate()

    def _update_metrics(self):
        min_x, max_x, min_y, max_y = compute_layers_bbox(self.layers_data)
        w = max(0.0, max_x - min_x)
        h = max(0.0, max_y - min_y)
        total_elems = sum(len(v) for v in self.layers_data.values())
        drills = sum(
            1 for ln, prims in self.layers_data.items()
            for p in prims
            if ("drill" in ln.lower() or "perforac" in ln.lower() or p.get("hole", 0) > 0)
        )
        self.pcb_info_lbl.setText(
            f"Dimensiones: {w:.2f} × {h:.2f} mm\n"
            f"Capas Cargadas: {len(self.layers_data)}\n"
            f"Elementos Vectoriales: {total_elems:,}\n"
            f"Perforaciones (Drills): {drills}"
        )

    # -------------------------------------------------------------------------
    # HISTORIAL UNDO / REDO Y ACCIONES DE RIBBON
    # -------------------------------------------------------------------------

    def _push_undo(self):
        snap = json.loads(json.dumps(self.layers_data))
        self.undo_stack.append(snap)
        if len(self.undo_stack) > 25:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def _undo(self):
        if not self.undo_stack:
            return
        self.redo_stack.append(json.loads(json.dumps(self.layers_data)))
        self.layers_data = self.undo_stack.pop()
        self._rebuild_scene()
        self.status_lbl.setText("Deshacer aplicado.")

    def _redo(self):
        if not self.redo_stack:
            return
        self.undo_stack.append(json.loads(json.dumps(self.layers_data)))
        self.layers_data = self.redo_stack.pop()
        self._rebuild_scene()
        self.status_lbl.setText("Rehacer aplicado.")

    def _toggle_left_panel(self, checked: bool):
        self.left_panel.setVisible(checked)

    def _toggle_right_panel(self, checked: bool):
        self.right_panel.setVisible(checked)

    def _toggle_grid(self, checked: bool):
        self.canvas.show_grid = checked
        self.canvas.viewport().update()

    def _on_theme_changed(self, theme_name: str):
        bg_colors = {
            "Verde Clásico (FR4)": "#0f3b23",
            "Azul Elegante": "#1b2d42",
            "Negro Mate Pro": "#181825",
            "Rojo PCB": "#4a1c1c"
        }
        bg = bg_colors.get(theme_name, "#0f3b23")
        self.canvas.setStyleSheet(f"QGraphicsView {{ background-color: {bg}; border: 1px solid #313244; }}")

    def _fit_pcb_in_view(self):
        r = self.canvas.scene.itemsBoundingRect()
        if not r.isEmpty():
            self.canvas.fitInView(r.adjusted(-5, -5, 5, 5), Qt.AspectRatioMode.KeepAspectRatio)

    def _select_tool(self, tool_name: str):
        for k, b in self.tool_buttons.items():
            b.setChecked(k == tool_name)
        self.canvas.set_tool(tool_name)
        self.status_lbl.setText(f"Herramienta activa: {tool_name.upper()}")

    def _on_mouse_coords(self, x: float, y: float):
        self.coords_lbl.setText(f"X: {x:.2f} mm  Y: {y:.2f} mm")

    def _focus_left_tab(self, idx: int):
        if not self.left_panel.isVisible():
            self.left_panel.setVisible(True)
            self.btn_toggle_left.setChecked(True)
        self.left_tabs.setCurrentIndex(idx)

    def _on_left_tab_changed(self, idx: int):
        if not hasattr(self, "canvas"):
            return
        if idx == 2:
            self._update_split_guide()
        else:
            self.canvas.clear_split_guide()

    # -------------------------------------------------------------------------
    # EDICIÓN DIRECTA EN EL LIENZO
    # -------------------------------------------------------------------------

    def _on_canvas_tool_action(self, x: float, y: float):
        tool = self.canvas.active_tool
        layer = self.combo_active_layer.currentText()
        if layer not in self.layers_data:
            self.layers_data[layer] = []
            self.layer_visibility[layer] = True

        if tool == "trace":
            if self.canvas.draw_start is not None:
                p0 = self.canvas.draw_start
                self._push_undo()
                self.layers_data[layer].append({
                    "type": "line", "x1": p0.x(), "y1": p0.y(),
                    "x2": x, "y2": y, "w": self.spin_trace_w.value()
                })
                self.canvas.draw_start = None
                self.canvas._clear_temp_preview()
                self._rebuild_scene()
        elif tool == "rect_edge":
            if self.canvas.draw_start is not None:
                p0 = self.canvas.draw_start
                self._push_undo()
                target_layer = "Edge Cuts (Borde)"
                if target_layer not in self.layers_data:
                    self.layers_data[target_layer] = []
                    self.layer_visibility[target_layer] = True
                x0, x1 = min(p0.x(), x), max(p0.x(), x)
                y0, y1 = min(p0.y(), y), max(p0.y(), y)
                for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
                    self.layers_data[target_layer].append({
                        "type": "line", "x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "w": 0.25
                    })
                self.canvas.draw_start = None
                self.canvas._clear_temp_preview()
                self._rebuild_scene()
        elif tool == "pad":
            self._push_undo()
            self.layers_data[layer].append({
                "type": "circle", "cx": x, "cy": y, "d": self.spin_pad_d.value(),
                "filled": True, "hole": self.spin_drill_d.value()
            })
            self._rebuild_scene()
        elif tool == "drill":
            self._push_undo()
            d_layer = "Drill Holes (Perforaciones)"
            if d_layer not in self.layers_data:
                self.layers_data[d_layer] = []
                self.layer_visibility[d_layer] = True
            self.layers_data[d_layer].append({
                "type": "circle", "cx": x, "cy": y, "d": self.spin_drill_d.value(), "filled": True
            })
            self._rebuild_scene()
        elif tool == "text":
            txt, ok = QInputDialog.getText(self, "Texto en PCB", "Etiqueta:")
            if ok and txt.strip():
                self._push_undo()
                self.layers_data[layer].append({
                    "type": "text", "x": x, "y": y, "text": txt.strip(), "size": 1.8
                })
                self._rebuild_scene()

    # -------------------------------------------------------------------------
    # ESCALAMIENTO, TRANSFORMACIONES Y DIVISIÓN
    # -------------------------------------------------------------------------

    def _sync_scale_fields(self):
        min_x, max_x, min_y, max_y = compute_layers_bbox(self.layers_data)
        w = max(1.0, max_x - min_x)
        h = max(1.0, max_y - min_y)
        self._updating_scale = True
        self.spin_pcb_w.setValue(w)
        self.spin_pcb_h.setValue(h)
        self._updating_scale = False

    def _on_pcb_dim_edited(self, axis: str, val: float):
        if self._updating_scale or not self.chk_pcb_prop.isChecked() or not self.layers_data:
            return
        min_x, max_x, min_y, max_y = compute_layers_bbox(self.layers_data)
        cw = max(1e-4, max_x - min_x)
        ch = max(1e-4, max_y - min_y)
        self._updating_scale = True
        if axis == "w":
            self.spin_pcb_h.setValue(max(1.0, val * (ch / cw)))
        else:
            self.spin_pcb_w.setValue(max(1.0, val * (cw / ch)))
        self._updating_scale = False

    def _apply_scale_dims(self):
        if not self.layers_data:
            return
        self._push_undo()
        self.layers_data = scale_layers_data(self.layers_data, self.spin_pcb_w.value(), self.spin_pcb_h.value())
        self._rebuild_scene(fit_view=True)
        self.status_lbl.setText(f"PCB escalada a {self.spin_pcb_w.value():.2f} × {self.spin_pcb_h.value():.2f} mm.")

    def _apply_scale_percent(self):
        if not self.layers_data:
            return
        min_x, max_x, min_y, max_y = compute_layers_bbox(self.layers_data)
        f = self.spin_scale_pct.value() / 100.0
        self._push_undo()
        self.layers_data = scale_layers_data(self.layers_data, max(1.0, (max_x - min_x) * f), max(1.0, (max_y - min_y) * f))
        self._rebuild_scene(fit_view=True)
        self.status_lbl.setText(f"PCB escalada al {self.spin_scale_pct.value():.1f}%.")

    def _apply_normalize_origin(self):
        if not self.layers_data:
            return
        self._push_undo()
        self.layers_data = normalize_layers_origin(self.layers_data)
        self._rebuild_scene(fit_view=True)

    def _apply_rotate_90(self):
        if not self.layers_data:
            return
        self._push_undo()
        self.layers_data = rotate_layers_90(self.layers_data)
        self._rebuild_scene(fit_view=True)
        self.status_lbl.setText("PCB rotada 90° horario.")

    def _apply_mirror_x(self):
        if not self.layers_data:
            return
        self._push_undo()
        self.layers_data = mirror_layers_x(self.layers_data)
        self._rebuild_scene(fit_view=True)
        self.status_lbl.setText("PCB espejada horizontalmente.")

    def _sync_split_range(self):
        if not self.layers_data:
            return
        min_x, max_x, min_y, max_y = compute_layers_bbox(self.layers_data)
        axis = "x" if self.combo_pcb_split_axis.currentIndex() == 0 else "y"
        lo, hi = (min_x, max_x) if axis == "x" else (min_y, max_y)
        self.spin_pcb_split_pos.blockSignals(True)
        self.spin_pcb_split_pos.setRange(lo + 0.5, max(lo + 1.0, hi - 0.5))
        self.spin_pcb_split_pos.setValue((lo + hi) * 0.5)
        self.spin_pcb_split_pos.blockSignals(False)
        if self.left_tabs.currentIndex() == 2:
            self._update_split_guide()

    def _update_split_guide(self):
        if self.left_tabs.currentIndex() == 2 and self.chk_pcb_split_guide.isChecked() and self.layers_data:
            axis = "x" if self.combo_pcb_split_axis.currentIndex() == 0 else "y"
            self.canvas.show_split_guide(axis, self.spin_pcb_split_pos.value(), compute_layers_bbox(self.layers_data))
        else:
            self.canvas.clear_split_guide()

    def _apply_split_pcb(self, mode: str):
        if not self.layers_data:
            return
        axis = "x" if self.combo_pcb_split_axis.currentIndex() == 0 else "y"
        pos = self.spin_pcb_split_pos.value()
        part_a, part_b = split_layers_by_line(self.layers_data, axis, pos)
        self._push_undo()

        if mode == "keep_a":
            self.layers_data = normalize_layers_origin(part_a)
        elif mode == "keep_b":
            self.layers_data = normalize_layers_origin(part_b)
        else:
            gap = self.spin_pcb_split_gap.value() * 0.5
            merged = {}
            for ln in set(part_a.keys()) | set(part_b.keys()):
                lst = []
                for p in part_a.get(ln, []):
                    np = dict(p)
                    if np["type"] == "line":
                        if axis == "x": np["x1"] -= gap; np["x2"] -= gap
                        else: np["y1"] -= gap; np["y2"] -= gap
                    elif np["type"] in ("circle", "rect"):
                        if axis == "x": np["cx"] -= gap
                        else: np["cy"] -= gap
                    elif np["type"] == "text":
                        if axis == "x": np["x"] -= gap
                        else: np["y"] -= gap
                    lst.append(np)
                for p in part_b.get(ln, []):
                    np = dict(p)
                    if np["type"] == "line":
                        if axis == "x": np["x1"] += gap; np["x2"] += gap
                        else: np["y1"] += gap; np["y2"] += gap
                    elif np["type"] in ("circle", "rect"):
                        if axis == "x": np["cx"] += gap
                        else: np["cy"] += gap
                    elif np["type"] == "text":
                        if axis == "x": np["x"] += gap
                        else: np["y"] += gap
                    lst.append(np)
                merged[ln] = lst
            self.layers_data = merged

        self.canvas.clear_split_guide()
        self._rebuild_scene(fit_view=True)
        self.status_lbl.setText(f"PCB dividida en {axis.upper()}={pos:.2f} mm.")

    # -------------------------------------------------------------------------
    # EXPORTACIÓN BMP PARA RAYFORGE
    # -------------------------------------------------------------------------

    def _get_rayforge_params(self):
        dpi_vals = (600, 1000, 1200, 300)
        dpi = dpi_vals[self.combo_rf_dpi.currentIndex()]
        invert = (self.combo_rf_polarity.currentIndex() == 0)
        selected = [ln for ln, vis in self.layer_visibility.items() if vis and self.layers_data.get(ln)]
        return {
            "selected": selected,
            "dpi": dpi,
            "invert": invert,
            "mirror_x": self.chk_rf_mirror.isChecked(),
            "margin_mm": self.spin_rf_margin.value(),
            "kerf": self.spin_rf_kerf.value(),
            "mark_drills": self.chk_rf_drills.isChecked(),
        }

    def _update_rayforge_estimate(self):
        p = self._get_rayforge_params()
        if not p["selected"]:
            self.lbl_rf_info.setText("Salida BMP: Sin capas visibles.")
            return
        min_x, max_x, min_y, max_y = compute_layers_bbox(self.layers_data, include_layers=p["selected"])
        w_mm = max(1.0, (max_x - min_x) + 2.0 * p["margin_mm"])
        h_mm = max(1.0, (max_y - min_y) + 2.0 * p["margin_mm"])
        w_px = int(round(w_mm * p["dpi"] / 25.4))
        h_px = int(round(h_mm * p["dpi"] / 25.4))
        self.lbl_rf_info.setText(f"Salida BMP 1:1: {w_mm:.1f} × {h_mm:.1f} mm\nResolución: {w_px} × {h_px} px @ {p['dpi']} DPI")

    def _render_rayforge_image(self, custom_layers=None):
        p = self._get_rayforge_params()
        data = custom_layers if custom_layers is not None else self.layers_data
        selected = [ln for ln in p["selected"] if data.get(ln)]
        return render_pcb_to_rayforge_bmp(
            data, selected,
            dpi=p["dpi"],
            invert_for_laser=p["invert"],
            mirror_x=p["mirror_x"],
            margin_mm=p["margin_mm"],
            kerf_comp_mm=p["kerf"],
            mark_drill_centers=p["mark_drills"],
        )

    def _preview_rayforge_bmp(self):
        img, w_mm, h_mm = self._render_rayforge_image()
        if img is None:
            QMessageBox.warning(self, "Aviso", "No hay capas visibles para generar el BMP.")
            return
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Vista Previa BMP Rayforge ({w_mm:.1f} × {h_mm:.1f} mm | {img.width()}×{img.height()} px)")
        dlg.resize(680, 520)
        lay = QVBoxLayout(dlg)
        lbl = QLabel()
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pix = QPixmap.fromImage(img).scaled(640, 440, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        lbl.setPixmap(pix)
        lay.addWidget(lbl, 1)
        btn = QPushButton("Cerrar")
        btn.clicked.connect(dlg.accept)
        lay.addWidget(btn)
        dlg.exec()

    def _export_rayforge_bmp_dialog(self):
        img, w_mm, h_mm = self._render_rayforge_image()
        if img is None:
            QMessageBox.warning(self, "Aviso", "No hay capas visibles para exportar a BMP.")
            return
        default_name = f"{self.item_calc.get('name', 'pcb').replace(' ', '_')}_rayforge.bmp"
        path, _ = QFileDialog.getSaveFileName(self, "Exportar BMP 1:1 para Rayforge", default_name, "Imagen BMP (*.bmp)")
        if path:
            img.save(path, "BMP")
            QMessageBox.information(
                self, "BMP Rayforge Exportado",
                f"Imagen BMP 1:1 guardada correctamente:\n{path}\n\n"
                f"Dimensiones físicas: {w_mm:.2f} × {h_mm:.2f} mm\n"
                f"Resolución: {img.width()} × {img.height()} px"
            )

    def _export_split_bmps(self):
        if not self.layers_data:
            return
        folder = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta para exportar Mitad A y B en BMP")
        if not folder:
            return
        axis = "x" if self.combo_pcb_split_axis.currentIndex() == 0 else "y"
        pos = self.spin_pcb_split_pos.value()
        part_a, part_b = split_layers_by_line(self.layers_data, axis, pos)
        base = self.item_calc.get("name", "pcb").replace(" ", "_")

        img_a, _, _ = self._render_rayforge_image(normalize_layers_origin(part_a))
        img_b, _, _ = self._render_rayforge_image(normalize_layers_origin(part_b))
        saved = []
        if img_a is not None:
            pa = os.path.join(folder, f"{base}_mitadA_rayforge.bmp")
            img_a.save(pa, "BMP")
            saved.append(pa)
        if img_b is not None:
            pb = os.path.join(folder, f"{base}_mitadB_rayforge.bmp")
            img_b.save(pb, "BMP")
            saved.append(pb)
        QMessageBox.information(self, "Exportación Completa", "Archivos BMP exportados:\n" + "\n".join(saved))

    # -------------------------------------------------------------------------
    # GENERADOR DE PLACA DE PRUEBA Y PARSERS KICAD / GERBER / EXCELLON
    # -------------------------------------------------------------------------

    def _create_sample_pcb(self):
        self._push_undo()
        self.layers_data = {
            "Edge Cuts (Borde)": [
                {"type": "line", "x1": 0, "y1": 0, "x2": 50, "y2": 0, "w": 0.25},
                {"type": "line", "x1": 50, "y1": 0, "x2": 50, "y2": 40, "w": 0.25},
                {"type": "line", "x1": 50, "y1": 40, "x2": 0, "y2": 40, "w": 0.25},
                {"type": "line", "x1": 0, "y1": 40, "x2": 0, "y2": 0, "w": 0.25},
            ],
            "Bottom Copper (B.Cu)": [
                {"type": "circle", "cx": 8, "cy": 10, "d": 2.4, "filled": True, "hole": 0.9},
                {"type": "circle", "cx": 8, "cy": 20, "d": 2.4, "filled": True, "hole": 0.9},
                {"type": "circle", "cx": 25, "cy": 10, "d": 2.4, "filled": True, "hole": 0.9},
                {"type": "circle", "cx": 25, "cy": 25, "d": 2.4, "filled": True, "hole": 0.9},
                {"type": "circle", "cx": 42, "cy": 25, "d": 2.8, "filled": True, "hole": 1.1},
                {"type": "line", "x1": 8, "y1": 10, "x2": 25, "y2": 10, "w": 0.8},
                {"type": "line", "x1": 8, "y1": 20, "x2": 18, "y2": 20, "w": 0.8},
                {"type": "line", "x1": 18, "y1": 20, "x2": 25, "y2": 25, "w": 0.8},
                {"type": "line", "x1": 25, "y1": 25, "x2": 42, "y2": 25, "w": 1.0},
            ],
            "Drill Holes (Perforaciones)": [
                {"type": "circle", "cx": 8, "cy": 10, "d": 0.9, "filled": True},
                {"type": "circle", "cx": 8, "cy": 20, "d": 0.9, "filled": True},
                {"type": "circle", "cx": 25, "cy": 10, "d": 0.9, "filled": True},
                {"type": "circle", "cx": 25, "cy": 25, "d": 0.9, "filled": True},
                {"type": "circle", "cx": 42, "cy": 25, "d": 1.1, "filled": True},
                {"type": "circle", "cx": 4, "cy": 4, "d": 3.0, "filled": True},
                {"type": "circle", "cx": 46, "cy": 4, "d": 3.0, "filled": True},
                {"type": "circle", "cx": 4, "cy": 36, "d": 3.0, "filled": True},
                {"type": "circle", "cx": 46, "cy": 36, "d": 3.0, "filled": True},
            ],
        }
        for k in self.layers_data:
            self.layer_visibility[k] = True
        self._rebuild_scene(fit_view=True)
        self.status_lbl.setText("Placa PCB base 50×40 mm creada.")

    def _open_file_dialog(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir Proyecto Gerber / KiCad", "",
            "Archivos PCB (*.gbr *.gtl *.gbl *.gts *.gbs *.gto *.gbo *.gm1 *.gko *.kicad_pcb *.drl *.zip)"
        )
        if path:
            self._process_file(path)

    def _process_file(self, file_path: str):
        ext = os.path.splitext(file_path)[1].lower()
        self.layers_data.clear()
        self.layer_visibility.clear()
        self.undo_stack.clear()
        self.redo_stack.clear()

        if ext == ".zip":
            self._parse_gerber_zip(file_path)
        elif ext == ".kicad_pcb":
            self._parse_kicad_pcb(file_path)
        elif ext == ".drl":
            self._parse_excellon_drill(file_path)
        else:
            self._parse_single_gerber(file_path)

        self._rebuild_scene(fit_view=True)
        self._save_imported_file(file_path)

    def _classify_gerber_layer(self, fname: str) -> str:
        low = fname.lower()
        if low.endswith(".gtl") or "f_cu" in low or "f.cu" in low or "top" in low and "cu" in low:
            return "Top Copper (F.Cu)"
        if low.endswith(".gbl") or "b_cu" in low or "b.cu" in low or "bot" in low and "cu" in low:
            return "Bottom Copper (B.Cu)"
        if low.endswith(".gto") or "f_silks" in low or "f.silks" in low:
            return "Top Silk (F.SilkS)"
        if low.endswith(".gbo") or "b_silks" in low or "b.silks" in low:
            return "Bottom Silk (B.SilkS)"
        if low.endswith(".gts") or "f_mask" in low or "f.mask" in low:
            return "Top Mask (F.Mask)"
        if low.endswith(".gbs") or "b_mask" in low or "b.mask" in low:
            return "Bottom Mask (B.Mask)"
        if low.endswith((".gm1", ".gko")) or "edge" in low or "outline" in low:
            return "Edge Cuts (Borde)"
        if low.endswith(".drl") or "drill" in low:
            return "Drill Holes (Perforaciones)"
        return os.path.basename(fname)

    def _parse_kicad_pcb(self, file_path: str):
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            top_cu, bot_cu, edge, drills = [], [], [], []
            for m in re.finditer(
                r'\(segment\s+\(start\s+([\d.-]+)\s+([\d.-]+)\)\s+\(end\s+([\d.-]+)\s+([\d.-]+)\)\s+\(width\s+([\d.-]+)\)\s+\(layer\s+"?([^"\s\)]+)"?\)',
                content
            ):
                x1, y1, x2, y2, w, layer = float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5)), m.group(6)
                prim = {"type": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "w": w}
                if "F.Cu" in layer:
                    top_cu.append(prim)
                else:
                    bot_cu.append(prim)

            for m in re.finditer(r'\(via\s+\(at\s+([\d.-]+)\s+([\d.-]+)\)\s+\(size\s+([\d.-]+)\)\s+\(drill\s+([\d.-]+)\)', content):
                vx, vy, vsz, vdr = float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4))
                top_cu.append({"type": "circle", "cx": vx, "cy": vy, "d": vsz, "filled": True, "hole": vdr})
                bot_cu.append({"type": "circle", "cx": vx, "cy": vy, "d": vsz, "filled": True, "hole": vdr})
                drills.append({"type": "circle", "cx": vx, "cy": vy, "d": vdr, "filled": True})

            for m in re.finditer(r'\(gr_line\s+\(start\s+([\d.-]+)\s+([\d.-]+)\)\s+\(end\s+([\d.-]+)\s+([\d.-]+)\).*?\(layer\s+"?Edge\.Cuts"?\)', content):
                edge.append({"type": "line", "x1": float(m.group(1)), "y1": float(m.group(2)), "x2": float(m.group(3)), "y2": float(m.group(4)), "w": 0.2})

            for m in re.finditer(r'\(gr_rect\s+\(start\s+([\d.-]+)\s+([\d.-]+)\)\s+\(end\s+([\d.-]+)\s+([\d.-]+)\).*?\(layer\s+"?Edge\.Cuts"?\)', content):
                x0, y0, x1, y1 = float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4))
                edge.extend([
                    {"type": "line", "x1": x0, "y1": y0, "x2": x1, "y2": y0, "w": 0.2},
                    {"type": "line", "x1": x1, "y1": y0, "x2": x1, "y2": y1, "w": 0.2},
                    {"type": "line", "x1": x1, "y1": y1, "x2": x0, "y2": y1, "w": 0.2},
                    {"type": "line", "x1": x0, "y1": y1, "x2": x0, "y2": y0, "w": 0.2},
                ])

            if top_cu: self.layers_data["Top Copper (F.Cu)"] = top_cu
            if bot_cu: self.layers_data["Bottom Copper (B.Cu)"] = bot_cu
            if edge: self.layers_data["Edge Cuts (Borde)"] = edge
            if drills: self.layers_data["Drill Holes (Perforaciones)"] = drills
            for k in self.layers_data:
                self.layer_visibility[k] = True
        except Exception as e:
            print(f"Error parsing KiCad PCB: {e}")

    def _parse_excellon_drill(self, file_path: str):
        drills = []
        tools = {}
        cur_diam = 0.8
        unit_scale = 1.0  # mm por defecto
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            for line in lines:
                s = line.strip().upper()
                if not s or s.startswith(";"):
                    continue
                if "INCH" in s:
                    unit_scale = 25.4
                elif "METRIC" in s:
                    unit_scale = 1.0
                m_tool = re.match(r"^(T\d+)C([\d.]+)", s)
                if m_tool:
                    tools[m_tool.group(1)] = float(m_tool.group(2)) * unit_scale
                    continue
                if s.startswith("T") and s in tools:
                    cur_diam = tools[s]
                    continue
                mx = re.search(r"X([+-]?[\d.]+)", s)
                my = re.search(r"Y([+-]?[\d.]+)", s)
                if mx and my:
                    vx = float(mx.group(1))
                    vy = float(my.group(1))
                    if "." not in mx.group(1):
                        vx *= (0.001 if unit_scale == 1.0 else 0.0001)
                    if "." not in my.group(1):
                        vy *= (0.001 if unit_scale == 1.0 else 0.0001)
                    drills.append({"type": "circle", "cx": vx * unit_scale, "cy": vy * unit_scale, "d": cur_diam, "filled": True})
        except Exception as e:
            print(f"Error parsing Excellon drill: {e}")

        if drills:
            self.layers_data["Drill Holes (Perforaciones)"] = drills
            self.layer_visibility["Drill Holes (Perforaciones)"] = True

    def _parse_gerber_zip(self, zip_path: str):
        try:
            self._ensure_storage_dir()
            with zipfile.ZipFile(zip_path, "r") as z:
                for fname in z.namelist():
                    if fname.endswith("/"):
                        continue
                    ext = os.path.splitext(fname)[1].lower()
                    if ext in (".gbr", ".gtl", ".gbl", ".gts", ".gbs", ".gto", ".gbo", ".gm1", ".gko", ".drl", ".txt", ".pho"):
                        tmp_dest = os.path.join(self.storage_dir, os.path.basename(fname))
                        with z.open(fname) as src, open(tmp_dest, "wb") as dst:
                            shutil.copyfileobj(src, dst)
                        if ext == ".drl":
                            self._parse_excellon_drill(tmp_dest)
                        else:
                            self._parse_single_gerber(tmp_dest)
        except Exception as e:
            print(f"Error parsing Gerber ZIP: {e}")

    def _parse_single_gerber(self, file_path: str):
        layer_name = self._classify_gerber_layer(os.path.basename(file_path))
        prims = self._parse_gerber_content(file_path)
        if prims:
            self.layers_data.setdefault(layer_name, []).extend(prims)
            self.layer_visibility[layer_name] = True

    def _parse_gerber_content(self, file_path: str):
        prims = []
        unit_scale = 1.0     # 1.0 = mm, 25.4 = inch
        dec_digits = 4
        apertures = {}       # code -> ('C'|'R'|'O', w, h)
        cur_ap = ("C", 0.25, 0.25)
        cur_x = cur_y = 0.0

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            for line in lines:
                s = line.strip()
                if not s:
                    continue
                if "%MOIN" in s:
                    unit_scale = 25.4
                elif "%MOMM" in s:
                    unit_scale = 1.0

                m_fs = re.search(r"%FSLAX\d(\d)Y\d(\d)", s)
                if m_fs:
                    dec_digits = int(m_fs.group(1))

                # Definición de apertura: %ADD10C,0.500*% o %ADD11R,1.2X0.8*%
                m_ad = re.search(r"%ADD(\d+)([CRO]),([^*]+)", s)
                if m_ad:
                    code = f"D{m_ad.group(1)}"
                    shape = m_ad.group(2)
                    params = [float(x) * unit_scale for x in re.split(r"[Xx]", m_ad.group(3)) if x]
                    w = params[0] if params else 0.3
                    h = params[1] if len(params) > 1 else w
                    apertures[code] = (shape, w, h)
                    continue

                # Selección de apertura D10* .. D999*
                m_sel = re.match(r"^(D\d+)\*?$", s)
                if m_sel and m_sel.group(1) in apertures:
                    cur_ap = apertures[m_sel.group(1)]
                    continue

                if s.startswith("%") or s.startswith("G04"):
                    continue

                # Coordenadas y comando D01/D02/D03
                mx = re.search(r"X([+-]?\d+)", s)
                my = re.search(r"Y([+-]?\d+)", s)
                div = 10.0 ** dec_digits
                nx = (float(mx.group(1)) / div) * unit_scale if mx else cur_x
                ny = (float(my.group(1)) / div) * unit_scale if my else cur_y

                if "D01" in s:
                    prims.append({"type": "line", "x1": cur_x, "y1": cur_y, "x2": nx, "y2": ny, "w": max(0.08, cur_ap[1])})
                elif "D03" in s:
                    shape, aw, ah = cur_ap
                    if shape == "R":
                        prims.append({"type": "rect", "cx": nx, "cy": ny, "w": aw, "h": ah, "filled": True})
                    else:
                        prims.append({"type": "circle", "cx": nx, "cy": ny, "d": aw, "filled": True})

                if mx or my:
                    cur_x, cur_y = nx, ny
        except Exception as e:
            print(f"Error parsing gerber content: {e}")

        return prims

    # -------------------------------------------------------------------------
    # PERSISTENCIA EN PROYECTO
    # -------------------------------------------------------------------------

    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir, exist_ok=True)

    def _save_imported_file(self, source_path: str):
        self._ensure_storage_dir()
        try:
            dest = os.path.join(self.storage_dir, os.path.basename(source_path))
            if os.path.abspath(source_path) != os.path.abspath(dest):
                shutil.copy2(source_path, dest)
        except Exception as e:
            print(f"Error saving PCB file: {e}")

    def _load_content(self):
        if not os.path.exists(self.storage_dir):
            return
        json_path = os.path.join(self.storage_dir, "pcb_project.json")
        if os.path.exists(json_path):
            try:
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.layers_data = data.get("layers", {})
                self.layer_visibility = {k: True for k in self.layers_data}
                self._rebuild_scene(fit_view=True)
                return
            except Exception as e:
                print(f"Error loading pcb_project.json: {e}")

        for fname in os.listdir(self.storage_dir):
            ext = os.path.splitext(fname)[1].lower()
            if ext in (".kicad_pcb", ".gbr", ".drl", ".zip"):
                self._process_file(os.path.join(self.storage_dir, fname))
                break

    def _save_content(self):
        self._ensure_storage_dir()
        if self.layers_data:
            json_path = os.path.join(self.storage_dir, "pcb_project.json")
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump({"layers": self.layers_data}, f, indent=2)
        QMessageBox.information(self, "Éxito", "Proyecto KiCad / Gerber guardado correctamente.")
        self.saved.emit()
