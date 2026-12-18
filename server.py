import json
import os
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8713"))
AUDIUS_HOST = os.environ.get("AUDIUS_HOST", "https://discoveryprovider.audius.co").rstrip("/")
APP_NAME = os.environ.get("AUDIUS_APP_NAME", "NovarioN")
MANIFEST = {
    "id": "novarion-audius",
    "name": "Audius",
    "version": "1.0.0",
    "description": "Trek publik yang diunggah artis sendiri di Audius, lewat API publik resminya.",
    "author": "Novarion Cosmos",
    "resources": ["search", "stream"],
    "allowDownloads": 0,
    "settings": [
        {
            "key": "quality",
            "label": "Kualitas",
            "options": [{"value": "mp3", "label": "MP3"}],
        }
    ],
}
CACHE = {}


def fetch_json(url):
    hit = CACHE.get(url)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    req = urllib.request.Request(url, headers={"User-Agent": "NovarioN-Audius-Addon/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read(2_000_000).decode("utf-8", "replace"))
    CACHE[url] = (time.time(), data)
    return data


def search(query):
    params = urllib.parse.urlencode({"query": query, "app_name": APP_NAME})
    data = fetch_json(AUDIUS_HOST + "/v1/tracks/search?" + params)
    tracks = []
    for item in data.get("data") or []:
        if not item.get("is_streamable"):
            continue
        if item.get("is_stream_gated") or item.get("stream_conditions"):
            continue
        title = (item.get("title") or "").strip()
        ident = item.get("id") or ""
        if not ident or not title:
            continue
        user = item.get("user") or {}
        track = {
            "id": ident,
            "title": title,
            "artist": (user.get("name") or user.get("handle") or "").strip(),
            "format": "mp3",
        }
        duration = item.get("duration")
        if isinstance(duration, (int, float)) and duration > 0:
            track["duration"] = duration
        tracks.append(track)
        if len(tracks) >= 25:
            break
    return tracks


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        path = parsed.path.rstrip("/") or "/"
        try:
            if path == "/manifest.json":
                self.send_json(200, MANIFEST)
            elif path == "/search":
                query = (params.get("q") or [""])[0].strip()
                self.send_json(200, {"tracks": search(query) if query else []})
            elif path.startswith("/stream/"):
                ident = urllib.parse.unquote(path[len("/stream/"):])
                url = (AUDIUS_HOST + "/v1/tracks/" + urllib.parse.quote(ident)
                       + "/stream?app_name=" + urllib.parse.quote(APP_NAME))
                self.send_json(200, {"url": url, "format": "mp3"})
            elif path == "/":
                self.send_json(200, {"name": MANIFEST["name"], "manifest": "/manifest.json"})
            else:
                self.send_json(404, {"error": "tidak ditemukan"})
        except Exception as exc:
            self.send_json(502, {"error": str(exc)})

    def log_message(self, fmt, *args):
        print(self.address_string(), fmt % args)


if __name__ == "__main__":
    print("Audius addon di http://" + HOST + ":" + str(PORT) + "/manifest.json")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
