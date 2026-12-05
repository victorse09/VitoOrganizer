import os
import json
import shutil
from PyQt6.QtCore import Qt, pyqtSignal, QUrl, QSize
from PyQt6.QtGui import QIcon, QPixmap, QDesktopServices, QTextCursor, QTextCharFormat, QFont, QTextListFormat, QColor
from plugins.plugin_base import open_local_file, load_image_pixmap, IMAGE_EXTENSIONS, IMAGE_FILE_FILTER
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
    QTextEdit, QFileDialog, QMessageBox, QFrame, QToolBar, QColorDialog, QDialog
)
from tools.math_renderer import MathRichTextEdit, FormulaDialog
from tools.word_editor import WordDocumentProcessorWidget
from tools.plain_text_editor import PlainTextProcessorWidget

class CalculationEditorWidget(QWidget):
    """
    Widget de pantalla completa (single_page) para editar un Cálculo de Análisis.
    Soporta: Texto plano, Imagen, Markdown (Texto Enriquecido).
    """
    
    close_requested = pyqtSignal() # Emitido cuando el usuario presiona "Volver"
    saved = pyqtSignal() # Emitido al guardar

    def __init__(self, calculation: dict, analysis_item: dict, agenda_path: str, sub_folder: str = 'analisis', parent=None):
        super().__init__(parent)
        self.calculation = calculation
        self.analysis_item = analysis_item
        self.agenda_path = agenda_path
        self.sub_folder = sub_folder
        
        self.calc_type = calculation.get('type', 'Texto')
        self.calc_id = calculation.get('id', 'unknown')
        
        item_name = analysis_item.get('name', 'Sin_Nombre').strip()
        safe_name = "".join([c for c in item_name if c.isalnum() or c in (' ', '_', '-', '.')]).strip() or 'Sin_Nombre'
        
        # Ruta de almacenamiento de assets según el módulo (analisis o desarrollo)
        self.storage_dir = os.path.join(self.agenda_path, 'laboratorio', self.sub_folder, safe_name, self.calc_id)
        
        # Migración de archivos de proyecto que fueron guardados por error en laboratorio/analisis/
        if self.sub_folder == 'desarrollo':
            misplaced_dir = os.path.join(self.agenda_path, 'laboratorio', 'analisis', safe_name, self.calc_id)
            if os.path.exists(misplaced_dir) and not os.path.exists(self.storage_dir):
                os.makedirs(os.path.dirname(self.storage_dir), exist_ok=True)
                try: shutil.move(misplaced_dir, self.storage_dir)
                except Exception as e: print(f"Error moving misplaced project dir: {e}")

        # Migración de rutas antiguas (si existían carpetas con id o data/)
        old_id_dir = os.path.join(self.agenda_path, 'laboratorio', self.sub_folder, analysis_item.get('id', ''), self.calc_id)
        old_data_dir = os.path.join(self.agenda_path, 'data', 'laboratorio', self.sub_folder, analysis_item.get('id', ''), self.calc_id)
        
        if not os.path.exists(self.storage_dir):
            if os.path.exists(old_id_dir):
                os.makedirs(os.path.dirname(self.storage_dir), exist_ok=True)
                try: shutil.move(old_id_dir, self.storage_dir)
                except Exception: pass
            elif os.path.exists(old_data_dir):
                os.makedirs(os.path.dirname(self.storage_dir), exist_ok=True)
                try: shutil.move(old_data_dir, self.storage_dir)
                except Exception: pass

        self._setup_ui()
        self._load_content()

    def _setup_ui(self):
        is_rich_doc = self.calc_type in ('Markdown (MD)', 'Texto Enriquecido', 'Texto Enriquecido (RTF)', 'Documento')
        is_plain_doc = (self.calc_type == 'Texto')
        is_full_doc = is_rich_doc or is_plain_doc
        layout = QVBoxLayout(self)
        if is_full_doc:
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(0)
        else:
            layout.setContentsMargins(24, 18, 24, 18)
            layout.setSpacing(12)

        icons_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'resources', 'icons')

        # Barra superior con título y botones
        header_frame = QFrame()
        if is_full_doc:
            header_frame.setStyleSheet("QFrame { background-color: #181825; border-bottom: 1px solid #313244; }")
        else:
            header_frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        top_bar = QHBoxLayout(header_frame)
        if is_full_doc:
            top_bar.setContentsMargins(12, 6, 12, 6)
        else:
            top_bar.setContentsMargins(0, 0, 0, 0)
        top_bar.setSpacing(10)

        self.btn_back = QPushButton(" Volver")
        icon_back = os.path.join(icons_dir, 'left.svg')
        if os.path.exists(icon_back):
            self.btn_back.setIcon(QIcon(icon_back))
            self.btn_back.setIconSize(QSize(14, 14))
        self.btn_back.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #45475A; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #585B70; }")
        self.btn_back.clicked.connect(self.close_requested.emit)
        top_bar.addWidget(self.btn_back)

        section_title = "Desarrollo y Proyectos" if self.sub_folder == 'desarrollo' else "Análisis y Pruebas"
        title_lbl = QLabel(f"{section_title}: <b>{self.calculation.get('name', 'Sin nombre')}</b> <span style='font-size:12px; color:#94A3B8;'>({self.calc_type})</span>")
        if is_full_doc:
            title_lbl.setStyleSheet("font-size: 14px; color: #CDD6F4; background: transparent;")
        else:
            title_lbl.setStyleSheet("font-size: 15px; color: #222; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(title_lbl, 1)

        if is_rich_doc:
            self.btn_export_pdf = QPushButton(" Exportar PDF")
            icon_pdf = os.path.join(icons_dir, 'document.svg')
            if os.path.exists(icon_pdf):
                self.btn_export_pdf.setIcon(QIcon(icon_pdf))
                self.btn_export_pdf.setIconSize(QSize(14, 14))
            self.btn_export_pdf.setToolTip("Exportar documento actual directamente a archivo PDF con formato de hoja")
            self.btn_export_pdf.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #D32F2F; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #B71C1C; }")
            self.btn_export_pdf.clicked.connect(self._export_rich_doc_pdf)
            top_bar.addWidget(self.btn_export_pdf)
        elif is_plain_doc:
            self.btn_export_txt = QPushButton(" Exportar TXT")
            icon_txt = os.path.join(icons_dir, 'document.svg')
            if os.path.exists(icon_txt):
                self.btn_export_txt.setIcon(QIcon(icon_txt))
                self.btn_export_txt.setIconSize(QSize(14, 14))
            self.btn_export_txt.setToolTip("Exportar texto plano actual a archivo .txt")
            self.btn_export_txt.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #2563EB; color: #FFFFFF; border: none; } QPushButton:hover { background-color: #1D4ED8; }")
            self.btn_export_txt.clicked.connect(lambda: self.plain_processor._export_txt_file())
            top_bar.addWidget(self.btn_export_txt)

        self.btn_save = QPushButton(" Guardar")
        self.btn_save.setIcon(QIcon(os.path.join(icons_dir, 'save.svg')))
        self.btn_save.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 14px; border-radius: 4px; background-color: #2E7D32; color: #fff; border: none; } QPushButton:hover { background-color: #1B5E20; }")
        self.btn_save.clicked.connect(self._save_content)
        top_bar.addWidget(self.btn_save)

        layout.addWidget(header_frame)

        if is_rich_doc:
            # Procesador de textos profesional tipo MS Word / LibreOffice Writer
            self.word_processor = WordDocumentProcessorWidget(self)
            self.word_processor.set_storage_dir(self.storage_dir)
            self.word_processor.save_requested.connect(self._save_content)
            # Mantener referencia a rich_editor para compatibilidad total con cualquier código externo
            self.rich_editor = self.word_processor.editor
            layout.addWidget(self.word_processor, 1)
            return

        if is_plain_doc:
            # Editor de texto plano con estética coherente del procesador de documentos
            self.plain_processor = PlainTextProcessorWidget(self)
            self.plain_processor.save_requested.connect(self._save_content)
            self.text_editor = self.plain_processor.editor
            layout.addWidget(self.plain_processor, 1)
            return

        # Contenedor principal de edición para Imagen
        self.editor_container = QFrame()
        self.editor_container.setStyleSheet("QFrame { background-color: rgba(255, 255, 255, 0.85); border: 1px solid #CCC; border-radius: 8px; }")
        editor_layout = QVBoxLayout(self.editor_container)
        editor_layout.setContentsMargins(20, 20, 20, 20)
        editor_layout.setSpacing(10)

        if self.calc_type == 'Imagen':
            img_layout = QVBoxLayout()
            self.img_preview = QLabel("No hay imagen cargada")
            self.img_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.img_preview.setStyleSheet("QLabel { background-color: #EEE; border: 1px dashed #AAA; border-radius: 4px; color: #777; }")
            self.img_preview.setMinimumHeight(300)
            img_layout.addWidget(self.img_preview, 1)
            
            btn_upload = QPushButton(" Cargar / Cambiar Imagen")
            icon_upload = os.path.join(icons_dir, 'image_file.svg')
            if os.path.exists(icon_upload):
                btn_upload.setIcon(QIcon(icon_upload))
                btn_upload.setIconSize(QSize(16, 16))
            btn_upload.setStyleSheet("QPushButton { font-weight: bold; padding: 6px 12px; border-radius: 4px; background-color: #1976D2; color: white; }")
            btn_upload.clicked.connect(self._upload_image)
            img_layout.addWidget(btn_upload, alignment=Qt.AlignmentFlag.AlignCenter)
            
            editor_layout.addLayout(img_layout)
            self.current_image_path = None

        layout.addWidget(self.editor_container, 1)

    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir, exist_ok=True)

    def _load_content(self):
        is_rich_doc = self.calc_type in ('Markdown (MD)', 'Texto Enriquecido', 'Texto Enriquecido (RTF)', 'Documento')
        if not os.path.exists(self.storage_dir):
            if is_rich_doc and hasattr(self, 'word_processor'):
                doc_title = self.calculation.get('name', 'Documento de Laboratorio')
                self.word_processor.setHtml(f"<h1>{doc_title}</h1><p>Comienza a redactar tu informe o cálculo técnico aquí...</p>")
            return
            
        if self.calc_type == 'Texto':
            file_path = os.path.join(self.storage_dir, 'content.txt')
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        self.text_editor.setPlainText(f.read())
                except Exception as e:
                    print(f"Error loading text: {e}")
                    
        elif self.calc_type == 'Imagen':
            # Find first image
            for f in os.listdir(self.storage_dir):
                if f.lower().endswith(IMAGE_EXTENSIONS):
                    self.current_image_path = os.path.join(self.storage_dir, f)
                    self._update_image_preview()
                    break
                    
        elif is_rich_doc:
            file_html = os.path.join(self.storage_dir, 'content.html')
            file_xml = os.path.join(self.storage_dir, 'content.xml')
            file_md = os.path.join(self.storage_dir, 'content.md')
            file_settings = os.path.join(self.storage_dir, 'page_settings.json')

            if os.path.exists(file_settings):
                try:
                    with open(file_settings, 'r', encoding='utf-8') as sf:
                        ps = json.load(sf)
                        self.word_processor.set_page_settings(
                            page_format=ps.get('page_format', 'Carta'),
                            orientation=ps.get('orientation', 'portrait'),
                            margin=ps.get('margin', 'normal')
                        )
                except Exception as e:
                    print(f"Error loading page_settings: {e}")

            if os.path.exists(file_html):
                try:
                    with open(file_html, 'r', encoding='utf-8') as f:
                        self.word_processor.setHtml(f.read())
                except Exception as e:
                    print(f"Error loading html: {e}")
            elif os.path.exists(file_xml):
                try:
                    with open(file_xml, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if '<document>' in content:
                            content = content.split('<document>', 1)[1].rsplit('</document>', 1)[0]
                        self.word_processor.setHtml(content)
                except Exception as e:
                    print(f"Error loading xml: {e}")
            elif os.path.exists(file_md):
                try:
                    with open(file_md, 'r', encoding='utf-8') as f:
                        self.word_processor.setMarkdown(f.read())
                except Exception as e:
                    print(f"Error loading md: {e}")
            else:
                doc_title = self.calculation.get('name', 'Documento de Laboratorio')
                self.word_processor.setHtml(f"<h1>{doc_title}</h1><p>Comienza a redactar tu informe o cálculo técnico aquí...</p>")

    def _save_content(self):
        self._ensure_storage_dir()
        
        try:
            if self.calc_type == 'Texto':
                file_path = os.path.join(self.storage_dir, 'content.txt')
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.text_editor.toPlainText())
                    
            elif self.calc_type == 'Imagen':
                # Already saved when uploaded
                pass
                
            elif self.calc_type in ('Markdown (MD)', 'Texto Enriquecido', 'Texto Enriquecido (RTF)', 'Documento'):
                file_html = os.path.join(self.storage_dir, 'content.html')
                file_xml = os.path.join(self.storage_dir, 'content.xml')
                file_md = os.path.join(self.storage_dir, 'content.md')
                file_settings = os.path.join(self.storage_dir, 'page_settings.json')
                
                html_data = self.word_processor.toHtml()
                
                # 1. Guardar archivo HTML primario para fidelidad 100% de procesador de texto (colores, fuentes, tablas, imágenes, bloques)
                with open(file_html, 'w', encoding='utf-8') as f:
                    f.write(html_data)
                    
                # 2. Guardar archivo XML para compatibilidad
                with open(file_xml, 'w', encoding='utf-8') as f:
                    f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<document>\n{html_data}\n</document>')
                    
                # 3. Guardar copia Markdown .md
                try:
                    with open(file_md, 'w', encoding='utf-8') as f:
                        f.write(self.word_processor.toMarkdown())
                except Exception:
                    pass

                # 4. Guardar configuración de página (Formato, Orientación, Márgenes)
                try:
                    with open(file_settings, 'w', encoding='utf-8') as sf:
                        json.dump(self.word_processor.get_page_settings(), sf, ensure_ascii=False, indent=2)
                except Exception:
                    pass
                    
            QMessageBox.information(self, "Éxito", "Cálculo guardado correctamente.")
            self.saved.emit()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el contenido:\n{str(e)}")

    def _export_rich_doc_pdf(self):
        if not hasattr(self, 'word_processor'):
            return
        self._ensure_storage_dir()
        safe_doc = "".join([c for c in self.calculation.get('name', 'documento') if c.isalnum() or c in (' ', '_', '-')]).strip().replace(' ', '_') or 'documento'
        default_pdf = os.path.join(self.storage_dir, f"{safe_doc}.pdf")
        filepath, _ = QFileDialog.getSaveFileName(self, "Exportar Documento a PDF", default_pdf, "Archivos PDF (*.pdf)")
        if filepath:
            try:
                self.word_processor.export_direct_pdf(filepath)
                QMessageBox.information(self, "PDF Exportado", f"Documento exportado exitosamente como PDF:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error al Exportar PDF", f"No se pudo exportar a PDF:\n{e}")

    def _upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Seleccionar Imagen", "", IMAGE_FILE_FILTER)
        if file_path:
            self._ensure_storage_dir()
            filename = os.path.basename(file_path)
            dest_path = os.path.join(self.storage_dir, filename)
            
            try:
                # Remove old images if any
                for f in os.listdir(self.storage_dir):
                    if f.lower().endswith(IMAGE_EXTENSIONS):
                        os.remove(os.path.join(self.storage_dir, f))
                
                shutil.copy2(file_path, dest_path)
                self.current_image_path = dest_path
                self._update_image_preview()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al copiar la imagen:\n{str(e)}")

    def _update_image_preview(self):
        if self.current_image_path and os.path.exists(self.current_image_path):
            pixmap = load_image_pixmap(self.current_image_path)
            # Scale to fit label roughly
            scaled_pixmap = pixmap.scaled(self.img_preview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.img_preview.setPixmap(scaled_pixmap)
            self.img_preview.setText("")
            
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.calc_type == 'Imagen' and hasattr(self, 'current_image_path'):
            self._update_image_preview()

    # Formatos de Texto Enriquecido
    def _set_format(self, fmt):
        if not hasattr(self, 'rich_editor'): return
        cursor = self.rich_editor.textCursor()
        format = QTextCharFormat()
        if fmt == 'bold':
            format.setFontWeight(QFont.Weight.Bold if cursor.charFormat().fontWeight() != QFont.Weight.Bold else QFont.Weight.Normal)
        elif fmt == 'italic':
            format.setFontItalic(not cursor.charFormat().fontItalic())
        cursor.mergeCharFormat(format)
        self.rich_editor.setTextCursor(cursor)

    def _insert_list(self):
        if not hasattr(self, 'rich_editor'): return
        cursor = self.rich_editor.textCursor()
        cursor.insertList(cursor.currentList().format() if cursor.currentList() else QTextListFormat.Style.ListDisc)

    def _change_text_color(self):
        if not hasattr(self, 'rich_editor'): return
        color = QColorDialog.getColor(Qt.GlobalColor.black, self, "Seleccionar color de texto")
        if color.isValid():
            fmt = QTextCharFormat()
            fmt.setForeground(color)
            cursor = self.rich_editor.textCursor()
            cursor.mergeCharFormat(fmt)
            self.rich_editor.setTextCursor(cursor)

    def _insert_image_in_doc(self):
        if not hasattr(self, 'rich_editor'): return
        file_path, _ = QFileDialog.getOpenFileName(self, "Insertar Imagen en Documento", "", IMAGE_FILE_FILTER)
        if file_path:
            self._ensure_storage_dir()
            filename = os.path.basename(file_path)
            dest_path = os.path.join(self.storage_dir, filename)
            try:
                shutil.copy2(file_path, dest_path)
                cursor = self.rich_editor.textCursor()
                cursor.insertHtml(f'<br><img src="{dest_path}" style="max-width: 100%; border-radius: 4px; margin: 8px 0;"><br>')
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al insertar la imagen:\n{str(e)}")

    def _insert_table(self):
        if not hasattr(self, 'rich_editor'): return
        table_html = """
        <br>
        <table border="1" cellspacing="0" cellpadding="6" style="border-collapse: collapse; border: 1px solid #888888; width: 90%; margin: 10px 0;">
          <tr style="background-color: #E0E0E0; font-weight: bold;">
            <td style="border: 1px solid #888888;"><b>Columna 1</b></td>
            <td style="border: 1px solid #888888;"><b>Columna 2</b></td>
            <td style="border: 1px solid #888888;"><b>Columna 3</b></td>
          </tr>
          <tr>
            <td style="border: 1px solid #888888;">Dato A1</td>
            <td style="border: 1px solid #888888;">Dato B1</td>
            <td style="border: 1px solid #888888;">Dato C1</td>
          </tr>
          <tr>
            <td style="border: 1px solid #888888;">Dato A2</td>
            <td style="border: 1px solid #888888;">Dato B2</td>
            <td style="border: 1px solid #888888;">Dato C2</td>
          </tr>
        </table>
        <br>
        """
        cursor = self.rich_editor.textCursor()
        cursor.insertHtml(table_html)

    def _insert_code_block(self):
        if not hasattr(self, 'rich_editor'): return
        code_html = """
        <br>
        <table width="100%" cellspacing="0" cellpadding="12" style="background-color: #36393e; color: #a6e3a1; border-radius: 6px; border: none; margin: 10px 0;">
          <tr>
            <td style="background-color: #36393e; color: #a6e3a1; font-family: 'Consolas', 'Courier New', monospace; font-size: 13px; border-radius: 6px; border: none;">
              <p style="margin:0px; color:#a6e3a1;"><span style="color:#a6e3a1; font-family:'Consolas', 'Courier New', monospace;"># Escribe tu código aquí...</span></p>
              <p style="margin:0px; color:#a6e3a1;"><span style="color:#a6e3a1; font-family:'Consolas', 'Courier New', monospace;">class Ejemplo:</span></p>
              <p style="margin:0px; color:#a6e3a1;"><span style="color:#a6e3a1; font-family:'Consolas', 'Courier New', monospace;">&nbsp;&nbsp;&nbsp;&nbsp;def __init__(self):</span></p>
              <p style="margin:0px; color:#a6e3a1;"><span style="color:#a6e3a1; font-family:'Consolas', 'Courier New', monospace;">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;pass</span></p>
            </td>
          </tr>
        </table>
        <br>
        """
        cursor = self.rich_editor.textCursor()
        cursor.insertHtml(code_html)
        
        # Aplicar formato de texto al cursor para que todo lo que se escriba continúe en verde pastel y monoespaciado
        fmt = QTextCharFormat()
        fmt.setForeground(QColor("#a6e3a1"))
        fmt.setFontFamilies(["Consolas", "Courier New", "monospace"])
        cursor.mergeCharFormat(fmt)
        self.rich_editor.setTextCursor(cursor)

    def _insert_formula_dialog(self):
        if not hasattr(self, 'rich_editor'): return
        cursor = self.rich_editor.textCursor()
        selected_text = cursor.selectedText().strip()
        dlg = FormulaDialog(self, initial_latex=selected_text)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            tag = dlg.get_formula_html()
            if tag:
                cursor.insertHtml(tag)

    def _render_all_math(self):
        if not hasattr(self, 'rich_editor'): return
        converted = self.rich_editor.render_all_unrendered_formulas()
        if converted:
            QMessageBox.information(self, "Fórmulas", "Se han convertido las fórmulas matemáticas encontradas en el documento a gráficos.")
        else:
            QMessageBox.information(self, "Fórmulas", "No se encontraron fórmulas LaTeX ($$...$$ o $...$) pendientes de renderizar.")

