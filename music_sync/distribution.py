"""Commandes locales et planification du cycle de distribution."""
from dataclasses import replace
import os
from pathlib import Path
import signal
import sqlite3
import sys
import time
from threading import Event

from . import audio, maintenance, playlist, publication, sources


def credentials(env, folder):
    values = dict(env)
    for name in ("api_key", "playlist_id"):
        key = "MUSIC_SYNC_" + name.upper()
        if key in env or not folder.is_absolute():
            raise ValueError
        path = folder / name
        sources.checked_path(path)
        value = path.read_text(encoding="ascii").rstrip("\r\n")
        if not value.strip() or not value.isprintable():
            raise ValueError
        values[key] = value
    return values


def schedule(interval, tick, now=time.monotonic, sleep=time.sleep, stopped=lambda: False):
    delay = 30
    while not stopped():
        start = now()
        code, reason = tick()
        if code == 2:
            return code
        if code and reason not in ("mass", "empty", "playlist_changed"):
            wait = min(interval, delay)
            delay = min(interval, delay * 2)
        else:
            delay = 30
            elapsed = now() - start
            wait = interval - elapsed if elapsed < interval else (-elapsed) % interval
        if wait:
            sleep(wait)
    return 0


def review(store):
    challenge = store.tracking.challenge
    if (not sys.stdin.isatty() or not sys.stdout.isatty() or not store.policy.enabled
            or not challenge or store.tracking.block not in ("empty", "mass")):
        raise ValueError
    print(f"reason={store.tracking.block} losses={len(challenge.losses)}")
    for video in sorted(challenge.losses):
        copy = store.copies.get(video)
        print(ascii(copy.filename) if copy and copy.revision else ascii(video))
    if input("CONFIRM > ") != "CONFIRM":
        raise ValueError
    return challenge


def execute(env, params, args, transport):
    command = args[0]
    mode = {("init",): "init", ("preview", "--initial"): "initial",
            ("preview",): "preview", ("check-share",): "inspect",
            ("disable-removals",): "disable", ("snapshot",): "snapshot",
            ("restore", "--confirm-isolated"): "restore"}.get(tuple(args), "normal")
    try:
        with sources.exclusive(params.directory), publication.registry(env, params, mode) as store:
            if command in ("snapshot", "restore"):
                maintenance.maintain(env, params, store, command == "restore")
                print("status=verified")
                return 0, "ok"
            if command in ("enable-removals", "disable-removals"):
                store.set_enabled(command == "enable-removals", params)
                print(f"enabled={int(store.policy.enabled)}")
                return 0, "ok"
            if command == "init":
                print("status=initialized")
                return 0, "ok"
            if command == "check-share":
                if not store.policy.share_initialized:
                    with store.db:
                        publication.save(store.db, "policy", replace(store.policy, share_initialized=True))
                print("status=verified")
                return 0, "ok"
            approval = review(store) if command == "review" else None
            return audio.process(store, params, transport, preview=command == "preview",
                                 approval=approval, strict=True)
    except sources.Busy:
        print("reason=busy")
        return 1, "busy"


def main(env, args, transport=playlist.request):
    try:
        if tuple(args) not in {("init",), ("preview",), ("preview", "--initial"),
                               ("once",), ("run",), ("check-share",), ("review",),
                               ("enable-removals", "--confirm-checks"), ("disable-removals",),
                               ("snapshot",), ("restore", "--confirm-isolated")}:
            raise ValueError
        offline = args[0] in ("disable-removals", "snapshot", "restore", "check-share")
        if not offline and "MUSIC_SYNC_SECRET_DIR" in env:
            env = credentials(env, Path(env["MUSIC_SYNC_SECRET_DIR"]))
        params = sources.parameters(env, offline=offline)
        if args[0] == "run":
            stop = Event()
            previous = signal.signal(signal.SIGTERM, lambda *_: stop.set())
            try:
                return schedule(params.interval, lambda: execute(env, params, args, transport),
                                sleep=stop.wait, stopped=stop.is_set)
            finally:
                signal.signal(signal.SIGTERM, previous)
        return execute(env, params, args, transport)[0]
    except KeyboardInterrupt:
        print("reason=interrupted")
        return 130
    except (publication.RegistryError, sqlite3.Error):
        print("reason=registry")
    except (ValueError, OSError):
        print("reason=configuration")
    except Exception:
        print("reason=internal")
    return 2


if __name__ == "__main__":
    sys.exit(main(os.environ, sys.argv[1:]))
