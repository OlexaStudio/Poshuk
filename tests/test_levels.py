"""The levels of trust and what counts as an independent fact. All people are invented."""
import unittest

from poshuk import evidence, settlements


def check(a, b, **kw):
    return evidence.check_match(a, b, **{"scan_read": True, "lang": "uk", **kw})


NAME = dict(given="Степан", surname="Гончаренко")


class IndependentFacts(unittest.TestCase):
    def same(self, **fields):
        a = dict(NAME, **fields)
        return check(a, a)

    def test_one_person_is_one_fact(self):
        for person in ("mother", "spouse"):
            r = self.same(**{f"{person}_given": "Марія", f"{person}_surname": "Коваленко"})
            self.assertEqual((r["verdict"], r["independent_matches"], r["strong_matches"]), ("probable", [person], [person]))

    def test_mother_and_a_year_confirm(self):
        self.assertEqual(self.same(mother_given="Марія", birth_year=1870)["verdict"], "confirmed")

    def test_another_maiden_name_is_not_a_match(self):
        a = dict(NAME, mother_given="Марія", mother_surname="Коваленко", birth_year=1870)
        r = check(a, dict(a, mother_surname="Савицька"))
        self.assertEqual((r["verdict"], r["to_check"], r["independent_matches"]), ("probable", ["mother_surname"], ["birth_year"]))

    def test_year_and_country(self):
        r = self.same(birth_year=1870, birth_place="Україна")
        self.assertEqual((r["verdict"], r["independent_matches"]), ("probable", ["birth_year"]))

    def test_father_year_and_occupation_are_weak(self):
        r = self.same(patronymic="Петрович", father_given="Петро", birth_year=1870, occupation="міщанин")
        self.assertEqual((r["verdict"], r["independent_matches"], r["strong_matches"]), ("probable", ["birth_year", "father", "occupation"], []))

    def test_patronymic_against_the_fathers_name(self):
        r = check(dict(NAME, patronymic="Олексійович"), dict(NAME, father_given="Алексей"))
        self.assertEqual(r["independent_matches"], ["father"])
        self.assertTrue(check(dict(NAME, patronymic="Олексійович"), dict(NAME, father_given="Петро"))["contradiction"])

    def test_a_full_date_holds_its_year(self):
        r = self.same(birth_year="15.08.1870")
        self.assertEqual((r["verdict"], r["independent_matches"]), ("probable", ["birth_date"]))

    def test_children(self):
        def kids(a, b):
            return check(dict(NAME, birth_year=1870, children=a), dict(NAME, birth_year=1870, children=b))
        self.assertEqual(kids(["Олена 1918"], [{"given": "Елена", "birth_year": 1918}])["verdict"], "confirmed")
        self.assertEqual(kids("Олена, Марія", "Мария, Елена")["verdict"], "confirmed")
        r = kids(["Олена"], ["Олена"])
        self.assertEqual((r["verdict"], r["strong_matches"], r["independent_matches"]), ("probable", [], ["birth_year", "children"]))
        self.assertEqual(kids(["Олена 1918"], ["Олена 1895"])["to_check"], ["children"])
        self.assertEqual(kids(["Олена", "Олена"], ["Олена"])["strong_matches"], [])   # one child is not counted twice

    def test_initials_prove_nothing_and_contradict_only_by_the_letter(self):
        a = dict(NAME, birth_year=1870, children=["Олена 1918"])
        self.assertEqual(check(a, dict(a, given="С."))["verdict"], "confirmed")
        self.assertEqual(check(NAME, dict(NAME, given="С."))["independent_matches"], [])
        self.assertTrue(check(a, dict(a, given="В."))["contradiction"])


class Places(unittest.TestCase):
    def test_strength(self):
        for a, b, expected in (
            ("с. Гатне", "Гатне", "settlement"), ("Гатне, Київський повіт", "Гатное, Киевскій уѣздъ", "settlement"),
            ("Гатне, Київський повіт", "Гатне, Васильківський повіт", "differs"), ("Лубни", "Чигирин", "differs"),
            ("Київ", "м. Київ, Київська губ.", "big_city"), ("Киевъ", "Kyiv, Ukraine", "big_city"),
            ("Київ, вул. Садова 5", "Київ", "big_city"), ("Fastiv", "Фастів", "settlement"),
            ("Україна", "Україна", None), ("Київська губернія", "Киевской губернии", None),
            ("Лубенський повіт", "Лубенский уезд", None), ("Київська губ.", "Полтавська губ.", "differs"),
            ("Фастів, Київ", "Київ", None), ("Біла Церква", "Белая Церковь", None)):
            self.assertEqual(settlements.compare(a, b), expected, (a, b))
            self.assertEqual(settlements.compare(b, a), expected, (b, a))

    def test_village_is_strong_and_a_capital_is_weak(self):
        for place, verdict in (("Гатне", "confirmed"), ("Київ", "probable"), ("Київська губернія", "probable")):
            a = dict(NAME, birth_year=1870, birth_place=place)
            self.assertEqual(check(a, a)["verdict"], verdict, place)

    def test_born_and_living_in_one_place(self):
        a = dict(NAME, birth_place="Гатне", residence="с. Гатне")
        self.assertEqual(check(a, a)["independent_matches"], ["birth_place"])

    def test_people_move(self):
        a = dict(NAME, birth_place="Гатне", birth_year=1870, residence="Гатне")
        self.assertEqual(check(a, dict(a, residence="Чигирин"))["verdict"], "confirmed")


class Levels(unittest.TestCase):
    FULL = dict(NAME, birth_year=1870, birth_place="Гатне")

    def test_the_scan_must_be_read(self):
        r = check(self.FULL, self.FULL, scan_read=False)
        self.assertEqual((r["verdict"], r["missing"], r["level"]), ("probable", ["scan"], "ймовірно"))

    def test_a_tree_never_confirms(self):
        r = check(self.FULL, self.FULL, source_kind="tree")
        self.assertEqual((r["verdict"], r["missing"]), ("probable", ["document"]))

    def test_only_the_name(self):
        r = check(NAME, NAME)
        self.assertEqual((r["verdict"], r["contradiction"]), ("version", False))

    def test_another_surname_is_not_offered(self):
        self.assertEqual(check(self.FULL, dict(self.FULL, surname="Савицький"))["verdict"], "different_person")

    def test_contradictions(self):
        a = dict(self.FULL, mother_given="Марія", father_given="Петро")
        for field, value in (("given", "Іван"), ("father_given", "Іван"), ("mother_given", "Ганна"), ("birth_place", "Чигирин"), ("birth_year", 1878)):
            r = check(a, dict(a, **{field: value}))
            self.assertEqual((r["verdict"], r["contradiction"], r["conflicts"]), ("version", True, [field]), field)

    def test_the_year_limit_is_a_setting(self):
        other = dict(self.FULL, birth_year=1877)
        self.assertEqual((check(self.FULL, other)["verdict"], check(self.FULL, other)["to_check"]), ("probable", ["birth_year"]))
        self.assertEqual(check(self.FULL, other, year_limit=5)["verdict"], "version")
        self.assertEqual(check(self.FULL, other)["limits"]["year_limit"], 7)

    def test_only_a_person_disproves(self):
        r = check(self.FULL, self.FULL, rejected="інший Степан, помер 1880 року")
        self.assertEqual((r["verdict"], r["level"]), ("disproved", "спростовано"))
        self.assertIn("помер 1880", r["explanation"])

    def test_a_later_record_only_states_the_birth(self):
        r = check(self.FULL, dict(self.FULL, record_year=1942))
        self.assertIn("зі слів", r["note"])
        self.assertNotIn("note", check(self.FULL, dict(self.FULL, record_year=1870)))

    def test_every_language(self):
        for lang, word in (("en", "confirmed"), ("ru", "подтверждено"), ("uk", "підтверджено")):
            self.assertEqual(check(self.FULL, self.FULL, lang=lang)["level"], word)


if __name__ == "__main__":
    unittest.main()
