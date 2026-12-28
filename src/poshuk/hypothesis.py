"""Parent hypotheses from a patronymic. A patronymic names the father's given name, not the father: in a village with
three Ivans it does not say which one. But a working hypothesis is how research moves on — so this ranks candidates by
patronymic, place and dates, lists the arguments for and against, says which record would settle it and warns about
namesakes from a neighbouring village. The result is always a hypothesis, never a link in the tree."""
import re

from . import evidence
from .lang import pick

PATRONYMIC = re.compile(r"(?i)(ович|евич|овна|евна|ична|инична|ич)(?:а|у|ем)?$")


def father_names(patronymic):
    """Петрович → Пётр/Петр; Васильевич → Василий; Андреевич → Андрей; Ильич → Илья; Кузьминична → Кузьма."""
    p = str(patronymic or "").strip()
    if not p:
        return []
    low = p.lower().replace("ё", "е")
    low = re.sub(r"(а|у|ем)$", "", low) if re.search(r"(вича|вичу|вичем)$", low) else low
    out = []
    m = re.match(r"(.+?)(инична|инишна)$", low) or re.match(r"(.+?)(ич|ична|ишна)$", low)
    if m and re.search(r"(ов|ев)$", m[1]):
        m = None
    if m:   # Ильич → Илья, Лукич → Лука, Кузьминична → Кузьма
        s = m[1]
        out.append(s + "я" if s.endswith("ь") else s + "а")
    m = re.match(r"(.+?)(евич|евна)$", low)
    if m:   # Васильевич → Василий, Андреевич → Андрей
        s = m[1]
        out.append(s[:-1] + "ий" if s.endswith("ь") else s + "й" if s[-1:] in "аеиоуэюя" else s)
    elif re.match(r"(.+?)(ович|овна)$", low):   # Петрович → Петр
        out.append(re.match(r"(.+?)(ович|овна)$", low)[1])
    elif re.match(r"(.+?)(ов|ев|ин)(а)?( сын| дочь)?$", low) and not out:   # the old short form: Петров сын
        out.append(re.match(r"(.+?)(ов|ев|ин)", low)[1])
    m = re.match(r"(.+?)(ovich|ovitch|owitsch|ovna|evich|evitch|evna|ich|ichna)$", low)
    if m and not out:   # Latin: Ivanovich → Ivan, Vasilievich → Vasili, Andreevna → Andrei, Ilyich → Ilya
        s = m[1]
        out.append(s + "a" if m[2] in ("ich", "ichna") else s.rstrip("i") + "i" if m[2].startswith("ev") else s)
    out = [x[:1].upper() + x[1:] for x in out if len(x) > 1]
    return list(dict.fromkeys(out))


def _given_match(father_forms, given):
    if not given:
        return None
    g = evidence._forms(given, "given")
    return any(evidence._forms(f, "given") & g for f in father_forms)


def _y(v):
    return evidence._year(v)


def _same_surname(a, b):
    return evidence._name_match(a, b, "surname")


def _place(a, b):
    return evidence._place_match(a, b)


def assess(child, candidate, father_forms, lang="en"):
    pro, con, warn, tags = [], [], [], []
    impossible = False   # set where the argument is found, never read back from its wording
    by = _y(child.get("birth_year"))
    cb, cd = _y(candidate.get("birth_year")), _y(candidate.get("death_year"))
    sex = str(candidate.get("sex", "M")).upper()[:1]

    gm = _given_match(father_forms, candidate.get("given"))
    if gm is True:
        pro.append(pick(lang, "the patronymic fits the given name", "отчество соответствует имени", "по батькові відповідає імені"))
        tags.append("patronymic")
    elif gm is False:
        con.append(pick(lang, "the patronymic does not fit the given name", "отчество не соответствует имени",
                        "по батькові не відповідає імені"))
        impossible = True
    sm = _same_surname(child.get("surname"), candidate.get("surname"))
    if sm is True:
        pro.append(pick(lang, "same surname (in some spelling)", "та же фамилия (в каком-то написании)",
                        "те саме прізвище (в якомусь написанні)"))
        tags.append("surname")
    elif sm is False:
        con.append(pick(lang, "another surname — possible only if surnames were not yet fixed or one of them is a nickname",
                        "другая фамилия — возможно, только если фамилии ещё не устоялись или одна из них прозвище",
                        "інше прізвище — можливо, лише якщо прізвища ще не усталилися або одне з них — прізвисько"))
    pm = _place(child.get("place"), candidate.get("place"))
    if pm is True:
        pro.append(pick(lang, "same village", "то же село", "те саме село"))
        tags.append("village")
    elif pm is False:
        warn.append(pick(
            lang,
            "a namesake from another village: the same given name and surname in a neighbouring village are common — "
            "it needs a record that links the villages (a move, a marriage, the same household in a revision list)",
            "однофамилец из другого села: те же имя и фамилия в соседнем селе — обычное дело; нужна запись, которая "
            "связывает сёла (переезд, брак, тот же двор в ревизской сказке)",
            "однофамілець з іншого села: ті самі ім'я та прізвище в сусідньому селі — звична річ; потрібен запис, який "
            "пов'язує села (переїзд, шлюб, той самий двір у ревізькій казці)"))
    if by and cb:
        gap = by - cb
        lo, hi = (18, 60) if sex != "F" else (16, 46)
        if gap < lo - 2 or gap > hi + 5:
            con.append(pick(lang, f"age at the child's birth: {gap} — outside {lo}–{hi}",
                            f"возраст при рождении ребёнка: {gap} — вне {lo}–{hi}",
                            f"вік на час народження дитини: {gap} — поза межами {lo}–{hi}"))
            impossible = True
        else:
            pro.append(pick(lang, f"age at the child's birth: {gap}", f"возраст при рождении ребёнка: {gap}",
                            f"вік на час народження дитини: {gap}"))
            tags.append("age")
    if by and cd and cd < by - 1:
        con.append(pick(lang, f"died in {cd}, before the child was born ({by})", f"умер в {cd} г., до рождения ребёнка ({by})",
                        f"смерть у {cd} р., до народження дитини ({by})"))
        impossible = True
    # naming after the grandfather: a son of the child named like the candidate
    grandsons = [x for x in (child.get("children_given") or []) if x]
    if candidate.get("given") and any(_given_match([candidate["given"]], g) for g in grandsons):
        pro.append(pick(lang, "a son of the child bears the candidate's name (grandsons were often named after a grandfather) — a weak clue",
                        "сын ребёнка носит имя кандидата (внуков часто называли в честь деда) — слабый довод",
                        "син дитини має ім'я кандидата (онуків часто називали на честь діда) — слабкий довід"))
        tags.append("grandson")
    # godparents and sureties from the candidate's family
    for role, people in (("godparents", child.get("godparents")), ("sureties", child.get("sureties"))):
        god = role == "godparents"
        for person in people or []:
            text = str(person).strip()
            if text and candidate.get("surname") and _same_surname(text.split()[-1], candidate["surname"]):
                pro.append(pick(
                    lang,
                    f"{'a godparent' if god else 'a surety at the marriage'} with the candidate's surname: {text} — families chose their own kin; a weak clue",
                    f"{'крёстный' if god else 'поручитель на свадьбе'} с фамилией кандидата: {text} — брали своих; слабый довод",
                    f"{'серед хрещених' if god else 'серед поручителів на шлюбі'} є прізвище кандидата: {text} — брали своїх; слабкий довід"))
                if "godparent" not in tags:
                    tags.append("godparent")
    kids = candidate.get("children") or []
    if child.get("given") and any(_given_match([k], child["given"]) for k in kids):
        pro.append(pick(lang, "a record of the candidate's household lists a child of this name — the strongest clue here; cite it",
                        "в записи о семье кандидата есть ребёнок с этим именем — самый сильный довод; сошлитесь на неё",
                        "у записі про родину кандидата є дитина з цим ім'ям — найсильніший довід; пошліться на нього"))
        tags.append("household")
    weights = {"patronymic": 2, "surname": 1, "village": 2, "age": 1, "grandson": 1, "godparent": 1, "household": 3}
    score = sum(weights[k] for k in tags) - 2 * len(warn)
    level = "against" if impossible else "strong" if score >= 7 and not warn else "moderate" if score >= 4 else "weak"
    return {"candidate": candidate, "level": level, "for": pro, "against": con, "warnings": warn}


SETTLE = [   # the records that settle a father → (en, ru, uk)
    ("The child's birth or baptism record: it names the father (and usually the mother) — the record that settles it.",
     "Запись о рождении или крещении ребёнка: в ней назван отец (и обычно мать) — она и решит вопрос.",
     "Запис про народження або хрещення дитини: у ньому названо батька (і зазвичай матір) — він і вирішить питання."),
    ("A revision list, confession list or census where the child is listed in the candidate's household as a son or daughter.",
     "Ревизская сказка, исповедная ведомость или перепись, где ребёнок записан в дворе кандидата сыном или дочерью.",
     "Ревізька казка, сповідна відомість або перепис, де дитину записано у дворі кандидата сином чи донькою."),
    ("The child's marriage record if it names the father ('son of …'), and the sureties — often the groom's or bride's kin.",
     "Запись о браке ребёнка, если в ней назван отец («сын такого-то»), и поручители — часто родня жениха или невесты.",
     "Запис про шлюб дитини, якщо в ньому названо батька («син такого-то»), і поручителі — часто рідня молодого чи молодої."),
    ("Records of the candidate's other children: the same mother and the same household confirm the family.",
     "Записи о других детях кандидата: та же мать и тот же двор подтверждают семью.",
     "Записи про інших дітей кандидата: та сама мати й той самий двір підтверджують родину."),
]
LEVELS_UK = {"strong": "сильна", "moderate": "середня", "weak": "слабка", "against": "проти"}


def hypothesis(child, candidates=None, lang="en"):
    child = dict(child or {})
    father_forms = father_names(child.get("patronymic"))
    if child.get("father_given"):
        father_forms = list(dict.fromkeys([child["father_given"]] + father_forms))
    if not father_forms:
        raise ValueError("give the child's patronymic (Петрович, Ivanovna) or the father's given name as recorded")
    rows = [assess(child, c, father_forms, lang) for c in (candidates or [])]
    order = {"strong": 0, "moderate": 1, "weak": 2, "against": 3}
    rows.sort(key=lambda r: (order[r["level"]], -len(r["for"])))
    viable = [r for r in rows if r["level"] != "against"]
    notes = []
    if len(viable) > 1 and viable[0]["level"] == viable[1]["level"]:
        notes.append(pick(
            lang, "Several candidates fit equally: the name and the place cannot choose between them. Keep all as open leads.",
            "Несколько кандидатов подходят одинаково: имя и место не выбирают между ними. Держите всех как открытые наводки.",
            "Кілька кандидатів підходять однаково: ім'я та місце не дають вибрати між ними. Тримайте всіх як відкриті зачіпки."))
    settle = [pick(lang, *row) for row in SETTLE]
    rule = pick(
        lang,
        "A hypothesis, not a link: do not attach the parent in the tree. Save it as an open lead (project_save kind='lead') "
        "or write 'probably' in the notes, with the arguments, until a record above confirms it (check_match).",
        "Это гипотеза, а не связь: не связывайте родителя в древе. Сохраните её открытой наводкой (project_save kind='lead') "
        "или с пометкой «вероятно» в заметках, с доводами, пока запись из списка выше её не подтвердит (check_match).",
        "Це гіпотеза, а не зв'язок: не приєднуйте батька в дереві. Збережіть її відкритою зачіпкою (project_save kind='lead') "
        "або з позначкою «ймовірно» в нотатках, з доводами, доки запис зі списку вище її не підтвердить (check_match).")
    out = {"status": "hypothesis", "father_given_from_patronymic": father_forms, "candidates": rows, "settle_with": settle,
           "rule": rule}
    if not candidates:
        who = " / ".join(father_forms[:3])
        out["find_candidates"] = pick(
            lang,
            f"Look for men named {who} in the same village (and the next ones) who were 18–60 when "
            "the child was born: revision lists, confession lists, the baptisms of the child's siblings. Then call again with "
            "them as candidates.",
            f"Ищите мужчин по имени {who} в том же селе (и соседних), которым при рождении ребёнка "
            "было 18–60 лет: ревизские сказки, исповедные ведомости, крещения братьев и сестёр ребёнка. Потом вызовите снова "
            "с ними как кандидатами.",
            f"Шукайте чоловіків на ім'я {who} у тому самому селі (і сусідніх), яким на час народження дитини "
            "було 18–60 років: ревізькі казки, сповідні відомості, хрещення братів і сестер дитини. Потім викличте знову "
            "з ними як кандидатами.")
    if viable:
        best = viable[0]
        c = best["candidate"]
        who = " ".join(x for x in (c.get("given"), c.get("surname")) if x) or c.get("id", "?")
        kid = f"{child.get('given', '')} {child.get('surname', '')}"
        title = pick(lang, f"Is {who} the father of {kid}? (hypothesis: {best['level']})",
                     f"{who} — отец {kid}? (гипотеза: {best['level']})",
                     f"{who} — батько для {kid}? (гіпотеза: {LEVELS_UK[best['level']]})")
        out["lead"] = {"title": title.replace("  ", " "),
                       "record": settle[0], "next": settle[0], "checked": None, "status": "open",
                       **({"person_id": child["id"]} if child.get("id") else {})}
    if notes:
        out["notes"] = notes
    return out


__all__ = ["hypothesis", "father_names"]
