import os
from pathlib import Path
import stat


def is_link(info):
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def settings(env):
    directory = Path(env.get("MUSIC_SYNC_STATE_DIR", ""))
    if not directory.is_absolute() or directory.drive.startswith("\\\\"):
        raise ValueError("directory")
    try:
        for part in (*reversed(directory.parents), directory):
            info = part.lstat()
            if is_link(info) or not stat.S_ISDIR(info.st_mode):
                raise ValueError("directory")
        with os.scandir(directory):
            if not os.access(directory, os.X_OK):
                raise ValueError("directory")
    except OSError:
        raise ValueError("directory") from None

    return directory, interval_seconds(env)


def interval_seconds(env):
    value = env.get("MUSIC_SYNC_INTERVAL_SECONDS", "1800")
    interval = value.lstrip("0")
    if not interval.isascii() or not interval.isdecimal():
        raise ValueError("interval")
    return interval
