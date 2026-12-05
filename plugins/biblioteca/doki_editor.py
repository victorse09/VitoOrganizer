# =============================================================================
# Vito Organizer v2.2 - Biblioteca: Creador y Editor de Documentos Doki (.doki)
# Formato contenedor propio (ZIP: metadata.json + content.html + content.xml + images/)
# Soporte de Alineación, Formato de Página (Carta, Oficio, A4, A3, A5), Salto de Página
# Exportación nativa a PDF, EPUB, OpenDocument (.odt) y XML
# =============================================================================

import os
import re
import json
import zipfile
import shutil
import math
from PyQt6.QtCore import Qt, pyqtSignal, QDate, QTime, QSize, QByteArray, QMarginsF
from PyQt6.QtGui import (
    QFont, QColor, QIcon, QPixmap, QPainter, QPen, QTextCharFormat, QTextBlockFormat,
    QTextCursor, QTextListFormat, QTextTableFormat, QTextLength, QImage,
    QDesktopServices, QClipboard, QGuiApplication, QPageSize, QPageLayout,
    QTextImageFormat, QTextDocument
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextEdit,
    QLineEdit, QComboBox, QSplitter, QMessageBox, QFileDialog, QFrame,
    QDialog, QInputDialog, QColorDialog, QSpinBox, QScrollArea, QToolButton,
    QMenu, QTabWidget, QApplication, QButtonGroup
)
from PyQt6.QtPrintSupport import QPrinter

from plugins.biblioteca.doc_translator import get_themed_svg_icon
from tools.math_renderer import FormulaDialog, latex_to_base64_img_tag, convert_math_to_rendered_html
from tools.word_editor import WordDocumentProcessorWidget, WordPaperTextEdit


# =============================================================================
# 1. GESTOR DE ARCHIVOS Y EXPORTACIONES DOKI (DokiManager)
# =============================================================================

class DokiManager:
    """
    Gestiona la creación, lectura, empaquetado y exportación de archivos .doki
    (Contenedores ZIP con metadata.json, content.html, content.xml e images/).
    """

    @classmethod
    def get_doki_dir(cls, agenda_path: str) -> str:
        doki_dir = os.path.join(agenda_path, 'biblioteca', 'doki')
        os.makedirs(doki_dir, exist_ok=True)
        os.makedirs(os.path.join(doki_dir, 'exports'), exist_ok=True)
        return doki_dir

    @classmethod
    def create_empty_doki(cls, agenda_path: str, title: str, author: str = "", description: str = "",
                          page_format: str = "Carta", orientation: str = "portrait", margin: str = "normal") -> dict:
        doki_dir = cls.get_doki_dir(agenda_path)
        doc_id = f"doki_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}"
        clean_title = re.sub(r'[^a-zA-Z0-9_-]', '_', title).lower()
        filename = f"{doc_id}_{clean_title}.doki"
        full_path = os.path.join(doki_dir, filename)

        metadata = {
            "id": doc_id,
            "title": title,
            "author": author or "Usuario",
            "created_at": QDate.currentDate().toString("yyyy-MM-dd"),
            "updated_at": QDate.currentDate().toString("yyyy-MM-dd"),
            "description": description,
            "filename": filename,
            "relative_path": f"biblioteca/doki/{filename}",
            "tags": ["doki", "documento"],
            "version": "1.0",
            "page_format": page_format,
            "orientation": orientation,
            "margin": margin,
            "exports": {}
        }

        initial_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #222; margin: 20px; }}
h1 {{ color: #1565C0; border-bottom: 2px solid #1565C0; padding-bottom: 6px; }}
h2 {{ color: #2E7D32; margin-top: 20px; }}
p {{ margin: 8px 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; }}
th, td {{ border: 1px solid #CCC; padding: 8px; text-align: left; }}
th {{ background-color: #ECEFF1; }}
img {{ max-width: 100%; height: auto; }}
.page-break-marker {{ page-break-after: always; break-after: page; border-top: 2px dashed #1E88E5; border-bottom: 2px dashed #1E88E5; margin: 25px 0; text-align: center; color: #1565C0; font-size: 11px; font-weight: bold; background: #E3F2FD; padding: 6px; }}
.author-box {{ font-style: italic; color: #666; margin-bottom: 16px; }}
</style>
</head>
<body>
<h1>{title}</h1>
<div class="author-box">Autor: {author or 'Usuario'} | Fecha: {metadata['created_at']} | Formato: {page_format} ({orientation})</div>
<p>{description or 'Escribe aquí el contenido de tu documento...'}</p>
</body>
</html>"""

        initial_xml = cls.generate_xml_content(metadata, initial_html)

        with zipfile.ZipFile(full_path, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('metadata.json', json.dumps(metadata, indent=2, ensure_ascii=False))
            z.writestr('content.html', initial_html)
            z.writestr('content.xml', initial_xml)

        return metadata

    @classmethod
    def load_doki(cls, file_path: str) -> dict:
        """Carga un archivo .doki y devuelve {metadata, html, xml, images}."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Archivo no encontrado: {file_path}")

        result = {'metadata': {}, 'html': '', 'xml': '', 'images': {}}
        with zipfile.ZipFile(file_path, 'r') as z:
            if 'metadata.json' in z.namelist():
                result['metadata'] = json.loads(z.read('metadata.json').decode('utf-8'))
            if 'content.html' in z.namelist():
                result['html'] = z.read('content.html').decode('utf-8')
            if 'content.xml' in z.namelist():
                result['xml'] = z.read('content.xml').decode('utf-8')
            for name in z.namelist():
                if name.startswith('images/') and len(name) > 7:
                    result['images'][name] = z.read(name)

        return result

    @classmethod
    def save_doki(cls, file_path: str, metadata: dict, html_content: str, images: dict = None) -> None:
        """Guarda y comprime los datos del documento en el contenedor .doki."""
        metadata['updated_at'] = QDate.currentDate().toString("yyyy-MM-dd")
        xml_content = cls.generate_xml_content(metadata, html_content)

        temp_path = file_path + ".tmp"
        with zipfile.ZipFile(temp_path, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('metadata.json', json.dumps(metadata, indent=2, ensure_ascii=False))
            z.writestr('content.html', html_content)
            z.writestr('content.xml', xml_content)
            if images:
                for img_name, img_bytes in images.items():
                    z.writestr(img_name, img_bytes)

        if os.path.exists(file_path):
            os.remove(file_path)
        shutil.move(temp_path, file_path)

    @classmethod
    def generate_xml_content(cls, metadata: dict, html_content: str) -> str:
        """Genera una representación semántica en XML del documento."""
        clean_body = re.sub(r'<head.*?</head>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
        clean_body = re.sub(r'<!DOCTYPE.*?>', '', clean_body, flags=re.IGNORECASE)
        clean_body = clean_body.replace('<html>', '').replace('</html>', '').replace('<body>', '').replace('</body>', '').strip()

        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<doki-document version="1.0">
  <metadata>
    <id>{metadata.get('id', '')}</id>
    <title><![CDATA[{metadata.get('title', '')}]]></title>
    <author><![CDATA[{metadata.get('author', '')}]]></author>
    <created-at>{metadata.get('created_at', '')}</created-at>
    <updated-at>{metadata.get('updated_at', '')}</updated-at>
    <page-format>{metadata.get('page_format', 'Carta')}</page-format>
    <orientation>{metadata.get('orientation', 'portrait')}</orientation>
    <margin>{metadata.get('margin', 'normal')}</margin>
    <description><![CDATA[{metadata.get('description', '')}]]></description>
  </metadata>
  <content>
    <![CDATA[
{clean_body}
    ]]>
  </content>
</doki-document>"""
        return xml

    # =========================================================================
    # EXPORTADORES A FORMATOS ESTÁNDAR
    # =========================================================================

    @classmethod
    def export_to_pdf(cls, doki_data: dict, output_pdf_path: str) -> str:
        """Exporta el documento Doki a formato PDF estándar de alta resolución respetando formato de página y saltos."""
        from PyQt6.QtGui import QTextDocument
        meta = doki_data.get('metadata', {})
        page_fmt_name = meta.get('page_format', 'Carta')
        orient_name = meta.get('orientation', 'portrait')
        margin_name = meta.get('margin', 'normal')

        # Mapeo de tamaño de página
        size_map = {
            'carta': QPageSize.PageSizeId.Letter,
            'letter': QPageSize.PageSizeId.Letter,
            'oficio': QPageSize.PageSizeId.Legal,
            'legal': QPageSize.PageSizeId.Legal,
            'a4': QPageSize.PageSizeId.A4,
            'a3': QPageSize.PageSizeId.A3,
            'a5': QPageSize.PageSizeId.A5,
        }
        clean_fmt = page_fmt_name.lower().split()[0].replace('(', '').replace(')', '')
        q_page_size_id = size_map.get(clean_fmt, QPageSize.PageSizeId.Letter)

        # Mapeo de orientación
        q_orient = QPageLayout.Orientation.Landscape if orient_name.lower() in ('horizontal', 'landscape') else QPageLayout.Orientation.Portrait

        # Mapeo de márgenes (mm)
        margin_val = 20.0
        if margin_name.lower() in ('estrecho', 'narrow'):
            margin_val = 10.0
        elif margin_name.lower() in ('ancho', 'wide'):
            margin_val = 30.0

        q_margins = QMarginsF(margin_val, margin_val, margin_val, margin_val)
        page_layout = QPageLayout(QPageSize(q_page_size_id), q_orient, q_margins, QPageLayout.Unit.Millimeter)

        html_src = doki_data.get('html', '')
        # Normalizar marcadores de salto de página para QTextDocument
        html_src = re.sub(r'<p[^>]*>.*?--- SALTO DE PÁGINA ---.*?</p>', r'<p style="page-break-before: always;"></p>', html_src, flags=re.IGNORECASE)
        html_src = re.sub(r'<div[^>]*class="page-break-marker"[^>]*>.*?</div>', r'<p style="page-break-before: always;"></p>', html_src, flags=re.IGNORECASE)

        doc = QTextDocument()
        
        # Apply the exact same stylesheet using pt (points) so it scales perfectly in HighResolution
        doc.setDefaultStyleSheet("""
            body { background-color: #FFFFFF; color: #111111; font-family: 'Segoe UI', Arial, sans-serif; font-size: 12pt; }
            h1 { color: #1565C0; border-bottom: 2px solid #1565C0; padding-bottom: 4px; font-size: 18pt; margin-top: 18pt; margin-bottom: 9pt; }
            h2 { color: #2E7D32; margin-top: 15pt; font-size: 15pt; margin-bottom: 7pt; }
            h3 { color: #C2185B; margin-top: 12pt; font-size: 13pt; margin-bottom: 6pt; }
            p { margin-bottom: 9pt; line-height: 1.5; }
            p, span, div, li, td, th { color: #111111; }
            pre { background-color: #282A36; color: #F8F8F2; font-family: 'Consolas', 'Courier New', monospace; font-size: 10pt; padding: 12px 16px; border-radius: 6px; border-left: 4px solid #BD93F9; margin: 12pt 0; }
            code { font-family: 'Consolas', 'Courier New', monospace; font-size: 10pt; }
            table { border-collapse: collapse; width: 100%; margin: 12pt 0; }
            th, td { border: 1px solid #B0BEC5; padding: 6px 10px; }
            th { background-color: #ECEFF1; color: #111111; font-weight: bold; }
            .author-box { color: #555555; font-style: italic; margin-bottom: 12pt; }
            .page-break-marker { color: #1565C0; font-weight: bold; background: #E3F2FD; margin: 15pt 0; padding: 8pt; text-align: center; border-top: 2px dashed #1E88E5; }
        """)
        doc.setHtml(html_src)
        doc.setDocumentMargin(0)

        # Usar ScreenResolution es crucial porque QTextEdit guarda los tamaños de fuente en 'px' en lugar de 'pt'.
        # En HighResolution, 16px sería microscópico. En ScreenResolution, 16px se mapea a un tamaño legible.
        printer = QPrinter(QPrinter.PrinterMode.ScreenResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setPageLayout(page_layout)
        printer.setOutputFileName(output_pdf_path)
        doc.print(printer)
        return output_pdf_path

    @classmethod
    def export_to_epub(cls, doki_data: dict, output_epub_path: str) -> str:
        """Exporta el documento Doki a formato EPUB estándar."""
        meta = doki_data.get('metadata', {})
        title = meta.get('title', 'Documento Doki')
        author = meta.get('author', 'Usuario')
        doc_id = meta.get('id', 'doki_epub')

        html_body = doki_data.get('html', '')
        body_m = re.search(r'<body.*?>(.*?)</body>', html_body, re.DOTALL | re.IGNORECASE)
        body_inner = body_m.group(1) if body_m else html_body

        xhtml_content = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head>
  <title>{title}</title>
  <style>
    body {{ font-family: sans-serif; line-height: 1.6; padding: 1em; color: #111; }}
    h1 {{ color: #1565C0; }}
    h2 {{ color: #2E7D32; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #999; padding: 6px; }}
    th {{ background: #eee; }}
    pre {{ background-color: #282A36; color: #F8F8F2; font-family: monospace; font-size: 0.9em; padding: 10px; border-radius: 5px; border-left: 4px solid #BD93F9; overflow-x: auto; }}
    code {{ font-family: monospace; }}
    .page-break-marker {{ page-break-after: always; break-after: page; display: block; height: 1px; border-top: 1px dashed #ccc; margin: 20px 0; }}
  </style>
</head>
<body>
{body_inner}
</body>
</html>"""

        container_xml = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>"""

        content_opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="BookID" version="3.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:title>{title}</dc:title>
    <dc:creator>{author}</dc:creator>
    <dc:identifier id="BookID">{doc_id}</dc:identifier>
    <dc:language>es</dc:language>
  </metadata>
  <manifest>
    <item id="page1" href="content.xhtml" media-type="application/xhtml+xml"/>
    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
  </manifest>
  <spine toc="ncx">
    <itemref idref="page1"/>
  </spine>
</package>"""

        toc_ncx = f"""<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="{doc_id}"/>
    <meta name="dtb:depth" content="1"/>
    <meta name="dtb:totalPageCount" content="0"/>
    <meta name="dtb:maxPageNumber" content="0"/>
  </head>
  <docTitle><text>{title}</text></docTitle>
  <navMap>
    <navPoint id="navPoint-1" playOrder="1">
      <navLabel><text>{title}</text></navLabel>
      <content src="content.xhtml"/>
    </navPoint>
  </navMap>
</ncx>"""

        with zipfile.ZipFile(output_epub_path, 'w') as z:
            z.writestr('mimetype', 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
            z.writestr('META-INF/container.xml', container_xml, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr('OEBPS/content.opf', content_opf, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr('OEBPS/toc.ncx', toc_ncx, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr('OEBPS/content.xhtml', xhtml_content, compress_type=zipfile.ZIP_DEFLATED)

        return output_epub_path

    @classmethod
    def export_to_odt(cls, doki_data: dict, output_odt_path: str) -> str:
        """Exporta el documento Doki a formato OpenDocument Text (.odt) compatible con LibreOffice Writer y MS Word."""
        from PyQt6.QtGui import QTextDocumentWriter
        meta = doki_data.get('metadata', {})
        title = meta.get('title', 'Documento Doki')
        author = meta.get('author', 'Usuario')
        html_src = doki_data.get('html', '')

        # Intentar exportación enriquecida nativa con QTextDocumentWriter (ODF)
        try:
            doc = QTextDocument()
            doc.setHtml(html_src)
            writer = QTextDocumentWriter(output_odt_path, QByteArray(b"ODF"))
            if writer.write(doc) and os.path.exists(output_odt_path):
                return output_odt_path
        except Exception:
            pass

        html_text = re.sub(r'<.*?>', ' ', html_src)
        clean_text = "\n".join([line.strip() for line in html_text.splitlines() if line.strip()])

        import html as html_mod
        odt_paragraphs = ""
        for line in clean_text.splitlines():
            odt_paragraphs += f'<text:p text:style-name="Standard">{html_mod.escape(line)}</text:p>\n'

        manifest_xml = """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">
  <manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/>
  <manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
  <manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/>
</manifest:manifest>"""

        meta_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document-meta xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:dc="http://purl.org/dc/elements/1.1/" office:version="1.2">
  <office:meta>
    <dc:title>{html_mod.escape(title)}</dc:title>
    <dc:creator>{html_mod.escape(author)}</dc:creator>
  </office:meta>
</office:document-meta>"""

        content_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
  xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.2">
  <office:body>
    <office:text>
      <text:h text:style-name="Heading_20_1" text:outline-level="1">{html_mod.escape(title)}</text:h>
      {odt_paragraphs}
    </office:text>
  </office:body>
</office:document-content>"""

        with zipfile.ZipFile(output_odt_path, 'w') as z:
            z.writestr('mimetype', 'application/vnd.oasis.opendocument.text', compress_type=zipfile.ZIP_STORED)
            z.writestr('META-INF/manifest.xml', manifest_xml, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr('meta.xml', meta_xml, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr('content.xml', content_xml, compress_type=zipfile.ZIP_DEFLATED)

        return output_odt_path

    @classmethod
    def export_to_xml(cls, doki_data: dict, output_xml_path: str) -> str:
        """Exporta el documento Doki a archivo XML semántico independiente."""
        xml = doki_data.get('xml', '')
        if not xml:
            xml = cls.generate_xml_content(doki_data.get('metadata', {}), doki_data.get('html', ''))

        with open(output_xml_path, 'w', encoding='utf-8') as f:
            f.write(xml)
        return output_xml_path


# =============================================================================
# 2. DIÁLOGO DE CREACIÓN RÁPIDA DE DOCUMENTO DOKI (NewDokiDialog)
# =============================================================================

class NewDokiDialog(QDialog):
    """Diálogo para crear un nuevo documento Doki con formato de página inicial."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nuevo Documento Doki (.doki)")
        self.setMinimumWidth(480)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; font-family: sans-serif; }
            QLabel { color: #CDD6F4; font-size: 12px; }
            QLineEdit, QTextEdit, QComboBox { background-color: #181825; color: #CDD6F4; border: 1px solid #313244; border-radius: 4px; padding: 6px; font-size: 12px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; padding: 6px 14px; border-radius: 4px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; color: #FFFFFF; }
            QPushButton#btnCreate { background-color: #1E88E5; color: #FFFFFF; border: none; }
            QPushButton#btnCreate:hover { background-color: #1565C0; }
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(18, 18, 18, 18)

        layout.addWidget(QLabel("<b>Título del Documento:</b>"))
        self.txt_title = QLineEdit()
        self.txt_title.setPlaceholderText("Ej: Guía de Diseño de Fuentes Conmutadas, Apuntes de Microcontroladores...")
        layout.addWidget(self.txt_title)

        layout.addWidget(QLabel("<b>Autor:</b>"))
        self.txt_author = QLineEdit()
        self.txt_author.setPlaceholderText("Nombre del autor o departamento...")
        layout.addWidget(self.txt_author)

        # Formato de Página y Orientación
        fmt_layout = QHBoxLayout()
        fmt_layout.setSpacing(8)

        f_box = QVBoxLayout()
        f_box.addWidget(QLabel("<b>Tamaño de Página:</b>"))
        self.cb_page_format = QComboBox()
        self.cb_page_format.addItems(["Carta (Predeterminado)", "Oficio", "A4", "A3", "A5"])
        self.cb_page_format.setCurrentText("Carta (Predeterminado)")
        f_box.addWidget(self.cb_page_format)
        fmt_layout.addLayout(f_box)

        o_box = QVBoxLayout()
        o_box.addWidget(QLabel("<b>Orientación:</b>"))
        self.cb_orientation = QComboBox()
        self.cb_orientation.addItems(["Vertical (Portrait)", "Horizontal (Landscape)"])
        self.cb_orientation.setCurrentText("Vertical (Portrait)")
        o_box.addWidget(self.cb_orientation)
        fmt_layout.addLayout(o_box)

        layout.addLayout(fmt_layout)

        layout.addWidget(QLabel("<b>Descripción o Resumen:</b>"))
        self.txt_desc = QTextEdit()
        self.txt_desc.setMaximumHeight(70)
        self.txt_desc.setPlaceholderText("Breve descripción del contenido del documento...")
        layout.addWidget(self.txt_desc)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'resources', 'icons')

        btn_cancel = QPushButton(" Cancelar")
        btn_cancel.setIcon(get_themed_svg_icon(os.path.join(icons_dir, 'close.svg'), '#CDD6F4', 14))
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)

        btn_create = QPushButton(" Crear Documento")
        btn_create.setIcon(get_themed_svg_icon(os.path.join(icons_dir, 'new_file.svg'), '#FFFFFF', 14))
        btn_create.setObjectName("btnCreate")
        btn_create.clicked.connect(self._validate_and_accept)
        btn_layout.addWidget(btn_create)
        layout.addLayout(btn_layout)

    def _validate_and_accept(self):
        title = self.txt_title.text().strip()
        if not title:
            QMessageBox.warning(self, "Título Requerido", "Por favor ingresa un título para el documento.")
            return
        self.accept()

    def get_data(self) -> dict:
        clean_fmt = "Carta" if "Carta" in self.cb_page_format.currentText() else self.cb_page_format.currentText()
        clean_orient = "portrait" if "Vertical" in self.cb_orientation.currentText() else "landscape"
        return {
            'title': self.txt_title.text().strip(),
            'author': self.txt_author.text().strip() or "Usuario",
            'page_format': clean_fmt,
            'orientation': clean_orient,
            'description': self.txt_desc.toPlainText().strip()
        }


# =============================================================================
# DIÁLOGOS AVANZADOS: FRAGMENTOS DE CÓDIGO Y PROPIEDADES DE IMAGEN
# =============================================================================

class CodeSnippetDialog(QDialog):
    """Diálogo interactivo para insertar fragmentos de código con estilo syntax box."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Insertar Fragmento de Código")
        self.setMinimumWidth(550)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel { color: #CDD6F4; font-weight: bold; font-size: 12px; }
            QLineEdit, QComboBox { background-color: #181825; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 4px 8px; font-size: 11px; }
            QTextEdit { background-color: #181825; color: #A6E3A1; font-family: 'Consolas', 'Fira Code', 'Monaco', monospace; font-size: 12px; border: 1px solid #45475A; border-radius: 4px; padding: 8px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 6px 14px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; color: #FFFFFF; }
            QPushButton#btnInsert { background-color: #2E7D32; color: #FFFFFF; border: none; }
            QPushButton#btnInsert:hover { background-color: #1B5E20; }
        """)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        top_row = QHBoxLayout()
        top_row.addWidget(QLabel("Lenguaje:"))
        self.cb_lang = QComboBox()
        self.cb_lang.setEditable(True)
        self.cb_lang.addItems(["Python", "C / C++", "JavaScript", "HTML / CSS", "Bash / Shell", "SQL", "JSON", "Rust", "Java", "Texto Plano"])
        self.cb_lang.setMinimumWidth(160)
        top_row.addWidget(self.cb_lang)
        top_row.addStretch()
        layout.addLayout(top_row)

        layout.addWidget(QLabel("Código:"))
        self.txt_code = QTextEdit()
        self.txt_code.setPlaceholderText("// Pega o escribe aquí el código...")
        self.txt_code.setMinimumHeight(220)
        layout.addWidget(self.txt_code)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_insert = QPushButton("Insertar Código")
        btn_insert.setObjectName("btnInsert")
        btn_insert.clicked.connect(self._validate_and_accept)
        btn_row.addWidget(btn_insert)
        layout.addLayout(btn_row)

    def _validate_and_accept(self):
        if not self.txt_code.toPlainText().strip():
            QMessageBox.warning(self, "Código Vacío", "Por favor ingresa o pega el código a insertar.")
            return
        self.accept()

    def get_html(self) -> str:
        lang = self.cb_lang.currentText().strip()
        code_text = self.txt_code.toPlainText()
        import html
        escaped_code = html.escape(code_text)

        header_html = ""
        if lang and lang != "Texto Plano":
            header_html = (
                f'<div style="background-color: #21222C; color: #BD93F9; font-family: sans-serif; '
                f'font-size: 11px; font-weight: bold; padding: 4px 12px; border-top-left-radius: 6px; '
                f'border-top-right-radius: 6px; border-bottom: 1px solid #44475A; display: inline-block;">'
                f'📦 {html.escape(lang)}</div>'
            )

        block_html = (
            f'{header_html}'
            f'<pre style="background-color: #282A36; color: #F8F8F2; font-family: \'Consolas\', \'Courier New\', monospace; '
            f'font-size: 12px; line-height: 1.45; padding: 12px 16px; margin: 0 0 12px 0; border-radius: 6px; '
            f'border-left: 4px solid #BD93F9; white-space: pre-wrap; word-break: break-word;">'
            f'<code>{escaped_code}</code></pre><p><br></p>'
        )
        return block_html


class ImagePropertiesDialog(QDialog):
    """Diálogo para configurar tamaño, alineación y aspecto de una imagen en el documento."""
    def __init__(self, current_width=450, current_align="center", max_allowed_width=800, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Propiedades de Imagen")
        self.setMinimumWidth(400)
        self.max_allowed_width = max_allowed_width
        self.selected_width = int(current_width) if current_width and current_width > 0 else 450
        self.selected_align = current_align or "center"

        self.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #CDD6F4; }
            QLabel { color: #CDD6F4; font-size: 12px; }
            QSpinBox, QComboBox { background-color: #181825; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 4px 8px; font-size: 11px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 5px 12px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; color: #FFFFFF; }
            QPushButton#btnApply { background-color: #1565C0; color: #FFFFFF; border: none; }
            QPushButton#btnApply:hover { background-color: #0D47A1; }
        """)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # 1. Alineación (Izquierda, Centro, Derecha)
        align_layout = QHBoxLayout()
        align_layout.addWidget(QLabel("<b>Alineación en la página:</b>"))
        self.cb_align = QComboBox()
        self.cb_align.addItem("Izquierda", "left")
        self.cb_align.addItem("Centro", "center")
        self.cb_align.addItem("Derecha", "right")

        idx = self.cb_align.findData(self.selected_align)
        if idx >= 0:
            self.cb_align.setCurrentIndex(idx)
        align_layout.addWidget(self.cb_align)
        layout.addLayout(align_layout)

        # 2. Tamaño de Imagen
        size_box = QFrame()
        size_box.setStyleSheet("QFrame { background-color: #181825; border: 1px solid #313244; border-radius: 6px; padding: 10px; }")
        sb_layout = QVBoxLayout(size_box)
        sb_layout.setSpacing(8)
        sb_layout.addWidget(QLabel("<b>Tamaño / Ancho de Imagen:</b>"))

        # Botones rápidos de tamaño predeterminado
        btn_preset_row = QHBoxLayout()
        btn_preset_row.setSpacing(6)
        presets = [("25%", int(self.max_allowed_width * 0.25)),
                   ("50%", int(self.max_allowed_width * 0.50)),
                   ("75%", int(self.max_allowed_width * 0.75)),
                   ("100%", int(self.max_allowed_width))]
        for label, px in presets:
            btn = QPushButton(label)
            btn.clicked.connect(lambda _, p=px: self.spn_width.setValue(p))
            btn_preset_row.addWidget(btn)
        sb_layout.addLayout(btn_preset_row)

        manual_row = QHBoxLayout()
        manual_row.addWidget(QLabel("Ancho exacto (px):"))
        self.spn_width = QSpinBox()
        self.spn_width.setRange(50, 1500)
        self.spn_width.setSingleStep(25)
        self.spn_width.setValue(min(self.selected_width, self.max_allowed_width))
        manual_row.addWidget(self.spn_width)
        manual_row.addStretch()
        sb_layout.addLayout(manual_row)

        layout.addWidget(size_box)

        # Botones Aceptar / Cancelar
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_apply = QPushButton("Aplicar")
        btn_apply.setObjectName("btnApply")
        btn_apply.clicked.connect(self.accept)
        btn_row.addWidget(btn_apply)
        layout.addLayout(btn_row)

    def get_settings(self) -> tuple:
        width = self.spn_width.value()
        alignment = self.cb_align.currentData()
        return width, alignment


class DokiPaperTextEdit(QTextEdit):
    """
    QTextEdit personalizado que simula hojas de papel físicas con división visual
    de páginas (líneas y numeración) y sin barras de desplazamiento internas.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.page_height = 960

    def wheelEvent(self, event):
        """Ignora los eventos de rueda del ratón para evitar el scroll interno.
        Esto permite que el QScrollArea padre maneje el scroll suavemente."""
        event.ignore()

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.page_height <= 0:
            return
        total_pages = max(1, math.ceil(self.height() / self.page_height))
        if total_pages <= 1:
            return

        # Continuous "Web Layout" view, but with clear page markers
        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        vp_width = self.viewport().width()
        
        for page_idx in range(1, total_pages):
            y = page_idx * self.page_height
            
            # Línea de separación más visible
            painter.setPen(QPen(QColor("#90A4AE"), 2, Qt.PenStyle.DashLine))
            painter.drawLine(20, y, vp_width - 20, y)
            
            # Texto claro y visible
            font = QFont("sans-serif", 9, QFont.Weight.Bold)
            painter.setFont(font)
            painter.setPen(QColor("#546E7A"))
            text = f"Pág. {page_idx + 1}"
            painter.drawText(30, y + 16, text)

        painter.end()


# =============================================================================
# 3. EDITOR DE DOCUMENTOS DOKI (DokiDocumentEditorWidget)
# =============================================================================

class DokiDocumentEditorWidget(QWidget):
    """Editor completo de documentos Doki con paginación visual tipo MS Word / LibreOffice Writer, suite de texto enriquecido y exportaciones."""

    back_requested = pyqtSignal()
    document_saved = pyqtSignal(dict)

    def __init__(self, doki_item: dict, agenda_path: str, parent=None):
        super().__init__(parent)
        self.doki_item = doki_item
        self.agenda_path = agenda_path
        self.doki_data = {}
        self.images_cache = {}
        self.icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'resources', 'icons')

        self._setup_ui()
        self._load_document_data()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Barra Superior de Metadatos y Acciones Globales de Documento Doki
        self.toolbar_frame = QFrame()
        self.toolbar_frame.setObjectName("toolbarFrame")
        self.toolbar_frame.setStyleSheet("""
            QFrame#toolbarFrame { background-color: #181825; border-bottom: 1px solid #313244; }
            QLabel { color: #CDD6F4; font-size: 11px; }
            QLineEdit { background-color: #1E1E2E; color: #CDD6F4; border: 1px solid #313244; border-radius: 4px; padding: 3px 8px; font-size: 11px; }
            QPushButton { background-color: #313244; color: #CDD6F4; border: 1px solid #45475A; border-radius: 4px; padding: 5px 10px; font-size: 11px; font-weight: bold; }
            QPushButton:hover { background-color: #45475A; color: #FFFFFF; }
            QPushButton#btnSave { background-color: #2E7D32; color: #FFFFFF; border: none; }
            QPushButton#btnSave:hover { background-color: #1B5E20; }
            QPushButton#btnExport { background-color: #D84315; color: #FFFFFF; border: none; }
            QPushButton#btnExport:hover { background-color: #BF360C; }
        """)
        tb_layout = QVBoxLayout(self.toolbar_frame)
        tb_layout.setContentsMargins(10, 6, 10, 6)
        tb_layout.setSpacing(4)

        # Fila Superior: Volver, Título, Autor, Contador de Página, Guardar y Exportar
        row1 = QHBoxLayout()
        row1.setSpacing(8)

        self.btn_back = QPushButton(" Volver a Biblioteca")
        self.btn_back.setIcon(get_themed_svg_icon(os.path.join(self.icons_dir, 'left.svg'), '#FFFFFF', 16))
        self.btn_back.setStyleSheet("QPushButton { background-color: #45475A; color: #FFFFFF; font-weight: bold; border-radius: 4px; padding: 5px 10px; } QPushButton:hover { background-color: #585B70; }")
        self.btn_back.clicked.connect(self._on_back_clicked)
        row1.addWidget(self.btn_back)

        row1.addWidget(QLabel("<b>Título:</b>"))
        self.txt_title = QLineEdit(self.doki_item.get('name', 'Documento Doki'))
        self.txt_title.setMinimumWidth(240)
        row1.addWidget(self.txt_title)

        row1.addWidget(QLabel("<b>Autor:</b>"))
        self.txt_author = QLineEdit(self.doki_item.get('author', 'Usuario'))
        self.txt_author.setFixedWidth(140)
        row1.addWidget(self.txt_author)

        row1.addStretch()

        # Contador dinámico de páginas en barra superior
        self.lbl_page_counter = QLabel("Pág. 1 de 1")
        self.lbl_page_counter.setObjectName("lblPageCounter")
        self.lbl_page_counter.setStyleSheet("""
            QLabel#lblPageCounter {
                background-color: #313244;
                color: #89DCEB;
                font-weight: bold;
                padding: 4px 12px;
                border-radius: 4px;
                border: 1px solid #45475A;
                font-size: 11px;
            }
        """)
        self.lbl_page_counter.setToolTip("Número de página actual y total de páginas del documento")
        row1.addWidget(self.lbl_page_counter)

        # Botón Guardar (.doki)
        self.btn_save = QPushButton(" Guardar (.doki)")
        self.btn_save.setIcon(get_themed_svg_icon(os.path.join(self.icons_dir, 'save.svg'), '#FFFFFF', 14))
        self.btn_save.setObjectName("btnSave")
        self.btn_save.clicked.connect(self._save_document)
        row1.addWidget(self.btn_save)

        # Botón Directo PDF
        self.btn_direct_export_pdf = QPushButton(" Exportar PDF")
        self.btn_direct_export_pdf.setIcon(get_themed_svg_icon(os.path.join(self.icons_dir, 'document.svg'), '#FFFFFF', 14))
        self.btn_direct_export_pdf.setObjectName("btnDirectPDF")
        self.btn_direct_export_pdf.clicked.connect(self._export_pdf)
        self.btn_direct_export_pdf.setStyleSheet("""
            QPushButton#btnDirectPDF { background-color: #D32F2F; color: white; font-weight: bold; border-radius: 4px; padding: 5px 10px; border: none; }
            QPushButton#btnDirectPDF:hover { background-color: #B71C1C; }
        """)
        row1.addWidget(self.btn_direct_export_pdf)

        # Menú Exportar (Otros formatos: PDF, EPUB, ODT, XML)
        self.btn_export = QPushButton(" Exportar ▼")
        self.btn_export.setIcon(get_themed_svg_icon(os.path.join(self.icons_dir, 'new_file.svg'), '#FFFFFF', 14))
        self.btn_export.setObjectName("btnExport")
        export_menu = QMenu(self)
        export_menu.addAction(get_themed_svg_icon(os.path.join(self.icons_dir, 'document.svg'), '#D32F2F', 16), "Exportar a PDF", self._export_pdf)
        export_menu.addAction(get_themed_svg_icon(os.path.join(self.icons_dir, 'manual.svg'), '#1565C0', 16), "Exportar a EPUB", self._export_epub)
        export_menu.addAction(get_themed_svg_icon(os.path.join(self.icons_dir, 'notes.svg'), '#2E7D32', 16), "Exportar a OpenDocument (.odt)", self._export_odt)
        export_menu.addAction(get_themed_svg_icon(os.path.join(self.icons_dir, 'software.svg'), '#E65100', 16), "Exportar a XML", self._export_xml)
        self.btn_export.setMenu(export_menu)
        row1.addWidget(self.btn_export)

        tb_layout.addLayout(row1)
        main_layout.addWidget(self.toolbar_frame)

        # 2. Procesador de Textos Profesional tipo MS Word / LibreOffice Writer
        self.word_processor = WordDocumentProcessorWidget(self)
        self.word_processor.save_requested.connect(self._save_document)
        self.word_processor.content_changed.connect(self._sync_header_page_counter)
        self.word_processor.editor.cursorPositionChanged.connect(self._sync_header_page_counter)
        self.word_processor.scroll_area.verticalScrollBar().valueChanged.connect(lambda _: self._sync_header_page_counter())

        # Referencias directas para total retrocompatibilidad con otros módulos
        self.editor = self.word_processor.editor
        self.scroll_area = self.word_processor.scroll_area
        self.cb_page_format = self.word_processor.cb_page_format
        self.cb_orientation = self.word_processor.cb_orientation
        self.cb_margins = self.word_processor.cb_margins
        self.cb_line_spacing = self.word_processor.cb_line_spacing
        self.cb_font_size = self.word_processor.cb_font_size

        main_layout.addWidget(self.word_processor, 1)

    def _sync_header_page_counter(self):
        if hasattr(self, 'word_processor') and hasattr(self, 'lbl_page_counter'):
            curr = getattr(self.word_processor, '_current_page', 1)
            total = getattr(self.word_processor, '_total_pages', 1)
            self.lbl_page_counter.setText(f"Pág. {curr} de {total}")

    def _load_document_data(self):
        rel_path = self.doki_item.get('relative_path', '')
        full_path = os.path.join(self.agenda_path, rel_path) if self.agenda_path and rel_path else ""

        if os.path.exists(full_path):
            try:
                self.doki_data = DokiManager.load_doki(full_path)
                meta = self.doki_data.get('metadata', {})
                self.txt_title.setText(meta.get('title', self.doki_item.get('name', '')))
                self.txt_author.setText(meta.get('author', 'Usuario'))

                pf = meta.get('page_format', 'Carta')
                ori = meta.get('orientation', 'portrait')
                marg = meta.get('margin', 'normal')
                self.word_processor.set_page_settings(page_format=pf, orientation=ori, margin=marg)

                self.images_cache = self.doki_data.get('images', {}) or {}
                self.word_processor.images_cache = self.images_cache
                self.word_processor.setHtml(self.doki_data.get('html', ''))
                self._sync_header_page_counter()
            except Exception as e:
                QMessageBox.critical(self, "Error al cargar .doki", f"No se pudo leer el archivo doki:\n{e}")
        else:
            # Documento nuevo
            self.word_processor.setHtml(f"<h1>{self.txt_title.text()}</h1><p>Comienza a escribir tu documento técnico aquí...</p>")
            self._sync_header_page_counter()

    def _insert_page_break(self):
        """Inserta un salto de página formal en el documento."""
        self.word_processor._insert_page_break()

    def append_text_or_translation(self, text: str, heading: str = ""):
        """Permite insertar texto o traducciones directamente desde otros módulos."""
        cursor = self.editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if heading:
            cursor.insertHtml(f"<h3>{heading}</h3>")
        cursor.insertHtml(f"<p>{text.replace(chr(10), '<br>')}</p><br>")
        self.editor.setTextCursor(cursor)
        self.word_processor._recalculate_pages_and_status()
        self._sync_header_page_counter()

    # =========================================================================
    # GUARDADO Y EXPORTACIONES
    # =========================================================================

    def _save_document(self) -> bool:
        if not self.agenda_path: return False
        try:
            doki_dir = DokiManager.get_doki_dir(self.agenda_path)
            rel_path = self.doki_item.get('relative_path', '')
            full_path = os.path.join(self.agenda_path, rel_path) if rel_path else ""

            if not full_path or not os.path.exists(os.path.dirname(full_path)):
                clean_title = re.sub(r'[^a-zA-Z0-9_-]', '_', self.txt_title.text().strip()).lower()
                doc_id = self.doki_item.get('id', f"doki_{QDate.currentDate().toString('yyyyMMdd')}_{QTime.currentTime().toString('hhmmsszzz')}")
                filename = f"{doc_id}_{clean_title}.doki"
                full_path = os.path.join(doki_dir, filename)
                self.doki_item['filename'] = filename
                self.doki_item['relative_path'] = f"biblioteca/doki/{filename}"

            meta = self.doki_data.get('metadata', {})
            meta['title'] = self.txt_title.text().strip()
            meta['author'] = self.txt_author.text().strip()
            meta['description'] = self.doki_item.get('description', '')

            # Guardar configuración de hoja desde el procesador Word
            ps = self.word_processor.get_page_settings()
            meta['page_format'] = ps.get('page_format', 'Carta')
            meta['orientation'] = ps.get('orientation', 'portrait')
            meta['margin'] = ps.get('margin', 'normal')

            self.doki_item['name'] = meta['title']
            self.doki_item['author'] = meta['author']

            # Sincronizar caché de imágenes con las insertadas en WordDocumentProcessorWidget
            self.images_cache.update(self.word_processor.images_cache)
            html_content = self.word_processor.toHtml()
            DokiManager.save_doki(full_path, meta, html_content, self.images_cache)

            self.doki_data['metadata'] = meta
            self.doki_data['html'] = html_content
            self.document_saved.emit(self.doki_item)

            QMessageBox.information(self, "Guardado", f"Documento Doki guardado exitosamente en:\n{full_path}")
            return True
        except Exception as e:
            QMessageBox.critical(self, "Error al Guardar", f"No se pudo guardar el archivo .doki:\n{e}")
            return False

    def _export_pdf(self):
        if not self._save_document(): return
        exp_dir = os.path.join(self.agenda_path, 'biblioteca', 'doki', 'exports')
        os.makedirs(exp_dir, exist_ok=True)
        clean_title = re.sub(r'[^a-zA-Z0-9_-]', '_', self.txt_title.text().strip()).lower()
        default_fn = f"{clean_title}.pdf"
        filepath, _ = QFileDialog.getSaveFileName(self, "Exportar a PDF", os.path.join(exp_dir, default_fn), "Archivos PDF (*.pdf)")
        if filepath:
            try:
                DokiManager.export_to_pdf(self.doki_data, filepath)
                QMessageBox.information(self, "PDF Exportado", f"Documento exportado exitosamente como PDF:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar PDF", str(e))

    def _export_epub(self):
        if not self._save_document(): return
        exp_dir = os.path.join(self.agenda_path, 'biblioteca', 'doki', 'exports')
        os.makedirs(exp_dir, exist_ok=True)
        clean_title = re.sub(r'[^a-zA-Z0-9_-]', '_', self.txt_title.text().strip()).lower()
        default_fn = f"{clean_title}.epub"
        filepath, _ = QFileDialog.getSaveFileName(self, "Exportar a EPUB", os.path.join(exp_dir, default_fn), "Libros Digitales EPUB (*.epub)")
        if filepath:
            try:
                DokiManager.export_to_epub(self.doki_data, filepath)
                QMessageBox.information(self, "EPUB Exportado", f"Documento exportado exitosamente como EPUB:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar EPUB", str(e))

    def _export_odt(self):
        if not self._save_document(): return
        exp_dir = os.path.join(self.agenda_path, 'biblioteca', 'doki', 'exports')
        os.makedirs(exp_dir, exist_ok=True)
        clean_title = re.sub(r'[^a-zA-Z0-9_-]', '_', self.txt_title.text().strip()).lower()
        default_fn = f"{clean_title}.odt"
        filepath, _ = QFileDialog.getSaveFileName(self, "Exportar a OpenDocument Text (.odt)", os.path.join(exp_dir, default_fn), "OpenDocument Text (*.odt)")
        if filepath:
            try:
                DokiManager.export_to_odt(self.doki_data, filepath)
                QMessageBox.information(self, "OpenDocument Exportado", f"Documento exportado exitosamente como OpenDocument (.odt):\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar ODT", str(e))

    def _export_xml(self):
        if not self._save_document(): return
        exp_dir = os.path.join(self.agenda_path, 'biblioteca', 'doki', 'exports')
        os.makedirs(exp_dir, exist_ok=True)
        clean_title = re.sub(r'[^a-zA-Z0-9_-]', '_', self.txt_title.text().strip()).lower()
        default_fn = f"{clean_title}.xml"
        filepath, _ = QFileDialog.getSaveFileName(self, "Exportar a XML", os.path.join(exp_dir, default_fn), "Archivos XML (*.xml)")
        if filepath:
            try:
                DokiManager.export_to_xml(self.doki_data, filepath)
                QMessageBox.information(self, "XML Exportado", f"Documento exportado exitosamente como XML:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar XML", str(e))

    def _on_back_clicked(self):
        self.back_requested.emit()
