#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monitor em tempo real da pasta Mestrado_2026_2028/ usando inotify nativo do kernel Linux.

Sempre que qualquer arquivo ou subpasta for criado, modificado, renomeado ou movido
dentro de Mestrado_2026_2028/, aguarda DEBOUNCE_SECS (5 s) de estabilidade e dispara
scripts/sync_gdrive_mestrado.sh para enviar as alterações ao Google Drive.
Também executa uma verificação de segurança periódica (a cada 15 min) para recuperar
alterações ocorridas enquanto o computador estava sem internet.
"""
from __future__ import annotations

import ctypes
import ctypes.util
import os
import select
import signal
import struct
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WATCH_DIR = ROOT / "Mestrado_2026_2028"
PROJECT_WATCH_DIRS = [
    WATCH_DIR,
    ROOT / "scripts",
    ROOT / "dissertacao_frotas" / "src",
    ROOT / "dissertacao_frotas" / "resultados" / "logs",
    ROOT / "relatorios" / "principais",
    ROOT / "overleaf_dissertacao_udesc",
    ROOT / "Metodologia de Pesquisa",
    ROOT / "revisao_sistematica",
    ROOT / "docs",
    ROOT / "tests",
    ROOT / "public-fleet-prescriptive-analytics" / "scripts",
    ROOT / "public-fleet-prescriptive-analytics" / "tests",
]
PYTHON_BIN = ROOT / ".venv" / "bin" / "python"
SYNC_LOCAL_SCRIPT = ROOT / "scripts" / "sincronizar_mestrado_2026_2028.py"
SYNC_SCRIPT = ROOT / "scripts" / "sync_gdrive_mestrado.sh"
SYNC_GITHUB_SCRIPT = ROOT / "scripts" / "sync_github_projeto.sh"
LOG_FILE = ROOT / "logs" / "sync_gdrive_mestrado.log"

DEBOUNCE_SECS = 15.0
PERIODIC_SYNC_SECS = 900.0  # 15 minutos

# Máscaras inotify (Linux)
IN_CLOSE_WRITE = 0x00000008
IN_MOVED_FROM = 0x00000040
IN_MOVED_TO = 0x00000080
IN_CREATE = 0x00000100
IN_DELETE = 0x00000200
IN_DELETE_SELF = 0x00000400
IN_MOVE_SELF = 0x00000800
IN_ISDIR = 0x40000000
WATCH_MASK = IN_CLOSE_WRITE | IN_MOVED_FROM | IN_MOVED_TO | IN_CREATE | IN_DELETE

EVENT_HEADER = struct.Struct("iIII")
RUNNING = True


def log(msg: str) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [watcher] {msg}"
    print(line, flush=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def _stop(_sig, _frame) -> None:
    global RUNNING
    RUNNING = False


class InotifyWatcher:
    def __init__(self) -> None:
        libc_name = ctypes.util.find_library("c") or "libc.so.6"
        self.libc = ctypes.CDLL(libc_name, use_errno=True)
        self.fd = self.libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
        if self.fd < 0:
            err = ctypes.get_errno()
            raise OSError(err, os.strerror(err))
        self.wd_to_path: dict[int, Path] = {}
        self.path_to_wd: dict[Path, int] = {}

    def add_tree(self, root: Path) -> None:
        if not root.exists():
            return
        for dp, _dn, _fn in os.walk(root):
            self.add_dir(Path(dp))

    def add_dir(self, path: Path) -> None:
        if path in self.path_to_wd or not path.is_dir():
            return
        wd = self.libc.inotify_add_watch(self.fd, os.fsencode(str(path)), WATCH_MASK)
        if wd >= 0:
            self.wd_to_path[wd] = path
            self.path_to_wd[path] = wd

    def read_events(self) -> list[tuple[int, Path | None, str]]:
        events: list[tuple[int, Path | None, str]] = []
        try:
            buf = os.read(self.fd, 65536)
        except BlockingIOError:
            return events
        offset = 0
        while offset + EVENT_HEADER.size <= len(buf):
            wd, mask, _cookie, length = EVENT_HEADER.unpack_from(buf, offset)
            offset += EVENT_HEADER.size
            raw_name = buf[offset : offset + length]
            offset += length
            name = raw_name.split(b"\x00", 1)[0].decode("utf-8", errors="replace")
            base = self.wd_to_path.get(wd)
            events.append((mask, base, name))
            if (mask & IN_ISDIR) and (mask & (IN_CREATE | IN_MOVED_TO)) and base and name:
                self.add_tree(base / name)
        return events

    def close(self) -> None:
        if self.fd >= 0:
            os.close(self.fd)
            self.fd = -1


def ignorar_evento(name: str) -> bool:
    if not name:
        return False
    return (
        name.startswith(".~lock.")
        or name.startswith("~$")
        or name.endswith(".tmp")
        or name.endswith(".part")
        or name.endswith(".pyc")
        or name == "__pycache__"
        or name.endswith(".log")
        or name.endswith(".lock")
    )


def executar_sync(motivo: str) -> None:
    log(f"Disparando sincronização completa ({motivo})...")
    py = str(PYTHON_BIN) if PYTHON_BIN.exists() else sys.executable
    if SYNC_LOCAL_SCRIPT.exists():
        subprocess.run([py, str(SYNC_LOCAL_SCRIPT)], check=False)

    rc_drive = subprocess.run(["bash", str(SYNC_SCRIPT)], check=False).returncode
    if rc_drive == 0:
        log("Sincronização com Google Drive finalizada (OK).")
    else:
        log(f"AVISO: Google Drive retornou código {rc_drive} (tentará novamente no próximo ciclo).")

    if SYNC_GITHUB_SCRIPT.exists():
        rc_git = subprocess.run(["bash", str(SYNC_GITHUB_SCRIPT)], check=False).returncode
        if rc_git == 0:
            log("Sincronização com GitHub finalizada (OK).")
        else:
            log(f"AVISO: GitHub retornou código {rc_git} (tentará novamente no próximo ciclo).")


def main() -> int:
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)

    if not WATCH_DIR.is_dir():
        log(f"ERRO: diretório inexistente: {WATCH_DIR}")
        return 1

    watcher = InotifyWatcher()
    for d in PROJECT_WATCH_DIRS:
        if d.is_dir():
            watcher.add_tree(d)
    log(f"Monitorando projeto + {WATCH_DIR.name} ({len(watcher.wd_to_path)} pastas observadas; Drive + GitHub).")

    # Sincronização inicial ao subir o serviço
    executar_sync("inicialização")
    last_sync = time.monotonic()
    pending_since: float | None = None
    last_event_desc = ""

    try:
        while RUNNING:
            now = time.monotonic()
            timeout = 1.0
            if pending_since is not None:
                rem = DEBOUNCE_SECS - (now - pending_since)
                timeout = max(0.1, min(1.0, rem))

            ready, _, _ = select.select([watcher.fd], [], [], timeout)
            if ready:
                for _mask, base, name in watcher.read_events():
                    if ignorar_evento(name):
                        continue
                    pending_since = time.monotonic()
                    rel = (base / name).relative_to(ROOT) if (base and name) else Path(".")
                    last_event_desc = str(rel)

            now = time.monotonic()
            if pending_since is not None and (now - pending_since) >= DEBOUNCE_SECS:
                executar_sync(f"alteração detectada em {last_event_desc}")
                pending_since = None
                last_sync = time.monotonic()
            elif (now - last_sync) >= PERIODIC_SYNC_SECS:
                executar_sync("verificação periódica de 15 min")
                last_sync = time.monotonic()
    finally:
        watcher.close()
        log("Monitor encerrado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
