from contextlib import closing
import json
import sqlite3
import stat
import struct

from .config import is_link, settings
from .sync import Approval, Entry, Inventory, Reading, Report, Session, canonical


SCHEMA = """CREATE TABLE cycles (
    cycle_id TEXT PRIMARY KEY NOT NULL,
    inputs TEXT NOT NULL,
    result TEXT NOT NULL
)"""


def create(directory):
    """Initialiser explicitement le dossier privé vierge du scénario."""
    folder, _ = settings({"MUSIC_SYNC_STATE_DIR": str(directory)})
    if any(folder.iterdir()):
        raise ValueError("directory")
    path = folder / "tracking.sqlite3"
    path.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("PRAGMA application_id=0x4D535452")
        db.execute("PRAGMA user_version=1")
        db.execute(SCHEMA)


def restore(db):
    # shortcut: relecture intégrale des petits scénarios, revoir avant un suivi permanent.
    session = Session()
    for key, inputs, result in db.execute("SELECT cycle_id, inputs, result FROM cycles ORDER BY rowid"):
        data, inventory, interval, approval = json.loads(inputs)
        data["entries"] = tuple(Entry(**entry) for entry in data["entries"])
        inventory["sources"] = set(inventory["sources"])
        if approval is not None:
            approval["losses"] = set(approval["losses"])
            approval = Approval(**approval)
        report = session.step(Reading(**data), Inventory(**inventory), interval, approval)
        if (key != data["cycle_id"] or session.history.get(key) != inputs
                or canonical(report, session.tracking) != result):
            raise ValueError("invalid_state")
    return session


def record(directory, reading, inventory, interval_seconds=None, approval=None):
    """Enregistrer un cycle fictif sans jamais créer de base de secours."""
    try:
        folder, _ = settings({"MUSIC_SYNC_STATE_DIR": str(directory)})
        path = folder / "tracking.sqlite3"
        info = path.lstat()
        if is_link(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            return Report("storage")
        with path.open("rb") as stream:
            header = stream.read(72)
            if header[18:20] != b"\x01\x01" or header[68:72] != b"MSTR":
                return Report("storage")
        # SQLite peut laisser son journal de restauration après un arrêt brutal.
        for other in folder.iterdir():
            if other == path:
                continue
            extra = other.lstat()
            if (other.name != "tracking.sqlite3-journal" or is_link(extra)
                    or not stat.S_ISREG(extra.st_mode) or extra.st_nlink != 1):
                return Report("storage")
            with other.open("rb") as stream:
                journal = stream.read(28)
            if len(journal) != 28:
                return Report("storage")
            magic, count, pages, sector, size = struct.unpack(">8sI4xIII", journal)
            page_size = int.from_bytes(header[16:18], "big")
            if (magic not in (bytes(8), bytes.fromhex("d9d505f920a163d7"))
                    or size != (65536 if page_size == 1 else page_size)
                    or not 512 <= sector <= 65536 or sector.bit_count() != 1
                    or not 0 < pages * size <= info.st_size
                    or extra.st_size < sector + (size + 8) * (1 if count == 0xFFFFFFFF else max(1, count))):
                return Report("storage")
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            size = db.execute("PRAGMA page_size").fetchone()[0]
            pages = db.execute("PRAGMA page_count").fetchone()[0]
            if (path.stat().st_size != pages * size
                    or db.execute("PRAGMA application_id").fetchone() != (0x4D535452,)
                    or db.execute("PRAGMA user_version").fetchone() != (1,)
                    or db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                    or db.execute("SELECT sql FROM sqlite_schema WHERE sql IS NOT NULL").fetchall()
                    != [(SCHEMA,)]):
                return Report("storage")
            session = restore(db)
            report = session.step(reading, inventory, interval_seconds, approval)
            if report.reason not in ("already_seen", "conflict"):
                db.execute("INSERT INTO cycles VALUES (?, ?, ?)", (
                    reading.cycle_id, session.history[reading.cycle_id],
                    canonical(report, session.tracking),
                ))
            return report
    except (OSError, sqlite3.Error, KeyError, TypeError, ValueError, RecursionError):
        return Report("storage")
