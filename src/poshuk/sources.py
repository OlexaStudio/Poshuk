"""The catalogue of genealogy sources (data/sources.json): search by country, years and kind of record."""
import json
import re
from functools import lru_cache
from importlib import resources
from urllib.parse import quote

from .i18n import sources_uk
from .lang import idx, pick

RECORD_KINDS = {   # kind → (en, ru, uk)
    "forums": ("genealogy discussion forums", "генеалогические форумы", "генеалогічні форуми"),
    "scans": ("collections with document or printed page images", "коллекции со сканами документов и печатных страниц", "колекції зі сканами документів і друкованих сторінок"),
    "church": ("parish registers: baptisms, marriages, burials", "метрические книги: крещения, браки, погребения", "метричні книги: хрещення, шлюби, поховання"),
    "vital": ("civil registration: births, marriages, deaths", "гражданская регистрация: рождения, браки, смерти", "цивільна реєстрація: народження, шлюби, смерті"),
    "census": ("censuses and population lists", "переписи и списки населения", "переписи та списки населення"),
    "revision": ("revision lists (tax censuses of the Russian Empire)", "ревизские сказки", "ревізькі казки"),
    "confession": ("confession lists (annual parish rolls)", "исповедные ведомости", "сповідні відомості"),
    "household": ("household books and cards", "похозяйственные книги и подворные карточки", "погосподарські книги та подвірні картки"),
    "military": ("military records", "военные документы", "військові документи"),
    "repression": ("victims of political repression", "жертвы политических репрессий", "жертви політичних репресій"),
    "deportation": ("deportations", "депортации", "депортації"),
    "holocaust": ("victims of the Holocaust", "жертвы Холокоста", "жертви Голокосту"),
    "forced_labour": ("forced labour", "принудительный труд", "примусова праця"),
    "displaced": ("displaced persons", "перемещённые лица", "переміщені особи"),
    "emigration": ("emigration and immigration, passenger lists", "эмиграция и иммиграция, списки пассажиров", "еміграція та імміграція, списки пасажирів"),
    "newspapers": ("newspapers", "газеты", "газети"),
    "directories": ("directories, address calendars, memorial books", "справочники, адрес-календари, памятные книжки", "довідники, адрес-календарі, пам'ятні книжки"),
    "books": ("digitised books", "оцифрованные книги", "оцифровані книги"),
    "graves": ("graves and cemeteries", "захоронения и кладбища", "поховання та кладовища"),
    "trees": ("family trees of other researchers", "чужие семейные деревья", "чужі родинні дерева"),
    "catalogs": ("archive catalogues and guides", "каталоги и путеводители архивов", "каталоги та путівники архівів"),
    "places": ("places: history, gazetteers", "места: история, справочники", "місця: історія, довідники"),
    "maps": ("old maps", "старые карты", "старі мапи"),
    "clergy": ("clergy", "духовенство", "духовенство"),
    "nobility": ("nobility and officials", "дворянство и чиновники", "дворянство та чиновники"),
}
REGIONS = {   # names people use → ISO country codes
    "europe": "AT BE BG BY CH CZ DE DK EE ES FI FR GB GR HR HU IE IT LT LV MD NL NO PL PT RO RS RU SE SI SK UA",
    "eastern_europe": "BY EE LT LV MD PL RO RU UA",
    "western_europe": "AT BE DE FR GB IE IT NL ES PT",
    "scandinavia": "DK FI NO SE",
    "latin_america": "AR BO BR CL CO CR CU EC GT MX PE PY UY VE",
    "russian_empire": "RU UA BY PL LT LV EE MD FI",
    "ussr": "RU UA BY MD LT LV EE KZ UZ KG TJ TM GE AM AZ",
    "central_asia": "KZ UZ KG TJ TM",
    "caucasus": "GE AM AZ RU",
    "north_america": "US CA MX",
    "oceania": "AU NZ",
    "balkans": "BG RO RS HR SI GR",
    "british_isles": "GB IE",
}
COUNTRY_NAMES = {
    "україна": "UA", "росія": "RU", "польща": "PL", "білорусь": "BY", "молдова": "MD", "румунія": "RO", "естонія": "EE",
    "німеччина": "DE", "австрія": "AT", "франція": "FR", "італія": "IT", "іспанія": "ES", "ізраїль": "IL", "китай": "CN",
    "японія": "JP", "південна африка": "ZA", "china": "CN", "japan": "JP", "япония": "JP", "south africa": "ZA", "юар": "ZA",
    "російська імперія": "russian_empire", "срср": "ussr", "європа": "europe",
    "russia": "RU", "россия": "RU", "рф": "RU", "ukraine": "UA", "украина": "UA", "belarus": "BY", "беларусь": "BY", "белоруссия": "BY",
    "moldova": "MD", "молдова": "MD", "молдавия": "MD", "бессарабия": "MD", "bessarabia": "MD", "romania": "RO", "румыния": "RO",
    "poland": "PL", "польша": "PL", "lithuania": "LT", "литва": "LT", "latvia": "LV", "латвия": "LV", "estonia": "EE", "эстония": "EE",
    "ireland": "IE", "ирландия": "IE", "united kingdom": "GB", "uk": "GB", "england": "GB", "scotland": "GB", "wales": "GB",
    "великобритания": "GB", "англия": "GB", "шотландия": "GB", "usa": "US", "united states": "US", "сша": "US", "америка": "US",
    "germany": "DE", "германия": "DE", "austria": "AT", "австрия": "AT", "france": "FR", "франция": "FR", "italy": "IT", "италия": "IT",
    "spain": "ES", "испания": "ES", "portugal": "PT", "португалия": "PT", "netherlands": "NL", "нидерланды": "NL", "голландия": "NL",
    "belgium": "BE", "бельгия": "BE", "sweden": "SE", "швеция": "SE", "norway": "NO", "норвегия": "NO", "denmark": "DK", "дания": "DK",
    "finland": "FI", "финляндия": "FI", "hungary": "HU", "венгрия": "HU", "czechia": "CZ", "чехия": "CZ", "slovakia": "SK", "словакия": "SK",
    "israel": "IL", "израиль": "IL", "mexico": "MX", "мексика": "MX", "brazil": "BR", "бразилия": "BR", "argentina": "AR", "аргентина": "AR",
    "chile": "CL", "чили": "CL", "peru": "PE", "перу": "PE", "colombia": "CO", "колумбия": "CO", "cuba": "CU", "куба": "CU",
    "uruguay": "UY", "уругвай": "UY", "paraguay": "PY", "парагвай": "PY", "venezuela": "VE", "венесуэла": "VE",
    "ecuador": "EC", "эквадор": "EC", "bolivia": "BO", "боливия": "BO",
    "canada": "CA", "канада": "CA", "australia": "AU", "австралия": "AU", "new zealand": "NZ", "новая зеландия": "NZ",
    "bulgaria": "BG", "болгария": "BG", "serbia": "RS", "сербия": "RS", "croatia": "HR", "хорватия": "HR",
    "slovenia": "SI", "словения": "SI", "greece": "GR", "греция": "GR", "switzerland": "CH", "швейцария": "CH",
    "georgia": "GE", "грузия": "GE", "armenia": "AM", "армения": "AM", "azerbaijan": "AZ", "азербайджан": "AZ",
    "kazakhstan": "KZ", "казахстан": "KZ", "uzbekistan": "UZ", "узбекистан": "UZ", "kyrgyzstan": "KG", "киргизия": "KG",
    "кыргызстан": "KG", "tajikistan": "TJ", "таджикистан": "TJ", "turkmenistan": "TM", "туркмения": "TM", "туркменистан": "TM",
    "средняя азия": "central_asia", "central asia": "central_asia", "кавказ": "caucasus", "caucasus": "caucasus",
    "north america": "north_america", "северная америка": "north_america", "балканы": "balkans", "balkans": "balkans",
    "европа": "europe", "латинская америка": "latin_america", "south america": "latin_america", "южная америка": "latin_america",
    "российская империя": "russian_empire", "ссср": "ussr", "soviet union": "ussr",
}
MODES = {   # who may search the site → (en, ru, uk)
    "api": ("the program may query it", "программа ищет сама", "програма шукає сама"),
    "ask": ("the program only with the owner's consent; until then open it for the user", "программа — только с согласия владельца; до этого откройте страницу пользователю", "програма — лише за згодою власника; до того відкрийте сторінку користувачеві"),
    "link": ("open the page for the user: its terms on automation were not read", "откройте страницу пользователю: условия для программ не прочитаны", "відкрийте сторінку користувачеві: умови для програм не прочитано"),
    "manual": ("a person only: programs are forbidden or blocked", "только человек: программам запрещено или закрыто", "лише людина: програмам заборонено або закрито"),
    "request": ("a letter or a visit", "письмо или визит", "лист або візит"),
}
ACCESS = {"free": ("free", "бесплатно", "безкоштовно"), "free_account": ("free, sign-in needed", "бесплатно, нужен вход", "безкоштовно, потрібен вхід"),
          "paid": ("paid", "платно", "платно"), "request": ("by request (letter, visit)", "по запросу (письмо, визит)", "на запит (лист, візит)"),
          "mixed": ("partly free", "частично бесплатно", "частково безкоштовно")}


@lru_cache(maxsize=1)
def catalogue():
    return json.loads(resources.files("poshuk").joinpath("data/sources.json").read_text(encoding="utf-8"))


def countries(where):
    """'Ukraine', 'UA', 'europe', 'Латинская Америка' → a set of ISO codes (empty = anywhere)."""
    out = set()
    for part in re.split(r"[,;/]+", where or ""):
        p = part.strip()
        if not p:
            continue
        key = COUNTRY_NAMES.get(p.lower(), p)
        if key.lower() in REGIONS:
            out |= set(REGIONS[key.lower()].split())
        elif re.fullmatch(r"[A-Za-z]{2}", key):
            out.add(key.upper())
    return out


def find(country="", year_from=None, year_to=None, records=None, text="", include_worldwide=True, mode=""):
    """Sources that cover the country (or region), overlap the years and hold the kinds of records."""
    codes = countries(country)
    kinds = set(records or [])
    out = []
    for s in catalogue():
        c = set(s["countries"])
        if codes and not (c & codes) and not (include_worldwide and "*" in c):
            continue
        if year_from and s["years"][1] < int(year_from):
            continue
        if year_to and s["years"][0] > int(year_to):
            continue
        if mode and s["mode"] != mode:
            continue
        if kinds and not kinds & set(s["records"]):
            continue
        if text and text.lower() not in json.dumps([s, sources_uk.SOURCES.get(s["id"])], ensure_ascii=False).lower():
            continue
        out.append(s)
    # sources of the country itself first, worldwide ones after
    out.sort(key=lambda s: (0 if codes & set(s["countries"]) else 1))
    return out


def link(s, given="", surname="", year_from=None, year_to=None, place="", q=""):
    """A search link for sources that have a URL template; empty fields are dropped from the query."""
    tpl = s.get("search")
    if not tpl:
        return None
    q = q or " ".join(x for x in (given, surname, place) if x)
    values = {"given": given, "surname": surname, "year_from": year_from or "", "year_to": year_to or "", "place": place, "q": q}
    url = tpl
    for k, v in values.items():
        url = url.replace("{" + k + "}", quote(str(v)))
    url = re.sub(r"[?&][\w.]+=(?=&|$)", "", url).replace("?&", "?")   # drop empty parameters
    if "?" not in url and "&" in url:
        url = url.replace("&", "?", 1)
    return url


def text(s, field, lang="en"):
    """A text of the catalogue (about, how, mode_note, availability_note) in the language. English and Russian come
    with the generated sources.json, Ukrainian is kept in i18n/sources_uk.py."""
    if lang == "uk":
        return sources_uk.text(s, field)
    return s[field + "_ru" if lang == "ru" else field]


def describe(s, lang="en"):
    i = idx(lang)
    kinds = ", ".join(RECORD_KINDS.get(k, (k,) * 3)[i] for k in s["records"])
    access = ACCESS.get(s["access"], (s["access"],) * 3)[i]
    years = (f"{s['years'][0]}–{s['years'][1]}" if s.get("coverage_known", True) else
             pick(lang, "date coverage unspecified: check the inventory", "годы не установлены: проверьте опись",
                  "роки не встановлено: перевірте опис"))
    where = ", ".join(pick(lang, "worldwide", "весь мир", "увесь світ") if c == "*" else c for c in s["countries"])
    lines = [f"**{s['name']}** — {s['url'] or pick(lang, 'no website', 'без сайта', 'без сайту')}",
             f"{pick(lang, 'What', 'Что', 'Що')}: {text(s, 'about', lang)}",
             f"{pick(lang, 'Records', 'Записи', 'Записи')}: {kinds}; {years}; {where}; {access}.",
             f"{pick(lang, 'How to search', 'Как искать', 'Як шукати')}: {text(s, 'how', lang)}"]
    lines.append(f"{pick(lang, 'Who searches', 'Кто ищет', 'Хто шукає')}: {MODES[s['mode']][i]}."
                 + (" " + text(s, "mode_note", lang) if s.get("mode_note") else ""))
    if s.get("availability_note"):
        lines.append(text(s, "availability_note", lang))
    return "\n".join(lines)
