"""test_download_mock.py -- test scripts/00_download_openalex.py without network access.

A small local HTTP server plays the OpenAlex API, answering from the snapshot in data/raw/:
  * /works?filter=publication_year:YYYY,<query>&cursor=...  -> the snapshot works of that year,
    50 per page (smaller than the script's 200, so cursor paging is exercised; per-page is ignored)
  * /works?filter=openalex:W1|W2|...&select=...              -> those cited works
The download script runs against it, and the test checks that it rebuilds the same 618 works
and the same cited works as the snapshot.

Run from the repository root:  python tests/test_download_mock.py
"""
import gzip, json, os, sys, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import importlib
dl = importlib.import_module("00_download_openalex")

load = lambda p: json.load(gzip.open(os.path.join(ROOT, "data", "raw", p), "rt", encoding="utf-8"))
WORKS = load("openalex_dropout_2015_2024.json.gz")["results"]
REFS = {r["id"].rsplit("/", 1)[-1]: r for r in load("openalex_cited_references.json.gz")["results"]}
PAGE = 50
seen_filters = []


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        flt = q["filter"][0]
        seen_filters.append(flt)
        if flt.startswith("openalex:"):
            ids = flt[len("openalex:"):].split("|")
            body = {"meta": {}, "results": [REFS[i] for i in ids if i in REFS]}
        else:
            assert dl.QUERY in flt, "query text changed"
            year = int(flt.split(",")[0].split(":")[1])
            rows = [w for w in WORKS if w["publication_year"] == year]
            start = 0 if q["cursor"][0] == "*" else int(q["cursor"][0])
            chunk = rows[start:start + PAGE]
            nxt = str(start + PAGE) if start + PAGE < len(rows) else None
            body = {"meta": {"next_cursor": nxt if chunk else None}, "results": chunk}
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    api = f"http://127.0.0.1:{srv.server_address[1]}/works"
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1"
    with tempfile.TemporaryDirectory() as out:
        dl.main(["--out", out], api=api)
        works = json.load(gzip.open(os.path.join(out, "openalex_dropout_2015_2024.json.gz"), "rt"))
        refs = json.load(gzip.open(os.path.join(out, "openalex_cited_references.json.gz"), "rt"))
    srv.shutdown()

    ok = True
    def check(name, cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + name)
        ok &= bool(cond)

    check("618 works downloaded", len(works["results"]) == 618)
    check("same work IDs as the snapshot",
          sorted(w["id"] for w in works["results"]) == sorted(w["id"] for w in WORKS))
    check("one request series per year 2015-2024",
          sorted({f.split(",")[0] for f in seen_filters if f.startswith("publication_year")})
          == [f"publication_year:{y}" for y in range(2015, 2025)])
    check("cursor paging used (more than one page for some year)",
          sum(f.startswith("publication_year") for f in seen_filters) > 10)
    check(f"{len(REFS)} cited works downloaded", len(refs["results"]) == len(REFS))
    check("cited works identical to the snapshot records",
          all(r == REFS[r["id"].rsplit('/', 1)[-1]] for r in refs["results"]))
    check("reference batches of at most 100 IDs",
          max(len(f.split("|")) for f in seen_filters if f.startswith("openalex:")) <= 100)
    print("ALL PASS" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
