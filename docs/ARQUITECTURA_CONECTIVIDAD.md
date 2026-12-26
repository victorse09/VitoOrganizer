# Arquitectura Técnica de Conectividad y Sincronización

Este documento describe el funcionamiento interno del sistema de conectividad de **Vito Organizer** (`core/connectivity.py` y `core/cloud_sync.py`), abarcando tanto la sincronización en red local (LAN) como la sincronización en la nube y servidores de archivos en red (Samba y NFS).

---

## 1. Sincronización en Red Local (LAN): Modo Servidor y Modo Cliente

El intercambio directo entre equipos de una misma red local utiliza un servidor HTTP embebido (`ConnectivityServerThread`) y un cliente asíncrono (`SyncWorkerThread`) que no bloquea la interfaz gráfica.

### Protocolo y Seguridad
* **Autenticación:** La contraseña del servidor se convierte en un resumen criptográfico `SHA-256` en el cliente y se envía en la cabecera HTTP `X-Auth-Token` junto con `X-Client-Name`.
* **Control de Acceso:** El servidor valida el token en cada petición, registra los equipos conectados con su IP y hora de último acceso, y permite desconectar o bloquear direcciones IP específicas.
* **Endpoints HTTP:**
  * `GET /handshake`: Verifica credenciales, devuelve el nombre del equipo servidor y comprueba compatibilidad de `APP_VERSION`.
  * `GET /manifest`: Escanea recursivamente la carpeta de la agenda activa (excluyendo archivos ocultos y `connectivity_log.json`) y retorna un diccionario JSON con la ruta relativa, fecha de modificación (`mtime`) y tamaño (`size`) de cada archivo.
  * `GET /download?file=<ruta>`: Transfiere el archivo solicitado y ajusta su marca de tiempo local mediante `os.utime` para igualarla a la del servidor.
  * `POST /upload?file=<ruta>&mtime=<ts>`: Recibe un archivo binario, lo escribe en la agenda del servidor y conserva su `mtime` original.

### Algoritmo de Sincronización Diferencial
* **Tolerancia de relojes:** Se aplica un umbral de `1.0 segundo` al comparar `mtime` entre sistemas de archivos distintos.
* **Modos:**
  * *Recibir del Servidor (`download`):* Descarga archivos inexistentes localmente o con `mtime` remoto mayor al local.
  * *Subir al Servidor (`upload`):* Sube archivos locales nuevos o más recientes que en el servidor.
  * *Bidireccional (`bidirectional`):* Combina ambos sentidos transfiriendo únicamente los archivos modificados o nuevos.

---

## 2. Sincronización en la Nube (`core/cloud_sync.py`)

El motor de nube unifica varios protocolos bajo una interfaz común (`test_connection`, `list_remote_files`, `upload_file`, `download_file`) ejecutada en segundo plano por `CloudSyncWorkerThread`.

### Motores Implementados
1. **ownCloud / Nextcloud (WebDAV Nativo — `WebDAVClient`):**
   * Normaliza automáticamente la URL base hacia `/remote.php/dav/files/<usuario>/`.
   * Usa autenticación HTTP `Basic Auth` y peticiones XML estándar WebDAV:
     * `PROPFIND` (`Depth: 0`) para verificar acceso y existencia de carpetas.
     * `MKCOL` recursivo por cada segmento de la carpeta destino para crearla automáticamente si no existe.
     * `PROPFIND` (`Depth: infinity` con respaldo recursivo `Depth: 1`) para obtener el manifiesto remoto (`getlastmodified` y `getcontentlength`).
     * `PUT` y `GET` para transferencia de archivos preservando fechas de modificación.
2. **Box:** Soporta **WebDAV nativo** (`https://dav.box.com/dav`), carpeta sincronizada local o `rclone`.
3. **Dropbox (`DropboxAPIClient`):** Utiliza la **API REST v2** oficial (`get_current_account`, `create_folder_v2`, `list_folder`, `upload`, `download`) mediante `Bearer Token`, además de soportar carpeta local o `rclone`.
4. **Google Drive, OneDrive, MEGA e iCloud:**
   * **Carpeta Sincronizada (`LocalMirrorCloudClient`):** Sincroniza de forma diferencial contra la carpeta local gestionada por el cliente oficial del proveedor o punto de montaje.
   * **`rclone` (`run_rclone_sync`):** Si `rclone` está instalado en el sistema, ejecuta transferencias incrementales (`--update`) contra cualquier remoto configurado (`gdrive:`, `onedrive:`, `mega:`, `icloud:`, `box:`).

---

## 3. Servidores de Archivos en Red: Samba (SMB/CIFS) y NFS

### Samba (`SambaClient`)
* **Resolución automática de montajes:** Si se indica una ruta UNC/SMB (`//servidor/recurso` o `smb://servidor/recurso`), busca primero si el recurso ya está montado en `/run/user/<uid>/gvfs/` o en `/proc/mounts` (`cifs`/`smb3`) para copiar con velocidad nativa.
* **Respaldo con `smbclient`:** Si el recurso no está montado localmente en el sistema de archivos, utiliza `smbclient` con el usuario y contraseña configurados para listar directorios, crear subcarpetas (`mkdir`), subir (`put`) y descargar (`get`) archivos.

### NFS (`NFSClient`)
* **Resolución de Export NFS:** Acepta tanto un punto de montaje local (`/mnt/nfs/...`) como una ruta exportada (`servidor:/ruta/export`) resolviendo el punto de montaje activo desde `/proc/mounts` (`nfs`/`nfs4`).
* Crea automáticamente la carpeta de la agenda dentro del recurso NFS si no existe y sincroniza diferencialmente los archivos modificados.

---

## 4. Flujos de Trabajo y Sincronización Automática

* **Subir Todo (`upload_all`):** Crea la carpeta remota si no existe y sube todos los archivos locales nuevos o con distinto tamaño/fecha (`mtime`).
* **Descargar Todo en Otro Equipo (`download_all`):** Permite descargar toda la agenda desde la nube hacia una carpeta local vacía (incluso sin tener una agenda abierta previamente) y abrirla automáticamente en el nuevo equipo.
* **Sincronización Automática en Segundo Plano:** Al activar el intervalo automático (`init_cloud_auto_sync` en `core/connectivity.py` llamado desde `MainWindow`), un `QTimer` ejecuta `CloudSyncWorkerThread("bidirectional", ...)` periódicamente mientras la aplicación permanece abierta y recarga la vista si hubo cambios descargados.
