from contextlib import closing
import os
from pathlib import Path
import sqlite3
import stat
import struct
import tempfile

from .config import is_link


def valid_journal(path, header, database_size):
    """Reconnaître un journal de restauration avant que SQLite puisse le supprimer."""
    info = path.lstat()
    if is_link(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        return False
    with path.open("rb") as stream:
        journal = stream.read(28)
    if len(journal) != 28:
        return False
    magic, count, pages, sector, size = struct.unpack(">8sI4xIII", journal)
    page_size = int.from_bytes(header[16:18], "big")
    records = 1 if count == 0xFFFFFFFF else max(1, count)
    return (magic in (bytes(8), bytes.fromhex("d9d505f920a163d7"))
            and size == (65536 if page_size == 1 else page_size)
            and 512 <= sector <= 65536 and sector.bit_count() == 1
            and 0 < pages * size <= database_size
            and info.st_size >= sector + (size + 8) * records)


def validate(path):
    info = path.lstat()
    if is_link(info) or not stat.S_ISREG(info.st_mode):
        return "invalid_state"
    # Écarter le mode WAL avant que SQLite puisse créer des fichiers annexes.
    with path.open("rb") as stream:
        if stream.read(20)[18:20] != b"\x01\x01":
            return "invalid_state"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0)) as db:
        db.execute("BEGIN")
        page_size = db.execute("PRAGMA page_size").fetchone()[0]
        page_count = db.execute("PRAGMA page_count").fetchone()[0]
        if info.st_size != page_size * page_count:
            return "invalid_state"
        if (db.execute("PRAGMA application_id").fetchone() == (0x4D53594E,)
                and db.execute("PRAGMA user_version").fetchone() == (1,)
                and db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                and db.execute("SELECT 1 FROM sqlite_schema LIMIT 1").fetchone() is None):
            return "ready"
    return "invalid_state"


def initialize(directory):
    path = directory / "state.sqlite3"
    try:
        for suffix in ("-journal", "-wal", "-shm"):
            try:
                Path(str(path) + suffix).lstat()
            except FileNotFoundError:
                continue
            return "invalid_state"
        try:
            path.lstat()
        except FileNotFoundError:
            pass
        else:
            return validate(path)

        with tempfile.NamedTemporaryFile(dir=directory, suffix=".sqlite3", delete=False) as file:
            temp = Path(file.name)
        try:
            with closing(sqlite3.connect(temp)) as db, db:
                db.execute("BEGIN")
                db.execute("PRAGMA application_id=0x4D53594E")
                db.execute("PRAGMA user_version=1")
            if validate(temp) != "ready":
                return "storage"
            os.link(temp, path)
            return "created"
        finally:
            temp.unlink()
    except OSError:
        return "storage"
    except sqlite3.Error as error:
        if getattr(error, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_NOTADB, sqlite3.SQLITE_CORRUPT):
            return "invalid_state"
        return "storage"
