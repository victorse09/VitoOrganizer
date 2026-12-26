# Historial de Cambios — Vito Organizer

Bitácora de desarrollo y control de versiones del proyecto **Vito Organizer**.

---

## v.2.15 — Diciembre 2026

### Almacenamientos Integrados y Control de Stock Múltiple en Componentes y Bodega
* **Herramienta Integrada de Almacenamientos en Componentes (`ComponentDialog`, `ExtraStorageDialog` y `StoragesManagerDialog` en `plugins/laboratorio/dialogs.py`):** Unificación del almacenamiento principal (con su condición *Nuevo / Usado*, ubicación, stock actual de solo lectura y estado **Testeado: Sí / No**) junto con múltiples almacenamientos adicionales (*Reciclado / Recuperado*, *Nuevo (Reserva)*, *Taller*, etc.) dentro de una sola tabla integrada. El stock no es editable desde esta herramienta; muestra únicamente la existencia actual y se modifica exclusivamente desde **Bodega**.
* **Visualización en Ficha Derecha y Lista de Laboratorio (`plugins/laboratorio/plugin.py`):** La lista de componentes y la ficha de la página derecha muestran el almacenamiento principal, el desglose de todos los almacenamientos adicionales (incluyendo si están testeados `Sí / No`), la existencia total acumulada y su valoración total, además de incluir las ubicaciones adicionales en la búsqueda.
* **Edición de Almacenamientos y Movimientos en Bodega (`plugins/bodega/plugin.py` y `MovementDialog`):** Bodega suma automáticamente la existencia de los almacenamientos adicionales en todas sus vistas (*Stock*, *Saldos*, *Costos* y *Consolidado*), incorpora el botón **Editar Almacenamientos** para modificar ubicaciones, condiciones o estado de prueba directamente desde Bodega, y permite elegir en **Registrar Ingreso / Retiro** si el movimiento afecta al almacenamiento **Principal** o a un **Almacenamiento Adicional** específico.

### Nueva Categoría "Otros Proyectos" en Biblioteca (`plugins/biblioteca/`)
* **Categoría y Carpeta Dedicada (`Otros_Proyectos`):** Se añadió la categoría **Otros Proyectos** en la barra lateral de Biblioteca (`BibliotecaSidebar`), en el diálogo de creación/edición de documentos (`DocumentDialog`) y en el mapeo de almacenamiento automático (`biblioteca/Otros_Proyectos/` con prefijo `proj`), además de su compatibilidad en el visor de documentos vinculados de Laboratorio y Retro (`LibraryDocViewerWidget`).

### Herramienta de Pruebas y Testeos de Componentes (`tools/component_testing.py` y `plugins/laboratorio/plugin.py`)
* **Botones Compactos SVG en Cabecera de Ficha:** El botón de **Movimientos** (`btn_toggle_view`) pasó a ser un botón compacto de solo ícono (`28×26 px`) acorde a los botones de pantalla y pinout, añadiendo a su lado el nuevo botón de **Pruebas y Testeos** con ícono SVG dedicado (`resources/icons/test_probe.svg`).
* **Vista Dividida de Pruebas de Componente:** Al pulsar el botón de **Pruebas y Testeos**, la ficha del componente se traslada a la página izquierda (con botón **Volver** para regresar al listado normal) y la página derecha muestra el panel **Pruebas de Componente** (estilo Proyectos) con botón **+ Agregar Elemento** y **Resultados**.
* **5 Módulos de Prueba Integrados:**
  * **Procedimiento y Texto:** Usa el editor enriquecido `WordDocumentProcessorWidget` guardado en la carpeta del componente (`laboratorio/componentes/<id>_<nombre>/tests/<id>/`).
  * **Medidor y Tabla Laboratorio:** Editores de tabla (`Parámetro`, `Valor`, `Unidad`) vinculados a Instrumentos/Herramientas o tablas personalizadas guardadas en JSON.
  * **Prueba Instrumento y Prueba de Laboratorio:** Ejecución de mediciones sobre las tablas creadas registrando resultado **Pasa / Se Rechaza (No Pasa)** en JSON.
  * **Vista de Resultados y Exportación PDF:** Listado cronológico de todas las mediciones realizadas con detalle de valores y exportación directa a informe PDF (`export_test_result_pdf`).

### Sincronización en la Nube, Samba y NFS (`core/cloud_sync.py` y `core/connectivity.py`)
* **Nueva Pestaña `Nube / Cloud` en Conectividad (`ConnectivityDialog`):** Incorporación de sincronización en la nube con soporte nativo **WebDAV (ownCloud / Nextcloud / Box)** mediante URL, usuario y contraseña (creando automáticamente la carpeta remota si no existe), **Dropbox API v2**, **rclone**, **Carpeta Sincronizada Local** para **Google Drive, OneDrive, Dropbox, MEGA, iCloud y Box**, además de soporte para servidores de red **Samba (SMB / Red Local)** (`SambaClient` mediante recurso UNC `//servidor/recurso` con `smbclient` o punto de montaje CIFS/GVFS) y **NFS (Network File System)** (`NFSClient` mediante punto de montaje local o exportación NFS en `/proc/mounts`).
* **Subida Inicial, Descarga en Otro Equipo y Sincronización Manual/Automática:** Botones dedicados para **Probar Conexión / Crear Carpeta**, **Subir Todo (Inicial)**, **Descargar Todo (Otro Equipo)** (permite descargar y abrir la agenda en un equipo nuevo sin agenda previa) y **Sincronizar Modificados (Bidireccional)**, además de **sincronización automática en segundo plano** configurable por intervalo en minutos (`init_cloud_auto_sync` en `core/main_window.py`).
* **Documentación de Conectividad e Íconos SVG (`core/help_dialogs.py` y `docs/ARQUITECTURA_CONECTIVIDAD.md`):** Se añadieron las instrucciones completas de uso en `InstructionsDialog` (LAN, Nube Multi-Proveedor, Samba y NFS), se incorporó el documento técnico `docs/ARQUITECTURA_CONECTIVIDAD.md` al visor de *Información Técnica* (`InformationDialog`) y se reemplazaron los emojis residuales por íconos SVG tintados (`get_themed_svg_icon`).

---

## v.2.14 — Noviembre 2026

### Nuevo Procesador de Documentos Tipo MS Word / LibreOffice Writer (Laboratorio y Documentos Doki)
* **Motor Unificado de Edición de Documentos (`WordDocumentProcessorWidget` en `tools/word_editor.py`):** Rediseño integral y unificación del editor de texto enriquecido en **Laboratorio** (*Análisis y Pruebas* y *Desarrollo y Proyectos*) y en **Documentos Doki** (`.doki` en *Biblioteca*), incorporando mesa de trabajo gris neutra (`#525659`), hoja de papel física real (`Carta`, `Oficio`, `A4`, `A3`, `A5`; orientación `Vertical` y `Horizontal`; márgenes `Normal`, `Estrecho` y `Ancho`), divisiones visuales de página con numeración y **regla horizontal graduada en centímetros** (`WordHorizontalRuler`).
* **Cinta de Opciones Compacta con Íconos Vectoriales SVG (Sin Emojis):** Barra de herramientas de doble fila perfectamente alineada con botones cuadrados compactos (`28×26 px`) basados exclusivamente en íconos vectoriales SVG (`WORD_SVG_ICONS`) y *tooltips* descriptivos. Incluye Deshacer/Rehacer, selector de estilos de párrafo (*Normal*, *Título 1–3*, *Subtítulo Técnico*, *Cita*, *Código*), familia y tamaño tipográfico, formato de carácter (Negrita, Cursiva, Subrayado, Tachado, Subíndice, Superíndice, Color, Resaltado, Limpiar formato), alineación, interlineado, listas (viñetas, numeradas y *checklists*), sangrías, inserción de tablas estilizadas (con menú contextual de clic derecho para agregar/eliminar filas y columnas), imágenes (con diálogo de ancho, alineación, pie de figura y edición con doble clic), ecuaciones LaTeX, bloques de código, cajas técnicas de aviso (*Callouts*), línea divisoria, salto de página y barra de **Buscar y Reemplazar** (`Ctrl+F`).
* **Barra de Estado Inferior, Zoom Interactivo y Optimización de Rendimiento:** Incorporación de barra de estado inferior con contador en vivo de páginas, palabras y caracteres, deslizador de zoom (`60%` a `180%` y `Ctrl + Rueda del ratón`), exportación directa a PDF en Laboratorio y cálculo de paginación multipágina mediante márgenes en `rootFrame` y temporizador *debounce* (`120 ms`) para una escritura fluida sin tirones.

### Nuevo Editor de Código IDE Tipo VSCode / Sublime Text (`tools/code_editor.py`)
* **Diseño Coherente con el Procesador de Textos y Cinta de Íconos SVG:** Rediseño integral de `CodeEditorWidget` con barra superior oscura (`#181825`), botón directo de **Exportar Archivo**, cinta de herramientas de doble fila con botones cuadrados (`28×26 px`) e íconos vectoriales SVG (`CODE_SVG_ICONS` sin emojis), barra de búsqueda y reemplazo avanzada (`Aa`, `[ab]`, `Ctrl+F`) y barra de estado inferior con indicadores de línea/columna, selección, codificación `UTF-8`, lenguaje activo y control deslizante de tamaño tipográfico.
* **Minimapa Lateral, Esquema de Símbolos (Outline) y Temas Visuales IDE:** Incorporación de **Minimapa interactivo** al estilo Sublime Text / VSCode (`CodeMinimapWidget`), panel lateral de **Esquema de Símbolos** (navegación en 1 clic hacia clases, funciones, procedimientos y etiquetas), selector de **4 esquemas de color** (*VSCode Dark+*, *Sublime Monokai*, *Catppuccin Mocha* y *GitHub Light*) y soporte para 12 lenguajes (incluyendo *Arduino*, *Python*, *C/C++*, *Pascal*, *BASIC* y *Assembler*).
* **Edición Inteligente de Código:** Auto-sangría inteligente al presionar `Enter`, auto-cierre de paréntesis, corchetes, llaves y comillas, resaltado de paréntesis correspondientes (*bracket matching*), guías punteadas de sangría (*indent guides*), regla vertical de 100 columnas, sangría de bloques (`Tab` / `Shift+Tab`), movimiento de líneas (`Alt+Arriba` / `Alt+Abajo`), menú de fragmentos rápidos (*Snippets*), formateador de limpieza de código, ordenamiento alfabético de líneas e importación/exportación de archivos fuente.

### Nuevo Editor de Mapas Mentales Profesional (`tools/mindmap_editor.py`)
* **Estética Unificada con Cinta de Íconos SVG y Exportación Directa (PNG / PDF):** Rediseño integral de `MindMapEditorWidget` en **Laboratorio** y **Retro**, integrando barra superior oscura (`#181825`) con botón directo **Exportar PNG / PDF**, cinta de opciones de 2 filas con botones cuadrados (`28×26 px`) e íconos vectoriales SVG (`MINDMAP_SVG_ICONS`, sin emojis), muestras rápidas de color, barra de búsqueda de nodos (`Ctrl+F`) y barra de estado inferior con contador de nodos/ramas y control deslizante de zoom (`35%` a `220%` y `Ctrl + Rueda`).
* **Auto-Layouts Inteligentes, Formas Geométricas y Curvas Bézier:** Incorporación de 3 motores de organización automática en 1 clic (**Árbol Jerárquico Horizontal**, **Mapa Radial 360°** y **Organigrama Vertical**), 6 formas de nodo (*Redondeado*, *Cápsula*, *Rectángulo*, *Óvalo*, *Rombo* y *Hexágono*), 4 estilos de línea conectora (*Curva Bézier*, *Ortogonal*, *Línea Recta* y *Segmentada*) y 4 temas de lienzo (*Pizarra Oscura*, *Papel Técnico Claro*, *Blueprint Ingeniería* y *Crema Clásico*).
* **Esquema Jerárquico Lateral, Notas Técnicas e Historial Undo/Redo:** Panel lateral izquierdo con el árbol jerárquico en vivo (`QTreeWidget`), soporte de **Notas Técnicas e Insignias de Prioridad** (`MindMapNodeNoteDialog`) con indicador visual en el nodo, historial completo de **Deshacer / Rehacer** (`Ctrl+Z` / `Ctrl+Y`) y atajos rápidos (`Tab` para subnodo, `Enter` para nodo hermano, `F2` o doble clic para editar).

### Nuevo Editor de Diagramas de Flujo Draw.io (`tools/flowchart_editor.py`)
* **Estética Coherente con Cinta de Íconos SVG y Librería Lateral Draw.io:** Rediseño integral de `FlowchartEditorWidget` en **Laboratorio** y **Retro**, con cabecera oscura (`#181825`), botón directo **Exportar PNG / PDF**, cinta de opciones de 2 filas con botones cuadrados (`28×26 px`) e íconos vectoriales SVG (`FLOWCHART_SVG_ICONS`, sin emojis), muestras rápidas de estilo (relleno + borde), panel lateral izquierdo con la **Librería de 11 Formas Estándar ISO / Draw.io** (*Inicio/Fin*, *Proceso*, *Decisión*, *Entrada/Salida*, *Subproceso*, *Base de Datos*, *Documento*, *Retardo/Espera*, *Entrada Manual*, *Nodo Conector* y *Nota*) y lista interactiva de conectores.
* **Enrutamiento Ortogonal con Puntas de Flecha, Puertos Cardinales y Auto-Layouts:** Enrutador de flechas **Ortogonal en ángulo recto (Draw.io)**, **Curva Bézier** o **Línea Directa** con puntas de flecha vectoriales rellenas, etiquetas con pastilla de fondo legible, puertos cardinales de conexión (`N`, `S`, `E`, `W`) visibles al pasar el cursor, **Modo Conectar interactivo clic-a-clic**, alineación en eje X/Y, auto-organización topológica vertical/horizontal y ajuste magnético a cuadrícula (*Snap to Grid*).
* **Compatibilidad Total `.drawio` / `.xml` e Historial Undo/Redo:** Conservación de geometrías, colores, tamaños y estilos al guardar/importar/exportar archivos `.drawio` compatibles con *diagrams.net*, junto con soporte completo de **Deshacer / Rehacer** (`Ctrl+Z` / `Ctrl+Y`) y duplicación rápida (`Ctrl+D`).

### Nuevo Editor de Dibujo y Pintura MS Paint / KolourPaint (`tools/paint_editor.py`)
* **Estética Coherente con Cinta de Íconos SVG y Mesa de Trabajo:** Rediseño integral de `PaintEditorWidget` en **Laboratorio** y **Retro**, con cabecera oscura (`#181825`), botón directo **Exportar PNG / JPG**, cinta de herramientas de 2 filas con botones cuadrados (`28×26 px`) e íconos vectoriales SVG (`PAINT_SVG_ICONS`, sin emojis), mesa de trabajo gris neutra (`#525659`) con sombra proyectada bajo el lienzo y barra de estado inferior con coordenadas `X, Y`, dimensiones del lienzo, tamaño de selección y control deslizante de zoom (`25%` a `400%` y `Ctrl + Rueda`).
* **Herramientas MS Paint y Formas Geométricas con 3 Modos de Relleno:** Incorporación de **Selección Rectangular Flotante** (arrastrar, mover, copiar `Ctrl+C`, pegar `Ctrl+V` y eliminar `Supr`), **Recortar al Área Seleccionada (Crop)**, **Lápiz Fino**, **Pincel Suave**, **Aerógrafo (Spray)**, **Borrador** (con Color 2 de fondo), **Cubo de Relleno Scanline de Alta Velocidad**, **Cuentagotas (Eyedropper)**, **Texto Tipográfico Enriquecido** (con diálogo de fuente, tamaño, negrita y cursiva) y **8 Formas Geométricas** (*Línea*, *Curva Bézier*, *Rectángulo*, *Rectángulo Redondeado*, *Elipse*, *Triángulo*, *Rombo* y *Flecha de Bloque*) con selector de modo de relleno (*Solo Contorno*, *Contorno + Relleno* y *Relleno Sólido*).
* **Sistema de Color Primario/Secundario, Paleta de 24 Colores y Transformaciones KolourPaint:** Soporte completo de **Color 1 (Clic Izquierdo / Trazo)** y **Color 2 (Clic Derecho / Relleno o Fondo)** con botón de intercambio rápido, paleta clásica de 24 muestras y transformaciones instantáneas de imagen al estilo KolourPaint (**Voltear Horizontalmente**, **Voltear Verticalmente**, **Rotar 90°**, **Invertir Colores / Negativo**, **Escala de Grises**, **Redimensionar / Escalar Lienzo** y **Cuadrícula de Píxeles**).

### Nuevo Editor de Diagramas Esquemáticos Electrónicos KiCad / QElectroTech (`tools/schematic_editor.py`)
* **Librería Lateral Ocultable y Separada por Categorías con Miniaturas en Vivo:** Rediseño integral de `SchematicEditorWidget` en **Laboratorio** y **Retro** con estética unificada (cabecera `#181825`, botón **Exportar PNG / PDF**, cinta de opciones de 2 filas con íconos SVG sin emojis y barra de estado inferior con zoom interactivo). La librería lateral de símbolos IEEE/IEC ahora es **ocultable desde el botón `Librería IEEE/IEC` en la barra de herramientas** y está organizada en **9 Categorías Desplegables** (*Pasivos*, *Cristales y Osciladores*, *Protección*, *Diodos y Optoelectrónica*, *Transistores y Válvulas*, *Amplificadores y Temporizadores*, *Reguladores y Conversores*, *Conversores ADC / Instrumentación* y *Alimentación, Llaves y Conectores*) con buscador en tiempo real y miniaturas vectoriales de cada componente.
* **Mejora Gráfica de Componentes y Textos Siempre Derechos sin Solapamientos:** Rediseño vectorial de `SchematicComponentItem` con encapsulados de circuitos integrados auto-ajustables (muesca de orientación *notch*, relleno sutil, terminales con nodos circulares y etiquetas de pines separadas del nombre central para eliminar colisiones en `ICL7107`, `ICL7660`, `LM338K`, `LM358` y `12AX7`), nuevos símbolos (`MOSFET Canal-N`, `Diodo Schottky`) y renderizado inteligente de etiquetas (`R1`, `U1`, `10k`) que permanecen **siempre horizontales y derechas** aunque el componente se rote a 90°, 180° o 270°.
* **Edición CAD Avanzada, Auto-Numeración, Alineación y Temas Esquemáticos:** Incorporación de **Deshacer / Rehacer** (`Ctrl+Z` / `Ctrl+Y`), **Espejado Horizontal (`F`)**, **Rotación Horaria / Antihoraria (`R` / `Shift+R`)**, **Duplicación (`Ctrl+D`)**, **Alineación X/Y de componentes**, **Auto-numeración secuencial de designadores (`R1, R2, C1, U1...`)**, buscador para localizar componentes en el plano y selector de 3 temas visuales (*KiCad Oscuro*, *Papel Ingeniería Claro* y *Blueprint Azul*).

### Nuevo Editor y Visor CAD 3D STL y G-Code para Gabinetes (`tools/stl_editor.py`)
* **Estética Coherente con Cinta SVG y Paneles Ocultables:** Rediseño integral de `STL3DViewerWidget` en **Laboratorio** y **Retro** con cabecera oscura (`#181825`), botones **Exportar STL** y **Guardar**, cinta de herramientas de 2 filas con botones cuadrados (`28×26 px`) e íconos SVG (`STL_SVG_ICONS`, sin emojis), paneles laterales ocultables (*Herramientas CAD de Gabinetes* e *Inspector / G-Code*) y barra de estado inferior.
* **Motor de Visualización 3D Mejorado (`STL3DCanvas`):** Renderizador 3D con fondo CAD degradado, cama de impresión con cuadrícula métrica (`10 mm` / `50 mm`), triada de ejes `X/Y/Z`, sombreado direccional de doble cara (apto para inspeccionar el interior de gabinetes abiertos), 5 modos de vista (*Sólido + Aristas*, *Sólido CAD*, *Malla Wireframe*, *Rayos X* y *Trayectoria G-Code*), 5 materiales visuales y vistas rápidas de cámara (*Isométrica*, *Superior*, *Frontal*, *Lateral* y *Centrar*).
* **Herramientas Paramétricas de Edición STL para Cajas y Gabinetes:**
  * **Generador de Gabinete Base:** Creación paramétrica desde cero de una caja hueca (`X × Y × Z`, espesor de pared, tapa opcional, 4 pilares internos y pestañas).
  * **Redimensionar / Escalar:** Ajuste directo de medidas `X, Y, Z` en milímetros con bloqueo opcional de proporción.
  * **Divisor para Imprimir:** Plano de corte interactivo (`Eje X`, `Eje Y`, `Eje Z`) con previsualización 3D en vivo para dividir y separar en cama o exportar `parteA.stl` y `parteB.stl`.
  * **Aperturas Circulares y Rectangulares:** Perforación en caras (`Z`, `Y`, `X`) con previsualización en vivo y generación automática de paredes interiores del hueco.
  * **Pestañas de Sujeción y Puntos para Tornillos:** Adición de orejetas externas perforadas (`M2.5`, `M3`, `M4`, `M5`) y pilares/standoffs cilíndricos huecos en las 4 esquinas o coordenadas personalizadas, con historial completo **Deshacer / Rehacer** (`Ctrl+Z` / `Ctrl+Y`).

### Nuevo Visor, Editor PCB KiCad / Gerber y Exportador BMP para Rayforge (`tools/pcb_editor.py`)
* **Estética Coherente con Cinta SVG y Paneles Ocultables:** Rediseño integral de `GerberKiCadViewerWidget` y `GerberCanvas` en **Laboratorio** y **Retro** con cabecera oscura (`#181825`), botones **Exportar BMP (Rayforge)** y **Guardar**, cinta de 2 filas con íconos SVG (`PCB_SVG_ICONS`, sin emojis), paneles laterales ocultables (*Capas / Escala / Dividir* y *Rayforge BMP / Métricas*) y barra de estado con coordenadas `X, Y` en milímetros.
* **Generador de Imagen BMP 1:1 para Grabado Láser en Rayforge (`render_pcb_to_rayforge_bmp`):** Exportación directa en escala de grises `.bmp` a escala real `1:1` con metadatos DPI (`300`, `600`, `1000` o `1200 DPI`), polaridad **Negativo (Pintura Láser: fondo negro / pistas blancas)** o **Positivo**, **Espejado Horizontal (`Mirror X`)**, compensación de *kerf* láser, marcado automático de centros de taladro como guía de perforación y vista previa en diálogo.
* **Parsers Mejorados, Edición Directa, Escalamiento y División de PCB:** Soporte real de aperturas Gerber RS-274X (`%MOMM/%MOIN`, `%FSLAX`, `%ADD`, `D01/D02/D03`), taladros Excellon (`.drl`) y `.kicad_pcb`; herramientas para dibujar pistas, pads, taladros, bordes (`Edge.Cuts`) y textos; escalamiento por dimensiones `mm` o porcentaje `%`, rotación `90°`, espejado `X`, división por línea de corte vertical/horizontal (con exportación de mitades A y B en `.bmp`) e historial **Deshacer / Rehacer** (`Ctrl+Z` / `Ctrl+Y`).

### Nuevo Editor de Texto Plano con Estética de Hoja de Trabajo (`tools/plain_text_editor.py`)
* **Estética Coherente con el Procesador de Textos (`PlainTextProcessorWidget`):** Rediseño del editor de texto plano en **Laboratorio** (`CalculationEditorWidget` para tipo `Texto`), incorporando cabecera oscura (`#181825`) con botón **Exportar TXT**, cinta de opciones de 2 filas con botones cuadrados (`28×26 px`) e íconos SVG (`PLAIN_SVG_ICONS`, sin emojis), mesa de trabajo gris neutra (`#525659`) con hoja centrada (*Carta*, *A4* o *Ancho Completo*), 3 temas visuales (*Papel Blanco*, *Crema Suave* y *Pizarra Oscura*) y barra de estado inferior con contador en vivo de línea, columna, líneas, palabras, caracteres y deslizador de zoom (`60%–180%`).
* **Herramientas Exclusivas de Texto Plano UTF-8:** Importación/exportación `.txt`, ajuste de línea (*Word Wrap*), numeración de líneas opcional (`PlainPaperTextEdit`), conversión a MAYÚSCULAS / minúsculas, ordenamiento alfabético `A→Z`, eliminación de líneas duplicadas, limpieza de espacios finales (*Trim*), inserción rápida de fecha/hora y barra de **Buscar y Reemplazar** (`Ctrl+F`).

### Mejoras en el Visor Integrado de PDF / EPUB (`plugins/biblioteca/doc_viewer.py`)
* **Inversión de Botones y Persistencia de Barra Lateral:** Se invirtió la posición del botón para **Mostrar/Ocultar Panel Lateral** (`btn_toggle_sidebar`, ahora a la izquierda junto al panel) y el botón de **Salir del Visor / Volver** (`btn_back`, ahora a la derecha), conservando automáticamente entre sesiones mediante `QSettings` el último estado visible u oculto de la barra lateral.
* **Edición de Nombres de Marcadores y Artículos desde la Barra Lateral:** Incorporación de edición de título y eliminación directamente en las pestañas **Marcadores** y **Artículos** mediante botones dedicados (*Editar Nombre* / *Eliminar*), doble clic y menú contextual (clic derecho), guardando los cambios automáticamente en el documento de Biblioteca.

### Gestión y Visualización de Pinout en Componentes de Laboratorio
* **Campo de Imagen de Pinout en Agregar / Editar Componente:** Incorporación del campo `Pinout (Imagen)` con selector de archivos (`Examinar...`) en `ComponentDialog`, permitiendo vincular un archivo gráfico con el diagrama de terminales/pines del componente y almacenando su copia de forma portable dentro de la carpeta propia del componente en `<agenda>/laboratorio/componentes/<ID>_<Nombre>/`.
* **Botones Compactos con Ícono SVG en Cabecera de Ficha:** Reducción del botón `Pantalla` a un botón compacto de solo ícono (`panoramic.svg`) e incorporación junto a él del nuevo botón de `Pinout` con ícono vectorial dedicado (`pinout.svg`).
* **Alternancia Directa en Ficha, Doble Clic para Ampliar y Modo Ventana Configurable:** En la ficha del componente (página derecha), al presionar el botón de Pinout se alterna entre la fotografía del componente y la imagen del Pinout (volviendo a la imagen original al presionarlo nuevamente), y al hacer **doble clic sobre la imagen del Pinout** en la ficha se abre automáticamente en una ventana dedicada con controles de zoom. Además, en `Configuración de Laboratorio` se añadió la opción **Botón de PINOUT** con los modos **Ver en Ficha** (por defecto) y **En Ventana**.

### Optimización Visual de la Ficha en Sección Biblioteca
* **Ocultación Automática de Marcadores y Artículos Vacíos:** En la página derecha (ficha del documento) de los módulos de Biblioteca, las tarjetas de **Marcadores de Páginas Guardados** y **Artículos y Secciones Extraídas (PDFs)** ahora se ocultan automáticamente cuando el documento no posee marcadores o artículos registrados, mostrando una ficha más limpia y despejada.

### Estandarización de Íconos SVG en Ventanas del Menú Ayuda
* **Reemplazo de Emojis por Íconos Vectoriales SVG en Instrucciones e Información Técnica:** En los diálogos **Centro de Ayuda e Instrucciones de Uso** (`InstructionsDialog`) e **Información Técnica y Documentación** (`InformationDialog`) del menú Ayuda, se reemplazaron todos los caracteres emoji en barras de búsqueda, listados laterales de temas y documentos, encabezados y cuerpo de texto por íconos vectoriales SVG (`resources/icons/*.svg`), asegurando uniformidad estética y compatibilidad multiplataforma.

### Gráfico de Contenido y Espacio Replicado en Todos los Plugins
* **Botón de Gráfico de Almacenamiento en Todas las Secciones:** Replicación de la herramienta de análisis gráfico de almacenamiento (`chart.svg`) en la barra lateral inferior —junto al ícono de configuración— para todos los plugins de la agenda (**Laboratorio**, **Bodega**, **Retro**, **Respaldos**, **Calendario**, **Cumpleaños**, **Tareas**, **Notas**, **Planificador**, **Gastos** y **Biblioteca**), permitiendo inspeccionar la distribución de espacio, cantidad de archivos y tamaño de cada subcarpeta o registro del módulo activo.

### Apertura Configurable de Archivos PDF en Laboratorio
* **Visor Integrado de PDF o Visor del Sistema para Archivos Asignados:** Al abrir cualquier archivo PDF desde **Archivos de Biblioteca Asignados** en Laboratorio (en fichas de componentes, instrumentos, herramientas, insumos o registros documentales de instrumentos), el documento se abre con el **Visor Integrado de PDF** (con soporte de marcadores, extracción de artículos, OCR y traductor técnico) o con el visor predeterminado del sistema operativo.
* **Selector en Configuración de Laboratorio:** Incorporación de la opción **Apertura de archivos PDF** en la pestaña General de `Configuración de Laboratorio` (`LabSettingsDialog`), permitiendo elegir entre **Visor Integrado** (por defecto) y **Visor del Sistema**.
* **Barra Superior Compacta con Íconos SVG en Visor Integrado de PDF:** Optimización del espacio horizontal en la barra de herramientas de `DocViewerSinglePageWidget` reemplazando los botones con texto por botones compactos con solo ícono SVG (`28×28 px`) y tooltips descriptivos, evitando el recorte de botones.

---

## v.2.13 — Octubre 2026

### Gráfico de Contenido en Sección Biblioteca
* **Herramienta de Análisis de Almacenamiento en Biblioteca:** Integración del sistema de gráfico de uso de disco en la sección Biblioteca, accesible mediante un nuevo botón con ícono de gráfico (`chart.svg`) ubicado en la barra lateral inferior, al lado derecho del ícono de configuración (engranaje).
* **Alcance Exclusivo a la Carpeta de Biblioteca:** El escaneo se focaliza exclusivamente en la ruta `<agenda>/biblioteca/`, analizando el tamaño y cantidad de archivos/subcarpetas de cada categoría documental (`Manuales`, `Datasheets`, `Libros`, `Revistas`, `doki`, etc.).
* **Depuración Visual del Diálogo:** Corrección de fondos y estilos en `DiskUsageChartDialog` para eliminar recuadros oscuros accidentales en el título y en el resumen de espacio, integrando las etiquetas con transparencia total.

### Rediseño Estilizado de Barras de Desplazamiento (ScrollBars)
* **Pista y Esquinas Transparentes:** Eliminación de los fondos oscuros sólidos (`#0c0d16`) y recuadros toscos de las barras de scroll en toda la aplicación, permitiendo que la textura y color del papel crema de la agenda fluyan limpiamente.
* **Diseño Minimalista y Delgado:** Reducción del grosor de 12 px a 8 px con tirador redondeado tipo píldora (`border-radius: 4px`) en tono translúcido adaptable (`rgba(130, 140, 160, 0.38)`), ofreciendo una apariencia moderna y armónica tanto sobre hojas claras como sobre paneles oscuros.

### Conversor de Tornillería y Equivalencias Métrico / Pulgadas en Conversor de Unidades
* **Conversor Bidireccional en Vivo (mm ↔ Pulgadas Decimales y Fracciones):** Incorporación de una nueva pestaña ("Tornillos ↔ Pulgadas") con cálculo dinámico en tiempo real entre milímetros, pulgadas en decimales y fracciones comerciales reducidas en base 64 (desde 1/16" hasta 1-1/4"), indicando la aproximación fraccionaria más cercana y el desvío exacto.
* **Tabla Completa de Tornillos Métricos (M):** Catálogo de tornillería métrica ISO (M1.6 hasta M30, incluyendo M4, M6, etc.) con especificación de diámetro nominal, paso de rosca estándar y fino, broca recomendada para macho de roscar, medida de llave para tuerca/cabeza y equivalencia en pulgadas.
* **Tabla de Tornillería y Tuercas en Pulgadas:** Guía técnica para tornillería estándar (#2 hasta 1-1/4", pasos UNC y UNF) con conversión exacta a milímetros, broca de roscado, medida de llave de tuerca y tornillo métrico equivalente más próximo.
* **Búsqueda Dinámica y Copiado Rápido:** Buscador en tiempo real para filtrar por designación (ej: M6, M4, 1/4), medida de broca o llave, sincronización directa con el conversor al hacer clic en cualquier fila de las tablas y botones para copiar resultados o especificaciones técnicas completas al portapapeles.
* **Depuración Estética (Transparencia en Etiquetas):** Corrección de estilos en el conversor de tornillería (`QFrame#calcCard`), eliminando fondos y recuadros oscuros accidentales para que los textos y resultados fluyan con transparencia total y perfecta armonía visual.
* **Purga Integral de Emojis:** Reemplazo de caracteres de emojis en botones de copiado y avisos del conversor por texto claro y homogéneo, garantizando estabilidad visual y compatibilidad tipográfica total entre Linux y Windows.

### Exportación a PDF de Ficha Técnica de Componentes en Laboratorio
* **Generación de Ficha Técnica en PDF:** Integración del exportador a PDF para componentes electrónicos en Laboratorio. El botón de la barra de herramientas principal (`Generar PDF`) y la opción en el menú se habilitan dinámicamente cuando un componente se encuentra seleccionado y visible en la ficha de la página derecha.
* **Diálogo de Configuración de Documento:** Ventana interactiva que permite seleccionar el tamaño de hoja con **Carta** (Letter) por defecto, **Oficio** (Legal) y **A4**; opciones para adjuntar la 1ª página, las 2 primeras páginas o el datasheet completo del PDF vinculado; y casilla para incluir el historial completo de movimientos de inventario (ingresos y egresos).
* **Fusión Vectorial de Datasheets:** Integración de páginas del datasheet mediante PyMuPDF (`fitz`), garantizando texto seleccionable, máxima resolución y fidelidad gráfica del archivo original.
* **Diseño Institucional Homogéneo:** Formato unificado con membrete oscuro (`#222436`), franja naranja corporativa (`#FF5722`), folio correlativo (`CorrelativosManager`), renderizado proporcional de la fotografía del componente y tabla detallada de movimientos de stock.

### Exportación a PDF de Ficha Técnica de Instrumentos en Laboratorio
* **Generación Formal de Ficha Técnica en PDF:** Habilitación reactiva del botón `Generar PDF` en la barra de herramientas principal al seleccionar cualquier instrumento de laboratorio (en la lista de inventario o en la vista detallada de registros).
* **Diálogo Integral de Configuración de Documento:** Ventana que permite seleccionar el tamaño de página con **Carta** (Letter) por defecto, **Oficio** (Legal) y **A4**; opciones modulares para incluir la Ficha Principal (portada con fotografía, marca, modelo, tipo, S/N y estado operativo), Especificaciones Técnicas con tablas de funciones y escalas de medición, Descripción Técnica formateada en HTML y el Historial de Check Lists e inspecciones.
* **Fusión Vectorial de Documentación (Datasheets y Manuales):** Inclusión de páginas seleccionadas (primera página, dos primeras páginas o documento completo) tanto para datasheets técnicos como para manuales de usuario asociados mediante PyMuPDF (`fitz`), conservando nitidez tipográfica y vectorial original.
* **Diseño Institucional Unificado:** Documento formal con membrete corporativo (`#222436`), franja naranja (`#FF5722`), folio correlativo (`CorrelativosManager`), renderizado proporcional de la imagen del instrumento y tablas estilizadas.

### Exportación a PDF de Ficha Técnica de Herramientas en Laboratorio
* **Generación Formal de Ficha Técnica en PDF:** Habilitación reactiva del botón `Generar PDF` en la barra de herramientas principal al seleccionar cualquier herramienta de taller en la vista de Laboratorio.
* **Diálogo Integral de Configuración de Documento:** Ventana que permite seleccionar el formato de página con **Carta** (Letter) por defecto, **Oficio** (Legal) y **A4**; opciones modulares para incluir la Ficha Principal (portada con fotografía, marca, modelo, tipo, estado operativo y notas), casilla para adjuntar el Historial de Chequeos y Mantenimientos, y selector de páginas (primera página, dos primeras páginas o documento completo) para manuales o documentación técnica asociada.
* **Fusión Vectorial de Documentación:** Concatena limpiamente las páginas seleccionadas de los manuales y guías de operación en PDF mediante PyMuPDF (`fitz`), garantizando máxima nitidez vectorial y tipográfica.
* **Diseño Institucional Unificado:** Documento formal con membrete corporativo (`#222436`), franja naranja (`#FF5722`), folio correlativo (`CorrelativosManager`), fotografía proporcional de la herramienta y tablas estilizadas de inspecciones.

---

## v.2.13 — Septiembre 2026

### Paginación y Navegación en Sección de Respaldos
* **Paginación Dinámica del Catálogo de Discos:** Implementación del cálculo adaptativo de elementos por página (`items_per_page`) en función de la altura disponible de la ventana.
* **Integración con la Barra de Herramientas y Encuadernación:** Conexión de las señales `pagination_changed`, `go_to_page`, `get_total_pages` y `get_current_page` con los controles de navegación superior (`< Página X de Y >`) y la rotulación de números de página de la agenda abierta.
* **Segmentación Limpia:** Eliminación de la lista infinita con scroll desbordado, permitiendo una lectura organizada pliego por pliego.

### Mejoras de Visibilidad y Contraste en Biblioteca
* **Iconografía Tematizada en Tarjetas Documentales:** Aplicación de `get_themed_svg_icon` con tono oscuro `#263238` para los iconos de categoría/documento y `#455A64` para el botón de edición rápida (lápiz/cuaderno), garantizando alto contraste y legibilidad sobre el fondo claro del papel.
* **Estilos del Buscador y Botones Laterales:** Ajuste del campo de filtrado (eliminando fondo negro transparente) y mejora visual en los botones de exportación en el panel de lectura. Se ocultaron acciones duplicadas para los archivos propios.
* **Pestañas de Configuración Independientes del SO:** Estandarización estética mediante CSS personalizado para todos los menús de configuración (Global, Laboratorio, Retro, Gastos), anulando la dependencia de temas nativos del sistema operativo (KDE, Cinnamon, Windows) y sustituyendo emojis por íconos SVG unificados para asegurar una apariencia oscura, moderna y homogénea en toda la plataforma.

### Mejoras Mayores en el Editor Doki (.doki)
* **Vista de Documento Continuo (Web Layout) Mejorada:** Rediseño visual del lienzo del editor con cálculo dinámico asíncrono (`documentSizeChanged`) que garantiza que todo el contenido se muestre sin recortes.
* **Indicadores de Página Claros:** Implementación de líneas separadoras segmentadas grises y marcadores de número de página visibles en la esquina derecha que aparecen solo cuando se llena el espacio de la hoja base.
* **Erradicación del Scroll Interno:** Incorporación de cálculo matemático de márgenes (`padding_y`) y evasión intencional de la rueda del ratón (`wheelEvent().ignore()`) en el editor de texto, forzando a que la navegación de la interfaz descanse exclusivamente sobre el deslizador externo general, logrando un flujo suave.
* **Exportación PDF Precisa (WYSIWYG):** Añadido de un botón de exportación rápida a PDF en la barra de herramientas principal. El motor de impresión migró a `ScreenResolution` y fuentes basadas en puntos (`pt`), erradicando las discrepancias de escala (texto minúsculo) y doble marginación en el documento final.

### Correcciones y Optimización en la Sección Notas
* **Optimización de Rendimiento al Escribir:** Se eliminó la reconstrucción innecesaria del panel lateral de notas al tipear (evento `textChanged`), erradicando el parpadeo constante y mejorando la fluidez de escritura en texto plano y Markdown.
* **Corrección del Lienzo a Mano Alzada:** Rediseño del área de dibujo (`HandwritingCanvasWidget`). Se eliminó el fondo sólido que tapaba los trazos, se aplicaron estilos a los menús de grosor y color para hacerlos visibles, y se implementó un mapeo preciso (`_map_to_image`) para alinear matemáticamente el trazo con la punta del cursor sin importar la resolución.
* **Visibilidad de Interfaz Corregida:** Solucionado el problema de texto invisible (blanco sobre blanco) en la tabla de Enlaces Web y en los botones de alternancia de Markdown. Actualización del ícono de "Propiedades" por su versión oscura para mayor legibilidad.

### Ajustes y Mejoras en la Sección Bodega
* **Paginación Adaptativa de Listados:** Incorporación de cálculo automático de filas para la tabla de inventario en función del alto de la ventana, permitiendo navegar pliego por pliego y eliminando las barras de desplazamiento vertical nativas (integración total con el navegador de páginas general).
* **Renovación del Panel de Alertas:** Reemplazo de la inestable tabla de elementos críticos (`QTableWidget`) en la vista de Consolidado por una inyección nativa en HTML/CSS, resolviendo problemas gráficos graves y conflictos de herencia visual con los temas globales.
* **Depuración Visual (UI):** Sustitución de iconografía con problemas de contraste por vectores tematizados (`get_themed_svg_icon`) en botones de la vista detallada (Movimientos, Ficha), mejorando la legibilidad sobre fondos claros.

---

## v.2.12 — Agosto 2026

### 📖 Centro de Información y Documentación Técnica (Markdown) en Menú Ayuda
* **Nuevo Explorador de Documentación (`InformationDialog`):** Acceso directo desde el menú `Ayuda → Información Técnica y Documentación...` con navegación lateral de artículos `.md` almacenados en `docs/`.
* **Especificación Técnica Completa del Formato `.doki` (`docs/FORMATO_DOKI.md`):** Estructura del paquete ZIP, descripción de `metadata.json`, `content.html`, `content.xml`, subdirectorio `images/`, algoritmos de empaquetado, exportaciones y compatibilidad.
* **Guías Adicionales en Markdown:** Manual de Biblioteca y Visor (`docs/MANUAL_BIBLIOTECA.md`), Guía de Laboratorio e Instrumentación (`docs/GUIA_LABORATORIO.md`) y Arquitectura del Sistema (`docs/ARQUITECTURA_SISTEMA.md`).
* **Visor Interactivo:** Renderizado Markdown nativo con soporte de enlaces externos, filtro de búsqueda y botón para abrir el archivo `.md` original en el editor del sistema.

### ℹ️ Actualización Institucional en Ventana "Acerca de..." (`AboutDialog`)
* Inclusión de la dedicatoria y visión del proyecto:
  * *"Una aplicación para rememorar a **Lotus Organizer** con implementaciones modernas."*
  * *"Desarrollado por **Vitokin** para toda la comunidad Naseriana."*

### 📝 Creador y Editor de Documentos Propios (.doki) en Biblioteca
* **Formato Contenedor Propio `.doki`:** Formato ZIP estructurado con `metadata.json` (identificador, título, autor, fechas, formato de página, orientación, márgenes, tags y versionado), `content.html` (diseño, estilos y tipografía), `content.xml` (representación semántica limpia) y subcarpeta `images/` con recursos gráficos incrustados.
* **Editor en Modo de Página Única (`DokiDocumentEditorWidget`):** Editor de texto enriquecido a pantalla completa con:
  * **Formato de Hoja Dinámico:** Selector de tamaño de página con soporte para **Carta (Letter - Predeterminado)**, **Oficio (Legal)**, **A4**, **A3** y **A5**.
  * **Orientación y Márgenes:** Conmutador para orientación **Vertical (Portrait)** y **Horizontal (Landscape)** con márgenes configurables (Normal 20mm, Estrecho 10mm, Ancho 30mm) y hoja visual con proporciones reales.
  * **Salto de Página Formal (`📄 Salto de Página`):** Inserción de saltos de página que segmentan limpiamente las hojas en la vista del editor y en la exportación a PDF.
  * **Alineación de Texto Completa:** Botones para alineación a la **Izquierda**, **Centrado**, **Derecha** y **Justificado**.
  * **Suite Completa de Formato:** Negrita, Cursiva, Subrayado, Selector de tamaño de fuente (9 a 32 pt), paleta de color de texto y color de resaltador de fondo.
  * Listas con viñetas y Listas numeradas.
  * Inserción de **Tablas Personalizadas** (filas y columnas configurables con bordes y padding).
  * Inserción de **Imágenes Locales** (copiadas al contenedor `.doki` y con previsualización base64 Data-URI).
  * Inserción de **Fórmulas Matemáticas LaTeX** con renderizado automático.
  * Botón directo para pegar texto o recortes desde el portapapeles.
* **Exportación Multiformato Nativa:**
  * **📄 PDF:** Generación nativa de documentos PDF vectoriales de alta resolución respetando tamaño de hoja, orientación y saltos de página.
  * **📚 EPUB:** Creación de libros electrónicos estándar (`application/epub+zip`) con manifest, spine, toc.ncx y xhtml listos para lectores digitales.
  * **📑 OpenDocument (.odt):** Generación de archivos ODF compatibles con LibreOffice, OpenOffice y Word.
  * **⚙️ XML:** Exportación a archivos XML semánticos estructurados.
* **Integración Directa desde el Visor de PDFs y Traductor:**
  * Desde el menú contextual de selección del visor de PDFs: *"📝 Enviar Texto Seleccionado a Doki..."* y *"🖼 Enviar Recorte de Imagen a Doki..."*.
  * Desde el diálogo de OCR (`OCRResultDialog`): botón *"📝 Enviar a Doki..."*.
  * Desde el traductor técnico (`DocTranslateDialog`): botón *"📝 Enviar a Documento Doki..."*.
* **Almacenamiento Organizado:** Todos los documentos se guardan en `<agenda>/biblioteca/doki/` y sus archivos exportados en `<agenda>/biblioteca/doki/exports/`.

### 📚 Visor Integrado de PDF y EPUB en Biblioteca (Modo de Página Única)
* **Visor Completo de Libros y Revistas:** Motor de lectura de alta fidelidad basado en PyMuPDF (`fitz`) para archivos `.pdf` y `.epub` en modo de página única de pantalla completa (`DocViewerSinglePageWidget`).
* **Modos de Visualización:**
  * **Vista Página a Página:** Visualización clásica centrada en la página individual.
  * **Vista Continua:** Flujo vertical continuo con desplazamiento suave entre todas las páginas del documento.
* **Ajustes y Zoom:**
  * **Ajustar al Ancho:** Botón con icono SVG para encajar el ancho del documento al ancho de la pantalla en un solo clic.
  * **Ajustar al Alto / Página Completa:** Botón con icono SVG para ver la página completa ajustada verticalmente.
  * Selector numérico directo de página, botones anterior/siguiente, niveles porcentuales de zoom (`50%` a `200%`) y botón de **Rotación 90°** (`↻`).
* **Panel Lateral con Pestañas:**
  * **Miniaturas:** Vista gráfica previa de todas las páginas del documento.
  * **Marcadores:** Lista interactiva de marcadores guardados por el usuario.
  * **Artículos:** Lista de artículos extraídos con acceso rápido a su PDF y ubicación en la página.
* **Modos de Interacción:** Alternancia entre **Modo Mano** (desplazamiento fluido) y **Modo Recortar / OCR** (selección rectangular de áreas sobre la página).

### 🌐 Traductor Técnico de Electrónica Integrado
* **Traducción Especializada de Documentación:** Traduce al español texto seleccionado, texto reconocido por el OCR, la página actual completa o un rango de páginas de libros y revistas.
* **Arquitectura Multimotor:**
  1. **🤖 IA Local (LM Studio / Ollama):** Modelos LLM locales con prompt de ingeniería que preserva términos y acrónimos estándar (MOSFET, PCB, PWM, SPI, I2C, UART, Datasheet, Pull-up, Ripple, ESR), unidades de medida (V, A, Hz, F, Ω, W, dB) y fórmulas matemáticas.
  2. **🌐 Traductor Online:** Servicio rápido en línea para traducción fluida de párrafos técnicos.
  3. **💾 Traductor Local Offline:** Motor de reglas y léxico especializado en electrónica que opera 100% sin conexión a internet.
* **Diálogo Interactivo (`DocTranslateDialog`):** Vista comparativa lado a lado (Original vs Español), selector de motor, contador de palabras y botones para copiar al portapapeles, enviar a Doki o exportar a `.txt`.

### 📌 Sistema de Marcadores de Página
* **Marcadores Personalizados:** Botón *Marcar Página* en la barra superior para guardar puntos clave de lectura con títulos descriptivos.
* **Salto Directo:** Acceso rápido a cualquier marcador guardado desde la pestaña lateral del visor o directamente desde la ficha derecha de la Biblioteca (`BibRightView`).

### 📑 Extracción y Selector de Artículos (Exportar a PDF)
* **Extractor de Artículos:** Permite seleccionar un rango de páginas (ej. páginas 15 a 22) de cualquier revista o libro y exportarlas como un nuevo documento PDF independiente guardado en `biblioteca/Articulos/`.
* **Gestión en Ficha:** Visualización de todos los artículos extraídos en la ficha derecha con botones dedicados para abrir su PDF individual o saltar a la página inicial en el libro maestro.

### 🔍 Reconocimiento de Texto (OCR) y Recorte de Áreas
* **OCR de Página Completa:** Reconoce y extrae el texto legible de la página completa mediante el botón *OCR*.
* **OCR por Selección:** Selección rectangular interactiva de párrafos, esquemas o diagramas para extraer su texto, traducirlo o enviarlo directamente a un documento Doki.

### ⚙️ Configuración de Apertura de Documentos
* Nueva opción en la configuración de Biblioteca (⚙) para definir el comportamiento predeterminado al abrir documentos PDF/EPUB:
  1. *Usar Visor Integrado de VitoOrganizer* (Recomendado).
  2. *Usar Visor del Sistema Operativo*.
  3. *Preguntar Siempre al Abrir* (con ventana emergente `OpenDocChoiceDialog` y opción de recordar la elección).

### 🔬 Laboratorio: Calibradores, Guías de Calibración y Especificaciones
* **Módulo de Calibradores y Dispositivos de Referencia:** Gestión completa de referencias patrón con persistencia en `laboratorio/calibradores/` y tablas de *Mediciones Realizadas* (importación/exportación Excel/CSV) y *Puntos de Referencia Patrón*.
* **Especificaciones Técnicas en Instrumentos:** Tablas dinámicas de rangos por función con resolución, exactitud porcentual y cuentas.
* **Visualización de Escalas de Contraste en Guías:** Muestra con qué escala y valor se está contrastando cada punto de medición.
* **Suite Completa de Texto Enriquecido en Guías:** Formato completo de texto, tablas HTML, imágenes locales y fórmulas matemáticas LaTeX.
* **Modo Panorámico / Pantalla Completa:** Expansión de fichas y tablas técnicas a pantalla completa sin compresión horizontal.

### 🎨 Iconografía Vectorial SVG Completa
* Estandarización de todos los botones, herramientas y diálogos del visor, biblioteca y creador de documentos utilizando iconos vectoriales SVG tematizados de alto contraste (`get_themed_svg_icon`).

---

## v.2.11 — Agosto 2026

* **Renderizado Automático y Pegado Inteligente de Fórmulas Matemáticas (LaTeX):**
  * Integración del motor de fórmulas LaTeX (`tools/math_renderer.py`).
  * Pegado inteligente (Ctrl+V) de ecuaciones desde la web o documentos Markdown.
  * Incrustación de fórmulas como imágenes base64 Data-URI dentro de documentos HTML.
  * Asistente interactivo *"📐 Fórmula"* con vista previa en vivo y paleta de símbolos matemáticos.
* **Modo Registros de Instrumentos en Laboratorio:**
  * Navegación sincronizada de dos páginas con menú lateral para Ficha, Documentación, Descripción Técnica (HTML), Checklists y Banco de Pruebas de Calibración.
* **Nuevo Apartado "Software / Firmware / Drivers" en Biblioteca.**
* **Soporte Completo para Imágenes AVIF (`.avif`).**
* **Nuevos Plugins "Gestor de Discos y Respaldos" y "Colección Retro y ROMs".**

---

## v.2.10 — Julio 2026

* **Editor CAD 2D de Diagramas Esquemáticos:** Trazado ortogonal inteligente, snapping magnético a pines, manipulación de cables por handles, catálogo de componentes IEEE/IEC y exportación BOM / Netlist SPICE / PNG.
* **Editor IDE de Código:** Resaltado de sintaxis para 10 lenguajes, plantillas para microcontroladores y búsqueda/reemplazo interactivo.
* **Listas de Chequeo y Reportes PDF:** Emisión de informes técnicos formales con logotipo y foliado correlativo.
