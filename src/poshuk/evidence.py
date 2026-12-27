"""Is the person in a found record the one we are looking for? The rule: a name is never enough — a match needs at
least two independent facts beyond the name, one of them strong (mother, spouse, children, an exact place or an exact
date), and nothing left to explain. A father's name (or patronymic) with a year of birth is not proof: common names
repeat, and a namesake of the same age is the classic mistake."""
import re
import unicodedata

from . import names
from .dates import GED_MONTHS, _jdn_greg, _jdn_jul, normalize_date

INDEPENDENT = {   # field → (label en, label ru)
    "father_given": ("father's given name", "имя отца"), "mother_given": ("mother's given name", "имя матери"),
    "mother_surname": ("mother's maiden name", "девичья фамилия матери"),
    "spouse_given": ("spouse's given name", "имя супруга(и)"), "spouse_surname": ("spouse's surname", "фамилия супруга(и)"),
    "birth_year": ("year of birth", "год рождения"), "birth_place": ("place of birth", "место рождения"),
    "residence": ("place of residence", "место жительства"), "death_year": ("year of death", "год смерти"),
    "children": ("children's names", "имена детей"), "occupation": ("occupation or estate", "занятие или сословие"),
    "patronymic": ("patronymic", "отчество"),
}


# Facts that single a person out. The father's name, the year alone, the town of residence and the occupation do not: many namesakes share them.
STRONG = {"mother_given", "mother_surname", "spouse_given", "spouse_surname", "children", "birth_place",
          "birth_date", "death_date"}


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
    if not a or not b:
        return None
    qualifier = r"\b(\w+)\s+(губерния|область|уезд|район|province|district|gubernia|uezd)\b"
    qa = {kind: name for name, kind in re.findall(qualifier, _norm(a))}
    qb = {kind: name for name, kind in re.findall(qualifier, _norm(b))}
    if any(qa[k] != qb[k] for k in qa.keys() & qb.keys()):
        return False

    def words(value):
        text = _norm(value)
        # A shared province is not a shared village. Remove labelled administrative
        # qualifiers, but keep settlement names; never match just a five-letter prefix.
        text = re.sub(r"\b\w+\s+(?:губерния|область|уезд|район|province|district|gubernia|uezd)\b", " ", text)
        stop = {"village", "село", "деревня", "д", "с", "город", "г", "town", "city", "parish", "приход"}
        return set(text.split()) - stop
    wa, wb = words(a), words(b)
    if not wa or not wb:
        return None
    return wa <= wb or wb <= wa


def _surname_match(known, found):
    """Surnames, with the other surnames the caller knows the person used ("surname_variants": ["Silberg", …])."""
    def every(p):
        extra = p.get("surname_variants") or []
        return [x for x in [p.get("surname"), *(extra if isinstance(extra, list) else [extra])] if x]
    a, b = every(known), every(found)
    return any(_name_match(x, y, "surname") for x in a for y in b) if a and b else None


def check_match(known, found, year_tolerance=3, lang="en"):
    """known / found: {"given", "surname", "surname_variants": [...], "patronymic", "father_given", "mother_given", "mother_surname", "spouse_given",
    "spouse_surname", "birth_year", "birth_place", "residence", "death_year", "children": [...], "occupation"}.
    Returns the verdict with every compared fact."""
    ru = lang == "ru"
    rows, matches, conflicts, to_check = [], [], [], []

    name_ok = _surname_match(known, found)
    given_ok = _name_match(known.get("given"), found.get("given"), "given")
    for field, ok, label in (("surname", name_ok, ("surname", "фамилия")), ("given", given_ok, ("given name", "имя"))):
        if ok is not None:
            rows.append({"field": field, "label": label[1 if ru else 0], "known": known.get(field), "found": found.get(field),
                         "result": "match" if ok else "differs"})

    for field, label in INDEPENDENT.items():
        a, b = known.get(field), found.get(field)
        if not a or not b:
            continue
        if field in ("birth_year", "death_year"):
            ya, yb = _year(a), _year(b)
            if ya is None or yb is None:
                continue
            diff = abs(ya - yb)
            res = "match" if diff <= year_tolerance else "near" if diff <= year_tolerance + 4 else "conflict"
            day = _date_match(a, b)   # two full dates say more than two years
            if day == "match":
                matches.append(field.replace("_year", "_date"))
            elif day == "differs" and res == "match":
                res = "differs"
                to_check.append(field)
        elif field in ("birth_place", "residence"):
            ok = _place_match(a, b)
            if ok is None:
                continue
            res = "match" if ok else "conflict"
        elif field == "children":
            ka = [x for x in (a if isinstance(a, list) else re.split(r"[,;]", a)) if x.strip()]
            kb = [x for x in (b if isinstance(b, list) else re.split(r"[,;]", b)) if x.strip()]
            hits = sum(1 for x in ka if any(_name_match(x.strip(), y.strip(), "given") for y in kb))
            res = "match" if hits >= 2 or (hits == 1 and min(len(ka), len(kb)) == 1) else "near" if hits == 1 else "differs"
        elif field == "occupation":
            res = "match" if _norm(a) == _norm(b) or _norm(a) in _norm(b) or _norm(b) in _norm(a) else "differs"
        else:
            kind = "surname" if field.endswith("surname") else "patronymic" if field == "patronymic" else "given"
            if field == "patronymic":
                ok = _patronymic_match(a, b)
            else:
                ok = _name_match(a, b, kind)
            res = "match" if ok else "conflict" if field in ("father_given", "mother_given", "patronymic") else "differs"
        rows.append({"field": field, "label": label[1 if ru else 0], "known": a, "found": b, "result": res})
        if res == "match":
            matches.append(field)
        elif res == "conflict":
            conflicts.append(field)
        elif res == "differs" and field in STRONG:   # another wife may be a second marriage — or another man
            to_check.append(field)

    # patronymic and father's name are one fact, birth and residence place too when they are equal
    independent = set(matches)
    for ev in ("birth", "death"):   # the day includes the year: one fact, not two
        if ev + "_date" in independent:
            independent.discard(ev + "_year")
    if {"patronymic", "father_given"} <= independent:
        independent.discard("patronymic")
    if {"birth_place", "residence"} <= independent and all(
        _place_match(row.get("birth_place"), row.get("residence")) is True for row in (known, found)
    ):
        independent.discard("residence")
    if name_ok is False:
        verdict = "different_person"
        why = ("Фамилия не сходится ни в одном из вариантов написания." if ru else "The surname does not match in any spelling variant.")
    elif given_ok is False:
        verdict = "conflict"
        conflicts.append("given")
        why = ("Имена различаются; без документа, объясняющего смену имени или прозвище, совпадение не подтверждено."
               if ru else "Given names differ; a record explaining the name change or alias is needed before linking them.")
    elif conflicts:
        verdict = "conflict"
        why = ((f"Противоречие: {', '.join(INDEPENDENT[c][1] for c in conflicts)}. Скорее всего, другой человек — или ошибка писаря; "
                "нужен третий документ.") if ru else
               (f"Conflict in: {', '.join(INDEPENDENT[c][0] for c in conflicts)}. Most likely another person — or a clerk's error; "
                "a third document is needed."))
    elif len(independent) >= 2 and independent & STRONG and not to_check:
        verdict = "confirmed"
        why = ("Совпадают два и больше независимых факта кроме имени, один из них сильный. Запишите, какие именно, "
               "и сошлитесь на снимок документа." if ru else
               "Two or more independent facts besides the name agree, one of them strong. Record which ones and cite the image.")
    elif len(independent) >= 2 and to_check:
        verdict = "probable"
        what = ", ".join(INDEPENDENT[c][1 if ru else 0] for c in to_check)
        why = (f"Не подтверждено: расходится {what}. Это может быть второй брак, дата крещения или ошибка — или тёзка. Нужен документ, который это объяснит."
               if ru else f"Not confirmed: {what} differs. It may be a second marriage, a baptism date or an error — or a namesake. Find a record that explains it.")
    elif len(independent) >= 2:
        verdict = "probable"
        why = ("Совпали только слабые признаки (отчество или имя отца, год, место жительства, занятие) — у тёзок они часто общие. Нужен сильный: "
               "мать, супруг(а), дети, точное место или точная дата." if ru else
               "Only weak facts agree (father's name, year, residence, occupation), and namesakes often share them. Look for a strong one: "
               "mother, spouse, children, the exact place or the exact date.")
    elif len(independent) == 1:
        verdict = "probable"
        why = ("Совпадает один факт кроме имени — «вероятно». Ищите второй: родители, супруг, дети, двор, сословие."
               if ru else "One fact besides the name agrees — 'probable'. Look for a second one: parents, spouse, children, household, estate.")
    else:
        verdict = "insufficient"
        why = ("Совпадает только имя. Однофамилец — не родственник: без второго факта запись не связывать."
               if ru else "Only the name agrees. A namesake is not a relative: do not attach the record without more facts.")
    return {"verdict": verdict, "independent_matches": sorted(independent), "conflicts": conflicts, "to_check": to_check,
            "strong_matches": sorted(independent & STRONG), "explanation": why, "compared": rows}
