"""Recorded answers of the open databases to an invented surname (tests/live/record_samples.py), replayed without a network."""
import io
import json
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

from poshuk import books, net, online

SAMPLES = Path(__file__).parent / "samples"


def replay(exchanges):
    out = []
    for x in exchanges:
        if x["status"] == 200:
            r = MagicMock()
            r.__enter__.return_value = r
            r.read.return_value = x["body"].encode()
            out.append(r)
        else:
            out.append(urllib.error.HTTPError("https://example.org/", x["status"], "refused", x["headers"], io.BytesIO()))
    return out


class Samples(unittest.TestCase):
    def test_every_database_has_a_sample(self):
        self.assertEqual({p.stem for p in SAMPLES.glob("*.json")}, set(online.SOURCES))

    def test_samples_say_nothing_about_the_caller(self):
        for p in SAMPLES.glob("*.json"):
            text = p.read_text(encoding="utf-8")
            self.assertNotIn("client_ip", text, p.name)
            self.assertNotRegex(text, r"\d{1,3}(?:\.\d{1,3}){3}", p.name)

    def test_the_recorded_answer_reads_the_same(self):
        for source in online.SOURCES:
            sample = json.loads((SAMPLES / f"{source}.json").read_text(encoding="utf-8"))
            books._CACHE.clear()
            with self.subTest(source=source), patch("time.sleep"), \
                    patch.object(online.urllib.request, "urlopen", side_effect=replay(sample["exchanges"])):
                r = online.search(source, "uk", surname=sample["surname"], limit=3)
                self.assertEqual((r["state"], r.get("count")), (sample["state"], sample["count"]))
                self.assertEqual(r["state_text"], net.STATES[sample["state"]][2])
                self.assertEqual("error" in r, sample["state"] != "answered")


class Refusals(unittest.TestCase):
    def refused(self, code, headers=None):
        error = urllib.error.HTTPError("https://example.org/", code, "refused", headers or {}, io.BytesIO())
        with patch("time.sleep"), patch.object(online.urllib.request, "urlopen", side_effect=error) as get:
            return online.search("open_archives", surname="Vyhadanenko"), get.call_count

    def test_states(self):
        for code, headers, state in ((429, {}, "too_many_requests"), (401, {}, "login"), (403, {}, "unavailable"),
                                     (403, {"cf-mitigated": "challenge"}, "captcha")):
            r, calls = self.refused(code, headers)
            self.assertEqual((r["state"], calls), (state, 1), "a refused query is not repeated")
            self.assertNotIn("count", r)

    def test_no_connection_is_not_an_empty_search(self):
        with patch("time.sleep"), patch.object(online.urllib.request, "urlopen", side_effect=TimeoutError("timed out")):
            r = online.search("open_archives", surname="Vyhadanenko")
        self.assertEqual(r["state"], "unavailable")
        self.assertNotIn("count", r)


if __name__ == "__main__":
    unittest.main()
