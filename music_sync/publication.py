"""Registre privé de la bibliothèque, sous le verrou commun des sources."""
from contextlib import closing, contextmanager
from dataclasses import dataclass, replace
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
from uuid import uuid4

from . import sources, sync
from .config import is_link
from .state import valid_journal


class RegistryError(Exception):
    pass


class Collision(Exception):
    pass


SCHEMA = "CREATE TABLE records (name TEXT PRIMARY KEY, value TEXT NOT NULL, checksum TEXT NOT NULL)"


def same_device(left, right):
    return left.stat().st_dev == right.stat().st_dev


def filename(title, alias):
    suffix = f" - {alias}.m4a"
    base = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", title).rstrip(". ")
    if re.match(r"^(CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³]) *(?:\.|$)", base, re.I):
        base = "_" + base
    budget = 2 * (150 - len(suffix))
    base = base.encode("utf-16-le")[:budget].decode("utf-16-le", errors="ignore").rstrip(". ")
    return (base or "Sans titre") + suffix


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def identity(info):
    return f"{info.st_dev}:{info.st_ino}"


def checksum(name, value):
    return hashlib.sha256((name + "\0" + value).encode()).hexdigest()


@dataclass(frozen=True)
class Copy:
    alias: str
    filename: str
    revision: int = 0
    file_id: str | None = None
    digest: str | None = None
    inputs: str | None = None

    def __post_init__(self):
        if (not re.fullmatch("[0-9a-f]{32}", self.alias)
                or not self.filename.endswith(f" - {self.alias}.m4a")
                or any(c in self.filename for c in "/\\:\0")
                or type(self.revision) is not int or self.revision < 0
                or (self.revision == 0 and any(x is not None for x in
                                              (self.file_id, self.digest, self.inputs)))
                or (self.revision and not all((self.file_id, self.digest, self.inputs)))):
            raise RegistryError


class Registry:
    def __init__(self, db, library, stage):
        self.db = db
        self.library = library
        self.stage = stage
        self.copies = {}
        self.pending = None
        self.tracking = None
        folders = None
        for name, value, check in db.execute("SELECT * FROM records"):
            if checksum(name, value) != check:
                raise RegistryError
            record, = json.loads(value)
            if name == "folders":
                folders = record
            elif name == "tracking":
                record["reference"] = set(record["reference"])
                record["proposed"] = set(record["proposed"])
                record["absences"] = {k: tuple(v) for k, v in record["absences"].items()}
                if record["challenge"]:
                    record["challenge"]["losses"] = set(record["challenge"]["losses"])
                    record["challenge"] = sync.Approval(**record["challenge"])
                self.tracking = sync.Tracking(**record)
            elif name == "pending":
                self.pending = record
            elif re.fullmatch(r"v-(?:[0-9a-f]{2})+", name):
                self.copies[name] = Copy(**record)
            else:
                raise RegistryError
        if (folders != [identity(library.stat()), identity(stage.stat())]
                or self.tracking is None or (self.copies and not self.tracking.playlist_id)
                or len({c.alias for c in self.copies.values()}) != len(self.copies)):
            raise RegistryError

    def save_tracking(self, tracking):
        with self.db:
            save(self.db, "tracking", tracking)
        self.tracking = tracking

    def status(self, copy):
        path = self.library / copy.filename
        try:
            info = path.lstat()
        except FileNotFoundError:
            return None
        if (not is_link(info) and stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and identity(info) == copy.file_id and digest(path) == copy.digest):
            return "managed"
        return "protected"

    def inventory(self):
        return {key: status for key, copy in self.copies.items()
                if (status := self.status(copy))}


    def clear_pending(self):
        with self.db:
            self.db.execute("DELETE FROM records WHERE name='pending'")
        self.pending = None

    def finish(self, video, copy):
        with self.db:
            save(self.db, video, copy)
            self.db.execute("DELETE FROM records WHERE name='pending'")
        self.copies[video] = copy
        self.pending = None

    def recover(self):
        pending = self.pending
        if pending:
            video = pending["video"]
            copy = self.copies[video]
            if (pending["operation"] not in ("create", "replace")
                    or not re.fullmatch(r"[a-f0-9]{32}\.part", pending["name"])):
                raise RegistryError
            temp = self.stage / pending["name"]
            target = self.library / copy.filename
            exists = os.path.lexists(temp)
            if exists:
                info = temp.lstat()
                if (is_link(info) or not stat.S_ISREG(info.st_mode)
                        or identity(info) != pending["file_id"]
                        or (pending["digest"] and digest(temp) != pending["digest"])):
                    raise RegistryError
            exposed = False
            if os.path.lexists(target):
                dst = target.lstat()
                exposed = (not is_link(dst) and stat.S_ISREG(dst.st_mode)
                           and identity(dst) == pending["file_id"])
            if exposed:
                if (dst.st_nlink != 1 + int(exists) or not pending["digest"]
                        or digest(target) != pending["digest"]
                        or (exists and pending["operation"] != "create")):
                    raise RegistryError
            elif (exists and info.st_nlink != 1) or self.status(copy) != (
                    None if pending["operation"] == "create" else "managed"):
                raise RegistryError
            if exists:
                temp.unlink()
            if exposed:
                self.finish(video, Copy(copy.alias, copy.filename, copy.revision + 1,
                                        pending["file_id"], pending["digest"], pending["inputs"]))
            else:
                self.clear_pending()
        if any(self.stage.iterdir()):
            raise RegistryError

    def publish(self, video, title, inputs, produce, replacement=None):
        if self.pending is not None:
            raise RegistryError
        copy = self.copies.get(video)
        if replacement:
            if (not copy or replacement != (copy.alias, copy.revision)
                    or self.status(copy) != "managed"):
                raise Collision
            if copy.inputs == inputs:
                self.finish(video, replace(copy, revision=copy.revision + 1))
                return "identical"
        elif copy is None:
            alias = uuid4().hex
            copy = Copy(alias, filename(title, alias))
        target = self.library / copy.filename
        if not replacement and any(p.name.casefold() == copy.filename.casefold()
                                   for p in self.library.iterdir()):
            raise Collision
        temp = self.stage / (uuid4().hex + ".part")
        temp.touch(mode=0o600, exist_ok=False)
        pending = dict(video=video, operation="replace" if replacement else "create",
                       name=temp.name, inputs=inputs,
                       file_id=identity(temp.lstat()), digest=None)
        with self.db:
            save(self.db, video, copy)
            save(self.db, "pending", pending)
        self.copies[video] = copy
        self.pending = pending
        try:
            produce(temp)
            if identity(sources.checked_path(temp)) != pending["file_id"]:
                raise RegistryError
            pending["digest"] = digest(temp)
            with self.db:
                save(self.db, "pending", pending)
        except Exception:
            self.recover()
            raise
        # L'intention enregistrée doit encore décrire le fichier à exposer.
        if (identity(sources.checked_path(temp)) != pending["file_id"]
                or digest(temp) != pending["digest"]):
            raise RegistryError
        try:
            if replacement:
                if self.status(copy) != "managed":
                    raise Collision
                if pending["digest"] == copy.digest:
                    temp.unlink()
                    self.finish(video, replace(copy, inputs=inputs, revision=copy.revision + 1))
                    return "identical"
                os.replace(temp, target)
            else:
                os.link(temp, target)
        except (FileExistsError, Collision):
            if identity(sources.checked_path(temp)) != pending["file_id"]:
                raise RegistryError
            temp.unlink()
            self.clear_pending()
            raise Collision from None
        except OSError:
            self.recover()
            raise
        self.recover()
        return "replaced" if replacement else "created"


def save(db, name, record):
    value = sync.canonical(record)
    db.execute("INSERT OR REPLACE INTO records VALUES (?,?,?)",
               (name, value, checksum(name, value)))


@contextmanager
def registry(env, params):
    library = Path(env.get("MUSIC_SYNC_LIBRARY_DIR", ""))
    stage = Path(env.get("MUSIC_SYNC_STAGING_DIR", ""))
    for folder in (library, stage):
        if not folder.is_absolute() or folder.drive.startswith("\\\\") or ".." in folder.parts:
            raise ValueError("configuration")
        sources.checked_path(folder, directory=True)
        for other in (params.root, params.table, params.directory):
            if folder.is_relative_to(other) or other.is_relative_to(folder):
                raise ValueError("configuration")
    if (library.is_relative_to(stage) or stage.is_relative_to(library)
            or not same_device(library, stage)):
        raise ValueError("configuration")

    path = params.directory / "audio.sqlite3"
    try:
        fresh = not os.path.lexists(path)
        if not fresh:
            info = sources.checked_path(path)
            with path.open("rb") as stream:
                header = stream.read(72)
            if header[18:20] != b"\x01\x01" or header[68:72] != b"MSAU":
                raise RegistryError
        for suffix in ("-journal", "-wal", "-shm"):
            extra = path.with_name(path.name + suffix)
            if os.path.lexists(extra):
                if (fresh or suffix != "-journal"
                        or not valid_journal(extra, header, info.st_size)):
                    raise RegistryError
        if fresh:
            if any(library.iterdir()) or any(stage.iterdir()):
                raise RegistryError
            path.touch(mode=0o600, exist_ok=False)
    except (ValueError, OSError):
        raise RegistryError from None

    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        if fresh:
            with db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("PRAGMA application_id=0x4D534155")
                db.execute("PRAGMA user_version=1")
                db.execute(SCHEMA)
                save(db, "folders", [identity(library.stat()), identity(stage.stat())])
                save(db, "tracking", sync.Tracking())
        if (db.execute("PRAGMA user_version").fetchone() != (1,)
                or db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                or db.execute("SELECT sql FROM sqlite_schema WHERE sql IS NOT NULL").fetchall()
                != [(SCHEMA,)]):
            raise RegistryError
        try:
            store = Registry(db, library, stage)
            store.recover()
        except (ValueError, KeyError, TypeError, AttributeError):
            raise RegistryError from None
        yield store
