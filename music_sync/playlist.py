import http.client
import json
import re
from urllib.parse import urlencode

from .sync import Entry, Reading, valid_key


def key(value, prefix="v"):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("invalid_id")
    return prefix + "-" + value.encode("ascii").hex()


def request(path, headers):
    conn = http.client.HTTPSConnection("www.googleapis.com", timeout=10)
    try:
        conn.request("GET", path, headers=headers)
        response = conn.getresponse()
        return response.status, response.read() if response.status == 200 else b""
    finally:
        conn.close()


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate_field")
    return fields


def read(playlist_id, api_key, cycle_id, at, transport=request):
    if not valid_key(cycle_id) or type(at) is not int or at < 0:
        raise ValueError("invalid_cycle")
    selection = key(playlist_id, "p")
    params = dict(part="snippet", playlistId=playlist_id, maxResults=50)
    tokens = set()
    seen = set()
    entries = []
    total = None

    def failure(status):
        return Reading(cycle_id, selection, at, status, None, ())

    while True:
        try:
            status, body = transport("/youtube/v3/playlistItems?" + urlencode(params),
                                     {"X-Goog-Api-Key": api_key})
            if status != 200:
                return failure("partial" if tokens else "unavailable")
        except (OSError, http.client.HTTPException):
            return failure("partial" if tokens else "unavailable")

        try:
            data = json.loads(body, object_pairs_hook=unique_fields)
            count = data["pageInfo"]["totalResults"]
            items = data["items"]
            if (type(count) is not int or count < 0 or total not in (None, count)
                    or not isinstance(items, list) or len(items) > 50
                    or len(entries) + len(items) > count):
                return failure("inconsistent")
            total = count
            for item in items:
                occurrence = item["id"]
                snippet = item["snippet"]
                resource = snippet["resourceId"]
                if (not isinstance(occurrence, str) or not occurrence.strip()
                        or occurrence in seen or snippet["playlistId"] != playlist_id
                        or resource["kind"] != "youtube#video"):
                    return failure("inconsistent")
                seen.add(occurrence)
                title = snippet.get("title")
                entries.append(Entry(key(resource["videoId"]),
                                     title if isinstance(title, str) else None))

            if "nextPageToken" not in data:
                if len(entries) < total:
                    return failure("partial")
                return Reading(cycle_id, selection, at, "complete", total, tuple(entries))
            token = data["nextPageToken"]
            if (not items or len(entries) >= total or not isinstance(token, str)
                    or not token or token in tokens):
                return failure("inconsistent")
            token.encode('utf-8')
            tokens.add(token)
            params["pageToken"] = token
        except (ValueError, TypeError, KeyError, RecursionError):
            return failure("inconsistent")
