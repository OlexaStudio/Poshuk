"""Records how each open database answers a search for an invented surname, as samples for the tests that run without a
network (needs the internet):  python tests/live/record_samples.py
A refusal is saved as its status only: no page, no cookies. Run it when a database changes its format."""
import json
import urllib.error
import urllib.request
from pathlib import Path

from poshuk import online

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
NAMES = {"open_list": "Вигаданенко"}   # the other databases read the Latin alphabet
real_open = urllib.request.urlopen


def public(value):
    """The answer without what the site says about the caller: Internet Archive returns the caller's IP address."""
    if isinstance(value, dict):
        return {k: public(v) for k, v in value.items() if k not in ("request", "session_context", "client_ip")}
    return [public(v) for v in value] if isinstance(value, list) else value


class Replayed:
    def __init__(self, body):
        self.body = body

    def read(self, *_):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


for source in online.SOURCES:
    exchanges = []

    def recording(req, **kw):
        try:
            with real_open(req, **kw) as r:
                body = r.read()
        except urllib.error.HTTPError as e:
            exchanges.append({"status": e.code, "headers": {k: e.headers[k] for k in ("cf-mitigated", "Retry-After") if e.headers.get(k)}})
            raise
        exchanges.append({"status": 200, "body": json.dumps(public(json.loads(body)), ensure_ascii=False) if body[:1] in b"{[" else body.decode("utf-8")})
        return Replayed(body)

    urllib.request.urlopen = recording
    result = online.search(source, surname=NAMES.get(source, "Vyhadanenko"), limit=3)
    urllib.request.urlopen = real_open
    (SAMPLES / f"{source}.json").write_text(json.dumps({"surname": NAMES.get(source, "Vyhadanenko"), "state": result["state"], "count": result.get("count"),
                                                        "exchanges": exchanges}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{source}: {result['state']}, {result.get('count')} results {result.get('error', '')[:80]}")
