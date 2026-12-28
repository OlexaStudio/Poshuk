"""Control cases on real family data. They live outside the repository: .poshuk-local.json (never committed) holds
{"control": "/path/to/the/folder"} with cases.json. Without the folder the tests are skipped."""
import json
import unittest
from pathlib import Path

from poshuk import audit, evidence

LOCAL = Path(__file__).resolve().parent.parent / ".poshuk-local.json"
CONTROL = Path(json.loads(LOCAL.read_text(encoding="utf-8"))["control"]) if LOCAL.exists() else None


@unittest.skipUnless(CONTROL and (CONTROL / "cases.json").exists(), "no private control set on this computer")
class Control(unittest.TestCase):
    def test_cases(self):
        cases = json.loads((CONTROL / "cases.json").read_text(encoding="utf-8"))
        for c in cases["match"]:
            with self.subTest(case=c["name"]):
                r = evidence.check_match(c["known"], c["found"], **c.get("options", {}))
                for key, value in c["expect"].items():
                    self.assertEqual(r[key], value, key)
                self.assertNotIn(r["verdict"], c.get("never", []))

    def test_tree(self):
        cases = json.loads((CONTROL / "cases.json").read_text(encoding="utf-8"))
        tree = CONTROL / cases.get("gedcom", "tree.ged")
        if not tree.exists():
            self.skipTest("the family tree was not exported yet")
        items = audit.report(str(tree), limit=10000)["items"]
        for c in cases["tree"]:
            with self.subTest(case=c["name"]):
                self.assertTrue([i for i in items if i["code"] == c["code"] and all(w in i["text"] for w in c["words"])])


if __name__ == "__main__":
    unittest.main()
