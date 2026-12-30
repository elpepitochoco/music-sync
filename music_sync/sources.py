from collections import Counter
from contextlib import contextmanager
import csv
from dataclasses import dataclass
import errno
import os
from pathlib import Path, PureWindowsPath
import stat
import sys
import time

from . import playlist, sync
from .config import is_link, settings


def checked_path(path, *, directory=False):
    for parent in reversed(path.parents):
        info = parent.lstat()
        if is_link(info) or not stat.S_ISDIR(info.st_mode):
            raise ValueError("unsafe")
    info = path.lstat()
    if is_link(info) or not (stat.S_ISDIR(info.st_mode) if directory else
                            stat.S_ISREG(info.st_mode) and info.st_nlink == 1):
        raise ValueError("unsafe")
    return info


def directory_matches(path, wanted):
    # Keep only requested spellings, including case mismatches for diagnostics.
    folded = {name.casefold() for name in wanted}
    exact, similar = set(), set()
    with os.scandir(path) as entries:
        for entry in entries:
            if entry.name in wanted:
                exact.add(entry.name)
            elif entry.name.casefold() in folded:
                similar.add(entry.name.casefold())
    similar.update(name.casefold() for name in exact)
    return {name: name in exact for name in wanted if name.casefold() in similar}


def check_audio(root, name, listings, requested=None):
    parts = name.split("/")
    if (any(c in "\\:" or ord(c) < 32 or 127 <= ord(c) <= 159 for c in name)
            or any(p in ("", ".", "..") or PureWindowsPath(p).is_reserved()
                   or p.endswith((" ", ".")) for p in parts)):
        raise ValueError("unsafe")
    checked_path(root, directory=True)
    path = root
    for i, part in enumerate(parts):
        # Even on case-insensitive filesystems, require the exact declared name.
        if path not in listings:
            wanted = requested if requested is not None else {part}
            listings[path] = directory_matches(path, wanted)
        names = listings[path]
        if part not in names:
            raise FileNotFoundError
        if not names[part]:
            raise ValueError("unsafe")
        if requested is not None:
            requested = requested[part]
        path = path / part
        checked_path(path, directory=i < len(parts) - 1)
    with path.open("rb"):
        pass


def resolve(root, table, selected):
    rows = {}
    selected = set(selected)
    limit = csv.field_size_limit()
    try:
        size = checked_path(table).st_size
        with table.open(encoding="utf-8", newline="") as stream:
            # Finish parsing even an oversized field to retain CSV row boundaries.
            if size > limit:
                csv.field_size_limit(min(size, 2**31 - 1))
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != ["video_id", "relative_path"]:
                raise ValueError("header")
            for row in reader:
                if not row:
                    raise ValueError("row")
                video = playlist.key(row[0])
                if video in selected:
                    name = row[1] if len(row) == 2 and len(row[1]) <= limit else ""
                    rows[video] = None if video in rows else name
    except (csv.Error, OSError, ValueError):
        return {}, {v: "table_invalid" for v in selected}
    finally:
        csv.field_size_limit(limit)

    # Share path prefixes without retaining unrelated directory entries.
    requested = {}
    for name in rows.values():
        if name:
            folder = requested
            for part in name.split("/"):
                folder = folder.setdefault(part, {})

    paths, issues, listings = {}, {}, {}
    for video in selected:
        if video not in rows:
            issues[video] = "unmapped"
        elif rows[video] is None:
            issues[video] = "ambiguous"
        else:
            try:
                check_audio(root, rows[video], listings, requested)
                paths[video] = rows[video]
            except FileNotFoundError:
                issues[video] = "missing"
            except ValueError:
                issues[video] = "unsafe"
            except OSError:
                issues[video] = "unreadable"
    return paths, issues


class Busy(Exception):
    pass


@contextmanager
def exclusive(directory):
    lock = directory / "sources.lock"
    if checked_path(lock).st_size != 1:
        raise ValueError("configuration")
    with lock.open("rb") as stream:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise Busy from None
            raise
        yield


@dataclass
class Result:
    report: sync.Report
    tracking: sync.Tracking
    paths: dict[str, str]
    waits: dict[int, str]
    status: str
    total: int | None
    distinct: int


def waits(positions, decisions, issues):
    return {position: issues[v] for v, position in positions.items()
            if decisions[v] == "wait_source"}


@dataclass(frozen=True)
class Parameters:
    directory: Path
    root: Path
    table: Path
    playlist_id: str
    api_key: str
    interval: int


@dataclass
class Selection:
    reading: sync.Reading
    report: sync.Report
    tracking: sync.Tracking
    positions: dict[str, int]
    paths: dict[str, str]
    issues: dict[str, str]
    titles: dict[str, list[str]]


def parameters(env, *, offline=False):
    directory, seconds = settings(env)
    interval = int(seconds)
    root = Path(env.get("MUSIC_SYNC_SOURCE_DIR", ""))
    table = Path(env.get("MUSIC_SYNC_MAPPING_FILE", ""))
    playlist_id = env.get("MUSIC_SYNC_PLAYLIST_ID", "")
    api_key = env.get("MUSIC_SYNC_API_KEY", "")
    if not offline:
        playlist.key(playlist_id, "p")
    for path in (directory, root, table):
        if (not path.is_absolute() or path.drive.startswith("\\\\")
                or ".." in path.parts or "\x00" in str(path)
                or (os.name == "nt" and any(":" in p or p.endswith((" ", "."))
                                            or PureWindowsPath(p).is_reserved()
                                            for p in path.parts[1:]))):
            raise ValueError("configuration")
    if not offline and (not api_key.isascii() or not api_key.isprintable() or not api_key.strip()):
        raise ValueError("configuration")
    if (table.is_relative_to(root)
            or table.is_relative_to(directory) or directory.is_relative_to(root)
            or root.is_relative_to(directory)):
        raise ValueError("configuration")

    return Parameters(directory, root, table, playlist_id, api_key, interval)


def select(params, cycle_id, at, tracking, copies, transport, approval=None):
    """Le propriétaire du verrou le conserve jusqu’à la fin du cycle."""
    reading = playlist.read(params.playlist_id, params.api_key, cycle_id, at, transport)
    positions = {}
    titles = {}
    for i, entry in enumerate(reading.entries, 1):
        positions.setdefault(entry.video_id, i)
        if entry.title:
            titles.setdefault(entry.video_id, []).append(entry.title)
    paths, issues = resolve(params.root, params.table, positions) if positions else ({}, {})
    report, proposed = sync.evaluate(tracking, reading, sync.Inventory(set(paths), copies),
                                     params.interval, approval)
    return Selection(reading, report, proposed, positions, paths, issues, titles)


def check(env, cycle_id, at, tracking, copies, transport=playlist.request):
    params = parameters(env)
    with exclusive(params.directory):
        batch = select(params, cycle_id, at, tracking, copies, transport)
        decisions = batch.report.decisions
        additions = {v: path for v, path in batch.paths.items() if decisions[v] == "add"}
        return Result(batch.report, batch.tracking, additions,
                      waits(batch.positions, decisions, batch.issues),
                      batch.reading.status, batch.reading.total, len(batch.positions))


def main(env, transport=playlist.request):
    try:
        return run(env, transport)
    except KeyboardInterrupt:
        print("interrupted")
        return 130


def run(env, transport):
    try:
        result = check(env, "probe", int(time.time()), sync.Tracking(), {}, transport)
    except Busy:
        print("busy")
        return 1
    except (ValueError, OSError):
        print("configuration")
        return 2
    except Exception:
        # Never expose private transport exceptions or filesystem paths.
        print("internal")
        return 2

    print(f"status={result.status} reason={result.report.reason}")
    if result.status == "complete":
        print(f"occurrences={result.total} videos={result.distinct}")
        for action, count in sorted(Counter(result.report.decisions.values()).items()):
            print(f"{action}={count}")
        for position, reason in result.waits.items():
            print(f"position={position} reason={reason}")
    return int(result.report.reason != "ok")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        print("configuration")
        sys.exit(2)
    sys.exit(main(os.environ))
