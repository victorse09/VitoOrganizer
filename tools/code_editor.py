# =============================================================================
# Vito Organizer - Suite de Editor de Código IDE (Estilo VSCode / Sublime Text)
# Diseño coherente con WordDocumentProcessorWidget (sin emojis, iconos SVG)
# =============================================================================

import os
import re
import json
from PyQt6.QtCore import (
    Qt, pyqtSignal, QRect, QRectF, QSize, QPoint, QRegularExpression,
    QTimer, QByteArray, QEvent
)
from PyQt6.QtGui import (
    QFont, QColor, QIcon, QPixmap, QPainter, QPen, QBrush, QPalette,
    QTextCursor, QTextCharFormat, QSyntaxHighlighter, QTextDocument,
    QKeySequence, QShortcut, QFontDatabase
)
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QPlainTextEdit,
    QTextEdit, QLineEdit, QComboBox, QSplitter, QMessageBox, QFileDialog,
    QFrame, QDialog, QInputDialog, QTabWidget, QMenu, QApplication, QSlider,
    QTreeWidget, QTreeWidgetItem, QCheckBox, QToolButton, QListWidget, QListWidgetItem
)


def make_code_svg_icon(svg_xml: str, size: int = 18) -> QIcon:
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


# Catálogo de iconos SVG para la cinta del Editor de Código IDE (consistente con word_editor.py)
CODE_SVG_ICONS = {
    "undo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg>""",
    "redo": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3l3 2.7"/></svg>""",
    "new_tab": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/></svg>""",
    "rename_tab": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg>""",
    "import_file": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>""",
    "export_file": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>""",
    "template": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#7C3AED" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>""",
    "snippet": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/><line x1="14" y1="4" x2="10" y2="20"/></svg>""",
    "comment": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="9" y1="4" x2="4" y2="20"/><line x1="15" y1="4" x2="10" y2="20"/><line x1="14" y1="12" x2="21" y2="12"/></svg>""",
    "duplicate": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>""",
    "move_up": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m18 15-6-6-6 6"/><line x1="4" y1="5" x2="20" y2="5"/></svg>""",
    "move_down": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/><line x1="4" y1="19" x2="20" y2="19"/></svg>""",
    "indent": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 8 7 12 3 16"/><line x1="21" y1="6" x2="11" y2="6"/><line x1="21" y1="12" x2="11" y2="12"/><line x1="21" y1="18" x2="11" y2="18"/></svg>""",
    "outdent": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="7 8 3 12 7 16"/><line x1="21" y1="6" x2="11" y2="6"/><line x1="21" y1="12" x2="11" y2="12"/><line x1="21" y1="18" x2="11" y2="18"/></svg>""",
    "format": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/></svg>""",
    "sort": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 16 4 4 4-4"/><path d="M7 20V4"/><line x1="11" y1="4" x2="21" y2="4"/><line x1="11" y1="8" x2="18" y2="8"/><line x1="11" y1="12" x2="15" y2="12"/></svg>""",
    "wrap": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="6" x2="21" y2="6"/><path d="M3 12h15a3 3 0 1 1 0 6h-4"/><polyline points="16 16 14 18 16 20"/><line x1="3" y1="18" x2="10" y2="18"/></svg>""",
    "minimap": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><line x1="15" y1="3" x2="15" y2="21"/><line x1="17" y1="7" x2="19" y2="7"/><line x1="17" y1="11" x2="19" y2="11"/><line x1="17" y1="15" x2="19" y2="15"/></svg>""",
    "outline": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/><line x1="13" y1="8" x2="18" y2="8"/><line x1="13" y1="12" x2="18" y2="12"/><line x1="13" y1="16" x2="18" y2="16"/></svg>""",
    "goto_line": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>""",
    "copy": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect width="8" height="4" x="8" y="2" rx="1" ry="1"/></svg>""",
    "search": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>""",
    "code_badge": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>""",
}


# Paletas de temas estilo IDE (VSCode Dark+, Monokai Sublime, Catppuccin Mocha, GitHub Light)
IDE_THEMES = {
    "VSCode Dark+": {
        "editor_bg": "#1E1E1E",
        "editor_fg": "#D4D4D4",
        "gutter_bg": "#181818",
        "gutter_fg": "#858585",
        "gutter_active": "#C6C6C6",
        "active_line": "#282828",
        "selection_bg": "#264F78",
        "selection_fg": "#FFFFFF",
        "indent_guide": "#333333",
        "bracket_bg": "#3A3D41",
        "keyword": "#569CD6",
        "control": "#C586C0",
        "builtin": "#4EC9B0",
        "string": "#CE9178",
        "comment": "#6A9955",
        "number": "#B5CEA8",
        "function": "#DCDCAA",
        "preproc": "#C586C0",
        "operator": "#D4D4D4",
    },
    "Sublime Monokai": {
        "editor_bg": "#272822",
        "editor_fg": "#F8F8F2",
        "gutter_bg": "#1F201B",
        "gutter_fg": "#90908A",
        "gutter_active": "#F8F8F2",
        "active_line": "#3E3D32",
        "selection_bg": "#49483E",
        "selection_fg": "#FFFFFF",
        "indent_guide": "#3B3A32",
        "bracket_bg": "#59584E",
        "keyword": "#F92672",
        "control": "#F92672",
        "builtin": "#66D9EF",
        "string": "#E6DB74",
        "comment": "#75715E",
        "number": "#AE81FF",
        "function": "#A6E22E",
        "preproc": "#FD971F",
        "operator": "#F92672",
    },
    "Catppuccin Mocha": {
        "editor_bg": "#1E1E2E",
        "editor_fg": "#CDD6F4",
        "gutter_bg": "#181825",
        "gutter_fg": "#6C7086",
        "gutter_active": "#F9E2AF",
        "active_line": "#252637",
        "selection_bg": "#45475A",
        "selection_fg": "#FFFFFF",
        "indent_guide": "#313244",
        "bracket_bg": "#585B70",
        "keyword": "#CBA6F7",
        "control": "#F38BA8",
        "builtin": "#89B4FA",
        "string": "#A6E3A1",
        "comment": "#6C7086",
        "number": "#FAB387",
        "function": "#89DCEB",
        "preproc": "#F9E2AF",
        "operator": "#94E2D5",
    },
    "GitHub Light": {
        "editor_bg": "#FFFFFF",
        "editor_fg": "#24292F",
        "gutter_bg": "#F6F8FA",
        "gutter_fg": "#8C959F",
        "gutter_active": "#24292F",
        "active_line": "#F0F4F8",
        "selection_bg": "#B6E3FF",
        "selection_fg": "#0A3069",
        "indent_guide": "#E2E8F0",
        "bracket_bg": "#D8E1EB",
        "keyword": "#CF222E",
        "control": "#8250DF",
        "builtin": "#0550AE",
        "string": "#0A3069",
        "comment": "#6E7781",
        "number": "#0550AE",
        "function": "#8250DF",
        "preproc": "#953800",
        "operator": "#CF222E",
    },
}


CODE_TEMPLATES = {
    "Arduino": """// --- Plantilla Arduino / ESP32 ---
const int PIN_LED = LED_BUILTIN;
unsigned long prevMillis = 0;
const long intervalMs = 1000;

void setup() {
    Serial.begin(115200);
    pinMode(PIN_LED, OUTPUT);
    Serial.println("Sistema iniciado correctamente.");
}

void loop() {
    unsigned long currentMillis = millis();
    if (currentMillis - prevMillis >= intervalMs) {
        prevMillis = currentMillis;
        digitalWrite(PIN_LED, !digitalRead(PIN_LED));
    }
}
""",
    "Pascal": """{ --- Plantilla Pascal --- }
program MiProyecto;

var
  nombre: string;
  contador: integer;

begin
  writeln('===================================');
  writeln('      PROYECTO EN PASCAL           ');
  writeln('===================================');
  write('Ingresa tu nombre: ');
  readln(nombre);
  writeln('Hola, ', nombre, '!');
end.
""",
    "BASIC": """10 REM --- Plantilla BASIC ---
20 CLS
30 PRINT "================================="
40 PRINT "      PROYECTO EN BASIC          "
50 PRINT "================================="
60 INPUT "INGRESE SU NOMBRE: ", N$
70 PRINT "HOLA "; N$
80 END
""",
    "Python": """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"Módulo de desarrollo y pruebas técnicas.\"\"\"


class ProcesadorDatos:
    def __init__(self, nombre: str):
        self.nombre = nombre

    def ejecutar(self, valores: list[float]) -> float:
        if not valores:
            return 0.0
        promedio = sum(valores) / len(valores)
        print(f"[{self.nombre}] Promedio calculado: {promedio:.3f}")
        return promedio


def main():
    proc = ProcesadorDatos("Sensor_Lab")
    proc.ejecutar([12.4, 15.1, 14.8, 13.9])


if __name__ == "__main__":
    main()
""",
    "C / C++": """#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

int main(int argc, char *argv[]) {
    printf("=== Proyecto C / C++ ===\\n");
    for (int i = 0; i < 5; ++i) {
        printf("Iteracion #%d\\n", i + 1);
    }
    return EXIT_SUCCESS;
}
""",
    "JavaScript": """// --- Plantilla JavaScript ---
class Controlador {
    constructor(nombre) {
        this.nombre = nombre;
    }

    iniciar() {
        console.log(`[${this.nombre}] Inicializado correctamente.`);
    }
}

const app = new Controlador("Laboratorio");
app.iniciar();
""",
    "HTML / CSS": """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Panel Técnico</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #1e1e2e; color: #cdd6f4; padding: 24px; }
        .card { background: #313244; border-radius: 8px; padding: 16px; border: 1px solid #45475a; }
    </style>
</head>
<body>
    <div class="card">
        <h1>Panel de Proyecto</h1>
        <p>Contenido del módulo web.</p>
    </div>
</body>
</html>
""",
    "JSON": """{
  "proyecto": "Mi Proyecto",
  "version": "1.0.0",
  "configuracion": {
    "activo": true,
    "puerto": 8080,
    "parametros": [10, 20, 30]
  }
}
""",
    "SQL": """-- --- Plantilla SQL ---
CREATE TABLE mediciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sensor VARCHAR(100) NOT NULL,
    valor REAL NOT NULL,
    fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
);

SELECT sensor, AVG(valor) AS promedio
FROM mediciones
GROUP BY sensor;
""",
    "Shell / Bash": """#!/bin/bash
set -euo pipefail

echo "================================="
echo "   EJECUTANDO SCRIPT BASH        "
echo "================================="
echo "Directorio actual: $(pwd)"
""",
    "Assembler (ASM)": """; --- Plantilla Ensamblador (Z80 / x86 / 6502) ---
    ORG $8000

START:
    LD A, $00
    LD B, $0A
LOOP:
    INC A
    DJNZ LOOP
    RET
""",
    "Plain Code": """// Archivo de código o notas técnicas
""",
}


CODE_SNIPPETS = {
    "Arduino": [
        ("Lectura Analógica y Voltaje", "int raw = analogRead(A0);\nfloat voltaje = raw * (5.0 / 1023.0);\nSerial.println(voltaje, 3);\n"),
        ("Comunicación I2C (Wire)", "#include <Wire.h>\n\nvoid initI2C() {\n    Wire.begin();\n    Wire.setClock(400000);\n}\n"),
        ("Temporizador no bloqueante (millis)", "static unsigned long tPrev = 0;\nif (millis() - tPrev >= 500) {\n    tPrev = millis();\n    // Acción periódica\n}\n"),
        ("Configuración PWM", "analogWrite(9, 128); // Ciclo de trabajo 50%\n"),
    ],
    "Python": [
        ("Clase con dataclass", "from dataclasses import dataclass\n\n@dataclass\nclass Medicion:\n    nombre: str\n    valor: float\n    unidad: str = 'V'\n"),
        ("Lectura / Escritura JSON", "with open('datos.json', 'r', encoding='utf-8') as f:\n    datos = json.load(f)\n"),
        ("Bloque try / except", "try:\n    resultado = procesar()\nexcept Exception as err:\n    print(f'Error: {err}')\n"),
        ("Gráfico rápido Matplotlib", "import matplotlib.pyplot as plt\n\nplt.figure(figsize=(8, 4))\nplt.plot(x, y, label='Señal')\nplt.grid(True)\nplt.legend()\nplt.show()\n"),
    ],
    "C / C++": [
        ("Estructura typedef", "typedef struct {\n    uint16_t id;\n    float valor;\n} SensorData_t;\n"),
        ("Bucle for estándar", "for (size_t i = 0; i < count; ++i) {\n    // código\n}\n"),
        ("Switch / Case", "switch (estado) {\n    case 0:\n        break;\n    default:\n        break;\n}\n"),
    ],
    "Pascal": [
        ("Procedimiento", "procedure ProcesarDatos(valor: integer);\nbegin\n  writeln('Valor: ', valor);\nend;\n"),
        ("Función", "function Calcular(x: real): real;\nbegin\n  Calcular := x * 2.0;\nend;\n"),
        ("Bucle For..Do", "for i := 1 to 10 do\nbegin\n  writeln(i);\nend;\n"),
    ],
    "BASIC": [
        ("Bucle FOR..NEXT", "100 FOR I = 1 TO 10\n110 PRINT \"PASO \"; I\n120 NEXT I\n"),
        ("Subrutina GOSUB", "200 GOSUB 500\n210 END\n500 REM SUBRUTINA\n510 PRINT \"EJECUTANDO SUBRUTINA\"\n520 RETURN\n"),
    ],
}


# =============================================================================
# 1. RESALTADOR DE SINTAXIS MULTILENGUAJE Y MULTITEMA
# =============================================================================

class CodeSyntaxHighlighter(QSyntaxHighlighter):
    """Resaltador de sintaxis para múltiples lenguajes con soporte de temas IDE."""
    def __init__(self, document, language="Python", theme_name="VSCode Dark+"):
        super().__init__(document)
        self.language = language
        self.theme_name = theme_name if theme_name in IDE_THEMES else "VSCode Dark+"
        self._rules = []
        self._build_rules()

    def set_language(self, language: str):
        self.language = language
        self._build_rules()
        self.rehighlight()

    def set_theme(self, theme_name: str):
        if theme_name in IDE_THEMES:
            self.theme_name = theme_name
            self._build_rules()
            self.rehighlight()

    def _build_rules(self):
        self._rules.clear()
        palette = IDE_THEMES.get(self.theme_name, IDE_THEMES["VSCode Dark+"])

        fmt_keyword = QTextCharFormat()
        fmt_keyword.setForeground(QColor(palette["keyword"]))
        fmt_keyword.setFontWeight(QFont.Weight.Bold)

        fmt_control = QTextCharFormat()
        fmt_control.setForeground(QColor(palette["control"]))
        fmt_control.setFontWeight(QFont.Weight.Bold)

        fmt_builtin = QTextCharFormat()
        fmt_builtin.setForeground(QColor(palette["builtin"]))

        fmt_string = QTextCharFormat()
        fmt_string.setForeground(QColor(palette["string"]))

        fmt_comment = QTextCharFormat()
        fmt_comment.setForeground(QColor(palette["comment"]))
        fmt_comment.setFontItalic(True)

        fmt_number = QTextCharFormat()
        fmt_number.setForeground(QColor(palette["number"]))

        fmt_function = QTextCharFormat()
        fmt_function.setForeground(QColor(palette["function"]))

        fmt_preproc = QTextCharFormat()
        fmt_preproc.setForeground(QColor(palette["preproc"]))

        keywords = []
        controls = []
        builtins = []

        if self.language in ("Python", "Plain Code"):
            keywords = ["and", "as", "async", "await", "class", "def", "del", "False", "global", "import", "in", "is", "lambda", "None", "nonlocal", "not", "or", "True", "with"]
            controls = ["assert", "break", "continue", "elif", "else", "except", "finally", "for", "from", "if", "pass", "raise", "return", "try", "while", "yield"]
            builtins = ["self", "int", "float", "str", "list", "dict", "set", "tuple", "bool", "print", "len", "range", "enumerate", "zip", "open", "super", "isinstance"]
        elif self.language in ("C / C++", "Arduino"):
            keywords = ["auto", "char", "const", "double", "enum", "extern", "float", "inline", "int", "long", "register", "short", "signed", "sizeof", "static", "struct", "typedef", "union", "unsigned", "void", "volatile", "class", "namespace", "new", "delete", "public", "private", "protected", "template", "using", "bool", "boolean", "byte", "word", "uint8_t", "uint16_t", "uint32_t", "int8_t", "int16_t", "int32_t", "size_t"]
            controls = ["break", "case", "continue", "default", "do", "else", "for", "goto", "if", "return", "switch", "while"]
            builtins = ["setup", "loop", "pinMode", "digitalWrite", "digitalRead", "analogRead", "analogWrite", "delay", "delayMicroseconds", "millis", "micros", "Serial", "Wire", "SPI", "HIGH", "LOW", "INPUT", "OUTPUT", "INPUT_PULLUP", "LED_BUILTIN", "printf", "scanf", "malloc", "free"]
        elif self.language == "Pascal":
            keywords = ["program", "unit", "uses", "type", "var", "const", "begin", "end", "procedure", "function", "array", "record", "file", "set", "string", "integer", "real", "boolean", "char"]
            controls = ["if", "then", "else", "case", "of", "while", "do", "repeat", "until", "for", "to", "downto"]
            builtins = ["writeln", "write", "readln", "read", "inc", "dec", "length", "ord", "chr"]
        elif self.language == "BASIC":
            keywords = ["PRINT", "INPUT", "LET", "DIM", "REM", "END", "CLS", "DATA", "READ", "RESTORE", "STOP", "DEF", "FN", "POKE", "PEEK"]
            controls = ["IF", "THEN", "ELSE", "FOR", "TO", "STEP", "NEXT", "GOTO", "GOSUB", "RETURN", "ON"]
        elif self.language in ("JavaScript", "HTML / CSS"):
            keywords = ["async", "await", "class", "const", "debugger", "delete", "export", "extends", "false", "function", "import", "in", "instanceof", "let", "new", "null", "of", "super", "this", "true", "typeof", "var", "void"]
            controls = ["break", "case", "catch", "continue", "default", "do", "else", "finally", "for", "if", "return", "switch", "throw", "try", "while", "with", "yield"]
            builtins = ["console", "window", "document", "Math", "JSON", "Promise", "Array", "Object", "String", "Number"]
        elif self.language == "SQL":
            keywords = ["SELECT", "FROM", "WHERE", "INSERT", "INTO", "UPDATE", "DELETE", "JOIN", "INNER", "LEFT", "RIGHT", "ON", "GROUP", "BY", "ORDER", "HAVING", "CREATE", "TABLE", "ALTER", "DROP", "INDEX", "AND", "OR", "NOT", "NULL", "PRIMARY", "KEY", "FOREIGN", "REFERENCES", "AS", "DISTINCT", "VALUES", "SET", "DEFAULT", "AUTOINCREMENT"]
            builtins = ["COUNT", "SUM", "AVG", "MIN", "MAX", "COALESCE", "VARCHAR", "INTEGER", "REAL", "TEXT", "DATETIME"]
        elif self.language == "Shell / Bash":
            keywords = ["function", "export", "set", "unset", "alias", "local", "readonly"]
            controls = ["if", "then", "else", "elif", "fi", "for", "do", "done", "while", "until", "case", "esac", "return", "exit"]
            builtins = ["echo", "cd", "pwd", "ls", "grep", "awk", "sed", "cat", "chmod", "chown", "mkdir", "rm", "cp", "mv"]
        elif self.language == "Assembler (ASM)":
            keywords = ["ORG", "EQU", "DB", "DW", "DS", "BYTE", "WORD", "DWORD", "SECTION", "GLOBAL", "EXTERN"]
            controls = ["JMP", "JE", "JNE", "JG", "JL", "JZ", "JNZ", "JC", "JNC", "CALL", "RET", "RETI", "DJNZ", "JR", "BEQ", "BNE", "BSR", "RTS"]
            builtins = ["LD", "LDA", "LDX", "LDY", "STA", "STX", "STY", "MOV", "PUSH", "POP", "ADD", "ADC", "SUB", "SBC", "INC", "DEC", "AND", "OR", "XOR", "CP", "CMP", "NOP", "HLT", "CLI", "STI", "IN", "OUT"]

        opt = (
            QRegularExpression.PatternOption.CaseInsensitiveOption
            if self.language in ("Pascal", "BASIC", "SQL", "Assembler (ASM)")
            else QRegularExpression.PatternOption.NoPatternOption
        )

        for kw in keywords:
            self._rules.append((QRegularExpression(rf"\b{kw}\b", opt), fmt_keyword))
        for ct in controls:
            self._rules.append((QRegularExpression(rf"\b{ct}\b", opt), fmt_control))
        for bi in builtins:
            self._rules.append((QRegularExpression(rf"\b{bi}\b", opt), fmt_builtin))

        # Funciones e identificadores seguidos de '('
        self._rules.append((QRegularExpression(r"\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\()"), fmt_function))

        # Números (hexadecimales, binarios, flotantes, ensamblador $FF)
        self._rules.append((QRegularExpression(r"\b0x[0-9a-fA-F]+\b|\b0b[01]+\b|\$[0-9a-fA-F]+\b|\b\d+(\.\d+)?\b"), fmt_number))

        # Directivas de preprocesador / Decoradores
        if self.language in ("C / C++", "Arduino"):
            self._rules.append((QRegularExpression(r"^\s*#\s*[a-zA-Z_]+.*"), fmt_preproc))
        elif self.language == "Python":
            self._rules.append((QRegularExpression(r"@[a-zA-Z_][a-zA-Z0-9_\.]*"), fmt_preproc))

        # Strings
        self._rules.append((QRegularExpression(r'"([^"\\]|\\.)*"'), fmt_string))
        self._rules.append((QRegularExpression(r"'([^'\\]|\\.)*'"), fmt_string))

        # Comentarios (al final para que prevalezcan sobre tokens internos)
        if self.language in ("Python", "Shell / Bash"):
            self._rules.append((QRegularExpression(r"#.*"), fmt_comment))
        elif self.language in ("C / C++", "Arduino", "JavaScript", "Plain Code"):
            self._rules.append((QRegularExpression(r"//.*"), fmt_comment))
            self._rules.append((QRegularExpression(r"/\*.*?\*/"), fmt_comment))
        elif self.language == "Pascal":
            self._rules.append((QRegularExpression(r"//.*"), fmt_comment))
            self._rules.append((QRegularExpression(r"\{.*?\}"), fmt_comment))
            self._rules.append((QRegularExpression(r"\(\*.*?\*\)"), fmt_comment))
        elif self.language == "BASIC":
            self._rules.append((QRegularExpression(r"\bREM\b.*", QRegularExpression.PatternOption.CaseInsensitiveOption), fmt_comment))
            self._rules.append((QRegularExpression(r"'.*"), fmt_comment))
        elif self.language == "SQL":
            self._rules.append((QRegularExpression(r"--.*"), fmt_comment))
        elif self.language == "Assembler (ASM)":
            self._rules.append((QRegularExpression(r";.*"), fmt_comment))

    def highlightBlock(self, text: str):
        for pattern, fmt in self._rules:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), fmt)


# =============================================================================
# 2. GUTTER DE NÚMEROS DE LÍNEA Y MINIMAPA LATERAL ESTILO VSCODE / SUBLIME
# =============================================================================

class LineNumberArea(QWidget):
    """Área lateral izquierda para renderizar números de línea e indicadores de bloque."""
    def __init__(self, editor):
        super().__init__(editor)
        self.code_editor = editor

    def sizeHint(self):
        return QSize(self.code_editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.code_editor.lineNumberAreaPaintEvent(event)


class CodeMinimapWidget(QWidget):
    """Minimapa vertical de vista general del código al estilo Sublime Text / VSCode."""
    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.editor = editor
        self.setFixedWidth(74)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Minimapa de código (clic o arrastrar para desplazarse)")

    def _scroll_to_y(self, y_pos: int):
        if not self.editor:
            return
        total_blocks = max(1, self.editor.blockCount())
        line_h = 3
        max_drawn_h = max(1, min(self.height(), total_blocks * line_h))
        ratio = max(0.0, min(1.0, y_pos / max_drawn_h))
        sb = self.editor.verticalScrollBar()
        sb.setValue(int(ratio * sb.maximum()))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._scroll_to_y(int(event.position().y()))

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._scroll_to_y(int(event.position().y()))

    def paintEvent(self, event):
        painter = QPainter(self)
        theme = IDE_THEMES.get(self.editor.theme_name, IDE_THEMES["VSCode Dark+"])
        bg_col = QColor(theme["gutter_bg"])
        painter.fillRect(self.rect(), bg_col)

        # Borde separador izquierdo
        painter.setPen(QPen(QColor(theme["indent_guide"]), 1))
        painter.drawLine(0, 0, 0, self.height())

        doc = self.editor.document()
        total_blocks = max(1, doc.blockCount())
        line_step = 3
        max_visible_lines = max(1, self.height() // line_step)

        first_vis = self.editor.firstVisibleBlock().blockNumber()
        vis_lines = max(5, self.editor.viewport().height() // max(1, self.editor.fontMetrics().height()))

        # Si el archivo tiene más líneas que las que caben en el minimapa, escalar inicio
        start_block = 0
        if total_blocks > max_visible_lines:
            scroll_ratio = first_vis / max(1, total_blocks - vis_lines)
            start_block = int(scroll_ratio * (total_blocks - max_visible_lines))
            start_block = max(0, min(start_block, total_blocks - max_visible_lines))

        # Sombreado del área visible actual (viewport slider en el minimapa)
        vp_top_line = max(0, first_vis - start_block)
        vp_y = vp_top_line * line_step
        vp_h = max(16, min(self.height() - vp_y, vis_lines * line_step))
        slider_col = QColor(theme["selection_bg"])
        slider_col.setAlpha(75)
        painter.fillRect(1, vp_y, self.width() - 2, vp_h, slider_col)
        painter.setPen(QPen(QColor(theme["keyword"]), 1))
        painter.drawRect(1, vp_y, self.width() - 3, vp_h)

        # Dibujar representación esquemática de cada línea de código
        block = doc.findBlockByNumber(start_block)
        y = 2
        fg_normal = QColor(theme["editor_fg"])
        fg_normal.setAlpha(135)
        fg_kw = QColor(theme["keyword"])
        fg_kw.setAlpha(180)
        fg_comment = QColor(theme["comment"])
        fg_comment.setAlpha(140)

        while block.isValid() and y < self.height() - 2:
            txt = block.text().expandtabs(4)
            if txt.strip():
                leading = len(txt) - len(txt.lstrip())
                stripped = txt.lstrip()
                x_start = min(self.width() - 8, 6 + int(leading * 1.2))
                bar_w = min(self.width() - x_start - 4, max(4, int(len(stripped) * 0.95)))

                if stripped.startswith(("#", "//", "--", ";", "{", "REM")):
                    painter.fillRect(x_start, y, bar_w, 2, fg_comment)
                elif stripped.startswith(("def ", "class ", "void ", "int ", "function ", "procedure ", "program ")):
                    painter.fillRect(x_start, y, bar_w, 2, fg_kw)
                else:
                    painter.fillRect(x_start, y, bar_w, 2, fg_normal)
            y += line_step
            block = block.next()

        painter.end()


# =============================================================================
# 3. LIENZO DE EDICIÓN DE CÓDIGO INTELIGENTE (CodeTextEdit)
# =============================================================================

class CodeTextEdit(QPlainTextEdit):
    """
    Editor de código avanzado estilo VSCode / Sublime Text:
    - Números de línea e indicador de línea activa
    - Guías verticales de sangría (indent guides) y línea de margen de 80/100 columnas
    - Auto-sangría inteligente al presionar Enter (tras ':', '{', 'begin', 'then')
    - Auto-cierre de paréntesis, corchetes, llaves y comillas
    - Resaltado de paréntesis/llaves correspondientes (bracket matching)
    - Sangría / des-sangría en bloque con Tab / Shift+Tab
    - Movimiento de líneas con Alt+Arriba / Alt+Abajo
    - Zoom con Ctrl + Rueda del ratón
    """
    zoom_requested = pyqtSignal(int)

    BRACKET_PAIRS = {"(": ")", "[": "]", "{": "}"}
    CLOSE_TO_OPEN = {")": "(", "]": "[", "}": "{"}
    AUTO_CLOSE_QUOTES = {'"': '"', "'": "'"}

    def __init__(self, parent=None, language="Python", theme_name="VSCode Dark+"):
        super().__init__(parent)
        self.theme_name = theme_name if theme_name in IDE_THEMES else "VSCode Dark+"
        self.font_size_pt = 12
        self.show_indent_guides = True
        self.show_column_ruler = True
        self.ruler_column = 100

        self.setProperty("language", language)
        self.line_number_area = LineNumberArea(self)
        self.highlighter = CodeSyntaxHighlighter(self.document(), language, self.theme_name)

        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line_and_brackets)

        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.set_font_size(self.font_size_pt)
        self.apply_theme(self.theme_name)
        self.update_line_number_area_width(0)
        self.highlight_current_line_and_brackets()

    def apply_theme(self, theme_name: str):
        if theme_name not in IDE_THEMES:
            return
        self.theme_name = theme_name
        t = IDE_THEMES[theme_name]
        self.setStyleSheet(f"""
            QPlainTextEdit {{
                background-color: {t['editor_bg']};
                color: {t['editor_fg']};
                border: none;
                selection-background-color: {t['selection_bg']};
                selection-color: {t['selection_fg']};
            }}
        """)
        self.highlighter.set_theme(theme_name)
        self.highlight_current_line_and_brackets()
        self.line_number_area.update()
        self.viewport().update()

    def set_font_size(self, size_pt: int):
        self.font_size_pt = max(8, min(28, size_pt))
        font = QFont("Consolas", self.font_size_pt)
        font.setStyleHint(QFont.StyleHint.Monospace)
        font.setFixedPitch(True)
        self.setFont(font)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
        self.update_line_number_area_width(0)
        self.viewport().update()

    def set_language(self, language: str):
        self.setProperty("language", language)
        self.highlighter.set_language(language)

    def line_number_area_width(self):
        digits = max(2, len(str(max(1, self.blockCount()))))
        return 22 + self.fontMetrics().horizontalAdvance("9") * digits

    def update_line_number_area_width(self, _=0):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = 1 if event.angleDelta().y() > 0 else -1
            self.zoom_requested.emit(delta)
            event.accept()
            return
        super().wheelEvent(event)

    def lineNumberAreaPaintEvent(self, event):
        painter = QPainter(self.line_number_area)
        t = IDE_THEMES.get(self.theme_name, IDE_THEMES["VSCode Dark+"])
        painter.fillRect(event.rect(), QColor(t["gutter_bg"]))

        # Línea divisoria derecha del gutter
        painter.setPen(QPen(QColor(t["indent_guide"]), 1))
        painter.drawLine(self.line_number_area.width() - 1, event.rect().top(), self.line_number_area.width() - 1, event.rect().bottom())

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        current_block = self.textCursor().block().blockNumber()

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                f = painter.font()
                if block_number == current_block:
                    painter.setPen(QColor(t["gutter_active"]))
                    f.setBold(True)
                    # Indicador lateral activo estilo VSCode
                    painter.fillRect(0, top, 3, self.fontMetrics().height(), QColor("#38BDF8"))
                else:
                    painter.setPen(QColor(t["gutter_fg"]))
                    f.setBold(False)
                painter.setFont(f)
                painter.drawText(
                    0, top, self.line_number_area.width() - 10, self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, number
                )

            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_number += 1

    def paintEvent(self, event):
        super().paintEvent(event)
        t = IDE_THEMES.get(self.theme_name, IDE_THEMES["VSCode Dark+"])
        painter = QPainter(self.viewport())
        space_w = self.fontMetrics().horizontalAdvance(" ")
        if space_w <= 0:
            painter.end()
            return

        # 1. Regla vertical de límite de columna (estilo VSCode / Sublime)
        if self.show_column_ruler and self.lineWrapMode() == QPlainTextEdit.LineWrapMode.NoWrap:
            ruler_x = int(space_w * self.ruler_column + self.contentOffset().x())
            if 0 < ruler_x < self.viewport().width():
                ruler_pen = QPen(QColor(t["indent_guide"]), 1, Qt.PenStyle.DashLine)
                painter.setPen(ruler_pen)
                painter.drawLine(ruler_x, 0, ruler_x, self.viewport().height())

        # 2. Guías verticales de sangría (indent guides cada 4 espacios)
        if self.show_indent_guides:
            guide_pen = QPen(QColor(t["indent_guide"]), 1, Qt.PenStyle.DotLine)
            painter.setPen(guide_pen)
            block = self.firstVisibleBlock()
            top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
            line_h = self.fontMetrics().height()

            while block.isValid() and top <= event.rect().bottom():
                if block.isVisible():
                    txt = block.text().expandtabs(4)
                    if txt.strip():
                        leading = len(txt) - len(txt.lstrip(" "))
                        for col in range(4, leading, 4):
                            gx = int(col * space_w + self.contentOffset().x() + 4)
                            if gx > 0:
                                painter.drawLine(gx, top, gx, top + line_h)
                top += round(self.blockBoundingRect(block).height())
                block = block.next()

        painter.end()

    def highlight_current_line_and_brackets(self):
        extra_selections = []
        t = IDE_THEMES.get(self.theme_name, IDE_THEMES["VSCode Dark+"])

        if not self.isReadOnly():
            # 1. Línea activa
            line_sel = QTextEdit.ExtraSelection()
            line_sel.format.setBackground(QColor(t["active_line"]))
            line_sel.format.setProperty(QTextCharFormat.Property.FullWidthSelection, True)
            line_sel.cursor = self.textCursor()
            line_sel.cursor.clearSelection()
            extra_selections.append(line_sel)

            # 2. Emparejamiento de paréntesis / corchetes / llaves
            bracket_sels = self._find_matching_brackets(t["bracket_bg"])
            extra_selections.extend(bracket_sels)

        self.setExtraSelections(extra_selections)

    def _find_matching_brackets(self, bg_hex: str) -> list:
        cursor = self.textCursor()
        doc = self.document()
        pos = cursor.position()
        text = self.toPlainText()
        if not text:
            return []

        check_pos = -1
        char_at = ""
        if pos < len(text) and text[pos] in "()[]{}":
            check_pos = pos
            char_at = text[pos]
        elif pos > 0 and text[pos - 1] in "()[]{}":
            check_pos = pos - 1
            char_at = text[pos - 1]

        if check_pos < 0:
            return []

        match_pos = -1
        if char_at in self.BRACKET_PAIRS:
            target = self.BRACKET_PAIRS[char_at]
            depth = 0
            for i in range(check_pos, min(len(text), check_pos + 5000)):
                if text[i] == char_at:
                    depth += 1
                elif text[i] == target:
                    depth -= 1
                    if depth == 0:
                        match_pos = i
                        break
        elif char_at in self.CLOSE_TO_OPEN:
            target = self.CLOSE_TO_OPEN[char_at]
            depth = 0
            for i in range(check_pos, max(-1, check_pos - 5000), -1):
                if text[i] == char_at:
                    depth += 1
                elif text[i] == target:
                    depth -= 1
                    if depth == 0:
                        match_pos = i
                        break

        if match_pos < 0:
            return []

        sels = []
        for p in (check_pos, match_pos):
            sel = QTextEdit.ExtraSelection()
            sel.format.setBackground(QColor(bg_hex))
            sel.format.setForeground(QColor("#38BDF8"))
            sel.format.setFontWeight(QFont.Weight.Bold)
            c = QTextCursor(doc)
            c.setPosition(p)
            c.movePosition(QTextCursor.MoveOperation.NextCharacter, QTextCursor.MoveMode.KeepAnchor)
            sel.cursor = c
            sels.append(sel)
        return sels

    def keyPressEvent(self, event):
        cursor = self.textCursor()
        key = event.key()
        text = event.text()

        # Tab / Shift+Tab para sangría de bloque o 4 espacios
        if key == Qt.Key.Key_Tab and not (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
            if cursor.hasSelection():
                self.indent_selection(1)
            else:
                cursor.insertText("    ")
            return
        if key == Qt.Key.Key_Backtab:
            self.indent_selection(-1)
            return

        # Auto-sangría al presionar Enter / Return
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            line_text = cursor.block().text()
            leading_ws = len(line_text) - len(line_text.lstrip(" \t"))
            indent_str = line_text[:leading_ws]
            col_in_block = cursor.positionInBlock()
            before_cursor = line_text[:col_in_block].rstrip()
            after_cursor = line_text[col_in_block:].lstrip()

            # Si estamos entre {} o () o [] vacíos, expandir con bloque intermedio
            if before_cursor.endswith(("{", "(", "[")) and after_cursor.startswith(("}", ")", "]")):
                cursor.beginEditBlock()
                cursor.insertText("\n" + indent_str + "    \n" + indent_str)
                cursor.movePosition(QTextCursor.MoveOperation.Up)
                cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
                cursor.endEditBlock()
                self.setTextCursor(cursor)
                return

            if before_cursor.endswith((":", "{", "(", "[")) or re.search(r"\b(begin|then|do)\s*$", before_cursor, re.IGNORECASE):
                indent_str += "    "

            cursor.insertText("\n" + indent_str)
            self.ensureCursorVisible()
            return

        # Auto-cierre de paréntesis, corchetes, llaves y comillas
        if text in self.BRACKET_PAIRS and not cursor.hasSelection():
            closing = self.BRACKET_PAIRS[text]
            cursor.insertText(text + closing)
            cursor.movePosition(QTextCursor.MoveOperation.PreviousCharacter)
            self.setTextCursor(cursor)
            return

        if text in self.CLOSE_TO_OPEN and not cursor.hasSelection():
            doc_txt = self.toPlainText()
            pos = cursor.position()
            if pos < len(doc_txt) and doc_txt[pos] == text:
                cursor.movePosition(QTextCursor.MoveOperation.NextCharacter)
                self.setTextCursor(cursor)
                return

        if text in self.AUTO_CLOSE_QUOTES and not cursor.hasSelection():
            doc_txt = self.toPlainText()
            pos = cursor.position()
            if pos < len(doc_txt) and doc_txt[pos] == text:
                cursor.movePosition(QTextCursor.MoveOperation.NextCharacter)
                self.setTextCursor(cursor)
                return
            cursor.insertText(text + text)
            cursor.movePosition(QTextCursor.MoveOperation.PreviousCharacter)
            self.setTextCursor(cursor)
            return

        super().keyPressEvent(event)

    def indent_selection(self, direction: int):
        """Aumenta (direction > 0) o disminuye (direction < 0) la sangría de las líneas seleccionadas."""
        cursor = self.textCursor()
        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()

        cursor.setPosition(start_pos)
        start_block = cursor.blockNumber()
        cursor.setPosition(end_pos)
        if cursor.positionInBlock() == 0 and end_pos > start_pos:
            end_block = max(start_block, cursor.blockNumber() - 1)
        else:
            end_block = cursor.blockNumber()

        cursor.beginEditBlock()
        for b_idx in range(start_block, end_block + 1):
            block = self.document().findBlockByNumber(b_idx)
            bc = QTextCursor(block)
            if direction > 0:
                bc.insertText("    ")
            else:
                txt = block.text()
                remove_count = 0
                for ch in txt[:4]:
                    if ch == " ":
                        remove_count += 1
                    elif ch == "\t":
                        remove_count += 1
                        break
                    else:
                        break
                for _ in range(remove_count):
                    bc.deleteChar()
        cursor.endEditBlock()

    def toggle_comment(self):
        lang = self.property("language") or "Python"
        symbols = {
            "Python": "# ",
            "Shell / Bash": "# ",
            "C / C++": "// ",
            "Arduino": "// ",
            "JavaScript": "// ",
            "Pascal": "// ",
            "Plain Code": "// ",
            "BASIC": "REM ",
            "SQL": "-- ",
            "Assembler (ASM)": "; ",
        }
        symbol = symbols.get(lang, "// ")
        cursor = self.textCursor()
        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()

        cursor.setPosition(start_pos)
        start_block = cursor.blockNumber()
        cursor.setPosition(end_pos)
        end_block = cursor.blockNumber()

        cursor.beginEditBlock()
        for block_idx in range(start_block, end_block + 1):
            block = self.document().findBlockByNumber(block_idx)
            text = block.text()
            block_cursor = QTextCursor(block)
            stripped_sym = symbol.strip()
            if text.lstrip().startswith(stripped_sym):
                pos = text.find(stripped_sym)
                block_cursor.setPosition(block.position() + pos)
                del_len = len(symbol) if text[pos:pos + len(symbol)] == symbol else len(stripped_sym)
                for _ in range(del_len):
                    block_cursor.deleteChar()
            else:
                block_cursor.setPosition(block.position())
                block_cursor.insertText(symbol)
        cursor.endEditBlock()

    def duplicate_line(self):
        cursor = self.textCursor()
        cursor.beginEditBlock()
        if cursor.hasSelection():
            text = cursor.selectedText().replace("\u2029", "\n")
            cursor.setPosition(cursor.selectionEnd())
            cursor.insertText(text)
        else:
            block = cursor.block()
            line_text = block.text()
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)
            cursor.insertText("\n" + line_text)
        cursor.endEditBlock()

    def move_line_up(self):
        cursor = self.textCursor()
        block = cursor.block()
        prev_block = block.previous()
        if not prev_block.isValid():
            return
        col = cursor.positionInBlock()
        cursor.beginEditBlock()
        curr_txt = block.text()
        prev_txt = prev_block.text()

        c_prev = QTextCursor(prev_block)
        c_prev.select(QTextCursor.SelectionType.BlockUnderCursor)
        c_prev.removeSelectedText()

        c_curr = QTextCursor(self.document().findBlockByNumber(prev_block.blockNumber()))
        c_curr.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        c_curr.insertText(curr_txt + "\n" + prev_txt)
        cursor.endEditBlock()

        new_block = self.document().findBlockByNumber(prev_block.blockNumber())
        new_c = QTextCursor(new_block)
        new_c.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.MoveAnchor, min(col, len(curr_txt)))
        self.setTextCursor(new_c)

    def move_line_down(self):
        cursor = self.textCursor()
        block = cursor.block()
        next_block = block.next()
        if not next_block.isValid():
            return
        col = cursor.positionInBlock()
        b_num = block.blockNumber()
        cursor.beginEditBlock()
        curr_txt = block.text()
        next_txt = next_block.text()

        c_next = QTextCursor(next_block)
        c_next.select(QTextCursor.SelectionType.BlockUnderCursor)
        c_next.removeSelectedText()

        c_curr = QTextCursor(self.document().findBlockByNumber(b_num))
        c_curr.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        c_curr.insertText(next_txt + "\n" + curr_txt)
        cursor.endEditBlock()

        new_block = self.document().findBlockByNumber(b_num + 1)
        new_c = QTextCursor(new_block)
        new_c.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.MoveAnchor, min(col, len(curr_txt)))
        self.setTextCursor(new_c)

    def format_clean_code(self):
        """Limpia espacios sobrantes al final de cada línea, convierte tabs a 4 espacios y normaliza el archivo."""
        cursor = self.textCursor()
        pos = cursor.position()
        raw = self.toPlainText()
        if not raw:
            return
        lines = [line.rstrip().expandtabs(4) for line in raw.splitlines()]
        cleaned = "\n".join(lines) + "\n"
        if cleaned != raw:
            cursor.beginEditBlock()
            cursor.select(QTextCursor.SelectionType.Document)
            cursor.insertText(cleaned)
            cursor.endEditBlock()
            c = self.textCursor()
            c.setPosition(min(pos, len(cleaned)))
            self.setTextCursor(c)

    def sort_selected_lines(self):
        cursor = self.textCursor()
        if not cursor.hasSelection():
            return
        selected = cursor.selectedText().replace("\u2029", "\n")
        lines = selected.splitlines()
        if len(lines) <= 1:
            return
        cursor.beginEditBlock()
        cursor.insertText("\n".join(sorted(lines)))
        cursor.endEditBlock()


# =============================================================================
# 4. COMPONENTE IDE COMPLETO (CodeEditorWidget) COHERENTE CON WORD EDITOR
# =============================================================================

class CodeEditorWidget(QWidget):
    """
    Suite IDE de Edición de Código estilo VSCode / Sublime Text con diseño visual
    100% coherente con WordDocumentProcessorWidget:
    - Cabecera oscura integrada (#181825) con botones Volver, Exportar Archivo y Guardar
    - Cinta de herramientas (Ribbon) de dos filas con iconos SVG limpios (sin emojis)
    - Barra de búsqueda y reemplazo con soporte de Mayúsculas/Minúsculas y Regex
    - Pestañas estilo VSCode, Panel Lateral de Esquema de Símbolos (Funciones/Clases) y Minimapa
    - Barra de estado inferior con Línea/Columna, Selección, Codificación UTF-8, Lenguaje y Zoom
    """
    close_requested = pyqtSignal()
    saved = pyqtSignal()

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
        self.current_font_size = 12
        self.current_theme = "VSCode Dark+"
        self.word_wrap_enabled = False
        self.minimap_enabled = True
        self.outline_enabled = True

        self._outline_timer = QTimer(self)
        self._outline_timer.setSingleShot(True)
        self._outline_timer.setInterval(250)
        self._outline_timer.timeout.connect(self._refresh_symbol_outline)

        self._setup_ui()
        self._setup_shortcuts()
        self._load_content()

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
        # 1. BARRA SUPERIOR OSCURA (Idéntica al Editor de Texto Enriquecido)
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
            f"<span style='font-size:12px; color:#38BDF8;'>(Editor de Código IDE)</span>"
        )
        title_lbl.setStyleSheet("font-size: 14px; color: #CDD6F4; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(title_lbl, 1)

        self.btn_export_code = QPushButton(" Exportar Archivo")
        self.btn_export_code.setIcon(make_code_svg_icon(CODE_SVG_ICONS["export_file"].replace("#1E293B", "#FFFFFF"), 14))
        self.btn_export_code.setIconSize(QSize(14, 14))
        self.btn_export_code.setToolTip("Exportar pestaña actual a un archivo de código fuente externo")
        self.btn_export_code.setStyleSheet(
            "QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; "
            "background-color: #0284C7; color: #FFFFFF; border: none; } "
            "QPushButton:hover { background-color: #0369A1; }"
        )
        self.btn_export_code.clicked.connect(self._export_active_file)
        top_bar.addWidget(self.btn_export_code)

        self.btn_save = QPushButton(" Guardar")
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
        self.ribbon_frame.setObjectName("codeRibbon")
        self.ribbon_frame.setStyleSheet("""
            QFrame#codeRibbon {
                background-color: #F1F5F9;
                border-bottom: 1px solid #CBD5E1;
            }
            QFrame#codeRibbon QLabel {
                color: #334155;
                font-size: 11px;
                background: transparent;
            }
            QFrame#codeRibbon QPushButton, QFrame#codeRibbon QToolButton {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px;
                font-size: 11px;
                font-weight: bold;
            }
            QFrame#codeRibbon QPushButton:hover, QFrame#codeRibbon QToolButton:hover {
                background-color: #E2E8F0;
                border-color: #94A3B8;
            }
            QFrame#codeRibbon QPushButton:checked, QFrame#codeRibbon QToolButton:checked {
                background-color: #BFDBFE;
                color: #1D4ED8;
                border-color: #3B82F6;
            }
            QFrame#codeRibbon QComboBox {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 11px;
                font-weight: 600;
                min-height: 22px;
            }
            QFrame#codeRibbon QComboBox:hover {
                border-color: #64748B;
            }
            QFrame#codeRibbon QComboBox QAbstractItemView {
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

        # --- FILA 1: Deshacer/Rehacer | Lenguaje | Tema Visual | Tamaño Fuente | Pestañas e Importación ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)

        self.btn_undo = QPushButton()
        self.btn_undo.setIcon(make_code_svg_icon(CODE_SVG_ICONS["undo"], 16))
        self.btn_undo.setIconSize(QSize(16, 16))
        self.btn_undo.setFixedSize(28, 26)
        self.btn_undo.setToolTip("Deshacer (Ctrl+Z)")
        self.btn_undo.clicked.connect(lambda: self._current_editor().undo() if self._current_editor() else None)
        row1.addWidget(self.btn_undo)

        self.btn_redo = QPushButton()
        self.btn_redo.setIcon(make_code_svg_icon(CODE_SVG_ICONS["redo"], 16))
        self.btn_redo.setIconSize(QSize(16, 16))
        self.btn_redo.setFixedSize(28, 26)
        self.btn_redo.setToolTip("Rehacer (Ctrl+Y)")
        self.btn_redo.clicked.connect(lambda: self._current_editor().redo() if self._current_editor() else None)
        row1.addWidget(self.btn_redo)

        row1.addWidget(self._make_vsep())

        row1.addWidget(QLabel("<b>Lenguaje:</b>"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems([
            "Arduino", "Python", "C / C++", "Pascal", "BASIC",
            "Assembler (ASM)", "JavaScript", "HTML / CSS", "JSON",
            "SQL", "Shell / Bash", "Plain Code"
        ])
        self.lang_combo.setFixedWidth(132)
        self.lang_combo.setToolTip("Lenguaje de programación y resaltado de sintaxis de la pestaña activa")
        self.lang_combo.currentTextChanged.connect(self._on_lang_changed)
        row1.addWidget(self.lang_combo)

        row1.addWidget(QLabel("<b>Tema:</b>"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(IDE_THEMES.keys()))
        self.theme_combo.setCurrentText(self.current_theme)
        self.theme_combo.setFixedWidth(136)
        self.theme_combo.setToolTip("Esquema de color del editor IDE")
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        row1.addWidget(self.theme_combo)

        self.cb_font_size = QComboBox()
        self.cb_font_size.addItems(["9 pt", "10 pt", "11 pt", "12 pt", "13 pt", "14 pt", "16 pt", "18 pt", "20 pt", "22 pt"])
        self.cb_font_size.setCurrentText(f"{self.current_font_size} pt")
        self.cb_font_size.setFixedWidth(68)
        self.cb_font_size.setToolTip("Tamaño de fuente del código")
        self.cb_font_size.currentTextChanged.connect(self._on_font_combo_changed)
        row1.addWidget(self.cb_font_size)

        row1.addWidget(self._make_vsep())

        # Gestión de pestañas y archivos (Botones cuadrados 28x26 con SVG)
        self.btn_add_tab = QPushButton()
        self.btn_add_tab.setIcon(make_code_svg_icon(CODE_SVG_ICONS["new_tab"], 16))
        self.btn_add_tab.setIconSize(QSize(16, 16))
        self.btn_add_tab.setFixedSize(28, 26)
        self.btn_add_tab.setToolTip("Nueva pestaña de código (Ctrl+N)")
        self.btn_add_tab.clicked.connect(self._add_new_tab_prompt)
        row1.addWidget(self.btn_add_tab)

        self.btn_rename_tab = QPushButton()
        self.btn_rename_tab.setIcon(make_code_svg_icon(CODE_SVG_ICONS["rename_tab"], 16))
        self.btn_rename_tab.setIconSize(QSize(16, 16))
        self.btn_rename_tab.setFixedSize(28, 26)
        self.btn_rename_tab.setToolTip("Renombrar pestaña actual (F2)")
        self.btn_rename_tab.clicked.connect(self._rename_active_tab)
        row1.addWidget(self.btn_rename_tab)

        self.btn_import = QPushButton()
        self.btn_import.setIcon(make_code_svg_icon(CODE_SVG_ICONS["import_file"], 16))
        self.btn_import.setIconSize(QSize(16, 16))
        self.btn_import.setFixedSize(28, 26)
        self.btn_import.setToolTip("Importar archivo de código desde el disco en una pestaña")
        self.btn_import.clicked.connect(self._import_external_file)
        row1.addWidget(self.btn_import)

        self.btn_export = QPushButton()
        self.btn_export.setIcon(make_code_svg_icon(CODE_SVG_ICONS["export_file"], 16))
        self.btn_export.setIconSize(QSize(16, 16))
        self.btn_export.setFixedSize(28, 26)
        self.btn_export.setToolTip("Exportar pestaña actual como archivo independiente")
        self.btn_export.clicked.connect(self._export_active_file)
        row1.addWidget(self.btn_export)

        row1.addStretch()
        ribbon_layout.addLayout(row1)

        # --- FILA 2: Herramientas de Código (Plantilla, Snippets, Comentar, Duplicar, Mover, Sangría, Limpiar, Vistas, Buscar) ---
        row2 = QHBoxLayout()
        row2.setSpacing(4)

        self.btn_template = QPushButton()
        self.btn_template.setIcon(make_code_svg_icon(CODE_SVG_ICONS["template"], 16))
        self.btn_template.setIconSize(QSize(16, 16))
        self.btn_template.setFixedSize(28, 26)
        self.btn_template.setToolTip("Cargar plantilla base para el lenguaje seleccionado")
        self.btn_template.clicked.connect(self._insert_template)
        row2.addWidget(self.btn_template)

        self.btn_snippets = QPushButton()
        self.btn_snippets.setIcon(make_code_svg_icon(CODE_SVG_ICONS["snippet"], 16))
        self.btn_snippets.setIconSize(QSize(16, 16))
        self.btn_snippets.setFixedSize(36, 26)
        self.btn_snippets.setToolTip("Insertar fragmento rápido de código (Snippets)")
        self.snippet_menu = QMenu(self)
        self.snippet_menu.setStyleSheet(
            "QMenu { background-color: #FFFFFF; color: #1E293B; border: 1px solid #CBD5E1; font-size: 11px; } "
            "QMenu::item { padding: 5px 14px; } "
            "QMenu::item:selected { background-color: #DBEAFE; color: #1D4ED8; }"
        )
        self.btn_snippets.setMenu(self.snippet_menu)
        self._rebuild_snippet_menu()
        row2.addWidget(self.btn_snippets)

        row2.addWidget(self._make_vsep())

        self.btn_comment = QPushButton()
        self.btn_comment.setIcon(make_code_svg_icon(CODE_SVG_ICONS["comment"], 16))
        self.btn_comment.setIconSize(QSize(16, 16))
        self.btn_comment.setFixedSize(28, 26)
        self.btn_comment.setToolTip("Alternar comentario de línea o bloque (Ctrl+/)")
        self.btn_comment.clicked.connect(self._toggle_comment)
        row2.addWidget(self.btn_comment)

        self.btn_dup = QPushButton()
        self.btn_dup.setIcon(make_code_svg_icon(CODE_SVG_ICONS["duplicate"], 16))
        self.btn_dup.setIconSize(QSize(16, 16))
        self.btn_dup.setFixedSize(28, 26)
        self.btn_dup.setToolTip("Duplicar línea o selección (Ctrl+D)")
        self.btn_dup.clicked.connect(self._duplicate_line)
        row2.addWidget(self.btn_dup)

        self.btn_move_up = QPushButton()
        self.btn_move_up.setIcon(make_code_svg_icon(CODE_SVG_ICONS["move_up"], 16))
        self.btn_move_up.setIconSize(QSize(16, 16))
        self.btn_move_up.setFixedSize(28, 26)
        self.btn_move_up.setToolTip("Mover línea hacia arriba (Alt+Arriba)")
        self.btn_move_up.clicked.connect(lambda: self._current_editor().move_line_up() if self._current_editor() else None)
        row2.addWidget(self.btn_move_up)

        self.btn_move_down = QPushButton()
        self.btn_move_down.setIcon(make_code_svg_icon(CODE_SVG_ICONS["move_down"], 16))
        self.btn_move_down.setIconSize(QSize(16, 16))
        self.btn_move_down.setFixedSize(28, 26)
        self.btn_move_down.setToolTip("Mover línea hacia abajo (Alt+Abajo)")
        self.btn_move_down.clicked.connect(lambda: self._current_editor().move_line_down() if self._current_editor() else None)
        row2.addWidget(self.btn_move_down)

        self.btn_outdent = QPushButton()
        self.btn_outdent.setIcon(make_code_svg_icon(CODE_SVG_ICONS["outdent"], 16))
        self.btn_outdent.setIconSize(QSize(16, 16))
        self.btn_outdent.setFixedSize(28, 26)
        self.btn_outdent.setToolTip("Disminuir sangría (Shift+Tab)")
        self.btn_outdent.clicked.connect(lambda: self._current_editor().indent_selection(-1) if self._current_editor() else None)
        row2.addWidget(self.btn_outdent)

        self.btn_indent = QPushButton()
        self.btn_indent.setIcon(make_code_svg_icon(CODE_SVG_ICONS["indent"], 16))
        self.btn_indent.setIconSize(QSize(16, 16))
        self.btn_indent.setFixedSize(28, 26)
        self.btn_indent.setToolTip("Aumentar sangría (Tab)")
        self.btn_indent.clicked.connect(lambda: self._current_editor().indent_selection(1) if self._current_editor() else None)
        row2.addWidget(self.btn_indent)

        row2.addWidget(self._make_vsep())

        self.btn_format = QPushButton()
        self.btn_format.setIcon(make_code_svg_icon(CODE_SVG_ICONS["format"], 16))
        self.btn_format.setIconSize(QSize(16, 16))
        self.btn_format.setFixedSize(28, 26)
        self.btn_format.setToolTip("Limpiar espacios finales y normalizar tabulaciones a 4 espacios")
        self.btn_format.clicked.connect(lambda: self._current_editor().format_clean_code() if self._current_editor() else None)
        row2.addWidget(self.btn_format)

        self.btn_sort = QPushButton()
        self.btn_sort.setIcon(make_code_svg_icon(CODE_SVG_ICONS["sort"], 16))
        self.btn_sort.setIconSize(QSize(16, 16))
        self.btn_sort.setFixedSize(28, 26)
        self.btn_sort.setToolTip("Ordenar alfabéticamente las líneas seleccionadas")
        self.btn_sort.clicked.connect(lambda: self._current_editor().sort_selected_lines() if self._current_editor() else None)
        row2.addWidget(self.btn_sort)

        self.btn_goto = QPushButton()
        self.btn_goto.setIcon(make_code_svg_icon(CODE_SVG_ICONS["goto_line"], 16))
        self.btn_goto.setIconSize(QSize(16, 16))
        self.btn_goto.setFixedSize(28, 26)
        self.btn_goto.setToolTip("Ir a número de línea (Ctrl+G)")
        self.btn_goto.clicked.connect(self._goto_line_dialog)
        row2.addWidget(self.btn_goto)

        self.btn_copy = QPushButton()
        self.btn_copy.setIcon(make_code_svg_icon(CODE_SVG_ICONS["copy"], 16))
        self.btn_copy.setIconSize(QSize(16, 16))
        self.btn_copy.setFixedSize(28, 26)
        self.btn_copy.setToolTip("Copiar todo el código de la pestaña al portapapeles")
        self.btn_copy.clicked.connect(self._copy_code)
        row2.addWidget(self.btn_copy)

        row2.addWidget(self._make_vsep())

        # Botones de vista tipo VSCode (Ajuste de línea, Minimapa, Panel de Símbolos)
        self.btn_wrap = QPushButton()
        self.btn_wrap.setIcon(make_code_svg_icon(CODE_SVG_ICONS["wrap"], 16))
        self.btn_wrap.setIconSize(QSize(16, 16))
        self.btn_wrap.setFixedSize(28, 26)
        self.btn_wrap.setCheckable(True)
        self.btn_wrap.setChecked(self.word_wrap_enabled)
        self.btn_wrap.setToolTip("Ajuste automático de línea (Alt+Z)")
        self.btn_wrap.clicked.connect(self._toggle_word_wrap)
        row2.addWidget(self.btn_wrap)

        self.btn_outline = QPushButton()
        self.btn_outline.setIcon(make_code_svg_icon(CODE_SVG_ICONS["outline"], 16))
        self.btn_outline.setIconSize(QSize(16, 16))
        self.btn_outline.setFixedSize(28, 26)
        self.btn_outline.setCheckable(True)
        self.btn_outline.setChecked(self.outline_enabled)
        self.btn_outline.setToolTip("Mostrar / ocultar panel lateral de Esquema de Símbolos y Funciones")
        self.btn_outline.clicked.connect(self._toggle_outline_panel)
        row2.addWidget(self.btn_outline)

        self.btn_minimap = QPushButton()
        self.btn_minimap.setIcon(make_code_svg_icon(CODE_SVG_ICONS["minimap"], 16))
        self.btn_minimap.setIconSize(QSize(16, 16))
        self.btn_minimap.setFixedSize(28, 26)
        self.btn_minimap.setCheckable(True)
        self.btn_minimap.setChecked(self.minimap_enabled)
        self.btn_minimap.setToolTip("Mostrar / ocultar Minimapa lateral de código (estilo Sublime / VSCode)")
        self.btn_minimap.clicked.connect(self._toggle_minimap)
        row2.addWidget(self.btn_minimap)

        row2.addStretch()

        self.btn_search = QPushButton()
        self.btn_search.setIcon(make_code_svg_icon(CODE_SVG_ICONS["search"], 16))
        self.btn_search.setIconSize(QSize(16, 16))
        self.btn_search.setFixedSize(28, 26)
        self.btn_search.setCheckable(True)
        self.btn_search.setToolTip("Buscar y reemplazar en el código (Ctrl+F)")
        self.btn_search.clicked.connect(self._toggle_search_panel)
        row2.addWidget(self.btn_search)

        ribbon_layout.addLayout(row2)
        layout.addWidget(self.ribbon_frame)

        # ─────────────────────────────────────────────────────────────────────
        # 3. BARRA DE BÚSQUEDA Y REEMPLAZO AVANZADA (Oculta por defecto)
        # ─────────────────────────────────────────────────────────────────────
        self.search_panel = QFrame()
        self.search_panel.setVisible(False)
        self.search_panel.setStyleSheet("""
            QFrame { background-color: #E2E8F0; border-bottom: 1px solid #CBD5E1; padding: 3px 8px; }
            QLabel { color: #1E293B; font-size: 11px; }
            QLineEdit { background-color: #FFFFFF; color: #1E293B; border: 1px solid #94A3B8; border-radius: 4px; padding: 3px 8px; font-size: 11px; }
            QPushButton { background-color: #FFFFFF; color: #1E293B; border: 1px solid #94A3B8; border-radius: 4px; padding: 3px 10px; font-size: 11px; font-weight: bold; }
            QPushButton:hover { background-color: #DBEAFE; color: #1D4ED8; }
            QPushButton:checked { background-color: #BFDBFE; color: #1D4ED8; border-color: #3B82F6; }
        """)
        sp_layout = QHBoxLayout(self.search_panel)
        sp_layout.setContentsMargins(6, 2, 6, 2)
        sp_layout.setSpacing(6)

        sp_layout.addWidget(QLabel("<b>Buscar:</b>"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Texto o patrón...")
        self.search_input.setMaximumWidth(200)
        self.search_input.textChanged.connect(self._on_search_text_changed)
        self.search_input.returnPressed.connect(self._find_next)
        sp_layout.addWidget(self.search_input)

        self.btn_case = QPushButton("Aa")
        self.btn_case.setCheckable(True)
        self.btn_case.setFixedWidth(30)
        self.btn_case.setToolTip("Coincidir mayúsculas y minúsculas")
        self.btn_case.clicked.connect(lambda: self._on_search_text_changed(self.search_input.text()))
        sp_layout.addWidget(self.btn_case)

        self.btn_word = QPushButton("[ab]")
        self.btn_word.setCheckable(True)
        self.btn_word.setFixedWidth(36)
        self.btn_word.setToolTip("Solo palabras completas")
        self.btn_word.clicked.connect(lambda: self._on_search_text_changed(self.search_input.text()))
        sp_layout.addWidget(self.btn_word)

        btn_prev = QPushButton("◀ Ant.")
        btn_prev.clicked.connect(self._find_prev)
        sp_layout.addWidget(btn_prev)

        btn_next = QPushButton("Sig. ▶")
        btn_next.clicked.connect(self._find_next)
        sp_layout.addWidget(btn_next)

        sp_layout.addWidget(QLabel("<b>Reemplazar:</b>"))
        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Reemplazar con...")
        self.replace_input.setMaximumWidth(180)
        sp_layout.addWidget(self.replace_input)

        btn_rep_one = QPushButton("Reemplazar")
        btn_rep_one.clicked.connect(self._replace_one)
        sp_layout.addWidget(btn_rep_one)

        btn_rep_all = QPushButton("Reemplazar Todo")
        btn_rep_all.clicked.connect(self._replace_all)
        sp_layout.addWidget(btn_rep_all)

        self.match_count_lbl = QLabel("0 coincidencias")
        self.match_count_lbl.setStyleSheet("color: #475569; font-weight: bold;")
        sp_layout.addWidget(self.match_count_lbl)

        sp_layout.addStretch()
        btn_close_search = QPushButton("✕")
        btn_close_search.setFixedWidth(26)
        btn_close_search.clicked.connect(lambda: self._toggle_search_panel(False))
        sp_layout.addWidget(btn_close_search)

        layout.addWidget(self.search_panel)

        # ─────────────────────────────────────────────────────────────────────
        # 4. ÁREA PRINCIPAL DEL IDE: ESQUEMA LATERAL + PESTAÑAS + MINIMAPA
        # ─────────────────────────────────────────────────────────────────────
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter.setHandleWidth(2)
        self.main_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #313244;
            }
        """)

        # 4A. Panel lateral izquierdo de Esquema de Símbolos (Outline estilo VSCode)
        self.outline_frame = QFrame()
        self.outline_frame.setMinimumWidth(165)
        self.outline_frame.setMaximumWidth(270)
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
            QListWidget {
                background-color: #181825;
                color: #CDD6F4;
                border: none;
                font-size: 11px;
                outline: none;
            }
            QListWidget::item {
                padding: 5px 8px;
                border-bottom: 1px solid #1E1E2E;
            }
            QListWidget::item:hover {
                background-color: #252637;
                color: #38BDF8;
            }
            QListWidget::item:selected {
                background-color: #313244;
                color: #38BDF8;
                font-weight: bold;
            }
        """)
        out_layout = QVBoxLayout(self.outline_frame)
        out_layout.setContentsMargins(0, 0, 0, 0)
        out_layout.setSpacing(0)

        lbl_outline = QLabel("ESQUEMA DE SÍMBOLOS")
        out_layout.addWidget(lbl_outline)

        self.outline_list = QListWidget()
        self.outline_list.itemClicked.connect(self._on_outline_item_clicked)
        out_layout.addWidget(self.outline_list, 1)

        self.main_splitter.addWidget(self.outline_frame)

        # 4B. Widget de Pestañas de Código + Minimapa integrado en cada pestaña
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.setMovable(True)
        self.tab_widget.setDocumentMode(True)
        self.tab_widget.tabCloseRequested.connect(self._close_tab)
        self.tab_widget.currentChanged.connect(self._on_tab_changed)

        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #1E1E1E;
            }
            QTabBar {
                background-color: #181825;
            }
            QTabBar::tab {
                background-color: #181825;
                color: #94A3B8;
                padding: 7px 16px;
                border-right: 1px solid #252637;
                border-top: 2px solid transparent;
                font-size: 12px;
                font-weight: 600;
            }
            QTabBar::tab:selected {
                background-color: #1E1E1E;
                color: #F8FAFC;
                border-top: 2px solid #38BDF8;
            }
            QTabBar::tab:hover:!selected {
                background-color: #252637;
                color: #E2E8F0;
            }
        """)
        self.main_splitter.addWidget(self.tab_widget)
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setSizes([190, 900])

        layout.addWidget(self.main_splitter, 1)

        # ─────────────────────────────────────────────────────────────────────
        # 5. BARRA DE ESTADO INFERIOR (Idéntica a WordDocumentProcessorWidget)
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

        self.status_bar_lbl = QLabel("Línea 1, Col 1")
        self.status_bar_lbl.setStyleSheet("color: #38BDF8; font-weight: bold;")
        st_layout.addWidget(self.status_bar_lbl)

        st_layout.addWidget(QLabel("|"))

        self.lbl_code_metrics = QLabel("Líneas: 1  •  Caracteres: 0")
        st_layout.addWidget(self.lbl_code_metrics)

        st_layout.addStretch()

        self.lbl_encoding = QLabel("Espacios: 4  •  UTF-8")
        self.lbl_encoding.setStyleSheet("color: #94A3B8;")
        st_layout.addWidget(self.lbl_encoding)

        st_layout.addWidget(QLabel("|"))

        self.lbl_lang_badge = QLabel("Python")
        self.lbl_lang_badge.setStyleSheet("color: #A6E3A1; font-weight: bold;")
        st_layout.addWidget(self.lbl_lang_badge)

        st_layout.addWidget(QLabel("|"))

        btn_zoom_out = QPushButton("−")
        btn_zoom_out.setFixedWidth(22)
        btn_zoom_out.setToolTip("Reducir tamaño de fuente")
        btn_zoom_out.clicked.connect(lambda: self._change_font_size(-1))
        st_layout.addWidget(btn_zoom_out)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(8, 24)
        self.zoom_slider.setValue(self.current_font_size)
        self.zoom_slider.setFixedWidth(90)
        self.zoom_slider.setToolTip("Tamaño de fuente del editor")
        self.zoom_slider.valueChanged.connect(self._on_zoom_slider_changed)
        st_layout.addWidget(self.zoom_slider)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedWidth(22)
        btn_zoom_in.setToolTip("Aumentar tamaño de fuente")
        btn_zoom_in.clicked.connect(lambda: self._change_font_size(1))
        st_layout.addWidget(btn_zoom_in)

        self.lbl_font_status = QLabel(f"{self.current_font_size} pt")
        self.lbl_font_status.setFixedWidth(40)
        self.lbl_font_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        st_layout.addWidget(self.lbl_font_status)

        layout.addWidget(self.status_frame)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self._save_content)
        QShortcut(QKeySequence("Ctrl+F"), self, activated=lambda: self._toggle_search_panel(True))
        QShortcut(QKeySequence("Ctrl+G"), self, activated=self._goto_line_dialog)
        QShortcut(QKeySequence("Ctrl+D"), self, activated=self._duplicate_line)
        QShortcut(QKeySequence("Ctrl+/"), self, activated=self._toggle_comment)
        QShortcut(QKeySequence("Ctrl+N"), self, activated=self._add_new_tab_prompt)
        QShortcut(QKeySequence("F2"), self, activated=self._rename_active_tab)
        QShortcut(QKeySequence("Alt+Z"), self, activated=self._toggle_word_wrap)
        QShortcut(QKeySequence("Alt+Up"), self, activated=lambda: self._current_editor().move_line_up() if self._current_editor() else None)
        QShortcut(QKeySequence("Alt+Down"), self, activated=lambda: self._current_editor().move_line_down() if self._current_editor() else None)

    # =========================================================================
    # GESTIÓN DE INSTANCIAS DE EDITOR, PESTAÑAS Y MINIMAPA
    # =========================================================================

    def _create_editor_page(self, language="Python", content="") -> QWidget:
        page = QWidget()
        h_layout = QHBoxLayout(page)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(0)

        editor = CodeTextEdit(page, language=language, theme_name=self.current_theme)
        editor.set_font_size(self.current_font_size)
        editor.setLineWrapMode(
            QPlainTextEdit.LineWrapMode.WidgetWidth if self.word_wrap_enabled else QPlainTextEdit.LineWrapMode.NoWrap
        )
        editor.setPlaceholderText("// Escribe o pega tu código fuente aquí...")

        minimap = CodeMinimapWidget(editor, page)
        minimap.setVisible(self.minimap_enabled)

        editor.cursorPositionChanged.connect(self._update_status_bar)
        editor.cursorPositionChanged.connect(minimap.update)
        editor.textChanged.connect(self._on_editor_text_changed)
        editor.textChanged.connect(minimap.update)
        editor.updateRequest.connect(lambda *_: minimap.update())
        editor.zoom_requested.connect(self._change_font_size)

        if content:
            editor.setPlainText(content)

        h_layout.addWidget(editor, 1)
        h_layout.addWidget(minimap)

        page.code_editor = editor
        page.minimap = minimap
        return page

    def _add_tab(self, title: str = "main.py", language: str = "Python", content: str = "") -> CodeTextEdit:
        page = self._create_editor_page(language, content)
        idx = self.tab_widget.addTab(page, make_code_svg_icon(CODE_SVG_ICONS["code_badge"], 14), title)
        self.tab_widget.setCurrentIndex(idx)
        self._update_status_bar()
        self._refresh_symbol_outline()
        return page.code_editor

    def _editor_at(self, index: int) -> CodeTextEdit:
        w = self.tab_widget.widget(index)
        if w is None:
            return None
        if isinstance(w, CodeTextEdit):
            return w
        return getattr(w, "code_editor", None)

    def _current_editor(self) -> CodeTextEdit:
        return self._editor_at(self.tab_widget.currentIndex())

    def _on_editor_text_changed(self):
        self._update_status_bar()
        self._outline_timer.start()

    def _on_tab_changed(self, index: int):
        editor = self._current_editor()
        if editor:
            lang = editor.property("language") or "Python"
            self.lang_combo.blockSignals(True)
            idx = self.lang_combo.findText(lang)
            if idx >= 0:
                self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)
            self.lbl_lang_badge.setText(lang)
            self._rebuild_snippet_menu()
            self._update_status_bar()
            self._refresh_symbol_outline()

    def _on_lang_changed(self, lang_name: str):
        editor = self._current_editor()
        if editor:
            editor.set_language(lang_name)
        self.lbl_lang_badge.setText(lang_name)
        self._rebuild_snippet_menu()
        self._refresh_symbol_outline()

    def _on_theme_changed(self, theme_name: str):
        if theme_name not in IDE_THEMES:
            return
        self.current_theme = theme_name
        for i in range(self.tab_widget.count()):
            ed = self._editor_at(i)
            if ed:
                ed.apply_theme(theme_name)
            w = self.tab_widget.widget(i)
            if w and hasattr(w, "minimap"):
                w.minimap.update()

    def _rebuild_snippet_menu(self):
        self.snippet_menu.clear()
        lang = self.lang_combo.currentText()
        items = CODE_SNIPPETS.get(lang, CODE_SNIPPETS.get("Python", []))
        for label, code_str in items:
            self.snippet_menu.addAction(label, lambda c=code_str: self._insert_snippet_text(c))

    def _insert_snippet_text(self, code_str: str):
        editor = self._current_editor()
        if editor:
            editor.textCursor().insertText(code_str)
            editor.setFocus()

    def _infer_lang_from_filename(self, filename: str) -> str:
        ext = os.path.splitext(filename)[1].lower()
        ext_map = {
            ".ino": "Arduino",
            ".pde": "Arduino",
            ".py": "Python",
            ".c": "C / C++",
            ".cpp": "C / C++",
            ".h": "C / C++",
            ".hpp": "C / C++",
            ".pas": "Pascal",
            ".pp": "Pascal",
            ".bas": "BASIC",
            ".asm": "Assembler (ASM)",
            ".s": "Assembler (ASM)",
            ".js": "JavaScript",
            ".html": "HTML / CSS",
            ".css": "HTML / CSS",
            ".json": "JSON",
            ".sql": "SQL",
            ".sh": "Shell / Bash",
        }
        return ext_map.get(ext, "")

    def _add_new_tab_prompt(self):
        ext_map = {
            "Arduino": ".ino", "Python": ".py", "C / C++": ".cpp",
            "Pascal": ".pas", "BASIC": ".bas", "Assembler (ASM)": ".asm",
            "JavaScript": ".js", "HTML / CSS": ".html", "JSON": ".json",
            "SQL": ".sql", "Shell / Bash": ".sh", "Plain Code": ".txt"
        }
        current_lang = self.lang_combo.currentText()
        ext = ext_map.get(current_lang, ".py")
        default_name = f"modulo_{self.tab_widget.count() + 1}{ext}"
        title, ok = QInputDialog.getText(self, "Nueva Pestaña de Código", "Nombre del archivo / pestaña:", text=default_name)
        if ok and title.strip():
            clean_title = title.strip()
            inferred = self._infer_lang_from_filename(clean_title) or current_lang
            self._add_tab(clean_title, inferred, "")

    def _rename_active_tab(self):
        idx = self.tab_widget.currentIndex()
        if idx >= 0:
            old_title = self.tab_widget.tabText(idx)
            title, ok = QInputDialog.getText(self, "Renombrar Pestaña", "Nuevo nombre de archivo:", text=old_title)
            if ok and title.strip():
                clean_title = title.strip()
                self.tab_widget.setTabText(idx, clean_title)
                inferred = self._infer_lang_from_filename(clean_title)
                if inferred:
                    self.lang_combo.setCurrentText(inferred)

    def _close_tab(self, index: int):
        if self.tab_widget.count() <= 1:
            QMessageBox.warning(self, "Aviso", "El editor debe conservar al menos una pestaña activa.")
            return
        widget = self.tab_widget.widget(index)
        self.tab_widget.removeTab(index)
        if widget:
            widget.deleteLater()

    def _import_external_file(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Importar Archivo de Código", "",
            "Archivos de Código (*.py *.ino *.c *.cpp *.h *.pas *.bas *.asm *.js *.html *.css *.json *.sql *.sh *.txt);;Todos los archivos (*)"
        )
        if not filepath:
            return
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            fname = os.path.basename(filepath)
            lang = self._infer_lang_from_filename(fname) or self.lang_combo.currentText()
            self._add_tab(fname, lang, content)
        except Exception as e:
            QMessageBox.critical(self, "Error al Importar", f"No se pudo leer el archivo:\n{e}")

    def _export_active_file(self):
        editor = self._current_editor()
        if not editor:
            return
        idx = self.tab_widget.currentIndex()
        tab_name = self.tab_widget.tabText(idx) if idx >= 0 else "codigo.py"
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Exportar Archivo de Código", tab_name,
            "Todos los archivos (*)"
        )
        if filepath:
            try:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(editor.toPlainText())
                QMessageBox.information(self, "Archivo Exportado", f"Código exportado exitosamente en:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar", f"No se pudo exportar el archivo:\n{e}")

    # =========================================================================
    # ESQUEMA LATERAL DE SÍMBOLOS Y FUNCIONES (OUTLINE ESTILO VSCODE)
    # =========================================================================

    def _refresh_symbol_outline(self):
        self.outline_list.clear()
        editor = self._current_editor()
        if not editor:
            return
        text = editor.toPlainText()
        if not text.strip():
            return

        symbol_patterns = [
            re.compile(r"^\s*(def|class)\s+([A-Za-z_][A-Za-z0-9_]*)"),
            re.compile(r"^\s*(?:void|int|float|double|bool|boolean|char|long|unsigned|uint\d+_t|String)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\("),
            re.compile(r"^\s*(procedure|function|program)\s+([A-Za-z_][A-Za-z0-9_]*)", re.IGNORECASE),
            re.compile(r"^\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\("),
            re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):"),
        ]

        for line_idx, line in enumerate(text.splitlines()):
            for pat in symbol_patterns:
                m = pat.match(line)
                if m:
                    groups = m.groups()
                    if len(groups) == 2:
                        kind, name = groups[0], groups[1]
                        prefix = "◆" if kind.lower() in ("class", "program") else "ƒ"
                        label = f"{prefix}  {name}  (L{line_idx + 1})"
                    else:
                        name = groups[0]
                        label = f"ƒ  {name}()  (L{line_idx + 1})"
                    item = QListWidgetItem(label)
                    item.setData(Qt.ItemDataRole.UserRole, line_idx + 1)
                    self.outline_list.addItem(item)
                    break

        if self.outline_list.count() == 0:
            placeholder = QListWidgetItem("Sin símbolos detectados")
            placeholder.setFlags(Qt.ItemFlag.NoItemFlags)
            self.outline_list.addItem(placeholder)

    def _on_outline_item_clicked(self, item: QListWidgetItem):
        line_num = item.data(Qt.ItemDataRole.UserRole)
        if isinstance(line_num, int) and line_num > 0:
            self._jump_to_line(line_num)

    def _jump_to_line(self, line_num: int):
        editor = self._current_editor()
        if not editor:
            return
        block = editor.document().findBlockByNumber(max(0, line_num - 1))
        if block.isValid():
            cursor = QTextCursor(block)
            editor.setTextCursor(cursor)
            editor.centerCursor()
            editor.setFocus()

    def _goto_line_dialog(self):
        editor = self._current_editor()
        if not editor:
            return
        max_lines = max(1, editor.blockCount())
        curr_line = editor.textCursor().blockNumber() + 1
        line_num, ok = QInputDialog.getInt(
            self, "Ir a Línea", f"Número de línea (1 - {max_lines}):",
            value=curr_line, min=1, max=max_lines
        )
        if ok:
            self._jump_to_line(line_num)

    # =========================================================================
    # COMANDOS DE EDICIÓN Y VISTAS
    # =========================================================================

    def _insert_template(self):
        editor = self._current_editor()
        if not editor:
            return
        lang = self.lang_combo.currentText()
        template_text = CODE_TEMPLATES.get(lang, "// --- Plantilla de código ---")
        if editor.toPlainText().strip():
            reply = QMessageBox.question(
                self, "Confirmar Plantilla",
                "El editor ya contiene código. ¿Deseas reemplazarlo con la plantilla base?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        editor.setPlainText(template_text)
        self._refresh_symbol_outline()
        editor.setFocus()

    def _toggle_comment(self):
        editor = self._current_editor()
        if editor:
            editor.toggle_comment()
            editor.setFocus()

    def _duplicate_line(self):
        editor = self._current_editor()
        if editor:
            editor.duplicate_line()
            editor.setFocus()

    def _copy_code(self):
        editor = self._current_editor()
        if editor:
            code = editor.toPlainText()
            if code:
                QApplication.clipboard().setText(code)
                QMessageBox.information(self, "Copiado", "Código copiado al portapapeles.")

    def _toggle_word_wrap(self):
        self.word_wrap_enabled = not self.word_wrap_enabled
        self.btn_wrap.setChecked(self.word_wrap_enabled)
        mode = QPlainTextEdit.LineWrapMode.WidgetWidth if self.word_wrap_enabled else QPlainTextEdit.LineWrapMode.NoWrap
        for i in range(self.tab_widget.count()):
            ed = self._editor_at(i)
            if ed:
                ed.setLineWrapMode(mode)

    def _toggle_outline_panel(self):
        self.outline_enabled = not self.outline_enabled
        self.btn_outline.setChecked(self.outline_enabled)
        self.outline_frame.setVisible(self.outline_enabled)

    def _toggle_minimap(self):
        self.minimap_enabled = not self.minimap_enabled
        self.btn_minimap.setChecked(self.minimap_enabled)
        for i in range(self.tab_widget.count()):
            w = self.tab_widget.widget(i)
            if w and hasattr(w, "minimap"):
                w.minimap.setVisible(self.minimap_enabled)

    def _on_font_combo_changed(self, text: str):
        try:
            pt = int(text.replace("pt", "").strip())
            self._set_all_font_sizes(pt)
        except ValueError:
            pass

    def _on_zoom_slider_changed(self, val: int):
        self._set_all_font_sizes(val)

    def _change_font_size(self, delta: int):
        self._set_all_font_sizes(self.current_font_size + delta)

    def _set_all_font_sizes(self, size_pt: int):
        self.current_font_size = max(8, min(24, size_pt))
        self.cb_font_size.blockSignals(True)
        self.cb_font_size.setCurrentText(f"{self.current_font_size} pt")
        self.cb_font_size.blockSignals(False)

        self.zoom_slider.blockSignals(True)
        self.zoom_slider.setValue(self.current_font_size)
        self.zoom_slider.blockSignals(False)

        self.lbl_font_status.setText(f"{self.current_font_size} pt")
        for i in range(self.tab_widget.count()):
            ed = self._editor_at(i)
            if ed:
                ed.set_font_size(self.current_font_size)

    # =========================================================================
    # BÚSQUEDA Y REEMPLAZO
    # =========================================================================

    def _toggle_search_panel(self, force_state=None):
        vis = force_state if isinstance(force_state, bool) else not self.search_panel.isVisible()
        self.search_panel.setVisible(vis)
        self.btn_search.setChecked(vis)
        if vis:
            self.search_input.setFocus()
            self.search_input.selectAll()

    def _build_find_flags(self, backward: bool = False) -> QTextDocument.FindFlag:
        flags = QTextDocument.FindFlag(0)
        if backward:
            flags |= QTextDocument.FindFlag.FindBackward
        if self.btn_case.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if self.btn_word.isChecked():
            flags |= QTextDocument.FindFlag.FindWholeWords
        return flags

    def _on_search_text_changed(self, text: str):
        self._find_next()

    def _find_next(self):
        editor = self._current_editor()
        if not editor:
            return
        text = self.search_input.text()
        if not text:
            self.match_count_lbl.setText("0 coincidencias")
            return

        doc_text = editor.toPlainText()
        if self.btn_case.isChecked():
            total_matches = doc_text.count(text)
        else:
            total_matches = doc_text.lower().count(text.lower())
        self.match_count_lbl.setText(f"{total_matches} coincidencias")

        flags = self._build_find_flags(backward=False)
        found = editor.find(text, flags)
        if not found:
            cursor = editor.textCursor()
            cursor.setPosition(0)
            editor.setTextCursor(cursor)
            editor.find(text, flags)

    def _find_prev(self):
        editor = self._current_editor()
        if not editor:
            return
        text = self.search_input.text()
        if not text:
            return
        flags = self._build_find_flags(backward=True)
        found = editor.find(text, flags)
        if not found:
            cursor = editor.textCursor()
            cursor.setPosition(len(editor.toPlainText()))
            editor.setTextCursor(cursor)
            editor.find(text, flags)

    def _replace_one(self):
        editor = self._current_editor()
        if not editor:
            return
        query = self.search_input.text()
        replacement = self.replace_input.text()
        if not query:
            return
        cursor = editor.textCursor()
        if cursor.hasSelection():
            sel = cursor.selectedText()
            if (self.btn_case.isChecked() and sel == query) or (not self.btn_case.isChecked() and sel.lower() == query.lower()):
                cursor.insertText(replacement)
        self._find_next()

    def _replace_all(self):
        editor = self._current_editor()
        if not editor:
            return
        query = self.search_input.text()
        replacement = self.replace_input.text()
        if not query:
            return
        content = editor.toPlainText()
        if self.btn_case.isChecked():
            count = content.count(query)
            new_content = content.replace(query, replacement)
        else:
            pattern = re.compile(re.escape(query), re.IGNORECASE)
            new_content, count = pattern.subn(replacement, content)
        editor.setPlainText(new_content)
        self.match_count_lbl.setText(f"{count} reemplazados")

    def _update_status_bar(self):
        editor = self._current_editor()
        if not editor:
            self.status_bar_lbl.setText("Línea 1, Col 1")
            self.lbl_code_metrics.setText("Líneas: 1  •  Caracteres: 0")
            return
        cursor = editor.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        total_lines = editor.blockCount()
        total_chars = len(editor.toPlainText())
        sel_text = f"  (Selección: {len(cursor.selectedText())})" if cursor.hasSelection() else ""
        self.status_bar_lbl.setText(f"Línea {line}, Col {col}{sel_text}")
        self.lbl_code_metrics.setText(f"Líneas: {total_lines:,}  •  Caracteres: {total_chars:,}")

    # =========================================================================
    # PERSISTENCIA Y COMPATIBILIDAD CON ALMACENAMIENTO EXISTENTE
    # =========================================================================

    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir, exist_ok=True)

    def _load_content(self):
        if not os.path.exists(self.storage_dir):
            self._add_tab("main.py", "Python", "")
            return

        tabs_path = os.path.join(self.storage_dir, "tabs.json")
        file_path = os.path.join(self.storage_dir, "code.txt")
        meta_path = os.path.join(self.storage_dir, "meta.json")

        if os.path.exists(tabs_path):
            try:
                with open(tabs_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    tabs_list = data.get("tabs", [])
                    active_idx = data.get("active_tab", 0)
                    saved_theme = data.get("theme", "")
                    if saved_theme in IDE_THEMES:
                        self.current_theme = saved_theme
                        self.theme_combo.blockSignals(True)
                        self.theme_combo.setCurrentText(saved_theme)
                        self.theme_combo.blockSignals(False)

                    self.tab_widget.blockSignals(True)
                    while self.tab_widget.count():
                        w = self.tab_widget.widget(0)
                        self.tab_widget.removeTab(0)
                        if w:
                            w.deleteLater()
                    self.tab_widget.blockSignals(False)

                    if tabs_list:
                        for tab_item in tabs_list:
                            self._add_tab(
                                tab_item.get("title", "archivo"),
                                tab_item.get("language", "Python"),
                                tab_item.get("content", "")
                            )
                        if 0 <= active_idx < self.tab_widget.count():
                            self.tab_widget.setCurrentIndex(active_idx)
                        self._on_tab_changed(self.tab_widget.currentIndex())
                    else:
                        self._add_tab("main.py", "Python", "")
                    return
            except Exception as e:
                print(f"Error loading tabs.json: {e}")

        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                lang = "Python"
                if os.path.exists(meta_path):
                    with open(meta_path, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                        lang = meta.get("language", "Python")
                self._add_tab("main", lang, content)
                self._on_tab_changed(0)
            except Exception as e:
                print(f"Error loading code.txt: {e}")
                self._add_tab("main.py", "Python", "")
        else:
            self._add_tab("main.py", "Python", "")

    def _save_content(self):
        self._ensure_storage_dir()
        try:
            tabs_path = os.path.join(self.storage_dir, "tabs.json")
            file_path = os.path.join(self.storage_dir, "code.txt")
            meta_path = os.path.join(self.storage_dir, "meta.json")

            tabs_data = []
            for i in range(self.tab_widget.count()):
                editor = self._editor_at(i)
                title = self.tab_widget.tabText(i)
                lang = editor.property("language") or "Python" if editor else "Python"
                content = editor.toPlainText() if editor else ""
                tabs_data.append({
                    "title": title,
                    "language": lang,
                    "content": content
                })

            data = {
                "active_tab": self.tab_widget.currentIndex(),
                "theme": self.current_theme,
                "tabs": tabs_data
            }

            with open(tabs_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            active_editor = self._current_editor()
            active_content = active_editor.toPlainText() if active_editor else ""
            active_lang = self.lang_combo.currentText()

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(active_content)

            meta = {"language": active_lang}
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)

            QMessageBox.information(self, "Éxito", "Código y pestañas guardados correctamente.")
            self.saved.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el código:\n{str(e)}")
