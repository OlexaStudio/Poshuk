"""What Poshuk changes: stricter matching, tree checks, Ukrainian spellings, who may search a site. All people are invented."""
import unittest

from poshuk import audit, evidence, names, online, sources


def verdict(a, b, **kw):
    return evidence.check_match(a, b, scan_read=True, **kw)["verdict"]


class Matching(unittest.TestCase):
    A = dict(given="Степан", surname="Гончаренко", patronymic="Петрович", birth_year="15.08.1870")

    def test_patronymic_and_year_are_not_proof(self):
        self.assertEqual(verdict(dict(self.A, birth_year=1870), dict(self.A, birth_year=1870)), "probable")

    def test_another_day_of_birth(self):
        r = evidence.check_match(dict(self.A, birth_place="Лубни"), dict(self.A, birth_year="29.07.1870", birth_place="Лубни"))
        self.assertEqual((r["verdict"], r["to_check"]), ("probable", ["birth_year"]))

    def test_julian_and_gregorian_day_are_one_day(self):
        r = evidence.check_match(self.A, dict(self.A, birth_year="27 AUG 1870"), scan_read=True)
        self.assertEqual(r["verdict"], "confirmed")
        self.assertEqual(r["strong_matches"], ["birth_date"])

    def test_another_wife_needs_checking(self):
        a = dict(self.A, birth_year=1870, birth_place="Лубни", spouse_given="Марія")
        r = evidence.check_match(a, dict(a, spouse_given="Катерина"))
        self.assertEqual((r["verdict"], r["to_check"]), ("probable", ["spouse_given"]))

    def test_strong_fact_confirms(self):
        a = dict(self.A, birth_year=1870, spouse_given="Марія")
        self.assertEqual(verdict(a, dict(a, spouse_given="Мария")), "confirmed")

    def test_patronymics_with_the_same_first_letters(self):
        self.assertFalse(evidence._patronymic_match("Александрович", "Алексеевич"))
        for a, b in (("Олексійович", "Алексеевич"), ("Андріївна", "Андреевна"), ("Мойсеевна", "Моисеевна"), ("Михайлович", "Михайлівна"),
                     ("Васильович", "Васильевич")):
            self.assertTrue(evidence._patronymic_match(a, b), (a, b))

    def test_surname_variants_from_the_caller(self):
        self.assertEqual(verdict({"surname": "Зальберг"}, {"surname": "Silberg"}), "different_person")
        self.assertEqual(verdict({"surname": "Зальберг", "surname_variants": ["Silberg"]}, {"surname": "Silberg"}), "version")


class Ukrainian(unittest.TestCase):
    def test_same_surname(self):
        for a, b in (("Бєляєв", "Беляев"), ("Бєляєв", "Beliaev"), ("Бєляев", "Беляев"), ("Бєляєва", "Беляев"), ("Нікітін", "Никитин"), ("Нікітіна", "Никитин"), ("Савицька", "Савицкая"),
                     ("Савицький", "Савицкая"), ("Воробйов", "Воробьев")):
            self.assertTrue(evidence._name_match(a, b, "surname"), (a, b))

    def test_different_surnames_stay_different(self):
        for a, b in (("Нікітін", "Нікішин"), ("Савицький", "Савченко"), ("Гончар", "Гончаренко")):
            self.assertFalse(evidence._name_match(a, b, "surname"), (a, b))

    def test_same_given_name(self):
        for a, b in (("Олена", "Елена"), ("Дмитро", "Дмитрий"), ("Віра", "Вера"), ("Любов", "Любовь"), ("Володимир", "Владимир")):
            self.assertTrue(evidence._name_match(a, b, "given"), (a, b))
        self.assertFalse(evidence._name_match("Любов", "Віра", "given"))

    def test_search_forms(self):
        self.assertIn("Беляев", names.all_forms("Бєляєв"))
        self.assertIn("Бєляєв", names.all_forms("Беляев"))
        self.assertIn("Савицкий", names.all_forms("Савицький"))


def tree(kids, extra=""):
    people = "".join(f"0 @C{i}@ INDI\n1 NAME {n}\n1 SEX F\n1 BIRT\n2 DATE {b}\n" + (f"1 DEAT\n2 DATE {d}\n" if d else "")
                     for i, (n, b, d) in enumerate(kids))
    return ("0 HEAD\n1 CHAR UTF-8\n0 @H@ INDI\n1 NAME Степан /Гончаренко/\n1 SEX M\n0 @W@ INDI\n1 NAME Ганна /Савицька/\n1 SEX F\n" + people
            + "0 @F@ FAM\n1 HUSB @H@\n1 WIFE @W@\n" + "".join(f"1 CHIL @C{i}@\n" for i in range(len(kids))) + extra + "0 TRLR\n")


class Tree(unittest.TestCase):
    def codes(self, *a):
        return audit.report(tree(*a))["counts"]

    def test_child_after_divorce(self):
        div = "1 MARR\n2 DATE 1885\n1 DIV\n2 DATE 27 APR 1886\n"
        self.assertEqual(self.codes([("Марія /Гончаренко/", "12 JUN 1888", "")], div)["born_after_divorce"], 1)
        self.assertNotIn("born_after_divorce", self.codes([("Марія /Гончаренко/", "12 NOV 1886", "")], div))
        self.assertNotIn("born_after_divorce", self.codes([("Марія /Гончаренко/", "1887", "")], div))

    def test_same_child_twice(self):
        self.assertEqual(self.codes([("Любов /Коваль/", "1907", "1987"), ("Любовь /Гончаренко/", "1911", "1988")])["possible_duplicate"], 1)

    def test_child_named_after_a_dead_one(self):
        self.assertNotIn("possible_duplicate", self.codes([("Любов /Гончаренко/", "1907", "1908"), ("Любов /Гончаренко/", "1911", "")]))

    def test_births_too_close(self):
        self.assertEqual(self.codes([("Любов /Г/", "15 MAR 1911", ""), ("Віра /Г/", "1 DEC 1910", "")])["siblings_too_close"], 1)
        self.assertNotIn("siblings_too_close", self.codes([("Любов /Г/", "15 MAR 1911", ""), ("Віра /Г/", "16 MAR 1911", "")]))


class Modes(unittest.TestCase):
    def test_every_source_has_a_mode(self):
        self.assertEqual({s["mode"] for s in sources.catalogue()}, set(sources.MODES))

    def test_live_search_only_where_the_program_may(self):
        ids = {"internet_archive": "archive_org", "open_archives": "openarchieven", "open_list": "openlist"}
        by_id = {s["id"]: s for s in sources.catalogue()}
        for name in online.SOURCES:
            self.assertEqual(by_id[ids.get(name, name)]["mode"], "api", name)

    def test_forbidden_sites_are_manual(self):
        self.assertIn("myheritage", {s["id"] for s in sources.find(mode="manual")})
        self.assertIn("GEDCOM", sources.describe(next(s for s in sources.catalogue() if s["id"] == "myheritage")))


if __name__ == "__main__":
    unittest.main()
