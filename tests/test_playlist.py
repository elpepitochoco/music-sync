import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from music_sync import playlist, sync


class Transport:
    def __init__(self, *pages):
        self.pages = iter(pages)
        self.calls = []

    def __call__(self, path, headers):
        self.calls.append((path, headers))
        page = next(self.pages)
        if isinstance(page, Exception):
            raise page
        if isinstance(page, tuple):
            return page
        return 200, json.dumps(page).encode()


class Keys(unittest.TestCase):
    def test_exact_identity(self):
        keys = {playlist.key(v) for v in ("A_B", "A-B", "a_b")}
        self.assertEqual(len(keys), 3)
        self.assertTrue(all(sync.valid_key(k) for k in keys))
        self.assertEqual(playlist.key("A_B"), "v-415f42")
        for invalid in ("", " ", "a/b", "é", "a\n", 1, None):
            with self.assertRaises(ValueError):
                playlist.key(invalid)


def page(*videos, total=None, token=None, offset=0):
    items = [{"id": str(i), "snippet": {"playlistId": "P_1", "title": "same",
              "resourceId": {"kind": "youtube#video", "videoId": v}}}
             for i, v in enumerate(videos, offset)]
    data = {"pageInfo": {"totalResults": len(items) if total is None else total},
            "items": items}
    if token is not None:
        data["nextPageToken"] = token
    return data


def read(transport):
    return playlist.read("P_1", "private", "cycle", 1800, transport)


class Pages(unittest.TestCase):
    def test_two_pages(self):
        first = page(*map(str, range(50)), total=51, token="a+b&")
        transport = Transport(first, page("0", offset=50, total=51))
        result = read(transport)
        self.assertEqual((result.status, result.total, len(result.entries)),
                         ("complete", 51, 51))
        self.assertEqual(len(set(result.entries)), 50)
        self.assertEqual(result.entries[0], result.entries[-1])
        self.assertEqual(len(transport.calls), 2)
        params = dict(part=["snippet"], playlistId=["P_1"], maxResults=["50"])
        for i, (path, headers) in enumerate(transport.calls):
            self.assertEqual(headers, {"X-Goog-Api-Key": "private"})
            self.assertEqual(urlsplit(path).path, "/youtube/v3/playlistItems")
            if i:
                params["pageToken"] = ["a+b&"]
            self.assertEqual(parse_qs(urlsplit(path).query), params)

    def test_no_redirect(self):
        with patch("music_sync.playlist.http.client.HTTPSConnection") as connect:
            conn = connect.return_value
            conn.getresponse.return_value.status = 302
            result = read(playlist.request)
            connect.assert_called_once_with("www.googleapis.com", timeout=10)
            conn.request.assert_called_once()
            self.assertEqual(conn.request.call_args.args[0], "GET")
            conn.close.assert_called_once()
            self.assertEqual(result.status, "unavailable")

    def test_fail_closed(self):
        first = page("a", total=3, token="next")
        wrong = page("b")
        wrong["items"][0]["snippet"]["playlistId"] = "other"
        missing = page("b")
        del missing["items"][0]["id"]
        cases = {
            "unavailable": [(TimeoutError(),), ((403, b"private"),), ((429, b""),)],
            "partial": [(first, OSError()), (first, (403, b"")), (page("a", total=2),)],
            "inconsistent": [(first, first), (first, page("b", total=2, offset=1)),
                             (first, page("b", total=3, offset=1, token="next")),
                             (first, page("a", total=3)), (wrong,), (missing,),
                             (page(None),), (page("a", total=True),), (page(token="x"),),
                             (page("a", token="x"),), (page("a", total=0),),
                             (page(*map(str, range(51))),), ({},), ((200, b"{"),),
                             ((200, b'{"pageInfo":{"totalResults":0},"items":[1],"items":[]}'),)]
        }
        prior = sync.Tracking(playlist_id=playlist.key("P_1", "p"),
                              reference={"x"}, absences={"x": (0, False)})
        for status, variants in cases.items():
            for pages in variants:
                with self.subTest(status=status, pages=pages):
                    result = read(Transport(*pages))
                    self.assertEqual((result.status, result.total, result.entries),
                                     (status, None, ()))
                    report, state = sync.evaluate(prior, result, sync.Inventory())
                    self.assertEqual((report.decisions, state.reference, state.absences),
                                     ({}, {"x"}, {}))


    def test_title_is_optional(self):
        data = page("clip", "clip", "clip")
        for item, title in zip(data["items"], [None, 42, "Aube"]):
            item["snippet"]["title"] = title
        result = read(Transport(data))
        self.assertEqual([e.title for e in result.entries], [None, None, "Aube"])
        self.assertEqual(len({e.video_id for e in result.entries}), 1)
