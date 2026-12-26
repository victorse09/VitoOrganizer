# -*- coding: utf-8 -*-
"""
Motor de Sincronización en la Nube para VitoOrganizer.
Soporta:
  - ownCloud / Nextcloud (WebDAV nativo con usuario y contraseña, creación automática de carpetas)
  - Box (WebDAV nativo o Carpeta Local / rclone)
  - Dropbox (API v2 con Token o Carpeta Local / rclone)
  - Google Drive (API v3 con Token o Carpeta Local / rclone)
  - OneDrive (Microsoft Graph API con Token o Carpeta Local / rclone)
  - MEGA / iCloud (Carpeta Local del cliente oficial o remoto rclone)
Incluye sincronización inicial (Subir Todo), descarga completa en otro equipo
(Descargar Todo) y sincronización incremental bidireccional de modificados.
"""

import os
import json
import time
import shutil
import base64
import subprocess
import urllib.request
import urllib.parse
import urllib.error
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from PyQt6.QtCore import QThread, pyqtSignal


CLOUD_PROVIDERS = [
    "ownCloud / Nextcloud (WebDAV)",
    "Samba (SMB / Red Local)",
    "NFS (Network File System)",
    "Google Drive",
    "OneDrive",
    "Dropbox",
    "MEGA",
    "iCloud",
    "Box",
]


def _scan_local_files(agenda_path: str) -> dict:
    """Escanea los archivos locales de la agenda retornando {rel_path: {'mtime': float, 'size': int}}."""
    manifest = {}
    if not agenda_path or not os.path.exists(agenda_path):
        return manifest
    for root, _, files in os.walk(agenda_path):
        for fname in files:
            if fname == "connectivity_log.json" or fname.startswith("."):
                continue
            full_p = os.path.join(root, fname)
            rel_p = os.path.relpath(full_p, agenda_path).replace("\\", "/")
            try:
                manifest[rel_p] = {
                    "mtime": os.path.getmtime(full_p),
                    "size": os.path.getsize(full_p),
                }
            except OSError:
                pass
    return manifest


# =============================================================================
# BACKEND WEBDAV (ownCloud / Nextcloud / Box WebDAV)
# =============================================================================

class WebDAVClient:
    """Cliente WebDAV ligero en Python puro para ownCloud, Nextcloud y Box."""

    def __init__(self, server_url: str, username: str, password: str, remote_folder: str):
        self.base_dav_url = self._normalize_dav_url(server_url, username)
        self.username = username
        self.password = password
        self.remote_folder = remote_folder.strip("/").replace("\\", "/")
        token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
        self.auth_header = f"Basic {token}"

    @staticmethod
    def _normalize_dav_url(server_url: str, username: str) -> str:
        url = server_url.strip().rstrip("/")
        if not url:
            return ""
        if "/remote.php/dav" in url or "/remote.php/webdav" in url or "dav.box.com" in url:
            return url
        return f"{url}/remote.php/dav/files/{urllib.parse.quote(username)}"

    def _build_url(self, rel_path: str = "") -> str:
        parts = []
        if self.remote_folder:
            parts.extend(self.remote_folder.split("/"))
        if rel_path:
            parts.extend(rel_path.strip("/").split("/"))
        encoded = "/".join(urllib.parse.quote(p) for p in parts if p)
        return f"{self.base_dav_url}/{encoded}" if encoded else self.base_dav_url

    def _request(self, method: str, url: str, data: bytes = None, headers: dict = None, timeout: int = 20):
        hdrs = {"Authorization": self.auth_header}
        if headers:
            hdrs.update(headers)
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        return urllib.request.urlopen(req, timeout=timeout)

    def ensure_folder(self, sub_rel_dir: str = ""):
        """Verifica y crea recursivamente la carpeta remota (MKCOL) si no existe."""
        segments = []
        if self.remote_folder:
            segments.extend([s for s in self.remote_folder.split("/") if s])
        if sub_rel_dir:
            segments.extend([s for s in sub_rel_dir.strip("/").split("/") if s])

        cur_url = self.base_dav_url
        for seg in segments:
            cur_url = f"{cur_url}/{urllib.parse.quote(seg)}"
            try:
                self._request("PROPFIND", cur_url + "/", headers={"Depth": "0"})
            except urllib.error.HTTPError as e:
                if e.code in (404, 409):
                    try:
                        self._request("MKCOL", cur_url + "/")
                    except urllib.error.HTTPError as mk_err:
                        if mk_err.code not in (200, 201, 204, 405):
                            raise
                elif e.code not in (200, 207):
                    raise

    def test_connection(self, create_if_missing: bool = True) -> str:
        if not self.base_dav_url:
            raise ValueError("URL del servidor WebDAV vacía.")
        # Validar raíz DAV
        self._request("PROPFIND", self.base_dav_url + "/", headers={"Depth": "0"})
        if create_if_missing and self.remote_folder:
            self.ensure_folder()
            return f"Conectado a WebDAV y carpeta '/{self.remote_folder}' lista."
        return "Conexión WebDAV exitosa."

    def list_remote_files(self) -> dict:
        """Lista recursivamente archivos bajo remote_folder retornando {rel_path: {'mtime': float, 'size': int}}."""
        self.ensure_folder()
        root_url = self._build_url("") + "/"
        body = (
            '<?xml version="1.0" encoding="utf-8" ?>'
            '<d:propfind xmlns:d="DAV:">'
            '<d:prop><d:getlastmodified/><d:getcontentlength/><d:resourcetype/></d:prop>'
            '</d:propfind>'
        ).encode("utf-8")

        manifest = {}
        try:
            resp = self._request("PROPFIND", root_url, data=body, headers={"Depth": "infinity", "Content-Type": "application/xml"}, timeout=30)
            xml_bytes = resp.read()
        except urllib.error.HTTPError as e:
            if e.code == 403:
                # Algunos servidores deshabilitan Depth: infinity; recorrer nivel por nivel
                return self._list_recursive_depth1("")
            raise

        base_path_prefix = urllib.parse.urlparse(root_url).path.rstrip("/") + "/"
        tree = ET.fromstring(xml_bytes)
        for response in tree.findall(".//{DAV:}response"):
            href_el = response.find("{DAV:}href")
            if href_el is None or not href_el.text:
                continue
            href_path = urllib.parse.unquote(urllib.parse.urlparse(href_el.text).path)
            if not href_path.startswith(base_path_prefix):
                continue
            rel = href_path[len(base_path_prefix):].strip("/")
            if not rel:
                continue
            is_col = response.find(".//{DAV:}collection") is not None
            if is_col:
                continue
            lm_el = response.find(".//{DAV:}getlastmodified")
            cl_el = response.find(".//{DAV:}getcontentlength")
            mtime = 0.0
            if lm_el is not None and lm_el.text:
                try:
                    mtime = parsedate_to_datetime(lm_el.text).timestamp()
                except Exception:
                    pass
            size = int(cl_el.text) if (cl_el is not None and cl_el.text and cl_el.text.isdigit()) else 0
            manifest[rel] = {"mtime": mtime, "size": size}
        return manifest

    def _list_recursive_depth1(self, sub_dir: str) -> dict:
        manifest = {}
        url = self._build_url(sub_dir).rstrip("/") + "/"
        body = (
            '<?xml version="1.0" encoding="utf-8" ?>'
            '<d:propfind xmlns:d="DAV:">'
            '<d:prop><d:getlastmodified/><d:getcontentlength/><d:resourcetype/></d:prop>'
            '</d:propfind>'
        ).encode("utf-8")
        resp = self._request("PROPFIND", url, data=body, headers={"Depth": "1", "Content-Type": "application/xml"}, timeout=20)
        tree = ET.fromstring(resp.read())
        base_path_prefix = urllib.parse.urlparse(url).path.rstrip("/") + "/"
        for response in tree.findall(".//{DAV:}response"):
            href_el = response.find("{DAV:}href")
            if href_el is None or not href_el.text:
                continue
            href_path = urllib.parse.unquote(urllib.parse.urlparse(href_el.text).path)
            if href_path.rstrip("/") == base_path_prefix.rstrip("/"):
                continue
            name = href_path.rstrip("/").split("/")[-1]
            rel = f"{sub_dir}/{name}".strip("/")
            if response.find(".//{DAV:}collection") is not None:
                manifest.update(self._list_recursive_depth1(rel))
            else:
                lm_el = response.find(".//{DAV:}getlastmodified")
                cl_el = response.find(".//{DAV:}getcontentlength")
                mtime = 0.0
                if lm_el is not None and lm_el.text:
                    try:
                        mtime = parsedate_to_datetime(lm_el.text).timestamp()
                    except Exception:
                        pass
                size = int(cl_el.text) if (cl_el is not None and cl_el.text and cl_el.text.isdigit()) else 0
                manifest[rel] = {"mtime": mtime, "size": size}
        return manifest

    def upload_file(self, local_path: str, rel_path: str):
        parent_dir = os.path.dirname(rel_path).replace("\\", "/")
        if parent_dir:
            self.ensure_folder(parent_dir)
        with open(local_path, "rb") as f:
            data = f.read()
        url = self._build_url(rel_path)
        self._request("PUT", url, data=data, headers={"Content-Type": "application/octet-stream"}, timeout=45)

    def download_file(self, rel_path: str, local_path: str, remote_mtime: float = 0.0):
        url = self._build_url(rel_path)
        resp = self._request("GET", url, timeout=45)
        content = resp.read()
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        with open(local_path, "wb") as f:
            f.write(content)
        if remote_mtime > 0:
            try:
                os.utime(local_path, (remote_mtime, remote_mtime))
            except OSError:
                pass


# =============================================================================
# BACKEND CARPETA LOCAL SINCRONIZADA (Google Drive, OneDrive, Dropbox, MEGA, iCloud, Box)
# =============================================================================

class LocalMirrorCloudClient:
    """
    Sincroniza contra una carpeta local gestionada por el cliente oficial de la nube
    (Dropbox, MEGA, OneDrive, Google Drive, iCloud Drive, Box Drive) o punto de montaje.
    """

    def __init__(self, mirror_root: str, remote_folder: str):
        self.mirror_root = mirror_root.strip()
        self.remote_folder = remote_folder.strip("/").replace("\\", "/")
        self.target_dir = os.path.join(self.mirror_root, self.remote_folder) if self.remote_folder else self.mirror_root

    def test_connection(self, create_if_missing: bool = True) -> str:
        if not self.mirror_root or not os.path.isdir(self.mirror_root):
            raise FileNotFoundError(f"La carpeta base de la nube no existe: '{self.mirror_root}'")
        if create_if_missing and not os.path.exists(self.target_dir):
            os.makedirs(self.target_dir, exist_ok=True)
        return f"Carpeta de nube lista: {self.target_dir}"

    def list_remote_files(self) -> dict:
        if not os.path.exists(self.target_dir):
            os.makedirs(self.target_dir, exist_ok=True)
        return _scan_local_files(self.target_dir)

    def upload_file(self, local_path: str, rel_path: str):
        dest = os.path.join(self.target_dir, rel_path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(local_path, dest)

    def download_file(self, rel_path: str, local_path: str, remote_mtime: float = 0.0):
        src = os.path.join(self.target_dir, rel_path)
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        shutil.copy2(src, local_path)


# =============================================================================
# BACKEND DROPBOX API v2 (CON ACCESS TOKEN)
# =============================================================================

class DropboxAPIClient:
    """Cliente Dropbox API v2 usando Access Token."""

    def __init__(self, access_token: str, remote_folder: str):
        self.token = access_token.strip()
        rf = remote_folder.strip("/").replace("\\", "/")
        self.root_path = f"/{rf}" if rf else ""

    def _api_call(self, url: str, payload: dict):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode("utf-8"))

    def test_connection(self, create_if_missing: bool = True) -> str:
        acc = self._api_call("https://api.dropboxapi.com/2/users/get_current_account", None or {})
        if create_if_missing and self.root_path:
            try:
                self._api_call("https://api.dropboxapi.com/2/files/create_folder_v2", {"path": self.root_path, "autorename": False})
            except urllib.error.HTTPError:
                pass
        return f"Conectado a Dropbox ({acc.get('email', 'OK')}) — Carpeta: {self.root_path or '/'}"

    def list_remote_files(self) -> dict:
        manifest = {}
        try:
            res = self._api_call("https://api.dropboxapi.com/2/files/list_folder", {"path": self.root_path, "recursive": True})
        except urllib.error.HTTPError as e:
            if e.code == 409:
                return manifest
            raise
        while True:
            for entry in res.get("entries", []):
                if entry.get(".tag") != "file":
                    continue
                p_disp = entry.get("path_display", "")
                rel = p_disp[len(self.root_path):].lstrip("/") if self.root_path else p_disp.lstrip("/")
                if not rel:
                    continue
                mtime = 0.0
                if entry.get("client_modified"):
                    try:
                        from datetime import datetime
                        mtime = datetime.fromisoformat(entry["client_modified"].replace("Z", "+00:00")).timestamp()
                    except Exception:
                        pass
                manifest[rel] = {"mtime": mtime, "size": int(entry.get("size", 0))}
            if not res.get("has_more"):
                break
            res = self._api_call("https://api.dropboxapi.com/2/files/list_folder/continue", {"cursor": res.get("cursor")})
        return manifest

    def upload_file(self, local_path: str, rel_path: str):
        with open(local_path, "rb") as f:
            data = f.read()
        dest = f"{self.root_path}/{rel_path}".replace("//", "/")
        arg = json.dumps({"path": dest, "mode": "overwrite", "mute": True})
        req = urllib.request.Request(
            "https://content.dropboxapi.com/2/files/upload",
            data=data,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Dropbox-API-Arg": arg,
                "Content-Type": "application/octet-stream",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as r:
            r.read()

    def download_file(self, rel_path: str, local_path: str, remote_mtime: float = 0.0):
        src = f"{self.root_path}/{rel_path}".replace("//", "/")
        arg = json.dumps({"path": src})
        req = urllib.request.Request(
            "https://content.dropboxapi.com/2/files/download",
            headers={
                "Authorization": f"Bearer {self.token}",
                "Dropbox-API-Arg": arg,
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as r:
            content = r.read()
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        with open(local_path, "wb") as f:
            f.write(content)
        if remote_mtime > 0:
            try:
                os.utime(local_path, (remote_mtime, remote_mtime))
            except OSError:
                pass


# =============================================================================
# BACKEND SAMBA (SMB/CIFS) Y NFS (NETWORK FILE SYSTEM)
# =============================================================================

class SambaClient:
    """
    Cliente para servidores Samba (SMB/CIFS):
    - Soporta puntos de montaje locales (/mnt/..., /run/user/.../gvfs/..., \\\\srv\\recurso en Windows)
    - En Linux con //servidor/recurso o smb://servidor/recurso, detecta montaje GVFS/CIFS o usa smbclient.
    """

    def __init__(self, share_path: str, username: str, password: str, remote_folder: str):
        self.raw_share = share_path.strip()
        self.username = username.strip()
        self.password = password
        self.remote_folder = remote_folder.strip("/").replace("\\", "/")
        self._mounted_root = self._resolve_mounted_path()
        self._smb_unc = self._normalize_unc(self.raw_share)

    @staticmethod
    def _normalize_unc(path: str) -> str:
        p = path.strip()
        if p.startswith("smb://"):
            p = "//" + p[6:]
        return p.replace("\\", "/").rstrip("/")

    def _resolve_mounted_path(self) -> str:
        if self.raw_share and os.path.isdir(self.raw_share):
            return self.raw_share
        unc = self._normalize_unc(self.raw_share)
        if unc.startswith("//"):
            parts = [x for x in unc.split("/") if x]
            if len(parts) >= 2:
                srv, share = parts[0], parts[1]
                # Buscar en GVFS de usuario
                uid = os.getuid() if hasattr(os, "getuid") else 1000
                gvfs_dir = f"/run/user/{uid}/gvfs"
                if os.path.isdir(gvfs_dir):
                    for entry in os.listdir(gvfs_dir):
                        if f"server={srv}" in entry and f"share={share}" in entry:
                            cand = os.path.join(gvfs_dir, entry, *parts[2:])
                            if os.path.isdir(cand):
                                return cand
                # Buscar en /proc/mounts (cifs / smb3)
                if os.path.exists("/proc/mounts"):
                    try:
                        with open("/proc/mounts", "r", encoding="utf-8", errors="ignore") as f:
                            for line in f:
                                cols = line.split()
                                if len(cols) >= 3 and cols[2] in ("cifs", "smb3"):
                                    src = cols[0].replace("\\040", " ").rstrip("/")
                                    if src.lower() == f"//{srv}/{share}".lower():
                                        cand = os.path.join(cols[1].replace("\\040", " "), *parts[2:])
                                        if os.path.isdir(cand):
                                            return cand
                    except OSError:
                        pass
        return ""

    def _use_smbclient(self) -> bool:
        return (not self._mounted_root) and self._smb_unc.startswith("//") and (shutil.which("smbclient") is not None)

    def _run_smb(self, cmd_str: str) -> str:
        parts = [x for x in self._smb_unc.split("/") if x]
        service = f"//{parts[0]}/{parts[1]}"
        sub_prefix = "/".join(parts[2:])
        full_cmd_str = f"cd \"{sub_prefix}\"; {cmd_str}" if sub_prefix else cmd_str
        cmd = ["smbclient", service, "-c", full_cmd_str]
        if self.username:
            auth = f"{self.username}%{self.password}" if self.password else self.username
            cmd.extend(["-U", auth])
        else:
            cmd.append("-N")
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or res.stdout.strip() or "Error ejecutando smbclient")
        return res.stdout

    def test_connection(self, create_if_missing: bool = True) -> str:
        if self._mounted_root:
            target = os.path.join(self._mounted_root, self.remote_folder) if self.remote_folder else self._mounted_root
            if create_if_missing and not os.path.exists(target):
                os.makedirs(target, exist_ok=True)
            return f"Conectado a recurso Samba montado: {target}"
        if self._use_smbclient():
            if create_if_missing and self.remote_folder:
                cur = ""
                for seg in [s for s in self.remote_folder.split("/") if s]:
                    cur = f"{cur}/{seg}".strip("/")
                    try:
                        self._run_smb(f'mkdir "{cur}"')
                    except RuntimeError:
                        pass
            self._run_smb(f'ls "{self.remote_folder}/*"')
            return f"Conectado a Samba ({self._smb_unc}) — Carpeta: /{self.remote_folder}"
        raise RuntimeError(
            "No se encontró el recurso Samba montado ni 'smbclient' en el sistema.\n"
            "Monta el recurso en una carpeta local (ej. /mnt/samba) o instala smbclient."
        )

    def list_remote_files(self) -> dict:
        if self._mounted_root:
            target = os.path.join(self._mounted_root, self.remote_folder) if self.remote_folder else self._mounted_root
            os.makedirs(target, exist_ok=True)
            return _scan_local_files(target)
        return self._list_smbclient_recursive("")

    def _list_smbclient_recursive(self, sub_dir: str) -> dict:
        manifest = {}
        rel_base = f"{self.remote_folder}/{sub_dir}".strip("/")
        try:
            out = self._run_smb(f'cd "{rel_base}"; ls' if rel_base else "ls")
        except RuntimeError:
            return manifest
        for line in out.splitlines():
            line_s = line.strip()
            if not line_s or line_s.startswith(".") or "blocks of size" in line_s:
                continue
            # Formato típico smbclient: "  nombre   D   0  Sun Dec 20 ..." o "  nombre   A   1234  ..."
            parts = line_s.rsplit(None, 6)
            if len(parts) < 7:
                continue
            name, attr, size_str = parts[0].strip(), parts[1], parts[2]
            if name in (".", ".."):
                continue
            rel = f"{sub_dir}/{name}".strip("/")
            if "D" in attr:
                manifest.update(self._list_smbclient_recursive(rel))
            elif size_str.isdigit():
                manifest[rel] = {"mtime": time.time(), "size": int(size_str)}
        return manifest

    def upload_file(self, local_path: str, rel_path: str):
        if self._mounted_root:
            target = os.path.join(self._mounted_root, self.remote_folder) if self.remote_folder else self._mounted_root
            dest = os.path.join(target, rel_path)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(local_path, dest)
            return
        full_rel = f"{self.remote_folder}/{rel_path}".strip("/")
        parent_dir = os.path.dirname(full_rel).replace("\\", "/")
        if parent_dir:
            cur = ""
            for seg in parent_dir.split("/"):
                cur = f"{cur}/{seg}".strip("/")
                try:
                    self._run_smb(f'mkdir "{cur}"')
                except RuntimeError:
                    pass
        self._run_smb(f'put "{local_path}" "{full_rel}"')

    def download_file(self, rel_path: str, local_path: str, remote_mtime: float = 0.0):
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        if self._mounted_root:
            target = os.path.join(self._mounted_root, self.remote_folder) if self.remote_folder else self._mounted_root
            shutil.copy2(os.path.join(target, rel_path), local_path)
            return
        full_rel = f"{self.remote_folder}/{rel_path}".strip("/")
        self._run_smb(f'get "{full_rel}" "{local_path}"')


class NFSClient:
    """
    Cliente para servidores NFS (Network File System):
    Opera sobre el punto de montaje local o resuelve un export 'servidor:/ruta' montado en /proc/mounts.
    """

    def __init__(self, nfs_path: str, remote_folder: str):
        self.raw_path = nfs_path.strip()
        self.remote_folder = remote_folder.strip("/").replace("\\", "/")
        self.mount_root = self._resolve_nfs_mount()
        self.target_dir = os.path.join(self.mount_root, self.remote_folder) if (self.mount_root and self.remote_folder) else self.mount_root

    def _resolve_nfs_mount(self) -> str:
        if self.raw_path and os.path.isdir(self.raw_path):
            return self.raw_path
        if ":" in self.raw_path and os.path.exists("/proc/mounts"):
            target_export = self.raw_path.rstrip("/")
            try:
                with open("/proc/mounts", "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        cols = line.split()
                        if len(cols) >= 3 and cols[2].startswith("nfs"):
                            src = cols[0].replace("\\040", " ").rstrip("/")
                            if src == target_export:
                                mnt = cols[1].replace("\\040", " ")
                                if os.path.isdir(mnt):
                                    return mnt
            except OSError:
                pass
        return ""

    def test_connection(self, create_if_missing: bool = True) -> str:
        if not self.mount_root or not os.path.isdir(self.mount_root):
            raise RuntimeError(
                f"El recurso NFS '{self.raw_path}' no está montado localmente.\n"
                f"Móntalo primero en el sistema (ej: sudo mount -t nfs {self.raw_path} /mnt/nfs) "
                "y selecciona la carpeta montada."
            )
        if create_if_missing and self.target_dir and not os.path.exists(self.target_dir):
            os.makedirs(self.target_dir, exist_ok=True)
        return f"Conectado a recurso NFS: {self.target_dir}"

    def list_remote_files(self) -> dict:
        if not self.target_dir:
            raise RuntimeError("Punto de montaje NFS no disponible.")
        os.makedirs(self.target_dir, exist_ok=True)
        return _scan_local_files(self.target_dir)

    def upload_file(self, local_path: str, rel_path: str):
        dest = os.path.join(self.target_dir, rel_path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(local_path, dest)

    def download_file(self, rel_path: str, local_path: str, remote_mtime: float = 0.0):
        src = os.path.join(self.target_dir, rel_path)
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        shutil.copy2(src, local_path)


# =============================================================================
# BACKEND RCLONE (OPCIONAL PARA GOOGLE DRIVE, ONEDRIVE, MEGA, ICLOUD, BOX)
# =============================================================================

def has_rclone() -> bool:
    return shutil.which("rclone") is not None


def run_rclone_sync(mode: str, rclone_target: str, agenda_path: str) -> tuple:
    """Ejecuta rclone copy/bisync hacia un remoto configurado (ej. 'gdrive:VitoOrganizer')."""
    if not has_rclone():
        return False, "rclone no está instalado en el sistema."
    if mode == "upload":
        cmd = ["rclone", "copy", agenda_path, rclone_target, "--update"]
    elif mode == "download":
        os.makedirs(agenda_path, exist_ok=True)
        cmd = ["rclone", "copy", rclone_target, agenda_path, "--update"]
    else:
        # Bidireccional seguro: copiar nuevos/modificados en ambos sentidos
        os.makedirs(agenda_path, exist_ok=True)
        r1 = subprocess.run(["rclone", "copy", agenda_path, rclone_target, "--update"], capture_output=True, text=True)
        if r1.returncode != 0:
            return False, r1.stderr or "Error subiendo con rclone"
        r2 = subprocess.run(["rclone", "copy", rclone_target, agenda_path, "--update"], capture_output=True, text=True)
        if r2.returncode != 0:
            return False, r2.stderr or "Error descargando con rclone"
        return True, f"Sincronización bidireccional rclone completada con '{rclone_target}'."

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return False, res.stderr or "Error ejecutando rclone."
    return True, f"Operación rclone ({mode}) completada con '{rclone_target}'."


# =============================================================================
# HILO DE SINCRONIZACIÓN EN LA NUBE
# =============================================================================

def create_cloud_client(cfg: dict):
    """Fábrica del cliente de nube según proveedor y modo de conexión."""
    provider = cfg.get("provider", CLOUD_PROVIDERS[0])
    conn_mode = cfg.get("conn_mode", "webdav")  # 'webdav', 'token', 'local_folder', 'rclone'
    remote_folder = cfg.get("remote_folder", "VitoOrganizer")

    if provider.startswith("ownCloud") or (provider == "Box" and conn_mode == "webdav"):
        url = cfg.get("server_url", "").strip()
        if provider == "Box" and not url:
            url = "https://dav.box.com/dav"
        return WebDAVClient(url, cfg.get("username", ""), cfg.get("password", ""), remote_folder)

    if provider.startswith("Samba"):
        share = cfg.get("local_cloud_dir", "").strip() or cfg.get("server_url", "").strip()
        return SambaClient(share, cfg.get("username", ""), cfg.get("password", ""), remote_folder)

    if provider.startswith("NFS"):
        nfs_p = cfg.get("local_cloud_dir", "").strip() or cfg.get("server_url", "").strip()
        return NFSClient(nfs_p, remote_folder)

    if provider == "Dropbox" and conn_mode == "token":
        return DropboxAPIClient(cfg.get("token", ""), remote_folder)

    if conn_mode == "local_folder":
        return LocalMirrorCloudClient(cfg.get("local_cloud_dir", ""), remote_folder)

    return None


class CloudSyncWorkerThread(QThread):
    """Hilo de sincronización en la nube (Subir Todo, Descargar Todo, Bidireccional)."""
    progress = pyqtSignal(int, str)
    finished_sync = pyqtSignal(bool, str)

    def __init__(self, mode: str, cfg: dict, agenda_path: str):
        super().__init__()
        self.mode = mode  # 'upload_all', 'download_all', 'bidirectional'
        self.cfg = dict(cfg)
        self.agenda_path = agenda_path

    def run(self):
        try:
            conn_mode = self.cfg.get("conn_mode", "webdav")
            if conn_mode == "rclone":
                self.progress.emit(20, "Sincronizando mediante rclone...")
                rc_mode = "upload" if self.mode == "upload_all" else ("download" if self.mode == "download_all" else "bidirectional")
                target = self.cfg.get("rclone_remote", "").strip()
                ok, msg = run_rclone_sync(rc_mode, target, self.agenda_path)
                self.progress.emit(100 if ok else 0, msg)
                self.finished_sync.emit(ok, msg)
                return

            client = create_cloud_client(self.cfg)
            if client is None:
                self.finished_sync.emit(False, "Configuración de proveedor no válida o incompleta.")
                return

            self.progress.emit(5, "Conectando con el servidor en la nube...")
            client.test_connection(create_if_missing=True)

            self.progress.emit(15, "Obteniendo listado de archivos remotos...")
            remote_manifest = client.list_remote_files()

            self.progress.emit(30, "Analizando archivos locales de la agenda...")
            os.makedirs(self.agenda_path, exist_ok=True)
            local_manifest = _scan_local_files(self.agenda_path)

            to_upload = []
            to_download = []
            all_files = set(local_manifest.keys()) | set(remote_manifest.keys())

            for rel in sorted(all_files):
                loc = local_manifest.get(rel)
                rem = remote_manifest.get(rel)
                if self.mode == "upload_all":
                    if loc:
                        if not rem or loc["mtime"] > rem["mtime"] + 1.5 or loc["size"] != rem["size"]:
                            to_upload.append(rel)
                elif self.mode == "download_all":
                    if rem:
                        if not loc or rem["mtime"] > loc["mtime"] + 1.5 or loc["size"] != rem["size"]:
                            to_download.append(rel)
                else:  # bidirectional
                    if loc and not rem:
                        to_upload.append(rel)
                    elif rem and not loc:
                        to_download.append(rel)
                    elif loc and rem:
                        if loc["mtime"] > rem["mtime"] + 1.5:
                            to_upload.append(rel)
                        elif rem["mtime"] > loc["mtime"] + 1.5:
                            to_download.append(rel)

            total = len(to_upload) + len(to_download)
            if total == 0:
                self.progress.emit(100, "Todo está sincronizado al día.")
                self.finished_sync.emit(True, "La agenda y la carpeta en la nube ya están sincronizadas.")
                return

            done = 0
            for rel in to_download:
                self.progress.emit(30 + int((done / total) * 65), f"Descargando {rel}...")
                loc_p = os.path.join(self.agenda_path, rel)
                client.download_file(rel, loc_p, remote_manifest[rel].get("mtime", 0.0))
                done += 1

            for rel in to_upload:
                self.progress.emit(30 + int((done / total) * 65), f"Subiendo {rel}...")
                loc_p = os.path.join(self.agenda_path, rel)
                client.upload_file(loc_p, rel)
                done += 1

            self.progress.emit(100, "Sincronización en la nube completada.")
            self.finished_sync.emit(
                True,
                f"Sincronización en la nube completada:\n"
                f"- {len(to_download)} archivo(s) descargado(s).\n"
                f"- {len(to_upload)} archivo(s) subido(s)."
            )
        except Exception as e:
            self.finished_sync.emit(False, f"Error en sincronización en la nube:\n{e}")
