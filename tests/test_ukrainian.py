"""With lang="uk" a tool answers in Ukrainian: no Russian or English text in place of a translation."""
import asyncio
import json
import os
import re
import tempfile
import unittest
from unittest import mock

from poshuk import audit, dna, estimate, guides, kinship, letters, lang, online, places, plan, sources
from poshuk.i18n import places_uk, sources_uk
from poshuk.server import server

RUSSIAN = re.compile(r"[ыэъё]|(?<![\w'’-])(?:и|или|что|это|если|только|когда|год|года|лет|были|есть|нет|после|также)(?![\w'’-])", re.I)
ENGLISH = re.compile(r"(?:\b[a-z]{2,}\b[ ,]+){3,}\b[a-z]{2,}\b")   # four English words in a row
# names, addresses and codes stay as they are in the source; so does what the user gave
NAMES = {"name", "names", "other_names", "archives", "now", "url", "id", "gedcom", "file", "known", "village", "church_village_ru",
         "project", "candidate", "records", "countries", "key", "father_given_from_patronymic", "field"}
TREE = """0 HEAD
0 @I1@ INDI
1 NAME Іван /Колодін/
1 BIRT
2 DATE 1900
1 DEAT
2 DATE 1890
0 @I2@ INDI
1 NAME Петро /Колодін/
1 SEX M
1 BIRT
2 DATE 1895
0 @I3@ INDI
1 NAME Олена /Колодіна/
1 BIRT
2 DATE когось
0 @F1@ FAM
1 HUSB @I2@
1 CHIL @I1@
0 TRLR
"""
CHILD = {"given": "Іван", "surname": "Колодін", "patronymic": "Петрович", "birth_year": 1880, "place": "Сынково",
         "children_given": ["Петро"], "godparents": ["Анна Колодіна"], "sureties": ["Павло Колодін"]}
FATHERS = [{"given": "Петро", "surname": "Колодін", "birth_year": 1850, "place": "Сынково", "children": ["Іван"]},
           {"given": "Петро", "surname": "Мельник", "birth_year": 1875, "death_year": 1870, "place": "Лека"},
           {"given": "Павло", "surname": "Колодін"}]
KNOWN = {"given": "Іван", "surname": "Колодін", "birth_year": 1880, "birth_place": "Лека", "father_given": "Петро"}
CASES = {   # every tool that takes lang → the calls to check
    "find_sources": [{"limit": 200}, {"country": "UA", "year_from": 1800, "year_to": 1900}],
    "source_details": [{"source_id": s["id"]} for s in sources.catalogue()],
    "where_are_records": [{"place": "Атлантида"}, {"place": "Bolgrad"}, {"place": "Київська губернія"},
                          {"place": "Bessarabia", "year": 1930, "village": "Porumbești"}]
    + [{"place": "Cahul", "year": y} for y in (1800, 1840, 1856, 1865, 1878, 1900, 1930, 1940, 1943, 1950, 2000)],
    "search_online": [{"source": "wikitree", "surname": "Колодін"}],
    "place_history": [{"name": "Porumbești"}],
    "plan_research": [{}, {"country": "UA", "year_from": 1850, "year_to": 1930}, {"country": "MX"}],
    "film_reading_plan": [{"parish": "Лека", "year_from": 1860}, {"parish": "Лека", "year_from": 1860, "year_to": 1862,
                                                                  "films": [{"film": "1", "years": "1860-1861"}]}],
    "dna_match": [{"shared_cm": c} for c in (8, 30, 100, 250, 450, 870, 1750, 2600, 3500, 5000)],
    "estimate_birth_year": [
        {"eldest_child_birth": "1880", "spouse_birth": "1850", "siblings_births": ["1851"], "father_birth": "1825",
         "mother_birth": "1828", "first_marriage": "1876"},
        {"ages": [{"age": 7, "date": "1850"}, {"age": 22, "date": "1882"}, {"age": 30, "date": "1880"}]}],
    "check_match": [{"known": KNOWN, "found": KNOWN}, {"known": KNOWN, "found": {**KNOWN, "birth_year": 1840, "father_given": "Павло"}},
                    {"known": KNOWN, "found": KNOWN, "scan_read": True}],
    "parent_hypothesis": [{"child": CHILD, "candidates": FATHERS}, {"child": CHILD}],
    "audit_tree": [{"file": TREE}],
    "record_guide": [{}] + [{"topic": t} for t in guides.GUIDES],
    "glossary": [{}],
    "project_coverage": [{"project": "uk-test", "action": "mark", "entries": [{"parish": "Лека", "year": 1860, "part": "births"}]},
                         {"project": "uk-test", "places": ["Лека", "Садик"], "year_from": 1860, "year_to": 1862},
                         {"project": "uk-test", "action": "list"}],
    "project_view": [{"project": "uk-test", "what": w} for w in ("summary", "checks", "workflow")],
}


def foreign(value, key=""):
    """The Russian or English strings in an answer, quotations and names left out."""
    if isinstance(value, dict):
        return [x for k, v in value.items() if k not in NAMES for x in foreign(v, k)]
    if isinstance(value, list):
        return [x for v in value for x in foreign(v, key)]
    if not isinstance(value, str):
        return []
    text = re.sub(r"«[^»]*»|\([^()]*[a-z]{3}[^()]*\)|https?://\S+|\*\*[^*\n]*\*\* — ", " ", value)
    return [f"{key}: {value[:160]}"] if RUSSIAN.search(text) or ENGLISH.search(text) else []


class TestUkrainian(unittest.TestCase):
    def test_detector(self):   # an instrument that finds nothing must be shown to find something
        self.assertTrue(foreign({"a": "Ищите по фамилии и году"}))
        self.assertTrue(foreign({"a": "объявление"}))
        self.assertTrue(foreign(["open the page for the user"]))
        self.assertFalse(foreign({"a": "Шукайте за прізвищем у «Памяти народа» та FamilySearch", "name": "Память народа"}))

    def test_every_tool(self):
        async def run():
            tools = {t.name for t in await server.list_tools() if "lang" in t.input_schema["properties"]}
            self.assertEqual(tools, set(CASES), "a tool with lang has no case here")
            for name, calls in CASES.items():
                for args in calls:
                    r = await server.call_tool(name, {**args, "lang": "uk"})
                    answer = r.structured_content if r.structured_content is not None else [c.text for c in r.content]
                    if name == "glossary":   # the terms themselves are Russian, and so are the examples
                        answer = [re.sub(r"\([^)]*\)", "", v) for k, v in (answer.get("result") or answer).items() if len(k) > 1]
                    with self.subTest(tool=name, args=json.dumps(args, ensure_ascii=False)[:80]):
                        self.assertNotIn("error", answer if name != "where_are_records" else {})
                        self.assertEqual(foreign(answer), [])
        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"POSHUK_HOME": home}), \
                mock.patch.object(online, "_get", return_value={"search": [], "entities": {}}), \
                mock.patch.object(online, "_search", return_value={"results": [], "state": "answered"}):
            asyncio.run(run())

    def test_every_source(self):
        cat = {s["id"]: s for s in sources.catalogue()}
        self.assertEqual(set(cat), set(sources_uk.SOURCES))
        stale = {i: sources_uk.mark(s) for i, s in cat.items() if sources_uk.SOURCES[i][2] != sources_uk.mark(s)}
        self.assertEqual(stale, {}, "the original changed: translate again and put the new mark")
        for s in cat.values():
            for k in ("mode_note", "availability_note"):
                if s.get(k):
                    self.assertIn(s[k], sources_uk.NOTES, s["id"])
            for k in ("about", "how"):
                self.assertTrue(re.search("[а-яіїєґ]", sources.text(s, k, "uk")), s["id"])
        self.assertIn("ukrfamily", {s["id"] for s in sources.find(text="дослідницькими")})

    def test_every_province(self):
        self.assertEqual({e["id"] for e in places.P}, set(places_uk.PLACES))
        for e in places.P:
            self.assertEqual(bool(e["note"]), bool(places.note(e, "uk")), e["id"])
            self.assertIn(e, places.find(places.title(e, "uk")))
            self.assertEqual(foreign([places.note(e, "uk"), places.then(e, "uk"), places.title(e, "uk")]), [])

    def test_tables_have_three_languages(self):
        for table in (audit.TEXT, audit.EVENTS, estimate.LABEL, guides.GLOSSARY, sources.RECORD_KINDS, sources.MODES, sources.ACCESS):
            for k, row in table.items():
                self.assertEqual(len(row), len(lang.LANGS), k)
        self.assertEqual(foreign([row[2] for row in list(audit.TEXT.values()) + plan.FIRST_STEPS + plan.PRIORITY]), [])
        self.assertEqual(foreign([row[6] for row in dna.TABLE]), [])

    def test_impossible_is_a_flag(self):
        from poshuk.hypothesis import hypothesis
        for lang_ in lang.LANGS:
            rows = hypothesis(CHILD, FATHERS, lang_)["candidates"]
            self.assertEqual([r["level"] for r in rows], ["strong", "against", "against"], lang_)

    def test_kinship(self):
        for path, want in (("син брата батька", "двоюрідний брат"), ("батько матері", "дід"), ("онука брата", "внучата племінниця"),
                           ("син онука", "правнук"), ("донька тітки", "двоюрідна сестра")):
            self.assertEqual(kinship.describe(path=path)["uk"], want, path)
        self.assertEqual(kinship.describe(2, 0, "F")["uk"], "бабуся")
        for up in range(6):
            for down in range(6):
                if up or down:
                    self.assertEqual(foreign(kinship.describe(up, down, "F")["uk"]), [])

    def test_letters(self):
        for kind in ("dracs_ua", "state_archive_ua", "sbu_ua"):
            self.assertEqual(foreign({k: v for k, v in letters.draft(kind, person="Колодін Іван").items() if k != "kind"}), [], kind)


if __name__ == "__main__":
    unittest.main()
