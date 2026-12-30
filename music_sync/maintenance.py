"""Inventaire à froid et rattachement d’une copie restaurée hors ligne."""
from dataclasses import replace
import json
import os
from pathlib import Path

from . import playlist, publication, sources


def inventory(store, db_path):
    entries = []
    paths = {"audio.sqlite3": db_path}
    for copy in store.copies.values():
        if copy.revision:
            paths["published/" + copy.filename] = store.library / copy.filename
    for name, path in sorted(paths.items()):
        info = sources.checked_path(path)
        entries.append(dict(path=name, size=info.st_size, digest=publication.digest(path)))
    return {"version": 1, "entries": entries}


def maintain(env, params, store, restore):
    directory = Path(env.get("MUSIC_SYNC_MAINTENANCE_DIR", "/maintenance"))
    if not directory.is_absolute() or ".." in directory.parts:
        raise ValueError
    sources.checked_path(directory, directory=True)
    for folder in (store.stage, store.library, params.directory, params.root, params.table):
        if folder.is_relative_to(directory) or directory.is_relative_to(folder):
            raise ValueError
    db_path = params.directory / "audio.sqlite3"
    manifest = directory / "manifest.json"
    if store.removals or store.pending:
        raise publication.RegistryError
    if not restore:
        if any(directory.iterdir()):
            raise ValueError
        data = inventory(store, db_path)
        with os.fdopen(os.open(manifest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
                       "w", encoding="utf-8") as stream:
            json.dump(data, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        return

    # Les chemins lus ne sont jamais ouverts. Seuls ceux du registre vérifié le sont.
    sources.checked_path(manifest)
    data = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=playlist.unique_fields)
    if (not isinstance(data, dict) or type(data.get("version")) is not int
            or data != inventory(store, db_path)):
        raise publication.RegistryError
    updated = {}
    for video, copy in store.copies.items():
        if not copy.revision:
            continue
        path = store.library / copy.filename
        new = replace(copy, file_id=publication.identity(sources.checked_path(path)))
        if store.status(new) != "managed":
            raise publication.RegistryError
        updated[video] = new
    store.copies.update(updated)
    store.policy = publication.Policy()
    store.check()
    tracking = replace(store.tracking, absences={}, proposed=set(), challenge=None,
                       reference=store.tracking.reference | set(updated))
    with store.db:
        publication.save(store.db, "folders", [publication.identity(p.stat())
                                               for p in (store.library, store.stage)])
        for video, copy in updated.items():
            publication.save(store.db, video, copy)
        publication.save(store.db, "tracking", tracking)
        publication.save(store.db, "policy", store.policy)
        publication.Registry(store.db, store.library, store.stage).check()
