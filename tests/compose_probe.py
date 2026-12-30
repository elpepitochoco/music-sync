"""Recette Compose isolée du réseau et des données de l’hôte."""
import json
import os
from pathlib import Path
import subprocess
import time
from uuid import uuid4


def main():
    project = "probe-" + uuid4().hex
    source = Path(__file__).resolve().parents[1] / "compose.example.yaml"
    base = ["docker", "compose", "-p", project, "-f"]
    config = subprocess.check_output(
        [*base, str(source), "config", "--format", "json"],
        env=dict(os.environ, PRIVATE_ROOT="/example"), text=True)
    worker = json.loads(config)["services"]["worker"]
    health = worker["healthcheck"]
    health.update(interval="1s", start_interval="1s", start_period="5s", timeout="5s")
    image = worker["image"]
    common = dict(image=image, network_mode="none", read_only=True, cap_drop=["ALL"],
                  pull_policy="never")
    job = dict(common, user=worker["user"], tmpfs=["/tmp"], healthcheck=health,
               environment=dict(MUSIC_SYNC_STATE_DIR="/tmp/state",
                                MUSIC_SYNC_SOURCE_DIR="/tmp/in",
                                MUSIC_SYNC_MAPPING_FILE="/tmp/map.csv",
                                MUSIC_SYNC_LIBRARY_DIR="/tmp/out",
                                MUSIC_SYNC_STAGING_DIR="/tmp/work",
                                MUSIC_SYNC_API_KEY="fixture", MUSIC_SYNC_PLAYLIST_ID="fixture"),
               entrypoint=["sh", "-ec"], command=["""
umask 077
mkdir /tmp/state /tmp/in /tmp/out /tmp/work
printf 0 >/tmp/state/sources.lock
touch /tmp/map.csv
python -B -m music_sync.distribution init
mkdir /tmp/out/.stfolder
exec python -B -m music_sync.distribution run
"""])
    witness = dict(common, depends_on={"worker": {"condition": "service_healthy"}},
                   entrypoint=["sleep", "90"])
    payload = json.dumps({"services": {"worker": job, "witness": witness}})

    def compose(*args):
        return subprocess.check_output([*base, "-", *args], input=payload, text=True, timeout=30)

    up = subprocess.Popen([*base, "-", "up", "--abort-on-container-exit"],
                          stdin=subprocess.PIPE, text=True)
    try:
        up.stdin.write(payload)
        up.stdin.close()
        for _ in range(20):
            if up.poll() is not None:
                raise RuntimeError("startup")
            if "witness" in compose("ps", "--services", "--status", "running").split():
                break
            time.sleep(1)
        else:
            raise TimeoutError("health")
        compose("exec", "-T", "worker", "python", "-B", "-c",
                "import time, pathlib; from music_sync.sources import exclusive; "
                "lock=exclusive(pathlib.Path('/tmp/state')); lock.__enter__(); time.sleep(4)")
        if up.poll() is not None:
            raise RuntimeError("busy")
        compose("exec", "-T", "worker", "touch", "/tmp/out/foreign")
        if up.wait(timeout=20) or compose("ps", "--services", "--status", "running").strip():
            raise RuntimeError("shutdown")
        print("probe_ok")
    finally:
        compose("down")
        up.wait(timeout=20)


if __name__ == "__main__":
    main()
