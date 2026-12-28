"""Is the person in a found record the one we are looking for? A name is never enough. "Confirmed" needs a scan that was
read, two independent facts beyond the name, one of them strong, and nothing left to explain. A father's name with a
year of birth is not proof: common names repeat, and a namesake of the same age is the classic mistake.

One person is one fact: the mother's given name and her maiden name are one match, so are the names of the spouse; all the
children together are one fact, and a full date already holds its year."""
import re
import unicodedata

from . import names, settlements
from .dates import GED_MONTHS, _jdn_greg, _jdn_jul, normalize_date
from .lang import idx, pick

LABELS = {   # field or fact → (en, ru, uk)
    "surname": ("surname", "фамилия", "прізвище"), "given": ("given name", "имя", "ім'я"),
    "father": ("father", "отец", "батько"), "mother": ("mother", "мать", "мати"), "spouse": ("spouse", "супруг(а)", "чоловік або дружина"),
    "father_given": ("father's given name", "имя отца", "ім'я батька"), "mother_given": ("mother's given name", "имя матери", "ім'я матері"),
    "mother_surname": ("mother's maiden name", "девичья фамилия матери", "дівоче прізвище матері"),
    "spouse_given": ("spouse's given name", "имя супруга(и)", "ім'я чоловіка або дружини"),
    "spouse_surname": ("spouse's surname", "фамилия супруга(и)", "прізвище чоловіка або дружини"),
    "birth_year": ("year of birth", "год рождения", "рік народження"), "birth_date": ("date of birth", "дата рождения", "дата народження"),
    "birth_place": ("place of birth", "место рождения", "місце народження"),
    "residence": ("place of residence", "место жительства", "місце проживання"),
    "death_year": ("year of death", "год смерти", "рік смерті"), "death_date": ("date of death", "дата смерти", "дата смерті"),
    "children": ("children", "дети", "діти"), "occupation": ("occupation or estate", "занятие или сословие", "професія або стан"),
    "patronymic": ("patronymic", "отчество", "по батькові"),
}
LEVELS = {   # verdict → (en, ru, uk). "Disproved" and "family memory" are set only by a person.
    "confirmed": ("confirmed", "подтверждено", "підтверджено"), "probable": ("probable", "вероятно", "ймовірно"),
    "version": ("version", "версия", "версія"), "disproved": ("disproved", "опровергнуто", "спростовано"),
    "family_memory": ("family memory", "семейное воспоминание", "родинний спогад"),
    "different_person": ("another person — not offered", "другой человек — запись не предлагается", "інша людина — запис не пропонується"),
}
SOURCE_KINDS = ("document", "index", "tree")   # somebody's tree, WikiTree included, never gives more than "probable"
YEAR_TOLERANCE = 3   # ages in records drift
YEAR_LIMIT = 7       # a working limit: years further apart contradict each other


def _exact(v):
    """A full date → (y, m, d); None for a bare year, a month or an approximate date."""
    n = normalize_date(v)
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", n or "")
    if m:
        return int(m[1]), int(m[2]), int(m[3])
    m = re.fullmatch(r"(\d{1,2}) ([A-Z]{3}) (\d{4})", n or "")
    return (int(m[3]), GED_MONTHS.index(m[2]) + 1, int(m[1])) if m and m[2] in GED_MONTHS else None


def _date_match(a, b):
    """'match' for one day, also when one side is Julian and the other Gregorian; otherwise 'differs'. None: not two full dates."""
    da, db = _exact(a), _exact(b)
    if not da or not db:
        return None
    same = da == db or _jdn_jul(*da) == _jdn_greg(*db) or _jdn_greg(*da) == _jdn_jul(*db)
    return "match" if same else "differs"


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode() if re.search(r"[a-z]", str(s or "").lower()) else str(s or "")
    s = s.lower().replace("ё", "е").replace("ъ", "").replace("і", "и").replace("ѣ", "е")
    return re.sub(r"[^\w ]+", " ", s).strip()


def _forms(value, kind):
    if not value:
        return set()
    v = str(value).strip()
    forms = {v} | set(names.all_forms(v, kind, limit=60))
    if kind == "given":
        forms |= set(names.given_equivalents(v))
    if kind == "patronymic":
        forms |= set(names.patronymic_forms(v))
    out = {_norm(x) for x in forms if x}
    # the same key for Ukrainian, Russian and pre-1918 spellings of the name itself (not of its guessed misspellings)
    own = {v} | (set(names.gendered(v)) if kind == "surname" else set(names.given_equivalents(v)) if kind == "given" else set())
    return out | {names.fold(x) for x in own if names._cyr(x)}


def _fathers(patronymic):
    """The father's given names a Ukrainian or Russian patronymic may stand for: Олексіївна → {Олексій…}."""
    p = str(patronymic or "").strip().lower()
    m = re.match(r"(.+?)(йович|ьович|ович|евич|євич|ївна|івна|йовна|овна|евна)$", p)
    if not m:
        return set()
    stem = m[1]
    tries = {stem, stem + "й", stem + "ь", stem + "о", stem + "ій", stem + "ий", re.sub("ь$", "", stem) + "ий", re.sub("ь$", "", stem) + "ій"}
    return {t for t in tries if t in names.GIVEN_INDEX}


def _patronymic_match(a, b):
    if _name_match(a, b, "patronymic"):
        return True
    fa, fb = _fathers(a), _fathers(b)
    if fa and fb:   # both fathers are known names: Александрович is not Алексеевич, whatever the first letters
        return any(_forms(x, "given") & _forms(y, "given") for x in fa for y in fb)
    return names.fold(str(a))[:4] == names.fold(str(b))[:4]


PARTICLES = {"de", "del", "de la", "y", "e", "da", "do", "dos", "das", "van", "von", "der", "di", "la", "le", "du"}


def _parts(value):
    """'Pérez García' → ['Pérez', 'García']; 'de la Cruz y Sánchez' → ['Cruz', 'Sánchez']. Hispanic records carry the
    father's and the mother's surname (Portuguese: mother's, then father's); one shared part is a match."""
    words = [w for w in re.split(r"[\s-]+", str(value)) if w and w.lower() not in PARTICLES]
    return words or [str(value)]


def _name_match(a, b, kind):
    if not a or not b:
        return None
    if kind == "surname":
        pa, pb = _parts(a), _parts(b)
        if len(pa) > 1 or len(pb) > 1:
            return any(_forms(x, kind) & _forms(y, kind) for x in pa for y in pb)
    return bool(_forms(a, kind) & _forms(b, kind))


def _year(v):
    m = re.search(r"\d{4}", str(v or ""))
    return int(m[0]) if m else None


def _place_match(a, b):
    """True, False or None (not comparable) — for callers that do not need to know how strong the match is."""
    r = settlements.compare(a, b)
    return None if r is None else r != "differs"


def _surname_match(known, found):
    """Surnames, with the other surnames the caller knows the person used ("surname_variants": ["Silberg", …])."""
    def every(p):
        extra = p.get("surname_variants") or []
        return [x for x in [p.get("surname"), *(extra if isinstance(extra, list) else [extra])] if x]
    a, b = every(known), every(found)
    return any(_name_match(x, y, "surname") for x in a for y in b) if a and b else None


def _initial(v):
    v = str(v or "").strip().rstrip(".")
    return v.lower() if len(v) == 1 else ""


def _person_name(a, b, kind):
    """'match', 'differs', 'initial' (the initial fits — that proves nothing) or None."""
    if not a or not b:
        return None
    if _initial(a) or _initial(b):
        def firsts(v):
            return {names.fold(v)} if _initial(v) else {f[0] for f in _forms(v, kind) if f}
        x, y = firsts(_initial(a) or a), firsts(_initial(b) or b)
        if not any(names._cyr(p) == names._cyr(q) for p in x for q in y):
            return None
        return "initial" if x & y else "differs"
    ok = _patronymic_match(a, b) if kind == "patronymic" else _name_match(a, b, kind)
    return "match" if ok else "differs"


def _children(value):
    """["Олена 1918", {"given": "Марія", "birth_year": 1920}] or "Олена 1918, Марія" → [(given, year or None)]."""
    if isinstance(value, dict):
        value = [value]
    items = value if isinstance(value, (list, tuple)) else re.split(r"[,;]", str(value))
    out = []
    for x in items:
        if isinstance(x, dict):
            given, year = str(x.get("given") or x.get("name") or "").strip(), _year(x.get("birth_year") or x.get("birth_date"))
        else:
            given, year = re.sub(r"[\s,(]*\d.*$", "", str(x)).strip(), _year(x)
        if given:
            out.append((given, year))
        elif year and out and out[-1][1] is None:   # «Олена, 1918»
            out[-1] = (out[-1][0], year)
    return out


def _compare_children(a, b, year_limit):
    """Strong: two children agree, or one child together with the year of birth. The name of one child is a weak fact."""
    left, hits, dated = _children(b), 0, False
    if not left or not _children(a):
        return None
    for given, year in _children(a):
        same = [c for c in left if _name_match(given, c[0], "given") and not (year and c[1] and abs(year - c[1]) > year_limit)]
        if same:
            best = min(same, key=lambda c: abs(year - c[1]) if year and c[1] else 99)
            left.remove(best)
            hits += 1
            dated = dated or bool(year and best[1] and abs(year - best[1]) <= 1)   # one year apart: the calendar or the clerk
    return "strong" if hits >= 2 or dated else "weak" if hits else "differs"


def check_match(known, found, year_tolerance=YEAR_TOLERANCE, lang="en", year_limit=YEAR_LIMIT, scan_read=False,
                source_kind="document", rejected=""):
    """known / found: {"given", "surname", "surname_variants": [...], "patronymic", "father_given", "mother_given", "mother_surname",
    "spouse_given", "spouse_surname", "birth_year", "birth_place", "residence", "death_year", "children": [...], "occupation"};
    found may add "record_year". scan_read: the image itself was read, not an index line. rejected: the reason a person
    gave for turning the record down. Returns the level with every compared fact and what is missing for "confirmed"."""
    if source_kind not in SOURCE_KINDS:
        raise ValueError(f"source_kind is one of {', '.join(SOURCE_KINDS)}")
    year_limit = max(int(year_limit), int(year_tolerance))
    rows, conflicts, to_check = [], [], []
    facts = {}   # an independent fact → "strong" / "weak"

    def row(field, a, b, result, **extra):
        rows.append({"field": field, "label": LABELS[field][idx(lang)], "known": a, "found": b, "result": result, **extra})

    name_ok = _surname_match(known, found)
    if name_ok is not None:
        row("surname", known.get("surname"), found.get("surname"), "match" if name_ok else "differs")
    given = _person_name(known.get("given"), found.get("given"), "given")
    if given:
        row("given", known.get("given"), found.get("given"), given)
        if given == "differs":
            conflicts.append("given")

    # the father: his name and the patronymic say one thing, and it is a weak one
    father = []
    for field, kind in (("father_given", "given"), ("patronymic", "patronymic")):
        res = _person_name(known.get(field), found.get(field), kind)
        if res:
            row(field, known[field], found[field], "conflict" if res == "differs" else res)
            father.append(res)
            if res == "differs":
                conflicts.append(field)
    if not father:   # one record gives the father, the other only the patronymic
        for a, b in ((known, found), (found, known)):
            stems = _fathers(a.get("patronymic"))
            if stems and b.get("father_given") and not _initial(b["father_given"]):
                same = any(_forms(x, "given") & _forms(b["father_given"], "given") for x in stems)
                row("father", known.get("father_given") or known.get("patronymic"), found.get("father_given") or found.get("patronymic"),
                    "match" if same else "conflict")
                father.append("match" if same else "differs")
                if not same:
                    conflicts.append("father")
                break
    if "match" in father and "differs" not in father:
        facts["father"] = "weak"

    # the mother and the spouse: one person is one fact, however many of the names agree
    for person in ("mother", "spouse"):
        got = {}
        for part in ("given", "surname"):
            field = f"{person}_{part}"
            res = _person_name(known.get(field), found.get(field), part)
            if res:
                got[part] = res
                contradiction = res == "differs" and person == "mother" and (part == "given" or got.get("given") != "match")
                row(field, known[field], found[field], "conflict" if contradiction else res)
                if contradiction:
                    conflicts.append(field)
                elif res == "differs":   # another wife may be a second marriage — or another man
                    to_check.append(field)
        if "match" in got.values() and "differs" not in got.values():
            facts[person] = "strong"

    for event in ("birth", "death"):
        field = f"{event}_year"
        a, b = known.get(field), found.get(field)
        ya, yb = _year(a), _year(b)
        if ya is None or yb is None:
            continue
        diff, day = abs(ya - yb), _date_match(a, b)   # two full dates say more than two years
        extra = {}
        recorded = _year(found.get("record_year"))
        if event == "birth" and recorded and recorded - yb > 1:   # a card of 1942 proves the card, not the birth
            extra["as_stated"] = True
        if day == "match":
            facts[f"{event}_date"] = "strong"
            row(field, a, b, "match", **extra)
        elif diff > year_limit:
            conflicts.append(field)
            row(field, a, b, "conflict", **extra)
        else:
            if diff <= year_tolerance:
                facts[field] = "weak"
            if day == "differs" or diff > year_tolerance:
                to_check.append(field)
            row(field, a, b, "differs" if day == "differs" else "match" if diff <= year_tolerance else "near", **extra)

    for field in ("birth_place", "residence"):
        a, b = known.get(field), found.get(field)
        if not a or not b:
            continue
        res = settlements.compare(a, b)
        if res is None:
            row(field, a, b, "not_counted")
        elif res == "differs":   # people move, but nobody is born twice
            row(field, a, b, "conflict" if field == "birth_place" else "differs")
            if field == "birth_place":
                conflicts.append(field)
        else:
            row(field, a, b, "match")
            facts[field] = "strong" if field == "birth_place" and res == "settlement" else "weak"
    if {"birth_place", "residence"} <= facts.keys() and all(_place_match(p["birth_place"], p["residence"]) for p in (known, found)):
        del facts["residence"]   # born and living in one place: one fact

    if known.get("children") and found.get("children"):
        res = _compare_children(known["children"], found["children"], year_limit)
        if res:
            row("children", known["children"], found["children"], "differs" if res == "differs" else "match")
            if res == "differs":
                to_check.append("children")
            else:
                facts["children"] = res
    a, b = _norm(known.get("occupation")), _norm(found.get("occupation"))
    if a and b:
        same = a in b or b in a
        row("occupation", known["occupation"], found["occupation"], "match" if same else "differs")
        if same:
            facts["occupation"] = "weak"

    # the rules, from the top: the first that fits decides
    strong = sorted(f for f, s in facts.items() if s == "strong")
    missing = [code for code, lacks in (("document", source_kind == "tree"), ("scan", source_kind != "tree" and not scan_read),
                                        ("second_fact", len(facts) < 2), ("strong_fact", not strong), ("explanation", bool(to_check))) if lacks]
    contradiction = bool(conflicts)
    if str(rejected or "").strip():
        verdict = "disproved"
    elif name_ok is False:
        verdict = "different_person"
    elif contradiction:
        verdict = "version"
    elif not missing:
        verdict = "confirmed"
    else:
        verdict = "probable" if facts else "version"
    out = {"verdict": verdict, "level": LEVELS[verdict][idx(lang)], "contradiction": contradiction,
           "independent_matches": sorted(facts), "strong_matches": strong, "conflicts": conflicts, "to_check": to_check,
           "missing": missing if verdict in ("probable", "version") else [],
           "explanation": _explain(verdict, lang, conflicts, to_check, facts, missing, rejected),
           "limits": {"year_tolerance": year_tolerance, "year_limit": year_limit}, "compared": rows}
    if any(r.get("as_stated") for r in rows):
        out["note"] = pick(lang, "The date of birth in this record is as stated by the person, until the birth record is found.",
                           "Дата рождения в этой записи — со слов, пока не найдена метрика.",
                           "Дата народження в цьому записі — зі слів, доки не знайдено метрики.")
    return out


MISSING = {   # what "confirmed" still lacks → (en, ru, uk)
    "document": ("a document: this is somebody's tree", "документа: это чужое дерево", "документа: це чуже дерево"),
    "scan": ("a scan that was read", "прочитанного скана", "прочитаного скану"),
    "second_fact": ("a second independent fact", "второго независимого факта", "другого незалежного факту"),
    "strong_fact": ("a strong fact (mother, spouse, children, the village of birth or an exact date)",
                    "сильного факта (мать, супруг(а), дети, село рождения или точная дата)",
                    "сильного факту (мати, подружжя, діти, село народження або точна дата)"),
    "explanation": ("a record that explains the difference", "документа, который объяснит расхождение", "документа, який пояснить розбіжність"),
}


def _explain(verdict, lang, conflicts, to_check, facts, missing, rejected):
    def listed(fields):
        return ", ".join(dict.fromkeys(LABELS[f][idx(lang)] for f in fields))
    if verdict == "disproved":
        return pick(lang, "A person turned the record down: ", "Человек отклонил запись: ", "Людина відхилила запис: ") + str(rejected).strip()
    if verdict == "different_person":
        return pick(lang, "The surname does not match in any spelling variant.", "Фамилия не сходится ни в одном из вариантов написания.",
                    "Прізвище не збігається в жодному написанні.")
    if conflicts:
        what = listed(conflicts)
        return pick(lang, f"Contradiction: {what}. Most likely another person — or a clerk's error; a third document is needed.",
                    f"Противоречие: {what}. Скорее всего, другой человек — или ошибка писаря; нужен третий документ.",
                    f"Суперечність: {what}. Найімовірніше, це інша людина або помилка писаря; потрібен третій документ.")
    if verdict == "version":
        return pick(lang, "Only the name agrees. A namesake is not a relative: do not attach the record without more facts.",
                    "Совпадает только имя. Однофамилец — не родственник: без других фактов запись не связывать.",
                    "Збіглося тільки ім'я. Тезка — не родич: без інших фактів запис не прив'язуйте.")
    text = pick(lang, f"Agree: {listed(sorted(facts))}.", f"Совпадает: {listed(sorted(facts))}.", f"Збіглося: {listed(sorted(facts))}.")
    if verdict == "confirmed":
        return text + pick(lang, " Two or more independent facts, one of them strong. Cite the image.",
                           " Два и больше независимых факта, один из них сильный. Сошлитесь на снимок документа.",
                           " Два або більше незалежні факти, один із них сильний. Пошліться на знімок документа.")
    if to_check:
        text += pick(lang, f" Differs: {listed(to_check)}.", f" Расходится: {listed(to_check)}.", f" Розбіжність: {listed(to_check)}.")
    lack = "; ".join(MISSING[m][idx(lang)] for m in missing)
    return text + pick(lang, f" To confirm it, find: {lack}.", f" Для «подтверждено» не хватает: {lack}.", f" Для «підтверджено» бракує: {lack}.")
