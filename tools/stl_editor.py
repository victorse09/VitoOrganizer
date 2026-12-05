# -*- coding: utf-8 -*-
"""
Motor compartido del Visor y Editor CAD 3D STL / G-Code para VitoOrganizer.
Incluye estética unificada (header oscuro + ribbon SVG de 2 filas + paneles ocultables),
renderizador 3D con cama de impresión, iluminación CAD y herramientas paramétricas
para modificar cajas y gabinetes (redimensionar, dividir para imprimir, aperturas
circulares/rectangulares, pestañas de sujeción y pilares/puntos para tornillos).
"""

import os
import math
import struct
import shutil
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox,
    QSlider, QTextEdit, QFileDialog, QMessageBox, QSplitter, QToolButton,
    QFrame, QScrollArea, QDoubleSpinBox, QSpinBox, QCheckBox, QTabWidget,
    QFormLayout, QGroupBox, QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QPointF, QRectF, QSize, QByteArray
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QPolygonF, QIcon, QPixmap,
    QKeySequence, QShortcut, QLinearGradient
)
from PyQt6.QtSvg import QSvgRenderer


# =============================================================================
# ICONOS SVG PUROS PARA EL RIBBON (SIN EMOJIS)
# =============================================================================

STL_SVG_ICONS = {
    "open": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7v10a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-6l-2-2H5a2 2 0 0 0-2 2z"/></svg>',
    "box_new": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>',
    "undo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5v0a5.5 5.5 0 0 1-5.5 5.5H11"/></svg>',
    "redo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 14l5-5-5-5"/><path d="M20 9H9.5A5.5 5.5 0 0 0 4 14.5v0A5.5 5.5 0 0 0 9.5 20H13"/></svg>',
    "panel_cad": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/></svg>',
    "panel_info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="15" y1="3" x2="15" y2="21"/></svg>',
    "view_iso": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 21 7 21 17 12 22 3 17 3 7 12 2"/><line x1="12" y1="22" x2="12" y2="12"/><line x1="21" y1="7" x2="12" y2="12"/><line x1="3" y1="7" x2="12" y2="12"/></svg>',
    "view_top": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2"/><circle cx="12" cy="12" r="3"/></svg>',
    "view_front": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="6" width="16" height="12" rx="1"/><line x1="4" y1="12" x2="20" y2="12"/></svg>',
    "view_side": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="4" width="12" height="16" rx="1"/><line x1="12" y1="4" x2="12" y2="20"/></svg>',
    "center": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M3 12h4m10 0h4M12 3v4m0 10v4"/></svg>',
    "grid": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3h18v18H3zM3 9h18M3 15h18M9 3v18M15 3v18"/></svg>',
    "resize": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
    "split": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="2" x2="12" y2="22" stroke-dasharray="3 2"/><rect x="3" y="6" width="6" height="12" rx="1"/><rect x="15" y="6" width="6" height="12" rx="1"/></svg>',
    "cutout_rect": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><rect x="8" y="8" width="8" height="8"/></svg>',
    "cutout_circ": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="12" cy="12" r="4"/></svg>',
    "tabs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="5" width="12" height="14" rx="1"/><path d="M2 10h4v4H2zM18 10h4v4h-4z"/></svg>',
    "screw_post": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/></svg>',
    "rotate_x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><polyline points="21 3 21 8 16 8"/></svg>',
    "drop_bed": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v12m0 0l-4-4m4 4l4-4"/><line x1="4" y1="20" x2="20" y2="20"/></svg>',
    "export": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    "save": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>',
    "back": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>',
}


def _make_svg_icon(svg_key: str, color: str = "#1e293b", size: int = 18) -> QIcon:
    svg_data = STL_SVG_ICONS.get(svg_key, "")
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
# MOTOR GEOMÉTRICO STL PARA GABINETES Y CAJAS
# =============================================================================

def compute_normal(v1, v2, v3):
    ux, uy, uz = v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]
    vx, vy, vz = v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    length = math.sqrt(nx * nx + ny * ny + nz * nz)
    if length < 1e-12:
        return (0.0, 0.0, 1.0)
    return (nx / length, ny / length, nz / length)


def compute_bbox(facets):
    if not facets:
        return (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    min_x = min_y = min_z = float('inf')
    max_x = max_y = max_z = float('-inf')
    for _, v1, v2, v3 in facets:
        for x, y, z in (v1, v2, v3):
            if x < min_x: min_x = x
            if x > max_x: max_x = x
            if y < min_y: min_y = y
            if y > max_y: max_y = y
            if z < min_z: min_z = z
            if z > max_z: max_z = z
    return (min_x, max_x, min_y, max_y, min_z, max_z)


def _add_tri(facets, v1, v2, v3):
    # Evitar triángulos degenerados
    ux, uy, uz = v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]
    vx, vy, vz = v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2]
    cx = uy * vz - uz * vy
    cy = uz * vx - ux * vz
    cz = ux * vy - uy * vx
    if cx * cx + cy * cy + cz * cz < 1e-14:
        return
    facets.append((compute_normal(v1, v2, v3), v1, v2, v3))


def _add_quad(facets, v1, v2, v3, v4):
    _add_tri(facets, v1, v2, v3)
    _add_tri(facets, v1, v3, v4)


def make_box_facets(x0, x1, y0, y1, z0, z1):
    """Genera un prisma rectangular sólido con normales hacia afuera."""
    f = []
    # Inferior (z0) - normal -Z
    _add_quad(f, (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0))
    # Superior (z1) - normal +Z
    _add_quad(f, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
    # Frontal (y0) - normal -Y
    _add_quad(f, (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
    # Trasera (y1) - normal +Y
    _add_quad(f, (x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1))
    # Izquierda (x0) - normal -X
    _add_quad(f, (x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1))
    # Derecha (x1) - normal +X
    _add_quad(f, (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))
    return f


def make_hollow_tube_facets(cx, cy, z0, z1, r_outer, r_inner, segments=24):
    """Genera un cilindro hueco (pilar de tornillo o anillo de pestaña)."""
    f = []
    r_inner = max(0.05, min(r_inner, r_outer - 0.1))
    for i in range(segments):
        a0 = 2.0 * math.pi * i / segments
        a1 = 2.0 * math.pi * ((i + 1) % segments) / segments
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)

        ox0, oy0 = cx + r_outer * c0, cy + r_outer * s0
        ox1, oy1 = cx + r_outer * c1, cy + r_outer * s1
        ix0, iy0 = cx + r_inner * c0, cy + r_inner * s0
        ix1, iy1 = cx + r_inner * c1, cy + r_inner * s1

        # Pared exterior (+radial)
        _add_quad(f, (ox0, oy0, z0), (ox1, oy1, z0), (ox1, oy1, z1), (ox0, oy0, z1))
        # Pared interior (-radial)
        _add_quad(f, (ix1, iy1, z0), (ix0, iy0, z0), (ix0, iy0, z1), (ix1, iy1, z1))
        # Tapa superior (+Z)
        _add_quad(f, (ix0, iy0, z1), (ox0, oy0, z1), (ox1, oy1, z1), (ix1, iy1, z1))
        # Tapa inferior (-Z)
        _add_quad(f, (ox0, oy0, z0), (ix0, iy0, z0), (ix1, iy1, z0), (ox1, oy1, z0))
    return f


def make_mounting_tab_facets(x0, x1, y0, y1, z0, z1, hole_cx, hole_cy, hole_r, segments=20):
    """Genera una pestaña rectangular con perforación circular central real."""
    f = []
    # Limitar radio para que quepa dentro del rectángulo
    max_rx = max(0.2, min(abs(hole_cx - x0), abs(x1 - hole_cx)) - 0.2)
    max_ry = max(0.2, min(abs(hole_cy - y0), abs(y1 - hole_cy)) - 0.2)
    r = min(hole_r, max_rx, max_ry)

    # Paredes exteriores de la pestaña
    _add_quad(f, (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
    _add_quad(f, (x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1))
    _add_quad(f, (x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1))
    _add_quad(f, (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))

    # Conectar el círculo interior con el perímetro rectangular en Z1 y Z0
    for i in range(segments):
        a0 = 2.0 * math.pi * i / segments
        a1 = 2.0 * math.pi * ((i + 1) % segments) / segments
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)

        ix0, iy0 = hole_cx + r * c0, hole_cy + r * s0
        ix1, iy1 = hole_cx + r * c1, hole_cy + r * s1

        # Proyectar rayos al borde del rectángulo [x0,x1] x [y0,y1]
        def _ray_to_rect(c, s):
            tx = ((x1 - hole_cx) / c) if c > 1e-6 else (((x0 - hole_cx) / c) if c < -1e-6 else 1e9)
            ty = ((y1 - hole_cy) / s) if s > 1e-6 else (((y0 - hole_cy) / s) if s < -1e-6 else 1e9)
            t = min(tx, ty)
            return (hole_cx + t * c, hole_cy + t * s)

        bx0, by0 = _ray_to_rect(c0, s0)
        bx1, by1 = _ray_to_rect(c1, s1)

        # Pared interna del agujero
        _add_quad(f, (ix1, iy1, z0), (ix0, iy0, z0), (ix0, iy0, z1), (ix1, iy1, z1))
        # Anillo superior
        _add_quad(f, (ix0, iy0, z1), (bx0, by0, z1), (bx1, by1, z1), (ix1, iy1, z1))
        # Anillo inferior
        _add_quad(f, (bx0, by0, z0), (ix0, iy0, z0), (ix1, iy1, z0), (bx1, by1, z0))

    return f


def generate_enclosure_mesh(width_x, depth_y, height_z, wall_t=2.5,
                            add_lid=False, add_posts=True, add_tabs=False,
                            post_od=7.0, post_id=2.8, tab_w=14.0, tab_ext=10.0, tab_hole_d=3.4):
    """Genera una caja/gabinete electrónico paramétrico centrado en XY con base en Z=0."""
    facets = []
    hx = width_x / 2.0
    hy = depth_y / 2.0
    wt = max(0.8, min(wall_t, min(width_x, depth_y) / 4.0))

    # Base de la caja (Z: 0 -> wt)
    facets.extend(make_box_facets(-hx, hx, -hy, hy, 0.0, wt))
    # Pared frontal (Y: -hy -> -hy + wt, Z: wt -> height_z)
    facets.extend(make_box_facets(-hx, hx, -hy, -hy + wt, wt, height_z))
    # Pared trasera (Y: hy - wt -> hy, Z: wt -> height_z)
    facets.extend(make_box_facets(-hx, hx, hy - wt, hy, wt, height_z))
    # Pared izquierda (X: -hx -> -hx + wt, Y entre paredes frontal/trasera)
    facets.extend(make_box_facets(-hx, -hx + wt, -hy + wt, hy - wt, wt, height_z))
    # Pared derecha (X: hx - wt -> hx)
    facets.extend(make_box_facets(hx - wt, hx, -hy + wt, hy - wt, wt, height_z))

    # 4 pilares internos para tornillos
    if add_posts:
        r_out = post_od / 2.0
        r_in = post_id / 2.0
        offset_x = hx - wt - r_out - 0.5
        offset_y = hy - wt - r_out - 0.5
        post_h = max(wt + 2.0, height_z - 1.5)
        if offset_x > 2.0 and offset_y > 2.0:
            for sx in (-1.0, 1.0):
                for sy in (-1.0, 1.0):
                    facets.extend(make_hollow_tube_facets(
                        sx * offset_x, sy * offset_y, wt, post_h, r_out, r_in, segments=20
                    ))

    # Pestañas externas de montaje en Z=0..wt
    if add_tabs:
        tab_t = max(2.0, wt)
        r_hole = tab_hole_d / 2.0
        y_off = max(0.0, min(hy - tab_w / 2.0, hy * 0.55))
        for sy in (-1.0, 1.0) if hy > tab_w * 1.4 else (0.0,):
            cy = sy * y_off
            # Pestaña izquierda
            facets.extend(make_mounting_tab_facets(
                -hx - tab_ext, -hx, cy - tab_w / 2.0, cy + tab_w / 2.0,
                0.0, tab_t, -hx - tab_ext / 2.0, cy, r_hole
            ))
            # Pestaña derecha
            facets.extend(make_mounting_tab_facets(
                hx, hx + tab_ext, cy - tab_w / 2.0, cy + tab_w / 2.0,
                0.0, tab_t, hx + tab_ext / 2.0, cy, r_hole
            ))

    # Tapa opcional ubicada a la derecha de la caja (+X)
    if add_lid:
        lid_x0 = hx + (tab_ext if add_tabs else 0.0) + 12.0
        lid_x1 = lid_x0 + width_x
        facets.extend(make_box_facets(lid_x0, lid_x1, -hy, hy, 0.0, wt))
        # Labio interior de encaje
        lip_t = max(1.2, wt * 0.6)
        tol = 0.3
        ix0, ix1 = lid_x0 + wt + tol, lid_x1 - wt - tol
        iy0, iy1 = -hy + wt + tol, hy - wt - tol
        if ix1 - ix0 > lip_t * 3 and iy1 - iy0 > lip_t * 3:
            facets.extend(make_box_facets(ix0, ix1, iy0, iy0 + lip_t, wt, wt + 2.5))
            facets.extend(make_box_facets(ix0, ix1, iy1 - lip_t, iy1, wt, wt + 2.5))
            facets.extend(make_box_facets(ix0, ix0 + lip_t, iy0 + lip_t, iy1 - lip_t, wt, wt + 2.5))
            facets.extend(make_box_facets(ix1 - lip_t, ix1, iy0 + lip_t, iy1 - lip_t, wt, wt + 2.5))

    return facets


def resize_mesh(facets, target_x: float, target_y: float, target_z: float):
    """Redimensiona la malla a las dimensiones exactas (mm), manteniendo base en Z=0 y centro XY=0."""
    if not facets:
        return []
    min_x, max_x, min_y, max_y, min_z, max_z = compute_bbox(facets)
    cur_x = max(1e-6, max_x - min_x)
    cur_y = max(1e-6, max_y - min_y)
    cur_z = max(1e-6, max_z - min_z)

    sx = target_x / cur_x
    sy = target_y / cur_y
    sz = target_z / cur_z
    cx = (min_x + max_x) * 0.5
    cy = (min_y + max_y) * 0.5

    def _xform(v):
        return ((v[0] - cx) * sx, (v[1] - cy) * sy, (v[2] - min_z) * sz)

    out = []
    for _, v1, v2, v3 in facets:
        nv1, nv2, nv3 = _xform(v1), _xform(v2), _xform(v3)
        _add_tri(out, nv1, nv2, nv3)
    return out


def rotate_mesh_90(facets, axis: str):
    """Rota la malla 90 grados alrededor de 'x', 'y' o 'z' y la asienta en Z=0."""
    if not facets:
        return []

    def _rot(v):
        x, y, z = v
        if axis == 'x':
            return (x, -z, y)
        elif axis == 'y':
            return (z, y, -x)
        else:
            return (-y, x, z)

    rotated = []
    for _, v1, v2, v3 in facets:
        _add_tri(rotated, _rot(v1), _rot(v2), _rot(v3))
    return align_mesh_to_bed(rotated)


def align_mesh_to_bed(facets):
    """Centra XY en (0, 0) y asienta la base mínima en Z = 0."""
    if not facets:
        return []
    min_x, max_x, min_y, max_y, min_z, _ = compute_bbox(facets)
    cx = (min_x + max_x) * 0.5
    cy = (min_y + max_y) * 0.5
    out = []
    for n, v1, v2, v3 in facets:
        out.append((
            n,
            (v1[0] - cx, v1[1] - cy, v1[2] - min_z),
            (v2[0] - cx, v2[1] - cy, v2[2] - min_z),
            (v3[0] - cx, v3[1] - cy, v3[2] - min_z),
        ))
    return out


def _interp_v(a, b, t):
    return (
        a[0] + (b[0] - a[0]) * t,
        a[1] + (b[1] - a[1]) * t,
        a[2] + (b[2] - a[2]) * t,
    )


def split_mesh_by_plane(facets, axis: str, plane_pos: float):
    """
    Divide una malla STL por un plano X=pos, Y=pos o Z=pos.
    Retorna (part_a, part_b) donde part_a tiene coord <= plane_pos y part_b tiene coord >= plane_pos.
    """
    idx = {'x': 0, 'y': 1, 'z': 2}[axis]
    part_a = []
    part_b = []
    eps = 1e-6

    for _, v1, v2, v3 in facets:
        verts = [v1, v2, v3]
        dists = [v[idx] - plane_pos for v in verts]

        pos_idx = [i for i, d in enumerate(dists) if d >= -eps]
        neg_idx = [i for i, d in enumerate(dists) if d <= eps]

        if len(neg_idx) == 3:
            _add_tri(part_a, v1, v2, v3)
            continue
        if len(pos_idx) == 3:
            _add_tri(part_b, v1, v2, v3)
            continue

        # El triángulo cruza el plano: identificar el vértice solitario
        strict_pos = [i for i, d in enumerate(dists) if d > eps]
        strict_neg = [i for i, d in enumerate(dists) if d < -eps]

        if not strict_pos:
            _add_tri(part_a, v1, v2, v3)
            continue
        if not strict_neg:
            _add_tri(part_b, v1, v2, v3)
            continue

        if len(strict_pos) == 1:
            # 1 vértice en B (+), 2 en A (-)
            ip = strict_pos[0]
            in1, in2 = (ip + 1) % 3, (ip + 2) % 3
            vp, vn1, vn2 = verts[ip], verts[in1], verts[in2]
            dp, dn1, dn2 = dists[ip], dists[in1], dists[in2]

            t1 = dp / (dp - dn1)
            t2 = dp / (dp - dn2)
            m1 = _interp_v(vp, vn1, t1)
            m2 = _interp_v(vp, vn2, t2)

            _add_tri(part_b, vp, m1, m2)
            _add_tri(part_a, m1, vn1, vn2)
            _add_tri(part_a, m1, vn2, m2)
        else:
            # 1 vértice en A (-), 2 en B (+)
            in0 = strict_neg[0]
            ip1, ip2 = (in0 + 1) % 3, (in0 + 2) % 3
            vn, vp1, vp2 = verts[in0], verts[ip1], verts[ip2]
            dn, dp1, dp2 = dists[in0], dists[ip1], dists[ip2]

            t1 = dn / (dn - dp1)
            t2 = dn / (dn - dp2)
            m1 = _interp_v(vn, vp1, t1)
            m2 = _interp_v(vn, vp2, t2)

            _add_tri(part_a, vn, m1, m2)
            _add_tri(part_b, m1, vp1, vp2)
            _add_tri(part_b, m1, vp2, m2)

    return part_a, part_b


def _clip_poly_halfplane_2d(poly_3d, u_idx, v_idx, axis_sign, limit_val, is_u=True):
    """Recorta un polígono 3D contra un semiplano 2D (u >= limit, u <= limit, v >= limit, v <= limit)."""
    if not poly_3d:
        return []

    def _val(pt):
        coord = pt[u_idx] if is_u else pt[v_idx]
        return (coord - limit_val) * axis_sign

    out = []
    n = len(poly_3d)
    for i in range(n):
        a = poly_3d[i]
        b = poly_3d[(i + 1) % n]
        da = _val(a)
        db = _val(b)
        if da >= -1e-7:
            out.append(a)
            if db < -1e-7:
                t = da / (da - db)
                out.append(_interp_v(a, b, t))
        elif db >= -1e-7:
            t = da / (da - db)
            out.append(_interp_v(a, b, t))
    return out


def _tri_2d_bbox(v1, v2, v3, u_idx, v_idx):
    us = (v1[u_idx], v2[u_idx], v3[u_idx])
    vs = (v1[v_idx], v2[v_idx], v3[v_idx])
    return min(us), max(us), min(vs), max(vs)


def punch_opening_in_mesh(facets, axis: str, shape: str, cu: float, cv: float,
                          w_or_diam: float, height_v: float,
                          depth_min: float, depth_max: float):
    """
    Perfora una apertura rectangular o circular a lo largo del eje ('x', 'y' o 'z')
    en el rango de profundidad [depth_min, depth_max], recortando las caras atravesadas
    y generando paredes interiores del marco/túnel donde hay espesor de pared.
    """
    if not facets:
        return []

    # Mapear eje de perforación (d_idx) y coordenadas 2D del plano (u_idx, v_idx)
    if axis == 'z':
        u_idx, v_idx, d_idx = 0, 1, 2
    elif axis == 'y':
        u_idx, v_idx, d_idx = 0, 2, 1
    else:
        u_idx, v_idx, d_idx = 1, 2, 0

    half_u = w_or_diam * 0.5
    half_v = (w_or_diam * 0.5) if shape == 'circle' else (height_v * 0.5)
    u0, u1 = cu - half_u, cu + half_u
    v0, v1 = cv - half_v, cv + half_v
    radius = half_u

    out = []
    # Almacenar profundidades tocadas en los bordes para reconstruir paredes de espesor
    hit_depths = []

    for n, p1, p2, p3 in facets:
        ds = (p1[d_idx], p2[d_idx], p3[d_idx])
        # Si está completamente fuera del rango de profundidad, conservar intacto
        if max(ds) < depth_min - 1e-4 or min(ds) > depth_max + 1e-4:
            out.append((n, p1, p2, p3))
            continue

        # Si el triángulo es perpendicular al plano (pared paralela al eje de corte),
        # verificar si su proyección está completamente dentro de la apertura
        tu0, tu1, tv0, tv1 = _tri_2d_bbox(p1, p2, p3, u_idx, v_idx)
        if tu1 < u0 - 1e-4 or tu0 > u1 + 1e-4 or tv1 < v0 - 1e-4 or tv0 > v1 + 1e-4:
            out.append((n, p1, p2, p3))
            continue

        # Triángulos paralelos al eje (paredes laterales de un agujero previo)
        if abs(n[d_idx]) < 0.08:
            # Si todos los vértices están estrictamente dentro de la apertura, eliminar
            if shape == 'rect':
                inside_all = all(
                    (u0 + 1e-3 < p[u_idx] < u1 - 1e-3 and v0 + 1e-3 < p[v_idx] < v1 - 1e-3)
                    for p in (p1, p2, p3)
                )
            else:
                inside_all = all(
                    ((p[u_idx] - cu) ** 2 + (p[v_idx] - cv) ** 2) < (radius - 1e-3) ** 2
                    for p in (p1, p2, p3)
                )
            if not inside_all:
                out.append((n, p1, p2, p3))
            continue

        # Registrar profundidad media para construir las paredes internas del hueco
        hit_depths.append(sum(ds) / 3.0)

        if shape == 'rect':
            # Dividir el triángulo en 4 regiones exteriores al rectángulo [u0, u1] x [v0, v1]
            tri = [p1, p2, p3]
            # 1. Izquierda: u <= u0
            left_poly = _clip_poly_halfplane_2d(tri, u_idx, v_idx, -1.0, u0, is_u=True)
            # 2. Derecha: u >= u1
            right_poly = _clip_poly_halfplane_2d(tri, u_idx, v_idx, 1.0, u1, is_u=True)
            # Franja central [u0, u1]
            mid_poly = _clip_poly_halfplane_2d(tri, u_idx, v_idx, 1.0, u0, is_u=True)
            mid_poly = _clip_poly_halfplane_2d(mid_poly, u_idx, v_idx, -1.0, u1, is_u=True)
            # 3. Inferior de la franja: v <= v0
            bot_poly = _clip_poly_halfplane_2d(mid_poly, u_idx, v_idx, -1.0, v0, is_u=False)
            # 4. Superior de la franja: v >= v1
            top_poly = _clip_poly_halfplane_2d(mid_poly, u_idx, v_idx, 1.0, v1, is_u=False)

            for poly in (left_poly, right_poly, bot_poly, top_poly):
                for i in range(1, len(poly) - 1):
                    _add_tri(out, poly[0], poly[i], poly[i + 1])
        else:
            # Apertura circular: subdividir el triángulo y recortar contra el polígono del círculo
            # Primero extraer la parte fuera del cuadrado envolvente [u0, u1] x [v0, v1]
            tri = [p1, p2, p3]
            left_poly = _clip_poly_halfplane_2d(tri, u_idx, v_idx, -1.0, u0, is_u=True)
            right_poly = _clip_poly_halfplane_2d(tri, u_idx, v_idx, 1.0, u1, is_u=True)
            mid_poly = _clip_poly_halfplane_2d(tri, u_idx, v_idx, 1.0, u0, is_u=True)
            mid_poly = _clip_poly_halfplane_2d(mid_poly, u_idx, v_idx, -1.0, u1, is_u=True)
            bot_poly = _clip_poly_halfplane_2d(mid_poly, u_idx, v_idx, -1.0, v0, is_u=False)
            top_poly = _clip_poly_halfplane_2d(mid_poly, u_idx, v_idx, 1.0, v1, is_u=False)
            in_box_poly = _clip_poly_halfplane_2d(mid_poly, u_idx, v_idx, 1.0, v0, is_u=False)
            in_box_poly = _clip_poly_halfplane_2d(in_box_poly, u_idx, v_idx, -1.0, v1, is_u=False)

            for poly in (left_poly, right_poly, bot_poly, top_poly):
                for i in range(1, len(poly) - 1):
                    _add_tri(out, poly[0], poly[i], poly[i + 1])

            # Para la porción dentro de la caja envolvente, subdividir adaptativamente para aproximar el círculo
            if len(in_box_poly) >= 3:
                sub_tris = [(in_box_poly[0], in_box_poly[i], in_box_poly[i + 1]) for i in range(1, len(in_box_poly) - 1)]
                for _ in range(3):
                    next_tris = []
                    for a, b, c in sub_tris:
                        da = (a[u_idx] - cu) ** 2 + (a[v_idx] - cv) ** 2
                        db = (b[u_idx] - cu) ** 2 + (b[v_idx] - cv) ** 2
                        dc = (c[u_idx] - cu) ** 2 + (c[v_idx] - cv) ** 2
                        r2 = radius * radius
                        in_cnt = (da < r2) + (db < r2) + (dc < r2)
                        if in_cnt == 0 or in_cnt == 3:
                            next_tris.append((a, b, c))
                        else:
                            mab = _interp_v(a, b, 0.5)
                            mbc = _interp_v(b, c, 0.5)
                            mca = _interp_v(c, a, 0.5)
                            next_tris.extend([(a, mab, mca), (mab, b, mbc), (mca, mbc, c), (mab, mbc, mca)])
                    sub_tris = next_tris

                r2 = radius * radius
                for a, b, c in sub_tris:
                    cent_u = (a[u_idx] + b[u_idx] + c[u_idx]) / 3.0
                    cent_v = (a[v_idx] + b[v_idx] + c[v_idx]) / 3.0
                    if (cent_u - cu) ** 2 + (cent_v - cv) ** 2 >= r2:
                        _add_tri(out, a, b, c)

    # Generar paredes interiores de la apertura agrupando pares de profundidades cercanas (espesor de pared)
    if hit_depths:
        unique_d = []
        for d in sorted(hit_depths):
            if not unique_d or abs(d - unique_d[-1]) > 0.25:
                unique_d.append(d)

        # Emparejar caras de pared (ej. z=0 y z=2.5, o pared frontal y trasera)
        wall_pairs = []
        i = 0
        while i + 1 < len(unique_d):
            if abs(unique_d[i + 1] - unique_d[i]) <= 12.0:
                wall_pairs.append((unique_d[i], unique_d[i + 1]))
                i += 2
            else:
                i += 1

        def _pt_from_uvd(u, v, d):
            coords = [0.0, 0.0, 0.0]
            coords[u_idx] = u
            coords[v_idx] = v
            coords[d_idx] = d
            return (coords[0], coords[1], coords[2])

        for d_lo, d_hi in wall_pairs:
            if shape == 'rect':
                c00_lo, c10_lo = _pt_from_uvd(u0, v0, d_lo), _pt_from_uvd(u1, v0, d_lo)
                c11_lo, c01_lo = _pt_from_uvd(u1, v1, d_lo), _pt_from_uvd(u0, v1, d_lo)
                c00_hi, c10_hi = _pt_from_uvd(u0, v0, d_hi), _pt_from_uvd(u1, v0, d_hi)
                c11_hi, c01_hi = _pt_from_uvd(u1, v1, d_hi), _pt_from_uvd(u0, v1, d_hi)
                _add_quad(out, c00_lo, c10_lo, c10_hi, c00_hi)
                _add_quad(out, c10_lo, c11_lo, c11_hi, c10_hi)
                _add_quad(out, c11_lo, c01_lo, c01_hi, c11_hi)
                _add_quad(out, c01_lo, c00_lo, c00_hi, c01_hi)
            else:
                segs = 24
                for s in range(segs):
                    a0 = 2.0 * math.pi * s / segs
                    a1 = 2.0 * math.pi * ((s + 1) % segs) / segs
                    pu0, pv0 = cu + radius * math.cos(a0), cv + radius * math.sin(a0)
                    pu1, pv1 = cu + radius * math.cos(a1), cv + radius * math.sin(a1)
                    _add_quad(
                        out,
                        _pt_from_uvd(pu1, pv1, d_lo),
                        _pt_from_uvd(pu0, pv0, d_lo),
                        _pt_from_uvd(pu0, pv0, d_hi),
                        _pt_from_uvd(pu1, pv1, d_hi),
                    )

    return out


def add_mounting_tabs_to_mesh(facets, side_mode: str, tab_w: float, tab_ext: float,
                              tab_t: float, hole_d: float):
    """Agrega pestañas de sujeción con perforación al perímetro inferior del modelo."""
    if not facets:
        return []
    min_x, max_x, min_y, max_y, min_z, _ = compute_bbox(facets)
    cx = (min_x + max_x) * 0.5
    cy = (min_y + max_y) * 0.5
    r_hole = hole_d * 0.5
    z0, z1 = min_z, min_z + tab_t
    new_facets = list(facets)

    if side_mode in ("lr_2", "lr_4"):
        ys = [cy] if side_mode == "lr_2" else [
            min_y + max(tab_w * 0.6, (max_y - min_y) * 0.2),
            max_y - max(tab_w * 0.6, (max_y - min_y) * 0.2),
        ]
        for py in ys:
            new_facets.extend(make_mounting_tab_facets(
                min_x - tab_ext, min_x + 0.5, py - tab_w * 0.5, py + tab_w * 0.5,
                z0, z1, min_x - tab_ext * 0.5, py, r_hole
            ))
            new_facets.extend(make_mounting_tab_facets(
                max_x - 0.5, max_x + tab_ext, py - tab_w * 0.5, py + tab_w * 0.5,
                z0, z1, max_x + tab_ext * 0.5, py, r_hole
            ))
    else:
        xs = [cx] if side_mode == "fb_2" else [
            min_x + max(tab_w * 0.6, (max_x - min_x) * 0.2),
            max_x - max(tab_w * 0.6, (max_x - min_x) * 0.2),
        ]
        for px in xs:
            new_facets.extend(make_mounting_tab_facets(
                px - tab_w * 0.5, px + tab_w * 0.5, min_y - tab_ext, min_y + 0.5,
                z0, z1, px, min_y - tab_ext * 0.5, r_hole
            ))
            new_facets.extend(make_mounting_tab_facets(
                px - tab_w * 0.5, px + tab_w * 0.5, max_y - 0.5, max_y + tab_ext,
                z0, z1, px, max_y + tab_ext * 0.5, r_hole
            ))

    return new_facets


def add_screw_posts_to_mesh(facets, placement: str, px: float, py: float,
                            outer_d: float, inner_d: float, height: float, z_base: float,
                            corner_inset: float = 6.0):
    """Agrega pilares / puntos para tornillos (standoffs) en las 4 esquinas o en (px, py)."""
    if not facets:
        return []
    min_x, max_x, min_y, max_y, min_z, _ = compute_bbox(facets)
    r_out = outer_d * 0.5
    r_in = inner_d * 0.5
    z0 = min_z + z_base
    z1 = z0 + height
    new_facets = list(facets)

    if placement == "corners":
        inset = max(r_out + 1.0, corner_inset)
        pts = [
            (min_x + inset, min_y + inset),
            (max_x - inset, min_y + inset),
            (min_x + inset, max_y - inset),
            (max_x - inset, max_y - inset),
        ]
    else:
        pts = [(px, py)]

    for x, y in pts:
        new_facets.extend(make_hollow_tube_facets(x, y, z0, z1, r_out, r_in, segments=20))

    return new_facets


def write_binary_stl(file_path: str, facets):
    """Exporta la lista de facetas en formato STL binario estándar."""
    header = b"VitoOrganizer CAD STL Editor v2.14".ljust(80, b"\x00")[:80]
    with open(file_path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(facets)))
        for n, v1, v2, v3 in facets:
            f.write(struct.pack(
                "<12fH",
                n[0], n[1], n[2],
                v1[0], v1[1], v1[2],
                v2[0], v2[1], v2[2],
                v3[0], v3[1], v3[2],
                0
            ))


# =============================================================================
# LIENZO DE RENDERIZADO 3D MEJORADO (STL3DCanvas)
# =============================================================================

MATERIAL_PALETTES = {
    "Azul CAD": (96, 165, 250),
    "Gris Aluminio": (168, 178, 193),
    "Verde PCB": (52, 211, 153),
    "Naranja PLA": (251, 146, 60),
    "Negro Mate": (90, 98, 112),
}


class STL3DCanvas(QWidget):
    """Lienzo 3D de alta calidad con cama de impresión, iluminación CAD y previsualización."""
    view_changed = pyqtSignal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.facets = []
        self.gcode_layers = []

        self.mode = "solid_edges"   # 'solid', 'solid_edges', 'wireframe', 'xray', 'gcode'
        self.material_name = "Azul CAD"
        self.show_grid = True

        self.rot_x = -62.0
        self.rot_y = 32.0
        self.scale = 1.0
        self.pan_offset = QPointF(0, 0)
        self.last_mouse_pos = QPoint()
        self.selected_layer = -1

        self.center_x = 0.0
        self.center_y = 0.0
        self.center_z = 0.0
        self.bbox = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        self.size_x = self.size_y = self.size_z = 0.0

        # Previsualización de herramientas CAD
        self.preview_split = None   # (axis, pos)
        self.preview_cutout = None  # (axis, shape, cu, cv, w_or_d, h)

        self.setMinimumSize(420, 360)
        self.setMouseTracking(True)

    def load_stl(self, facets, bbox=None):
        self.facets = facets or []
        self.gcode_layers = []
        self.bbox = bbox if bbox is not None else compute_bbox(self.facets)
        if self.facets:
            min_x, max_x, min_y, max_y, min_z, max_z = self.bbox
            self.center_x = (min_x + max_x) / 2.0
            self.center_y = (min_y + max_y) / 2.0
            self.center_z = (min_z + max_z) / 2.0
            self.size_x = max_x - min_x
            self.size_y = max_y - min_y
            self.size_z = max_z - min_z
            if self.mode == "gcode":
                self.mode = "solid_edges"
            self._auto_fit_scale()
        else:
            self.size_x = self.size_y = self.size_z = 0.0
        self.update()

    def load_gcode(self, layers, bbox):
        self.gcode_layers = layers
        self.facets = []
        self.bbox = bbox
        if layers:
            min_x, max_x, min_y, max_y, min_z, max_z = bbox
            self.center_x = (min_x + max_x) / 2.0
            self.center_y = (min_y + max_y) / 2.0
            self.center_z = (min_z + max_z) / 2.0
            self.size_x = max_x - min_x
            self.size_y = max_y - min_y
            self.size_z = max_z - min_z
            self.mode = "gcode"
            self.selected_layer = len(layers) - 1
            self._auto_fit_scale()
        self.update()

    def _auto_fit_scale(self):
        max_dim = max(self.size_x, self.size_y, self.size_z, 10.0)
        w = max(self.width(), 560)
        h = max(self.height(), 440)
        self.scale = (min(w, h) * 0.52) / max_dim
        self.pan_offset = QPointF(0, 0)
        self.view_changed.emit(self.scale)

    def set_preview_split(self, axis, pos):
        self.preview_split = (axis, pos) if axis else None
        self.update()

    def set_preview_cutout(self, axis, shape, cu, cv, w_or_d, h):
        self.preview_cutout = (axis, shape, cu, cv, w_or_d, h) if axis else None
        self.update()

    def mousePressEvent(self, event):
        self.last_mouse_pos = event.pos()

    def mouseMoveEvent(self, event):
        dx = event.pos().x() - self.last_mouse_pos.x()
        dy = event.pos().y() - self.last_mouse_pos.y()
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.rot_y = (self.rot_y + dx * 0.55) % 360.0
            self.rot_x = max(-180.0, min(180.0, self.rot_x + dy * 0.55))
            self.update()
        elif event.buttons() & (Qt.MouseButton.RightButton | Qt.MouseButton.MiddleButton):
            self.pan_offset += QPointF(dx, dy)
            self.update()
        self.last_mouse_pos = event.pos()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        factor = 1.12 if delta > 0 else 1.0 / 1.12
        self.scale = max(0.08, min(self.scale * factor, 120.0))
        self.view_changed.emit(self.scale)
        self.update()

    def _make_projector(self):
        rad_x = math.radians(self.rot_x)
        rad_y = math.radians(self.rot_y)
        cx_r, sx_r = math.cos(rad_x), math.sin(rad_x)
        cy_r, sy_r = math.cos(rad_y), math.sin(rad_y)
        w2 = self.width() / 2.0 + self.pan_offset.x()
        h2 = self.height() / 2.0 + self.pan_offset.y()
        sc = self.scale
        ocx, ocy, ocz = self.center_x, self.center_y, self.center_z

        def project(px, py, pz):
            x, y, z = px - ocx, py - ocy, pz - ocz
            # Rotación Z/Y (azimut)
            x1 = x * cy_r - y * sy_r
            y1 = x * sy_r + y * cy_r
            # Rotación X (elevación)
            y2 = y1 * cx_r - z * sx_r
            z2 = y1 * sx_r + z * cx_r
            return (w2 + x1 * sc, h2 - y2 * sc, z2)

        def rotate_normal(nx, ny, nz):
            x1 = nx * cy_r - ny * sy_r
            y1 = nx * sy_r + ny * cy_r
            y2 = y1 * cx_r - nz * sx_r
            z2 = y1 * sx_r + nz * cx_r
            return (x1, y2, z2)

        return project, rotate_normal

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Fondo degradado profesional tipo CAD
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.0, QColor("#111420"))
        grad.setColorAt(1.0, QColor("#1b2032"))
        painter.fillRect(self.rect(), grad)

        project, rot_n = self._make_projector()

        # 1. Cama de impresión (Build Plate Grid) en Z = min_z (o Z=0)
        if self.show_grid:
            self._draw_build_plate(painter, project)

        if not self.facets and not self.gcode_layers:
            painter.setPen(QColor("#94a3b8"))
            painter.setFont(QFont("Segoe UI", 11))
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "Sin modelo 3D cargado.\nUse 'Abrir STL / G-Code' o 'Crear Gabinete' en la barra superior."
            )
            self._draw_axes_triad(painter, rot_n)
            return

        # 2. Renderizado STL o G-Code
        if self.mode == "gcode" and self.gcode_layers:
            self._draw_gcode(painter, project)
        elif self.facets:
            self._draw_stl(painter, project, rot_n)

        # 3. Previsualizaciones CAD (Plano de corte / Apertura)
        if self.preview_split:
            self._draw_split_plane(painter, project, *self.preview_split)
        if self.preview_cutout:
            self._draw_cutout_preview(painter, project, *self.preview_cutout)

        # 4. Triada de ejes y HUD de información
        self._draw_axes_triad(painter, rot_n)
        self._draw_hud_overlay(painter)

    def _draw_build_plate(self, painter: QPainter, project):
        z_bed = self.bbox[4] if self.facets else 0.0
        half_span = max(80.0, math.ceil(max(self.size_x, self.size_y, 100.0) / 20.0) * 10.0 + 20.0)
        step = 10.0 if half_span <= 140.0 else 20.0
        n_steps = int(half_span / step)

        minor_pen = QPen(QColor(148, 163, 184, 30), 1)
        major_pen = QPen(QColor(148, 163, 184, 65), 1.2)

        cx = round(self.center_x / step) * step if self.facets else 0.0
        cy = round(self.center_y / step) * step if self.facets else 0.0

        for i in range(-n_steps, n_steps + 1):
            offset = i * step
            is_major = (i % 5 == 0)
            painter.setPen(major_pen if is_major else minor_pen)
            # Línea paralela a Y
            p1 = project(cx + offset, cy - half_span, z_bed)
            p2 = project(cx + offset, cy + half_span, z_bed)
            painter.drawLine(QPointF(p1[0], p1[1]), QPointF(p2[0], p2[1]))
            # Línea paralela a X
            p3 = project(cx - half_span, cy + offset, z_bed)
            p4 = project(cx + half_span, cy + offset, z_bed)
            painter.drawLine(QPointF(p3[0], p3[1]), QPointF(p4[0], p4[1]))

    def _draw_stl(self, painter: QPainter, project, rot_n):
        base_r, base_g, base_b = MATERIAL_PALETTES.get(self.material_name, (96, 165, 250))

        if self.mode == "wireframe":
            painter.setPen(QPen(QColor(base_r, base_g, base_b, 200), 1))
            for _, v1, v2, v3 in self.facets:
                p1 = project(*v1)
                p2 = project(*v2)
                p3 = project(*v3)
                painter.drawPolygon(QPolygonF([QPointF(p1[0], p1[1]), QPointF(p2[0], p2[1]), QPointF(p3[0], p3[1])]))
            return

        # Proyectar triángulos y ordenar por profundidad (Painter's algorithm)
        # Luz principal desde arriba-frente-izquierda
        lx, ly, lz = -0.35, 0.55, 0.75
        rendered = []
        for n, v1, v2, v3 in self.facets:
            p1 = project(*v1)
            p2 = project(*v2)
            p3 = project(*v3)
            depth = (p1[2] + p2[2] + p3[2]) / 3.0
            rn = rot_n(*n)
            # Iluminación de doble cara suave para poder inspeccionar interiores de cajas
            dot = rn[0] * lx + rn[1] * ly + rn[2] * lz
            facing = abs(dot)
            shade = 0.34 + 0.58 * facing + (0.08 if rn[2] > 0 else 0.0)
            rendered.append((depth, p1, p2, p3, min(1.08, shade)))

        rendered.sort(key=lambda item: item[0])

        is_xray = (self.mode == "xray")
        alpha = 95 if is_xray else 255
        draw_edges = (self.mode == "solid_edges") or is_xray
        edge_pen = QPen(QColor(15, 23, 42, 135 if not is_xray else 180), 0.8) if draw_edges else Qt.PenStyle.NoPen

        for _, p1, p2, p3, shade in rendered:
            r = min(255, int(base_r * shade))
            g = min(255, int(base_g * shade))
            b = min(255, int(base_b * shade))
            color = QColor(r, g, b, alpha)
            painter.setBrush(QBrush(color))
            if draw_edges:
                painter.setPen(edge_pen)
            else:
                painter.setPen(QPen(color, 0.6))
            painter.drawPolygon(QPolygonF([
                QPointF(p1[0], p1[1]),
                QPointF(p2[0], p2[1]),
                QPointF(p3[0], p3[1]),
            ]))

    def _draw_gcode(self, painter: QPainter, project):
        limit = len(self.gcode_layers)
        if 0 <= self.selected_layer < limit:
            limit = self.selected_layer + 1

        for idx in range(limit):
            layer = self.gcode_layers[idx]
            is_top = (idx == limit - 1)
            if is_top:
                pen = QPen(QColor("#fb7185"), 2.0)
            else:
                ratio = idx / max(1, len(self.gcode_layers))
                pen = QPen(QColor.fromHsvF(0.55 - 0.35 * ratio, 0.75, 0.85, 0.55), 1.1)
            painter.setPen(pen)
            for p_start, p_end in layer['paths']:
                ps = project(*p_start)
                pe = project(*p_end)
                painter.drawLine(QPointF(ps[0], ps[1]), QPointF(pe[0], pe[1]))

    def _draw_split_plane(self, painter: QPainter, project, axis: str, pos: float):
        min_x, max_x, min_y, max_y, min_z, max_z = self.bbox
        pad = 12.0
        if axis == 'x':
            corners = [
                (pos, min_y - pad, min_z - pad),
                (pos, max_y + pad, min_z - pad),
                (pos, max_y + pad, max_z + pad),
                (pos, min_y - pad, max_z + pad),
            ]
        elif axis == 'y':
            corners = [
                (min_x - pad, pos, min_z - pad),
                (max_x + pad, pos, min_z - pad),
                (max_x + pad, pos, max_z + pad),
                (min_x - pad, pos, max_z + pad),
            ]
        else:
            corners = [
                (min_x - pad, min_y - pad, pos),
                (max_x + pad, min_y - pad, pos),
                (max_x + pad, max_y + pad, pos),
                (min_x - pad, max_y + pad, pos),
            ]
        pts = [project(*c) for c in corners]
        poly = QPolygonF([QPointF(p[0], p[1]) for p in pts])
        painter.setBrush(QBrush(QColor(56, 189, 248, 70)))
        painter.setPen(QPen(QColor("#38bdf8"), 2.0, Qt.PenStyle.DashLine))
        painter.drawPolygon(poly)

    def _draw_cutout_preview(self, painter: QPainter, project, axis: str, shape: str,
                             cu: float, cv: float, w_or_d: float, h: float):
        if not self.facets:
            return
        min_x, max_x, min_y, max_y, min_z, max_z = self.bbox
        d_vals = (min_z, max_z) if axis == 'z' else ((min_y, max_y) if axis == 'y' else (min_x, max_x))

        def _to_3d(u, v, d):
            if axis == 'z': return (u, v, d)
            if axis == 'y': return (u, d, v)
            return (d, u, v)

        painter.setPen(QPen(QColor("#facc15"), 2.0, Qt.PenStyle.DashLine))
        painter.setBrush(QBrush(QColor(250, 204, 21, 55)))

        for d in d_vals:
            if shape == 'rect':
                hu, hv = w_or_d * 0.5, h * 0.5
                pts = [
                    project(*_to_3d(cu - hu, cv - hv, d)),
                    project(*_to_3d(cu + hu, cv - hv, d)),
                    project(*_to_3d(cu + hu, cv + hv, d)),
                    project(*_to_3d(cu - hu, cv + hv, d)),
                ]
            else:
                r = w_or_d * 0.5
                pts = [
                    project(*_to_3d(cu + r * math.cos(2 * math.pi * i / 24),
                                     cv + r * math.sin(2 * math.pi * i / 24), d))
                    for i in range(24)
                ]
            painter.drawPolygon(QPolygonF([QPointF(p[0], p[1]) for p in pts]))

    def _draw_axes_triad(self, painter: QPainter, rot_n):
        ox, oy = 46.0, self.height() - 46.0
        axis_len = 26.0
        axes = [
            ("X", (1, 0, 0), QColor("#ef4444")),
            ("Y", (0, 1, 0), QColor("#22c55e")),
            ("Z", (0, 0, 1), QColor("#3b82f6")),
        ]
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        for label, vec, col in axes:
            rx, ry, _ = rot_n(*vec)
            ex, ey = ox + rx * axis_len, oy - ry * axis_len
            painter.setPen(QPen(col, 2.0))
            painter.drawLine(QPointF(ox, oy), QPointF(ex, ey))
            painter.drawText(QPointF(ex + 3, ey + 3), label)

    def _draw_hud_overlay(self, painter: QPainter):
        txt = f"{self.size_x:.1f} × {self.size_y:.1f} × {self.size_z:.1f} mm  |  {len(self.facets):,} triángulos"
        painter.setPen(QColor("#cbd5e1"))
        painter.setFont(QFont("Segoe UI", 9))
        painter.drawText(14, 22, txt)


# =============================================================================
# WIDGET PRINCIPAL: STL3DViewerWidget
# =============================================================================

class STL3DViewerWidget(QWidget):
    """Visor y Editor CAD 3D para archivos STL y G-Code con estética unificada."""
    close_requested = pyqtSignal()
    saved = pyqtSignal()

    def __init__(self, item_calc: dict, project_item: dict, agenda_path: str,
                 sub_root: str = "laboratorio", parent=None):
        super().__init__(parent)
        self.item_calc = item_calc
        self.project_item = project_item
        self.agenda_path = agenda_path
        self.sub_root = sub_root
        self.storage_dir = os.path.join(
            os.path.dirname(agenda_path), sub_root, "proyectos",
            str(project_item.get("id", "0")), str(item_calc.get("id", "0"))
        )

        self.undo_stack = []
        self.redo_stack = []
        self.current_file_type = "stl"  # 'stl' o 'gcode'

        self._setup_ui()
        self._load_content()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ---------------------------------------------------------------------
        # 1. HEADER OSCURO UNIFICADO (#181825)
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

        title = self.item_calc.get("name", "Modelo 3D")
        lbl_title = QLabel(f"Editor y Visor 3D STL / G-Code: <b>{title}</b>")
        lbl_title.setStyleSheet("color: #f8fafc; font-size: 13px; border: none;")
        h_lay.addWidget(lbl_title, 1)

        btn_export = QPushButton(" Exportar STL")
        btn_export.setIcon(_make_svg_icon("export", "#ffffff", 16))
        btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_export.setStyleSheet(
            "QPushButton { background-color: #2563eb; color: #ffffff; border: none; "
            "border-radius: 6px; padding: 6px 12px; font-weight: bold; font-size: 12px; }"
            "QPushButton:hover { background-color: #1d4ed8; }"
        )
        btn_export.clicked.connect(self._export_stl_dialog)
        h_lay.addWidget(btn_export)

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

        # --- Fila 1: Archivo, Historial, Paneles, Modos de Render y Cámaras ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)
        row1.addWidget(_svg_btn("open", "Abrir archivo STL o G-Code", self._open_file_dialog))
        row1.addWidget(_svg_btn("box_new", "Crear Gabinete / Caja Paramétrica Base", self._create_default_enclosure))
        row1.addWidget(_vsep())

        self.btn_undo = _svg_btn("undo", "Deshacer (Ctrl+Z)", self._undo)
        self.btn_redo = _svg_btn("redo", "Rehacer (Ctrl+Y)", self._redo)
        row1.addWidget(self.btn_undo)
        row1.addWidget(self.btn_redo)
        row1.addWidget(_vsep())

        self.btn_toggle_cad = _svg_btn("panel_cad", "Mostrar/Ocultar Panel de Herramientas CAD", self._toggle_cad_panel, checkable=True, checked=True)
        self.btn_toggle_info = _svg_btn("panel_info", "Mostrar/Ocultar Inspector y G-Code", self._toggle_info_panel, checkable=True, checked=True)
        row1.addWidget(self.btn_toggle_cad)
        row1.addWidget(self.btn_toggle_info)
        row1.addWidget(_vsep())

        row1.addWidget(QLabel("Vista:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Sólido + Aristas", "Sólido CAD", "Malla Wireframe", "Rayos X", "Trayectoria G-Code"])
        self.mode_combo.currentTextChanged.connect(self._on_mode_changed)
        row1.addWidget(self.mode_combo)

        row1.addWidget(QLabel("Material:"))
        self.mat_combo = QComboBox()
        self.mat_combo.addItems(list(MATERIAL_PALETTES.keys()))
        self.mat_combo.currentTextChanged.connect(self._on_material_changed)
        row1.addWidget(self.mat_combo)
        row1.addWidget(_vsep())

        row1.addWidget(_svg_btn("view_iso", "Vista Isométrica", lambda: self._set_preset_view(-62.0, 32.0)))
        row1.addWidget(_svg_btn("view_top", "Vista Superior (Planta)", lambda: self._set_preset_view(0.0, 0.0)))
        row1.addWidget(_svg_btn("view_front", "Vista Frontal", lambda: self._set_preset_view(-90.0, 0.0)))
        row1.addWidget(_svg_btn("view_side", "Vista Lateral", lambda: self._set_preset_view(-90.0, 90.0)))
        row1.addWidget(_svg_btn("center", "Centrar y Ajustar Cámara", self._reset_camera))
        self.btn_grid = _svg_btn("grid", "Mostrar/Ocultar Cama de Impresión", self._toggle_grid, checkable=True, checked=True)
        row1.addWidget(self.btn_grid)
        row1.addStretch()
        rib_lay.addLayout(row1)

        # --- Fila 2: Accesos rápidos de Edición STL + Slider G-Code ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)
        row2.addWidget(_svg_btn("resize", "Redimensionar Gabinete (X, Y, Z)", lambda: self._focus_cad_tab(0)))
        row2.addWidget(_svg_btn("split", "Dividir Modelo para Imprimir (Plano X/Y/Z)", lambda: self._focus_cad_tab(1)))
        row2.addWidget(_svg_btn("cutout_rect", "Agregar Apertura Rectangular", lambda: self._focus_cutout_shape("rect")))
        row2.addWidget(_svg_btn("cutout_circ", "Agregar Apertura Circular", lambda: self._focus_cutout_shape("circle")))
        row2.addWidget(_svg_btn("tabs", "Agregar Pestañas de Sujeción", lambda: self._focus_cad_tab(3)))
        row2.addWidget(_svg_btn("screw_post", "Agregar Puntos / Pilares para Tornillos", lambda: self._focus_cad_tab(3)))
        row2.addWidget(_vsep())

        row2.addWidget(_svg_btn("rotate_x", "Rotar 90° en Eje X", lambda: self._apply_rotate("x")))
        row2.addWidget(_svg_btn("drop_bed", "Asentar Base en Cama (Z = 0) y Centrar", self._apply_align_bed))
        row2.addWidget(_vsep())

        self.layer_lbl = QLabel("Capa G-Code: -/-")
        row2.addWidget(self.layer_lbl)
        self.layer_slider = QSlider(Qt.Orientation.Horizontal)
        self.layer_slider.setFixedWidth(150)
        self.layer_slider.valueChanged.connect(self._on_layer_slider_changed)
        row2.addWidget(self.layer_slider)
        row2.addStretch()
        rib_lay.addLayout(row2)

        layout.addWidget(ribbon)

        # ---------------------------------------------------------------------
        # 3. ÁREA CENTRAL: [PANEL CAD IZQUIERDO] | [LIENZO 3D] | [INSPECTOR DERECHO]
        # ---------------------------------------------------------------------
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)

        # --- Panel CAD Izquierdo ---
        self.cad_panel = self._build_cad_panel()
        self.main_splitter.addWidget(self.cad_panel)

        # --- Lienzo 3D ---
        self.canvas_3d = STL3DCanvas()
        self.canvas_3d.view_changed.connect(self._on_canvas_view_changed)
        self.main_splitter.addWidget(self.canvas_3d)

        # --- Inspector Derecho ---
        self.info_panel = self._build_info_panel()
        self.main_splitter.addWidget(self.info_panel)

        self.main_splitter.setSizes([275, 620, 235])
        layout.addWidget(self.main_splitter, 1)

        # ---------------------------------------------------------------------
        # 4. BARRA DE ESTADO INFERIOR
        # ---------------------------------------------------------------------
        status_bar = QWidget()
        status_bar.setFixedHeight(26)
        status_bar.setStyleSheet("background-color: #1e1e2e; border-top: 1px solid #313244;")
        sb_lay = QHBoxLayout(status_bar)
        sb_lay.setContentsMargins(10, 2, 10, 2)
        self.status_lbl = QLabel("Listo. Arrastra con clic izquierdo para rotar, derecho para mover, rueda para zoom.")
        self.status_lbl.setStyleSheet("color: #94a3b8; font-size: 11px; border: none;")
        sb_lay.addWidget(self.status_lbl, 1)
        self.zoom_lbl = QLabel("Escala: 1.00x")
        self.zoom_lbl.setStyleSheet("color: #cbd5e1; font-size: 11px; font-weight: bold; border: none;")
        sb_lay.addWidget(self.zoom_lbl)
        layout.addWidget(status_bar)

        # Atajos de teclado
        QShortcut(QKeySequence("Ctrl+Z"), self, activated=self._undo)
        QShortcut(QKeySequence("Ctrl+Y"), self, activated=self._redo)

    def _build_cad_panel(self) -> QWidget:
        container = QWidget()
        container.setMinimumWidth(250)
        container.setMaximumWidth(330)
        container.setStyleSheet(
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
        vlay = QVBoxLayout(container)
        vlay.setContentsMargins(6, 6, 6, 6)
        vlay.setSpacing(6)

        hdr = QLabel("<b>Herramientas CAD de Gabinetes</b>")
        hdr.setStyleSheet("color: #f8fafc; font-size: 12px; padding: 2px;")
        vlay.addWidget(hdr)

        self.cad_tabs = QTabWidget()
        self.cad_tabs.currentChanged.connect(self._on_cad_tab_changed)

        # --- TAB 0: REDIMENSIONAR Y CREAR CAJA ---
        tab_resize = QWidget()
        tr_lay = QVBoxLayout(tab_resize)

        gb_dim = QGroupBox("Dimensiones Actuales (mm)")
        f_dim = QFormLayout(gb_dim)
        self.spin_dim_x = QDoubleSpinBox(); self.spin_dim_x.setRange(1.0, 2000.0); self.spin_dim_x.setValue(90.0)
        self.spin_dim_y = QDoubleSpinBox(); self.spin_dim_y.setRange(1.0, 2000.0); self.spin_dim_y.setValue(130.0)
        self.spin_dim_z = QDoubleSpinBox(); self.spin_dim_z.setRange(1.0, 2000.0); self.spin_dim_z.setValue(30.0)
        self.chk_uniform = QCheckBox("Mantener proporción (escala uniforme)")
        self._updating_dims = False
        self.spin_dim_x.valueChanged.connect(lambda v: self._on_dim_edited("x", v))
        self.spin_dim_y.valueChanged.connect(lambda v: self._on_dim_edited("y", v))
        self.spin_dim_z.valueChanged.connect(lambda v: self._on_dim_edited("z", v))
        f_dim.addRow("Ancho X:", self.spin_dim_x)
        f_dim.addRow("Fondo Y:", self.spin_dim_y)
        f_dim.addRow("Alto Z:", self.spin_dim_z)
        f_dim.addRow(self.chk_uniform)
        btn_apply_resize = QPushButton("Aplicar Redimensión")
        btn_apply_resize.clicked.connect(self._apply_resize)
        f_dim.addRow(btn_apply_resize)
        tr_lay.addWidget(gb_dim)

        gb_new = QGroupBox("Generar Gabinete Base")
        f_new = QFormLayout(gb_new)
        self.spin_wall_t = QDoubleSpinBox(); self.spin_wall_t.setRange(0.8, 15.0); self.spin_wall_t.setValue(2.5)
        self.chk_new_posts = QCheckBox("Incluir 4 pilares p/ tornillos"); self.chk_new_posts.setChecked(True)
        self.chk_new_tabs = QCheckBox("Incluir pestañas de montaje")
        self.chk_new_lid = QCheckBox("Incluir tapa junto a la caja")
        f_new.addRow("Espesor pared:", self.spin_wall_t)
        f_new.addRow(self.chk_new_posts)
        f_new.addRow(self.chk_new_tabs)
        f_new.addRow(self.chk_new_lid)
        btn_gen_box = QPushButton("Crear Gabinete Paramétrico")
        btn_gen_box.setStyleSheet("background-color: #0d9488;")
        btn_gen_box.clicked.connect(self._create_default_enclosure)
        f_new.addRow(btn_gen_box)
        tr_lay.addWidget(gb_new)
        tr_lay.addStretch()

        # --- TAB 1: DIVIDIR PARA IMPRIMIR ---
        tab_split = QWidget()
        ts_lay = QVBoxLayout(tab_split)
        gb_split = QGroupBox("Corte por Plano (Dividir Pieza)")
        f_split = QFormLayout(gb_split)
        self.combo_split_axis = QComboBox()
        self.combo_split_axis.addItems(["Eje Y (Fondo)", "Eje X (Ancho)", "Eje Z (Altura)"])
        self.combo_split_axis.currentIndexChanged.connect(self._sync_split_limits)

        self.spin_split_pos = QDoubleSpinBox()
        self.spin_split_pos.setRange(-1000.0, 1000.0)
        self.spin_split_pos.valueChanged.connect(self._update_split_preview)

        self.slider_split = QSlider(Qt.Orientation.Horizontal)
        self.slider_split.setRange(0, 100)
        self.slider_split.setValue(50)
        self.slider_split.valueChanged.connect(self._on_split_slider)

        self.spin_split_gap = QDoubleSpinBox(); self.spin_split_gap.setRange(0.0, 100.0); self.spin_split_gap.setValue(15.0)
        self.chk_split_preview = QCheckBox("Mostrar plano de corte 3D"); self.chk_split_preview.setChecked(True)
        self.chk_split_preview.toggled.connect(self._update_split_preview)

        f_split.addRow("Plano:", self.combo_split_axis)
        f_split.addRow("Posición (mm):", self.spin_split_pos)
        f_split.addRow(self.slider_split)
        f_split.addRow("Separación (mm):", self.spin_split_gap)
        f_split.addRow(self.chk_split_preview)

        btn_split_sep = QPushButton("Dividir y Separar en Cama")
        btn_split_sep.clicked.connect(lambda: self._apply_split("both_separated"))
        btn_keep_a = QPushButton("Conservar Solo Parte A (-)")
        btn_keep_a.setStyleSheet("background-color: #475569;")
        btn_keep_a.clicked.connect(lambda: self._apply_split("keep_a"))
        btn_keep_b = QPushButton("Conservar Solo Parte B (+)")
        btn_keep_b.setStyleSheet("background-color: #475569;")
        btn_keep_b.clicked.connect(lambda: self._apply_split("keep_b"))
        btn_export_ab = QPushButton("Exportar Parte A y B (.stl)")
        btn_export_ab.setStyleSheet("background-color: #0284c7;")
        btn_export_ab.clicked.connect(self._export_split_parts)

        f_split.addRow(btn_split_sep)
        f_split.addRow(btn_keep_a)
        f_split.addRow(btn_keep_b)
        f_split.addRow(btn_export_ab)
        ts_lay.addWidget(gb_split)
        ts_lay.addStretch()

        # --- TAB 2: APERTURAS CIRCULARES / RECTANGULARES ---
        tab_cut = QWidget()
        tc_lay = QVBoxLayout(tab_cut)
        gb_cut = QGroupBox("Perforar Apertura en Gabinete")
        f_cut = QFormLayout(gb_cut)

        self.combo_cut_axis = QComboBox()
        self.combo_cut_axis.addItems([
            "Superior / Inferior (Eje Z)",
            "Frontal / Trasera (Eje Y)",
            "Lateral Izq / Der (Eje X)"
        ])
        self.combo_cut_axis.currentIndexChanged.connect(self._update_cutout_preview)

        self.combo_cut_shape = QComboBox()
        self.combo_cut_shape.addItems(["Rectangular (Display / Conector)", "Circular (Botón / Cable / LED)"])
        self.combo_cut_shape.currentIndexChanged.connect(self._on_cut_shape_changed)

        self.spin_cut_u = QDoubleSpinBox(); self.spin_cut_u.setRange(-1000.0, 1000.0); self.spin_cut_u.setValue(0.0)
        self.spin_cut_v = QDoubleSpinBox(); self.spin_cut_v.setRange(-1000.0, 1000.0); self.spin_cut_v.setValue(15.0)
        self.spin_cut_w = QDoubleSpinBox(); self.spin_cut_w.setRange(1.0, 1000.0); self.spin_cut_w.setValue(24.0)
        self.spin_cut_h = QDoubleSpinBox(); self.spin_cut_h.setRange(1.0, 1000.0); self.spin_cut_h.setValue(14.0)
        self.lbl_cut_w = QLabel("Ancho (mm):")
        self.lbl_cut_h = QLabel("Alto (mm):")

        self.combo_cut_side = QComboBox()
        self.combo_cut_side.addItems(["Solo Cara Positiva (+)", "Solo Cara Negativa (-)", "Pasante Completo"])
        self.chk_cut_preview = QCheckBox("Previsualizar apertura 3D"); self.chk_cut_preview.setChecked(True)
        self.chk_cut_preview.toggled.connect(self._update_cutout_preview)

        for sp in (self.spin_cut_u, self.spin_cut_v, self.spin_cut_w, self.spin_cut_h):
            sp.valueChanged.connect(self._update_cutout_preview)

        btn_center_cut = QPushButton("Centrar en Cara")
        btn_center_cut.setStyleSheet("background-color: #475569;")
        btn_center_cut.clicked.connect(self._center_cutout_coords)

        f_cut.addRow("Eje:", self.combo_cut_axis)
        f_cut.addRow("Forma:", self.combo_cut_shape)
        f_cut.addRow("Centro U (mm):", self.spin_cut_u)
        f_cut.addRow("Centro V (mm):", self.spin_cut_v)
        f_cut.addRow(self.lbl_cut_w, self.spin_cut_w)
        f_cut.addRow(self.lbl_cut_h, self.spin_cut_h)
        f_cut.addRow("Alcance:", self.combo_cut_side)
        f_cut.addRow(self.chk_cut_preview)
        f_cut.addRow(btn_center_cut)

        btn_apply_cut = QPushButton("Perforar Apertura")
        btn_apply_cut.setStyleSheet("background-color: #d97706;")
        btn_apply_cut.clicked.connect(self._apply_cutout)
        f_cut.addRow(btn_apply_cut)
        tc_lay.addWidget(gb_cut)
        tc_lay.addStretch()

        # --- TAB 3: PESTAÑAS Y PUNTOS PARA TORNILLOS ---
        tab_mount = QWidget()
        tm_lay = QVBoxLayout(tab_mount)

        gb_tabs = QGroupBox("Pestañas de Sujeción Externas")
        f_tabs = QFormLayout(gb_tabs)
        self.combo_tab_sides = QComboBox()
        self.combo_tab_sides.addItems(["2 Pestañas (Izq / Der)", "4 Pestañas (Izq / Der)", "2 Pestañas (Front / Tras)", "4 Pestañas (Front / Tras)"])
        self.spin_tab_w = QDoubleSpinBox(); self.spin_tab_w.setRange(4.0, 80.0); self.spin_tab_w.setValue(14.0)
        self.spin_tab_ext = QDoubleSpinBox(); self.spin_tab_ext.setRange(4.0, 50.0); self.spin_tab_ext.setValue(10.0)
        self.spin_tab_t = QDoubleSpinBox(); self.spin_tab_t.setRange(1.0, 15.0); self.spin_tab_t.setValue(2.5)
        self.combo_tab_hole = QComboBox()
        self.combo_tab_hole.addItems(["M3 (3.4 mm)", "M4 (4.4 mm)", "M5 (5.4 mm)", "M2.5 (2.8 mm)"])
        f_tabs.addRow("Disposición:", self.combo_tab_sides)
        f_tabs.addRow("Ancho (mm):", self.spin_tab_w)
        f_tabs.addRow("Saliente (mm):", self.spin_tab_ext)
        f_tabs.addRow("Espesor (mm):", self.spin_tab_t)
        f_tabs.addRow("Tornillo:", self.combo_tab_hole)
        btn_add_tabs = QPushButton("Agregar Pestañas")
        btn_add_tabs.clicked.connect(self._apply_add_tabs)
        f_tabs.addRow(btn_add_tabs)
        tm_lay.addWidget(gb_tabs)

        gb_posts = QGroupBox("Puntos / Pilares para Tornillos")
        f_posts = QFormLayout(gb_posts)
        self.combo_post_mode = QComboBox()
        self.combo_post_mode.addItems(["4 Esquinas Internas", "Coordenada Personalizada (X, Y)"])
        self.spin_post_x = QDoubleSpinBox(); self.spin_post_x.setRange(-500.0, 500.0); self.spin_post_x.setValue(0.0)
        self.spin_post_y = QDoubleSpinBox(); self.spin_post_y.setRange(-500.0, 500.0); self.spin_post_y.setValue(0.0)
        self.spin_post_od = QDoubleSpinBox(); self.spin_post_od.setRange(3.0, 30.0); self.spin_post_od.setValue(7.0)
        self.spin_post_id = QDoubleSpinBox(); self.spin_post_id.setRange(1.0, 15.0); self.spin_post_id.setValue(2.6)
        self.spin_post_h = QDoubleSpinBox(); self.spin_post_h.setRange(2.0, 200.0); self.spin_post_h.setValue(12.0)
        self.spin_post_z = QDoubleSpinBox(); self.spin_post_z.setRange(0.0, 200.0); self.spin_post_z.setValue(2.5)
        f_posts.addRow("Ubicación:", self.combo_post_mode)
        f_posts.addRow("Pos X (mm):", self.spin_post_x)
        f_posts.addRow("Pos Y (mm):", self.spin_post_y)
        f_posts.addRow("Diám. Ext:", self.spin_post_od)
        f_posts.addRow("Agujero Int:", self.spin_post_id)
        f_posts.addRow("Altura (mm):", self.spin_post_h)
        f_posts.addRow("Base Z (mm):", self.spin_post_z)
        btn_add_posts = QPushButton("Agregar Puntos de Tornillo")
        btn_add_posts.setStyleSheet("background-color: #0d9488;")
        btn_add_posts.clicked.connect(self._apply_add_posts)
        f_posts.addRow(btn_add_posts)
        tm_lay.addWidget(gb_posts)
        tm_lay.addStretch()

        self.cad_tabs.addTab(tab_resize, "Medidas")
        self.cad_tabs.addTab(tab_split, "Dividir")
        self.cad_tabs.addTab(tab_cut, "Aperturas")
        self.cad_tabs.addTab(tab_mount, "Tornillos")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(self.cad_tabs)
        vlay.addWidget(scroll, 1)
        return container

    def _build_info_panel(self) -> QWidget:
        side_panel = QWidget()
        side_panel.setMinimumWidth(200)
        side_panel.setMaximumWidth(290)
        side_panel.setStyleSheet(
            "QWidget { background-color: #181825; color: #e2e8f0; }"
            "QTextEdit { background-color: #111827; color: #cbd5e1; border: 1px solid #313244; border-radius: 6px; font-family: monospace; font-size: 11px; }"
        )
        sp_layout = QVBoxLayout(side_panel)
        sp_layout.setContentsMargins(8, 8, 8, 8)
        sp_layout.setSpacing(6)

        sp_layout.addWidget(QLabel("<b>Información del Modelo:</b>"))
        self.info_lbl = QLabel("Ningún archivo cargado.")
        self.info_lbl.setWordWrap(True)
        self.info_lbl.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; padding: 8px; border-radius: 6px; font-size: 11px;")
        sp_layout.addWidget(self.info_lbl)

        sp_layout.addWidget(QLabel("<b>Registro CAD / G-Code:</b>"))
        self.gcode_text = QTextEdit()
        self.gcode_text.setReadOnly(True)
        sp_layout.addWidget(self.gcode_text, 1)
        return side_panel

    # -------------------------------------------------------------------------
    # GESTIÓN DE ESTADO, HISTORIAL UNDO/REDO Y UI
    # -------------------------------------------------------------------------

    def _push_undo(self):
        if self.canvas_3d.facets:
            self.undo_stack.append(list(self.canvas_3d.facets))
            if len(self.undo_stack) > 25:
                self.undo_stack.pop(0)
            self.redo_stack.clear()

    def _undo(self):
        if not self.undo_stack:
            return
        self.redo_stack.append(list(self.canvas_3d.facets))
        facets = self.undo_stack.pop()
        self._apply_mesh_update(facets, log_msg="// Deshacer aplicado.", record_undo=False)

    def _redo(self):
        if not self.redo_stack:
            return
        self.undo_stack.append(list(self.canvas_3d.facets))
        facets = self.redo_stack.pop()
        self._apply_mesh_update(facets, log_msg="// Rehacer aplicado.", record_undo=False)

    def _apply_mesh_update(self, new_facets, log_msg: str = "", record_undo: bool = True, fit: bool = False):
        if record_undo and self.canvas_3d.facets:
            self._push_undo()
        self.current_file_type = "stl"
        bbox = compute_bbox(new_facets)
        self.canvas_3d.load_stl(new_facets, bbox)
        if not fit and self.canvas_3d.scale > 0:
            pass
        self._sync_dimension_fields()
        self._sync_split_limits()
        self._update_info_panel("modelo_editado.stl")
        if log_msg:
            self.gcode_text.append(log_msg)
            self.status_lbl.setText(log_msg.replace("// ", ""))

    def _sync_dimension_fields(self):
        self._updating_dims = True
        self.spin_dim_x.setValue(max(1.0, self.canvas_3d.size_x))
        self.spin_dim_y.setValue(max(1.0, self.canvas_3d.size_y))
        self.spin_dim_z.setValue(max(1.0, self.canvas_3d.size_z))
        self._updating_dims = False

    def _on_dim_edited(self, axis: str, new_val: float):
        if self._updating_dims or not self.chk_uniform.isChecked() or not self.canvas_3d.facets:
            return
        sx, sy, sz = self.canvas_3d.size_x, self.canvas_3d.size_y, self.canvas_3d.size_z
        base = sx if axis == "x" else (sy if axis == "y" else sz)
        if base <= 1e-6:
            return
        ratio = new_val / base
        self._updating_dims = True
        if axis != "x": self.spin_dim_x.setValue(max(1.0, sx * ratio))
        if axis != "y": self.spin_dim_y.setValue(max(1.0, sy * ratio))
        if axis != "z": self.spin_dim_z.setValue(max(1.0, sz * ratio))
        self._updating_dims = False

    def _update_info_panel(self, filename: str):
        dx, dy, dz = self.canvas_3d.size_x, self.canvas_3d.size_y, self.canvas_3d.size_z
        min_x, max_x, min_y, max_y, min_z, max_z = self.canvas_3d.bbox
        self.info_lbl.setText(
            f"Archivo: {filename}\n"
            f"Dimensiones: {dx:.1f} × {dy:.1f} × {dz:.1f} mm\n"
            f"Triángulos: {len(self.canvas_3d.facets):,}\n"
            f"X: [{min_x:.1f}, {max_x:.1f}] mm\n"
            f"Y: [{min_y:.1f}, {max_y:.1f}] mm\n"
            f"Z: [{min_z:.1f}, {max_z:.1f}] mm"
        )

    # -------------------------------------------------------------------------
    # ACCIONES DE CÁMARA, PANELES Y RIBBON
    # -------------------------------------------------------------------------

    def _toggle_cad_panel(self, checked: bool):
        self.cad_panel.setVisible(checked)

    def _toggle_info_panel(self, checked: bool):
        self.info_panel.setVisible(checked)

    def _toggle_grid(self, checked: bool):
        self.canvas_3d.show_grid = checked
        self.canvas_3d.update()

    def _on_mode_changed(self, mode_text: str):
        mapping = {
            "Sólido + Aristas": "solid_edges",
            "Sólido CAD": "solid",
            "Malla Wireframe": "wireframe",
            "Rayos X": "xray",
            "Trayectoria G-Code": "gcode",
        }
        self.canvas_3d.mode = mapping.get(mode_text, "solid_edges")
        self.canvas_3d.update()

    def _on_material_changed(self, mat_name: str):
        self.canvas_3d.material_name = mat_name
        self.canvas_3d.update()

    def _set_preset_view(self, rx: float, ry: float):
        self.canvas_3d.rot_x = rx
        self.canvas_3d.rot_y = ry
        self.canvas_3d.update()

    def _reset_camera(self):
        self.canvas_3d.rot_x = -62.0
        self.canvas_3d.rot_y = 32.0
        self.canvas_3d._auto_fit_scale()

    def _on_canvas_view_changed(self, scale: float):
        self.zoom_lbl.setText(f"Escala: {scale:.2f}x")

    def _on_layer_slider_changed(self, val: int):
        self.canvas_3d.selected_layer = val
        total = len(self.canvas_3d.gcode_layers)
        self.layer_lbl.setText(f"Capa G-Code: {val + 1}/{total}" if total else "Capa G-Code: -/-")
        self.canvas_3d.update()

    def _focus_cad_tab(self, idx: int):
        if not self.cad_panel.isVisible():
            self.cad_panel.setVisible(True)
            self.btn_toggle_cad.setChecked(True)
        self.cad_tabs.setCurrentIndex(idx)

    def _focus_cutout_shape(self, shape: str):
        self._focus_cad_tab(2)
        self.combo_cut_shape.setCurrentIndex(0 if shape == "rect" else 1)

    def _on_cad_tab_changed(self, idx: int):
        if not hasattr(self, "canvas_3d"):
            return
        self.canvas_3d.set_preview_split(None, 0.0)
        self.canvas_3d.set_preview_cutout(None, "rect", 0, 0, 10, 10)
        if idx == 1:
            self._update_split_preview()
        elif idx == 2:
            self._update_cutout_preview()

    # -------------------------------------------------------------------------
    # OPERACIONES CAD SOBRE EL STL
    # -------------------------------------------------------------------------

    def _create_default_enclosure(self):
        w = self.spin_dim_x.value() if self.spin_dim_x.value() >= 20 else 90.0
        d = self.spin_dim_y.value() if self.spin_dim_y.value() >= 20 else 130.0
        h = self.spin_dim_z.value() if self.spin_dim_z.value() >= 10 else 30.0
        facets = generate_enclosure_mesh(
            w, d, h,
            wall_t=self.spin_wall_t.value(),
            add_lid=self.chk_new_lid.isChecked(),
            add_posts=self.chk_new_posts.isChecked(),
            add_tabs=self.chk_new_tabs.isChecked(),
        )
        self._apply_mesh_update(facets, f"// Gabinete paramétrico creado ({w:.1f}×{d:.1f}×{h:.1f} mm).")
        self.canvas_3d._auto_fit_scale()

    def _apply_resize(self):
        if not self.canvas_3d.facets:
            return
        nx, ny, nz = self.spin_dim_x.value(), self.spin_dim_y.value(), self.spin_dim_z.value()
        resized = resize_mesh(self.canvas_3d.facets, nx, ny, nz)
        self._apply_mesh_update(resized, f"// Redimensionado a {nx:.1f} × {ny:.1f} × {nz:.1f} mm.")

    def _apply_rotate(self, axis: str):
        if not self.canvas_3d.facets:
            return
        rotated = rotate_mesh_90(self.canvas_3d.facets, axis)
        self._apply_mesh_update(rotated, f"// Rotado 90° en eje {axis.upper()} y asentado en cama.")

    def _apply_align_bed(self):
        if not self.canvas_3d.facets:
            return
        aligned = align_mesh_to_bed(self.canvas_3d.facets)
        self._apply_mesh_update(aligned, "// Modelo centrado en XY y asentado en Z=0.")

    def _get_split_axis_code(self) -> str:
        idx = self.combo_split_axis.currentIndex()
        return ("y", "x", "z")[idx]

    def _sync_split_limits(self):
        if not self.canvas_3d.facets:
            return
        axis = self._get_split_axis_code()
        b = self.canvas_3d.bbox
        lo, hi = (b[0], b[1]) if axis == "x" else ((b[2], b[3]) if axis == "y" else (b[4], b[5]))
        mid = (lo + hi) * 0.5
        self.spin_split_pos.blockSignals(True)
        self.spin_split_pos.setRange(lo + 0.5, hi - 0.5)
        self.spin_split_pos.setValue(mid)
        self.spin_split_pos.blockSignals(False)
        self.slider_split.blockSignals(True)
        self.slider_split.setValue(50)
        self.slider_split.blockSignals(False)
        if self.cad_tabs.currentIndex() == 1:
            self._update_split_preview()

    def _on_split_slider(self, val: int):
        if not self.canvas_3d.facets:
            return
        axis = self._get_split_axis_code()
        b = self.canvas_3d.bbox
        lo, hi = (b[0], b[1]) if axis == "x" else ((b[2], b[3]) if axis == "y" else (b[4], b[5]))
        pos = lo + (hi - lo) * (val / 100.0)
        self.spin_split_pos.setValue(pos)

    def _update_split_preview(self):
        if self.cad_tabs.currentIndex() == 1 and self.chk_split_preview.isChecked() and self.canvas_3d.facets:
            self.canvas_3d.set_preview_split(self._get_split_axis_code(), self.spin_split_pos.value())
        else:
            self.canvas_3d.set_preview_split(None, 0.0)

    def _apply_split(self, mode: str):
        if not self.canvas_3d.facets:
            return
        axis = self._get_split_axis_code()
        pos = self.spin_split_pos.value()
        part_a, part_b = split_mesh_by_plane(self.canvas_3d.facets, axis, pos)
        if mode == "keep_a":
            result = part_a
            msg = f"// Corte en {axis.upper()}={pos:.1f} mm (conservada Parte A)."
        elif mode == "keep_b":
            result = part_b
            msg = f"// Corte en {axis.upper()}={pos:.1f} mm (conservada Parte B)."
        else:
            gap = self.spin_split_gap.value() * 0.5
            idx = {"x": 0, "y": 1, "z": 2}[axis]

            def _shift(facets_list, delta):
                out = []
                for n, v1, v2, v3 in facets_list:
                    def _s(v):
                        c = [v[0], v[1], v[2]]
                        c[idx] += delta
                        return (c[0], c[1], c[2])
                    out.append((n, _s(v1), _s(v2), _s(v3)))
                return out

            result = _shift(part_a, -gap) + _shift(part_b, gap)
            msg = f"// Modelo dividido en {axis.upper()}={pos:.1f} mm (separación {gap * 2:.1f} mm)."

        self.canvas_3d.set_preview_split(None, 0.0)
        self._apply_mesh_update(result, msg)

    def _export_split_parts(self):
        if not self.canvas_3d.facets:
            return
        folder = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta para exportar Parte A y B")
        if not folder:
            return
        axis = self._get_split_axis_code()
        pos = self.spin_split_pos.value()
        part_a, part_b = split_mesh_by_plane(self.canvas_3d.facets, axis, pos)
        base_name = os.path.splitext(self.item_calc.get("name", "gabinete"))[0].replace(" ", "_")
        path_a = os.path.join(folder, f"{base_name}_parteA.stl")
        path_b = os.path.join(folder, f"{base_name}_parteB.stl")
        write_binary_stl(path_a, align_mesh_to_bed(part_a))
        write_binary_stl(path_b, align_mesh_to_bed(part_b))
        QMessageBox.information(self, "Exportación Completa", f"Partes exportadas:\n- {path_a}\n- {path_b}")

    def _on_cut_shape_changed(self, idx: int):
        is_circ = (idx == 1)
        self.lbl_cut_w.setText("Diámetro (mm):" if is_circ else "Ancho (mm):")
        self.lbl_cut_h.setVisible(not is_circ)
        self.spin_cut_h.setVisible(not is_circ)
        self._update_cutout_preview()

    def _get_cutout_params(self):
        axis = ("z", "y", "x")[self.combo_cut_axis.currentIndex()]
        shape = "rect" if self.combo_cut_shape.currentIndex() == 0 else "circle"
        return axis, shape, self.spin_cut_u.value(), self.spin_cut_v.value(), self.spin_cut_w.value(), self.spin_cut_h.value()

    def _center_cutout_coords(self):
        if not self.canvas_3d.facets:
            return
        b = self.canvas_3d.bbox
        axis = ("z", "y", "x")[self.combo_cut_axis.currentIndex()]
        if axis == "z":
            cu, cv = (b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5
        elif axis == "y":
            cu, cv = (b[0] + b[1]) * 0.5, (b[4] + b[5]) * 0.5
        else:
            cu, cv = (b[2] + b[3]) * 0.5, (b[4] + b[5]) * 0.5
        self.spin_cut_u.setValue(cu)
        self.spin_cut_v.setValue(cv)

    def _update_cutout_preview(self):
        if self.cad_tabs.currentIndex() == 2 and self.chk_cut_preview.isChecked() and self.canvas_3d.facets:
            self.canvas_3d.set_preview_cutout(*self._get_cutout_params())
        else:
            self.canvas_3d.set_preview_cutout(None, "rect", 0, 0, 10, 10)

    def _apply_cutout(self):
        if not self.canvas_3d.facets:
            return
        axis, shape, cu, cv, w_or_d, h = self._get_cutout_params()
        b = self.canvas_3d.bbox
        lo, hi = (b[4], b[5]) if axis == "z" else ((b[2], b[3]) if axis == "y" else (b[0], b[1]))
        mid = (lo + hi) * 0.5
        side_idx = self.combo_cut_side.currentIndex()
        if side_idx == 0:
            d_min, d_max = mid, hi + 1.0
        elif side_idx == 1:
            d_min, d_max = lo - 1.0, mid
        else:
            d_min, d_max = lo - 1.0, hi + 1.0

        cut_facets = punch_opening_in_mesh(
            self.canvas_3d.facets, axis, shape, cu, cv, w_or_d, h, d_min, d_max
        )
        desc = f"{w_or_d:.1f}mm" if shape == "circle" else f"{w_or_d:.1f}×{h:.1f}mm"
        self._apply_mesh_update(cut_facets, f"// Apertura {shape} ({desc}) perforada en eje {axis.upper()}.")

    def _apply_add_tabs(self):
        if not self.canvas_3d.facets:
            return
        side_modes = ("lr_2", "lr_4", "fb_2", "fb_4")
        hole_diams = (3.4, 4.4, 5.4, 2.8)
        mode = side_modes[self.combo_tab_sides.currentIndex()]
        hole_d = hole_diams[self.combo_tab_hole.currentIndex()]
        updated = add_mounting_tabs_to_mesh(
            self.canvas_3d.facets, mode,
            self.spin_tab_w.value(), self.spin_tab_ext.value(),
            self.spin_tab_t.value(), hole_d
        )
        self._apply_mesh_update(updated, f"// Pestañas de sujeción agregadas (agujero Ø{hole_d:.1f} mm).")

    def _apply_add_posts(self):
        if not self.canvas_3d.facets:
            return
        placement = "corners" if self.combo_post_mode.currentIndex() == 0 else "custom"
        updated = add_screw_posts_to_mesh(
            self.canvas_3d.facets, placement,
            self.spin_post_x.value(), self.spin_post_y.value(),
            self.spin_post_od.value(), self.spin_post_id.value(),
            self.spin_post_h.value(), self.spin_post_z.value()
        )
        self._apply_mesh_update(updated, "// Puntos / pilares para tornillos agregados al modelo.")

    # -------------------------------------------------------------------------
    # PARSEO, CARGA, EXPORTACIÓN Y GUARDADO
    # -------------------------------------------------------------------------

    def _open_file_dialog(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir Archivo 3D / G-Code", "", "Archivos 3D (*.stl *.gcode *.g)"
        )
        if path:
            self._process_file(path)

    def _export_stl_dialog(self):
        if not self.canvas_3d.facets:
            QMessageBox.warning(self, "Aviso", "No hay malla STL cargada para exportar.")
            return
        default_name = f"{self.item_calc.get('name', 'modelo').replace(' ', '_')}.stl"
        path, _ = QFileDialog.getSaveFileName(self, "Exportar STL Modificado", default_name, "STL (*.stl)")
        if path:
            write_binary_stl(path, self.canvas_3d.facets)
            QMessageBox.information(self, "Éxito", f"Archivo STL exportado en:\n{path}")

    def _process_file(self, file_path: str):
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".stl":
            facets, bbox = self._parse_stl(file_path)
            if facets:
                self.undo_stack.clear()
                self.redo_stack.clear()
                self.current_file_type = "stl"
                self.canvas_3d.load_stl(facets, bbox)
                self._sync_dimension_fields()
                self._sync_split_limits()
                self._update_info_panel(os.path.basename(file_path))
                self.gcode_text.setText("// Archivo STL cargado correctamente.\n// Herramientas CAD habilitadas.")
                self._save_imported_file(file_path, "model.stl")
        elif ext in (".gcode", ".g"):
            layers, bbox, code_lines = self._parse_gcode(file_path)
            if layers:
                self.current_file_type = "gcode"
                self.canvas_3d.load_gcode(layers, bbox)
                self.mode_combo.setCurrentText("Trayectoria G-Code")
                self.layer_slider.setRange(0, len(layers) - 1)
                self.layer_slider.setValue(len(layers) - 1)
                self.layer_lbl.setText(f"Capa G-Code: {len(layers)}/{len(layers)}")
                dim_x, dim_y, dim_z = self.canvas_3d.size_x, self.canvas_3d.size_y, self.canvas_3d.size_z
                self.info_lbl.setText(
                    f"Archivo G-Code: {os.path.basename(file_path)}\n"
                    f"Volumen: {dim_x:.1f} × {dim_y:.1f} × {dim_z:.1f} mm\n"
                    f"Capas Z: {len(layers)}\n"
                    f"Líneas: {len(code_lines):,}"
                )
                self.gcode_text.setText("\n".join(code_lines[:500]))
                self._save_imported_file(file_path, "model.gcode")

    def _parse_stl(self, file_path: str):
        facets = []
        min_x = min_y = min_z = float("inf")
        max_x = max_y = max_z = float("-inf")
        try:
            with open(file_path, "rb") as f:
                header = f.read(80)
                if len(header) < 80:
                    return [], (0, 0, 0, 0, 0, 0)
                count_bytes = f.read(4)
                if len(count_bytes) == 4:
                    count = struct.unpack("<I", count_bytes)[0]
                    expected = 84 + count * 50
                    if os.path.getsize(file_path) == expected:
                        for _ in range(count):
                            data = f.read(50)
                            if len(data) < 50:
                                break
                            nx, ny, nz, x1, y1, z1, x2, y2, z2, x3, y3, z3 = struct.unpack("<12f", data[:48])
                            facets.append(((nx, ny, nz), (x1, y1, z1), (x2, y2, z2), (x3, y3, z3)))
                            for x, y, z in ((x1, y1, z1), (x2, y2, z2), (x3, y3, z3)):
                                if x < min_x: min_x = x
                                if x > max_x: max_x = x
                                if y < min_y: min_y = y
                                if y > max_y: max_y = y
                                if z < min_z: min_z = z
                                if z > max_z: max_z = z
                        return facets, (min_x, max_x, min_y, max_y, min_z, max_z)

            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            cur_normal = (0.0, 0.0, 1.0)
            cur_verts = []
            for line in lines:
                line_s = line.strip().lower()
                if line_s.startswith("facet normal"):
                    parts = line_s.split()
                    if len(parts) >= 5:
                        cur_normal = (float(parts[2]), float(parts[3]), float(parts[4]))
                elif line_s.startswith("vertex"):
                    parts = line_s.split()
                    if len(parts) >= 4:
                        v = (float(parts[1]), float(parts[2]), float(parts[3]))
                        cur_verts.append(v)
                        min_x, max_x = min(min_x, v[0]), max(max_x, v[0])
                        min_y, max_y = min(min_y, v[1]), max(max_y, v[1])
                        min_z, max_z = min(min_z, v[2]), max(max_z, v[2])
                elif line_s.startswith("endfacet"):
                    if len(cur_verts) == 3:
                        facets.append((cur_normal, cur_verts[0], cur_verts[1], cur_verts[2]))
                    cur_verts = []
            return facets, (min_x, max_x, min_y, max_y, min_z, max_z)
        except Exception as e:
            print(f"Error parsing STL: {e}")
            return [], (0, 0, 0, 0, 0, 0)

    def _parse_gcode(self, file_path: str):
        layers = []
        code_lines = []
        min_x = min_y = min_z = float("inf")
        max_x = max_y = max_z = float("-inf")
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            code_lines = lines
            cur_x = cur_y = cur_z = 0.0
            cur_paths = []
            cur_layer_z = 0.0

            for line in lines:
                line_s = line.strip()
                if not line_s or line_s.startswith(";"):
                    continue
                parts = line_s.split()
                cmd = parts[0].upper()
                if cmd in ("G0", "G1", "G00", "G01"):
                    nx, ny, nz = cur_x, cur_y, cur_z
                    is_move = False
                    for p in parts[1:]:
                        pu = p.upper()
                        if pu.startswith("X"):
                            nx = float(p[1:]); is_move = True
                        elif pu.startswith("Y"):
                            ny = float(p[1:]); is_move = True
                        elif pu.startswith("Z"):
                            nz = float(p[1:]); is_move = True
                    if nz != cur_layer_z and cur_paths:
                        layers.append({"z": cur_layer_z, "paths": list(cur_paths)})
                        cur_paths = []
                        cur_layer_z = nz
                    if is_move:
                        cur_paths.append(((cur_x, cur_y, cur_z), (nx, ny, nz)))
                        min_x, max_x = min(min_x, nx), max(max_x, nx)
                        min_y, max_y = min(min_y, ny), max(max_y, ny)
                        min_z, max_z = min(min_z, nz), max(max_z, nz)
                    cur_x, cur_y, cur_z = nx, ny, nz

            if cur_paths:
                layers.append({"z": cur_layer_z, "paths": cur_paths})
            return layers, (min_x, max_x, min_y, max_y, min_z, max_z), code_lines
        except Exception as e:
            print(f"Error parsing G-Code: {e}")
            return [], (0, 0, 0, 0, 0, 0), []

    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir, exist_ok=True)

    def _save_imported_file(self, source_path: str, target_name: str):
        self._ensure_storage_dir()
        try:
            dest = os.path.join(self.storage_dir, target_name)
            if os.path.abspath(source_path) != os.path.abspath(dest):
                shutil.copy2(source_path, dest)
        except Exception as e:
            print(f"Error saving imported file: {e}")

    def _load_content(self):
        if not os.path.exists(self.storage_dir):
            return
        stl_path = os.path.join(self.storage_dir, "model.stl")
        gcode_path = os.path.join(self.storage_dir, "model.gcode")
        if os.path.exists(stl_path):
            self._process_file(stl_path)
        elif os.path.exists(gcode_path):
            self._process_file(gcode_path)

    def _save_content(self):
        self._ensure_storage_dir()
        if self.current_file_type == "stl" and self.canvas_3d.facets:
            stl_path = os.path.join(self.storage_dir, "model.stl")
            write_binary_stl(stl_path, self.canvas_3d.facets)
        QMessageBox.information(self, "Éxito", "Modelo 3D / G-Code guardado en el proyecto.")
        self.saved.emit()
