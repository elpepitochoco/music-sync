"""Préparation audio locale et publication explicite."""
from collections import Counter
from dataclasses import replace
import hashlib
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import unicodedata
from uuid import uuid4

from . import playlist, publication, sources


class MediaError(Exception):
    pass


def tool(program, path, options, *, reason="decode", timeout=900):
    # Disable indirect inputs, stdin and inherited credentials (including FFREPORT).
    args = [program, "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", "wav,flac,mp3,mov"]
    if program == "ffmpeg":
        args += ["-nostdin", "-xerror", "-y"]
    try:
        proc = subprocess.run([*args, "-i", str(path), *options], env={"PATH": os.defpath},
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise MediaError("timeout") from None
    if proc.returncode or proc.stderr:
        raise MediaError(reason)
    return proc.stdout


def probe(path):
    raw = tool("ffprobe", path, ["-show_streams", "-show_format", "-of", "json"], timeout=30)
    try:
        return json.loads(raw)
    except ValueError:
        raise MediaError("decode") from None


def packets(path):
    return tool("ffprobe", path, ["-select_streams", "a:0", "-show_packets",
                                  "-show_data_hash", "sha256", "-show_entries",
                                  "packet=data_hash", "-of", "csv=p=0"])


def decode(path):
    tool("ffmpeg", path, ["-map", "0:a:0", "-f", "null", "-"], reason="validation")


def compatible(stream):
    return (stream.get("codec_name") == "aac" and stream.get("profile") == "LC"
            and stream.get("channels") in (1, 2)
            and stream.get("sample_rate") in ("44100", "48000"))


def duration(stream):
    try:
        seconds = float(stream["duration"])
    except (ValueError, KeyError, TypeError):
        raise MediaError("validation") from None
    if not math.isfinite(seconds) or seconds <= 0:
        raise MediaError("validation")
    return seconds


def media_info(path):
    data = probe(path)
    if (not isinstance(data, dict) or not isinstance(data.get("streams"), list)
            or not isinstance(data.get("format"), dict)
            or not isinstance(data["format"].get("format_name"), str)):
        raise MediaError("validation")
    for item in [data["format"], *data["streams"]]:
        if not isinstance(item, dict) or not isinstance(item.get("tags", {}), dict):
            raise MediaError("validation")
    return data["streams"], data["format"]


def inspect_audio(path):
    streams, fmt = media_info(path)
    try:
        stream = next(s for s in streams if s["codec_type"] == "audio")
        container = fmt["format_name"].split(",")[0]
        codec = stream["codec_name"]
        if not ((container == "wav" and codec.startswith("pcm_"))
                or (container == "mov" and codec == "aac")
                or container == codec in ("mp3", "flac")):
            raise MediaError("unsupported")
        if (stream.get("codec_tag_string") == "enca"
                or type(stream["channels"]) is not int or stream["channels"] < 1):
            raise MediaError("unsupported")
        duration(stream)
        return stream, fmt
    except (KeyError, StopIteration, TypeError, AttributeError, ValueError):
        raise MediaError("unsupported") from None


def convert(source, target, media, tags):
    stream, _ = media
    options = ["-map", "0:a:0", "-map_metadata", "-1", "-map_metadata:s:a", "-1",
               "-map_chapters", "-1", "-vn", "-sn", "-dn"]
    if compatible(stream):
        options += ["-c:a", "copy"]
    else:
        channels = min(2, stream["channels"])
        rate = stream.get("sample_rate")
        options += ["-c:a", "aac", "-profile:a", "aac_low", "-ac", str(channels),
                    "-ar", rate if rate in ("44100", "48000") else "48000",
                    "-b:a", "96k" if channels == 1 else "192k"]
    for field, value in tags.items():
        options += ["-metadata", f"{field}={value}"]
    tool("ffmpeg", source, [*options, "-f", "ipod", str(target)], reason="encode")
    tracks, fmt = media_info(target)
    actual = fmt.get("tags", {})
    allowed = {"major_brand", "minor_version", "compatible_brands", "encoder"} | tags.keys()
    stream_tags = {"language": "und", "handler_name": "SoundHandler",
                   "vendor_id": "[0][0][0][0]"}
    if (len(tracks) != 1 or not compatible(tracks[0])
            or any(stream_tags.get(k) != v for k, v in tracks[0].get("tags", {}).items())
            or not fmt.get("format_name", "").startswith("mov,")
            or abs(duration(tracks[0]) - duration(stream)) > 0.1
            or actual.keys() - allowed or any(actual.get(k) != v for k, v in tags.items())):
        raise MediaError("validation")
    decode(target)
    if compatible(stream):
        original = packets(source)
        if not original.strip() or original != packets(target):
            raise MediaError("validation")


PROMO = re.compile(r"\s*(?:\[official (?:music video|video|audio)\]|"
                   r"\(official (?:music video|video|audio)\))$", re.I)


PRIVATE_LOCATION = re.compile(
    r"(?i)(?:file:|[a-z][a-z0-9+.-]*://|www\.|\\|(?:^|[\s(\[{=:])(?:/|~/|\.{1,2}/|[a-z]:/))"
)


def private_value(value, private):
    return (any(secret and secret in value for secret in private)
            or PRIVATE_LOCATION.search(value))


def metadata(media, titles, private):
    tags = {}
    for field in ("title", "artist", "album"):
        choices = [item.get("tags", {}).get(field) for item in media]
        if field == "title":
            choices.extend(titles)
        for raw in choices:
            if not isinstance(raw, str) or private_value(raw, private):
                continue
            text = "".join(c for c in raw if unicodedata.category(c) not in ("Cc", "Cf", "Cs"))
            text = unicodedata.normalize("NFC", " ".join(text.split()))
            if field == "title":
                while PROMO.search(text):
                    text = PROMO.sub("", text).strip()
            if (text and text.casefold() not in ("private video", "deleted video")
                    and not private_value(text, private)):
                tags[field] = text
                break
    tags.setdefault("title", "Sans titre")
    return tags


def prepare(store, params, batch, video, replacement):
    name = batch.paths[video]
    try:
        sources.check_audio(params.root, name, {})
        source = params.root / name
        media = inspect_audio(source)
        sources.check_audio(params.root, name, {})
        private = {params.api_key, params.playlist_id, batch.reading.playlist_id,
                   str(source), str(params.root), str(params.table), name, *batch.positions}
        private.update(bytes.fromhex(v[2:]).decode("ascii") for v in batch.positions)
        tags = metadata(media, batch.titles.get(video, ()), private)
        basename = publication.filename(tags["title"], "0" * 32).rsplit(" - ", 1)[0]
        if private_value(basename, private):
            tags["title"] = "Sans titre"
        inputs = hashlib.sha256((publication.digest(source) + json.dumps(
            tags, sort_keys=True)).encode()).hexdigest()

        def produce(target):
            sources.check_audio(params.root, name, {})
            convert(source, target, media, tags)

        reason = store.publish(video, tags["title"], inputs, produce, replacement)
        return ("kept" if reason == "identical" else "published"), reason
    except MediaError as exc:
        return "failed", exc.args[0]
    except publication.Collision:
        return "refused", "collision"
    except FileNotFoundError:
        return "waiting", "missing"
    except ValueError:
        return "waiting", "unsafe"
    except OSError:
        return "failed", "storage"


def process(store, params, transport, replacement=None, *, preview=False, approval=None,
            strict=False):
    strict = strict or store.policy.share_initialized or store.policy.enabled
    if replacement and store.removals:
        raise publication.RegistryError
    copies = store.check() if strict else store.inventory()
    prior = store.tracking
    if not preview:
        # A stopped read must break the streak without advancing the reference.
        store.save_tracking(replace(prior, absences={}, challenge=None))
    batch = sources.select(params, uuid4().hex, int(time.time()), prior, copies,
                           transport, approval)
    reason = batch.report.reason
    if preview:
        print(f"reason={reason} losses={len(batch.report.losses)}")
        for action, count in sorted(Counter(batch.report.decisions.values()).items()):
            print(f"{action}={count}")
        waits = (sources.waits(batch.positions, batch.report.decisions, batch.issues)
                 if batch.report.decisions else {})
        for issue, count in sorted(Counter(waits.values()).items()):
            print(f"reason={issue} waiting={count}")
        return int(reason != "ok"), reason
    tracking = batch.tracking
    if replacement and reason in ("ok", "mass", "empty"):
        tracking = replace(prior, challenge=None, absences={
            k: v for k, v in prior.absences.items() if k not in batch.positions})
    elif reason == "ok" and not store.policy.enabled:
        tracking = replace(tracking, reference=tracking.reference | set(copies), proposed=set())
    if strict and (approval or reason not in ("ok", "approved")):
        store.check()
    if approval and reason == "ok":
        print("reason=stale")
        return 1, "stale"
    if reason not in ("ok", "approved"):
        store.save_tracking(tracking)
        print(f"reason={reason} losses={len(batch.report.losses)}")
        return 1, reason
    if replacement:
        store.save_tracking(tracking)
    else:
        store.apply(batch, tracking)
    code = produce_selected(store, params, batch, copies, replacement)
    if strict:
        store.check()
    return code, "temporary" if code else "ok"


def produce_selected(store, params, batch, copies, replacement):
    positions = batch.positions
    if replacement:
        alias, revision = replacement
        video = next((v for v, c in store.copies.items() if c.alias == alias), None)
        if video not in positions:
            print("status=refused reason=not_selected refused=1")
            return 1
        positions = {video: positions[video]}
    counts = Counter()
    for video, position in positions.items():
        if copies.get(video) == "protected":
            status, reason = "refused", "protected"
        elif replacement and (copies.get(video) != "managed"
                              or store.copies[video].revision != revision):
            status, reason = "refused", "stale"
        elif not replacement and batch.report.decisions[video] == "keep":
            status, reason = "kept", "current"
        elif video in batch.issues:
            status, reason = "waiting", batch.issues[video]
        else:
            status, reason = prepare(store, params, batch, video, replacement)
        if store.pending:
            raise publication.RegistryError
        counts[status] += 1
        line = f"position={position} status={status} reason={reason}"
        if status in ("kept", "published"):
            line += f" revision={store.copies[video].revision}"
        print(line)
    print(" ".join(f"{name}={n}" for name, n in sorted(counts.items())))
    return int(bool(counts["refused"] or counts["failed"] or (replacement and counts["waiting"])))


def main(env, args, transport=playlist.request):
    try:
        replacement = None
        if args:
            if (len(args) != 3 or args[0] != "--replace"
                    or not re.fullmatch("[a-f0-9]{32}", args[1])
                    or not re.fullmatch("[1-9][0-9]*", args[2])):
                raise ValueError
            replacement = (args[1], int(args[2]))
        params = sources.parameters(env)
        if not all(shutil.which(name, path=os.defpath) for name in ("ffmpeg", "ffprobe")):
            print("tool_missing")
            return 2
        with sources.exclusive(params.directory), publication.registry(env, params) as store:
            return process(store, params, transport, replacement)[0]
    except KeyboardInterrupt:
        print("interrupted")
        return 130
    except sources.Busy:
        print("busy")
        return 1
    except (publication.RegistryError, sqlite3.Error):
        print("registry")
    except (ValueError, OSError):
        print("configuration")
    except Exception:
        print("internal")
    return 2


if __name__ == "__main__":
    sys.exit(main(os.environ, sys.argv[1:]))
