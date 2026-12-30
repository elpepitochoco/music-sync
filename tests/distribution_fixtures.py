from contextlib import redirect_stdout
import io
from unittest.mock import patch

from music_sync import distribution
from test_playlist import Transport, page
from test_publication import Library


def pages():
    return Transport(page(*(f"id{i}" for i in range(50)), total=51, token="next"),
                     page("id0", total=51, offset=50))


class Clock:
    now = 0

    def sleep(self, seconds):
        self.now += seconds


class Installation(Library):
    initialize = False

    def setUp(self):
        super().setUp()
        self.db = self.state / "audio.sqlite3"
        self.env["MUSIC_SYNC_INTERVAL_SECONDS"] = "120"
        self.clock = Clock()
        self.enterContext(patch("music_sync.audio.time.time", lambda: self.clock.now))

    def command(self, *args, transport=None):
        output = io.StringIO()
        output.isatty = lambda: args == ('review',)
        with redirect_stdout(output):
            code = distribution.main(self.env, list(args), transport or Transport(page("clip_A")))
        self.output = output.getvalue()
        for private in ("private-key", "clip_A", str(self.root), "P_1"):
            self.assertNotIn(private, self.output)
        return code
