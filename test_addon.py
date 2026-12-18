import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

PORT = "18713"
QUERY = "lofi"
QUALITY = "mp3"
ENV = dict(os.environ, PORT=PORT, HOST="127.0.0.1")


def get(path):
    req = urllib.request.Request("http://127.0.0.1:" + PORT + path,
                                 headers={"User-Agent": "NovarioN"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def main():
    proc = subprocess.Popen([sys.executable, "server.py"], env=ENV,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        manifest = None
        for _ in range(50):
            try:
                _, manifest = get("/manifest.json")
                break
            except Exception:
                time.sleep(0.2)
        assert manifest and manifest.get("id"), "manifest gagal"
        print("manifest:", manifest["id"], manifest.get("name"), manifest.get("version"))
        q = urllib.parse.urlencode({"q": QUERY, "quality": QUALITY, "atmos": "auto"})
        status, data = get("/search?" + q)
        tracks = data.get("tracks") or []
        print("search:", status, len(tracks), "trek untuk", repr(QUERY))
        for track in tracks[:3]:
            print(" ", track)
        assert tracks, "search kosong"
        first = tracks[0]
        assert first.get("id") and first.get("title")
        sid = urllib.parse.quote(str(first["id"]), safe="")
        status, stream = get("/stream/" + sid + "?quality=" + QUALITY + "&atmos=auto")
        print("stream:", status, stream)
        assert stream.get("url", "").startswith(("https://", "http://"))
        req = urllib.request.Request(stream["url"], method="HEAD",
                                     headers={"User-Agent": "NovarioN"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                print("berkas:", resp.status, resp.headers.get("Content-Type"),
                      resp.headers.get("Content-Length"))
        except Exception as exc:
            print("berkas HEAD:", exc)
        print("LULUS")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
