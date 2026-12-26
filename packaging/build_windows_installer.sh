#!/bin/bash
# =============================================================================
# Vito Organizer - Generador de Ejecutable e Instalador/Actualizador Windows
# Genera el paquete ejecutable (.exe) con PyInstaller y el instalador/actualizador
# amigable (.exe Setup) con Inno Setup (iscc nativo o mediante Wine).
# =============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

VERSION=$(grep 'APP_VERSION = ' core/version.py | cut -d '"' -f 2)
ISS_FILE="packaging/windows/VitoOrganizer.iss"

echo "============================================================"
echo "  Vito Organizer v$VERSION - Constructor Instalador Windows"
echo "============================================================"

mkdir -p dist

# 1. Generar carpeta ejecutable con PyInstaller (si no existe o si se solicita)
if [ ! -f "dist/VitoOrganizer/VitoOrganizer.exe" ] || [ "${REBUILD_EXE:-0}" = "1" ]; then
    echo "[1/3] Compilando ejecutable con PyInstaller..."
    PYINSTALLER_CMD=""
    if command -v pyinstaller >/dev/null 2>&1; then
        PYINSTALLER_CMD="pyinstaller"
    elif command -v wine >/dev/null 2>&1 && wine python -m PyInstaller --version >/dev/null 2>&1; then
        PYINSTALLER_CMD="wine python -m PyInstaller"
    fi

    if [ -n "$PYINSTALLER_CMD" ]; then
        $PYINSTALLER_CMD --noconfirm --windowed --name "VitoOrganizer" \
            --add-data "config;config" \
            --add-data "core;core" \
            --add-data "data;data" \
            --add-data "docs;docs" \
            --add-data "graphics;graphics" \
            --add-data "plugins;plugins" \
            --add-data "resources;resources" \
            --add-data "tools;tools" \
            --hidden-import "PyQt6.QtSvg" \
            --hidden-import "PyQt6.QtPrintSupport" \
            --hidden-import "fitz" \
            --hidden-import "fpdf" \
            main.py
    else
        echo "AVISO: No se encontró PyInstaller para Windows en este entorno Linux."
        echo "       Asegúrate de tener 'dist/VitoOrganizer/VitoOrganizer.exe' o ejecutar en Windows/CI."
    fi
fi

# 2. Empaquetar ZIP portable si existe dist/VitoOrganizer
if [ -d "dist/VitoOrganizer" ]; then
    echo "[2/3] Creando archivo ZIP portable..."
    (cd dist/VitoOrganizer && zip -rq "../VitoOrganizer_v${VERSION}_Windows_x64.zip" .)
    echo "OK: dist/VitoOrganizer_v${VERSION}_Windows_x64.zip"
fi

# 3. Compilar Instalador / Actualizador amigable con Inno Setup
echo "[3/3] Compilando Instalador / Actualizador Windows (Inno Setup)..."
if command -v iscc >/dev/null 2>&1; then
    iscc "/DMyAppVersion=$VERSION" "$ISS_FILE"
elif command -v wine >/dev/null 2>&1 && [ -f "$HOME/.wine/drive_c/Program Files (x86)/Inno Setup 6/ISCC.exe" ]; then
    wine "$HOME/.wine/drive_c/Program Files (x86)/Inno Setup 6/ISCC.exe" "/DMyAppVersion=$VERSION" "$ISS_FILE"
else
    echo "AVISO: Inno Setup (iscc) no está instalado localmente."
    echo "       El script '$ISS_FILE' se compilará automáticamente en GitHub Actions (.github/workflows/build_windows.yml)"
    echo "       generando 'dist/VitoOrganizer_Setup_v${VERSION}_Windows_x64.exe'."
    exit 0
fi

echo "============================================================"
echo "  Instalador generado en: dist/VitoOrganizer_Setup_v${VERSION}_Windows_x64.exe"
echo "============================================================"
