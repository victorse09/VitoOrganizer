# 📖 Vito Organizer

<p align="center">
  <b>Una agenda personal esqueumórfica al estilo clásico de Lotus Organizer con implementaciones modernas.</b><br>
  <i>Desarrollado por <b>Vitokin</b> con especial dedicatoria para todos los entusiastas de la electrónica y el grupo de <b>Naser Electrónica</b>.</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Versi%C3%B3n-2.15-blue.svg" alt="Versión 2.15">
  <img src="https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg" alt="Python 3">
  <img src="https://img.shields.io/badge/GUI-PyQt6-green.svg" alt="PyQt6">
  <img src="https://img.shields.io/badge/Plataforma-Linux%20%7C%20Windows-orange.svg" alt="Linux y Windows">
  <img src="https://img.shields.io/badge/Licencia-MIT-green.svg" alt="Licencia MIT">
</p>

---

## 🌟 Acerca del Proyecto y Dedicatoria

**Vito Organizer** rescata la calidez, claridad y elegancia del mítico **Lotus Organizer**, combinando una estética esqueumórfica de libreta encuadernada en anillas con las herramientas de productividad y tecnología actuales.

> ❤️ **Dedicatoria Especial:** Este proyecto está dedicado con mucho aprecio a **todos los entusiastas de la electrónica** y a la gran comunidad de **Naser Electrónica**.

No es solo una agenda: integra un avanzado ecosistema para gestión personal, laboratorio de electrónica e instrumentación, visor documental con traducción técnica por IA y suite ofimática propia.

---

## 📸 Capturas de Pantalla

### 🔬 Laboratorio y Gestor de Desarrollo de Proyectos
Gestión integral de proyectos de electrónica e instrumentación, con documentos asociados, especificaciones, esquemas y notas técnicas.
![Gestor de Desarrollo y Proyectos](screenshot1.png)

### ⚡ Editor Esquemático de Circuitos Integrado
Diseño rápido de diagramas y esquemas electrónicos interactivos, rotación de componentes, asignación de netlists y exportación directa.
![Editor Esquemático](screenshot2.png)

### 📚 Biblioteca Documental y Visor Integrado
Catálogo documental organizado por categorías (datasheets, manuales, revistas, libros) con previsualización, gestión de marcadores de página y extracción de artículos.
![Biblioteca Documental](screenshot3.png)

---

## ✨ Características Principales

### 📅 Agenda y Organización Personal
- **Portada interactiva:** Reloj analógico, calendario mensual, tareas del día, notas rápidas y resumen general.
- **Calendario multianual:** Vistas mensual, semanal y diaria con eventos, citas, categorías y alarmas.
- **Planificador / Diagrama de Gantt:** Cronograma panorámico para seguimiento visual de metas y proyectos.
- **Tareas y Listas de Pendientes:** Clasificación por estado, prioridad, fechas límite y listas de chequeo.
- **Cumpleaños y Aniversarios:** Recordatorios automáticos calculando edad y días restantes.
- **Notas y Canvas Libre:** Bloc de notas enriquecido y lienzo gráfico con soporte multimedia.
- **Control de Gastos:** Registro financiero, ingresos/egresos y estadísticas.

### 🔬 Laboratorio, Proyectos Retro y Suite de Editores Técnicos (v2.14)
- **Gestión de Instrumentos y Pinout:** Banco de instrumentos y componentes con especificaciones técnicas detalladas, imagen de **Pinout** alternable en ficha o en ventana dedicada, y exportación a PDF.
- **Calibradores y Patrones:** Dispositivos de referencia patrón, control de tolerancias e importación/exportación a Excel/CSV.
- **Guías de Calibración:** Procedimientos paso a paso con escalas de contraste y fórmulas matemáticas LaTeX.
- **Suite Unificada de Editores en Proyectos (Laboratorio y Retro):**
  - **Procesador de Textos Multipágina (`tools/word_editor.py`):** Diseño tipo MS Word / LibreOffice Writer con regla horizontal en cm, hojas Carta/A4/A3/A5, cinta SVG, tablas, imágenes, LaTeX y exportación PDF.
  - **Editor de Texto Plano (`tools/plain_text_editor.py`):** Hoja centrada sin formato HTML, numeración de líneas opcional, buscar/reemplazar y utilidades UTF-8.
  - **Editor de Código IDE (`tools/code_editor.py`):** Estilo VSCode / Sublime Text con minimapa, esquema de símbolos, 4 temas y soporte para 12 lenguajes.
  - **Editor de Mapas Mentales (`tools/mindmap_editor.py`):** Auto-layouts (árbol, radial, organigrama), curvas Bézier y exportación PNG/PDF.
  - **Editor de Diagramas de Flujo (`tools/flowchart_editor.py`):** Estilo Draw.io con enrutamiento ortogonal, puertos cardinales e importación/exportación `.drawio`.
  - **Editor de Dibujo (`tools/paint_editor.py`):** Estilo MS Paint / KolourPaint con paleta de 24 colores, formas, relleno scanline y transformaciones.
  - **Editor de Diagramas Esquemáticos (`tools/schematic_editor.py`):** Librería IEEE/IEC ocultable por categorías con miniaturas en vivo, netlist, BOM y exportación PNG/PDF.
  - **Visor y Editor CAD 3D STL / G-Code (`tools/stl_editor.py`):** Redimensionado, divisor por plano para impresión 3D, aperturas circulares/rectangulares, pestañas y pilares de tornillos para gabinetes.
  - **Visor y Editor PCB KiCad / Gerber (`tools/pcb_editor.py`):** Edición, escalamiento, división de placas y **generador de imagen BMP 1:1 para grabado láser en Rayforge**.
- **Bodega de Componentes:** Control de stock e inventario de piezas electrónicas.

### 📚 Biblioteca, Visor PDF/EPUB y Formato Propio `.doki`
- **Visor Integrado de Libros y Revistas:** Motor PyMuPDF de alto rendimiento con modo de página única o flujo vertical continuo, barra lateral persistente entre sesiones y edición directa de nombres de marcadores y artículos.
- **Herramientas de Lectura:** Zoom con ajuste al ancho/alto, rotación 90°, panel de miniaturas y marcadores personalizados.
- **Extracción de Artículos:** Convierte rangos de páginas de revistas o libros en archivos PDF independientes.
- **OCR y Recorte de Áreas:** Reconocimiento de texto en páginas completas o secciones seleccionadas.
- **Traductor Técnico Especializado:**
  - 🤖 **IA Local (Ollama / LM Studio):** Preserva acrónimos técnicos (MOSFET, PCB, SPI, I2C), unidades y fórmulas.
  - 🌐 **Servicio en línea:** Traducción fluida inmediata.
  - 💾 **Motor Local Offline:** Diccionario léxico de ingeniería 100% desconectado.
- **Editor de Documentos Propios (`.doki`):** Formato contenedor ZIP enriquecido con soporte para páginas Letter/A4/A3, exportación a PDF, EPUB, ODT y XML.

### 🧮 Herramientas de Ingeniería Integradas
- Calculadora electrónica y científica con fórmulas interactivas.
- Conversor de unidades multipropósito.
- Renderizado interactivo de fórmulas LaTeX.
- Sistema de copias de seguridad automáticas y manuales.

---

## 🚀 Instalación y Ejecución

### 🪟 Windows (Desde GitHub Releases — Recomendado)

Descarga el archivo que prefieras desde la sección de [Releases en GitHub](https://github.com/victorse09/VitoOrganizer/releases):

1. **Instalador y Actualizador (`VitoOrganizer_Setup_v2.15_Windows_x64.exe`) — Recomendado:**
   - Ejecuta el asistente de instalación para instalar **Vito Organizer** con accesos directos en el Menú Inicio y Escritorio.
   - En futuras versiones, basta con ejecutar el nuevo `Setup` para **actualizar la aplicación automáticamente** conservando tus agendas y configuraciones.
2. **Ejecutable Portable Único (`VitoOrganizer_v2.15_Windows_x64.exe`):**
   - No requiere instalación: haz doble clic directamente sobre el archivo para abrir la aplicación.
3. **Paquete Portable Comprimido (`VitoOrganizer_Windows_x64.zip`):**
   - Descomprime la carpeta en cualquier ubicación y ejecuta `VitoOrganizer.exe`.

> **Nota para Windows:** Si Windows SmartScreen muestra un aviso la primera vez al ser una aplicación independiente, haz clic en **"Más información"** y luego en **"Ejecutar de todas formas"**.

#### Ejecutar en Windows desde el Código Fuente
```powershell
git clone https://github.com/victorse09/VitoOrganizer.git
cd VitoOrganizer
pip install PyQt6 fpdf2 pymupdf requests pillow markdown
python main.py
```

### 🐧 Linux (Requisitos y Ejecución desde Código Fuente)
- Python 3.10 o superior
- PyQt6 y PyQt6-Svg
- PyMuPDF (`fitz`) para el visor de documentos

```bash
# En Debian / Ubuntu / Linux Mint:
sudo apt update
sudo apt install python3 python3-pyqt6 python3-pyqt6.qtsvg fonts-noto-color-emoji fonts-dejavu-core
pip install pymupdf fpdf2 requests pillow markdown
```

1. Clona el repositorio:
   ```bash
   git clone https://github.com/victorse09/VitoOrganizer.git
   cd VitoOrganizer
   ```

2. Ejecuta la aplicación:
   * **Opción recomendada (con entorno virtual automático `./run.sh`):**
     ```bash
     chmod +x run.sh
     ./run.sh
     ```
     Este script crea automáticamente el entorno virtual `.venv` (si no existe), lo activa, verifica/instala las dependencias de `requirements.txt`, inicia la aplicación y **desactiva el entorno virtual automáticamente al cerrar Vito Organizer**.
   * **Opción directa (usando Python del sistema):**
     ```bash
     python3 main.py
     ```

---

## 📦 Paquetes de Instalación (.deb, Flatpak y Windows)

### Linux (`.deb` y `.flatpak`)
Puedes descargar los paquetes listos desde [Releases en GitHub](https://github.com/victorse09/VitoOrganizer/releases) o construirlos localmente:

```bash
# Construir paquetes .deb y .flatpak:
./build_packages.sh
```

Los instaladores resultantes se generarán en la carpeta `dist/`:
- **Paquete Debian:** `dist/vitoorganizer_2.15.deb`
- **Paquete Flatpak:** `dist/vitoorganizer_2.15.flatpak`

Para instalar o actualizar el paquete `.deb`:
```bash
sudo apt install ./vitoorganizer_2.15.deb
```

Para instalar o actualizar el paquete `.flatpak`:
```bash
flatpak install --user ./vitoorganizer_2.15.flatpak
```

### Windows (Constructor `.sh` + Inno Setup)
El script `packaging/build_windows_installer.sh` (junto con `packaging/windows/VitoOrganizer.iss` y el workflow `.github/workflows/build_windows.yml`) automatiza la compilación del ejecutable `.exe` y del instalador/actualizador `VitoOrganizer_Setup_v2.15_Windows_x64.exe`.

---

## 📁 Estructura del Código

```text
VitoOrganizer/
├── config/             # Parámetros, configuración global y temas
├── core/               # Núcleo: ventana principal, vista de libro, anillas y menú
├── data/               # Gestores de persistencia y almacenamiento local
├── docs/               # Documentación técnica (Markdown) y arquitectura
├── graphics/           # Renderizadores visuales, texturas y estilos esqueumórficos
├── plugins/            # Módulos desacoplados del organizador:
│   ├── portada/        # Portada interactiva
│   ├── calendario/     # Calendario y eventos
│   ├── planificador/   # Planificador y Gantt
│   ├── tareas/         # Gestión de tareas y listas
│   ├── cumpleanos/     # Recordatorio de cumpleaños
│   ├── notas/          # Bloc de notas y canvas
│   ├── gastos/         # Control presupuestario
│   ├── biblioteca/     # Biblioteca, visor PDF/EPUB, traductor y editor .doki
│   ├── laboratorio/    # Laboratorio, esquemas, proyectos y calibradores
│   ├── retro/          # Proyectos retro, preservación y editores técnicos
│   ├── bodega/         # Control de stock de componentes
│   └── respaldos/      # Copias de seguridad
├── resources/          # Iconos SVG vectoriales, fuentes y texturas
├── tools/              # Suite de editores (Word, Código, Flujo, STL, PCB, Pruebas), calculadora e IA
├── packaging/          # Scripts de instalador/actualizador Windows (Inno Setup + .sh)
├── main.py             # Punto de entrada de la aplicación
├── run.sh              # Script de inicio con entorno virtual (.venv) automático
└── build_packages.sh   # Script generador de paquetes (.deb / .flatpak)
```

---

## 📄 Licencia

Este proyecto está bajo la Licencia **MIT**. Consulta el archivo [`LICENSE`](LICENSE) para más detalles.

---

<p align="center">
  Hecho con dedicación para los entusiastas de la electrónica y la comunidad de <b>Naser Electrónica</b>.
</p>
