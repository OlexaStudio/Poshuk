"""Do two places from records name one settlement? A shared country, province or uezd is not a shared place, and a
provincial capital is a weak clue: too many namesakes lived there."""
import difflib
import re
import unicodedata

from . import names

# Kinds of administrative units, written as `names.fold` leaves them. Units are compared only within one kind:
# a province of 1900 and an oblast of today are different things.
_UNITS = (
    ("province", r"губ(?:ерни\w*)?|governorate|guberniya|gubernia|province"),
    ("uezd", r"уезд\w*|повит\w*|пов|uezd|uyezd|county|powiat"),
    ("volost", r"волост\w*|вол|volost"),
    ("district", r"раион\w*|р-н|district|raion"),
    ("oblast", r"област\w*|обл|oblast|region"),
)
_SETTLEMENT = (r"(?:село|сели?ще|с|деревня|дер|д|хутор|хут|х|мисто|город|гор|г|мистечко|местечко|м-ко|м|слобода|станица|ст-ца|"
               r"пгт|смт|поселок|пос|village|town|city|shtetl|parish|приход|парафия)")

_COUNTRIES = """Україна Украина Росія Россия Польща Польша Білорусь Беларусь Белоруссия Молдова Молдавия Литва Латвія Латвия Естонія Эстония
Грузія Грузия Вірменія Армения Азербайджан Казахстан Узбекистан Німеччина Германия Австрія Австрия Угорщина Венгрия Румунія Румыния
Франція Франция Ізраїль Израиль Канада Аргентина Бразилія Бразилия США СССР СРСР УРСР УССР УСРР РСФСР РРФСР
Ukraine Russia Poland Belarus Moldova Lithuania Latvia Estonia Georgia Armenia Azerbaijan Kazakhstan Uzbekistan Germany Austria Hungary
Romania France Israel Canada Argentina Brazil USA USSR England Italy Spain Portugal""".split() + [
    "Російська імперія", "Российская империя", "Russian Empire", "United States"]

# Provincial capitals of the Empire, today's regional centres of Ukraine and other big cities: the spellings of one city on a line.
_BIG = """Київ Киев Kyiv Kiev|Харків Харьков Kharkiv Kharkov|Одеса Одесса Odesa Odessa|Полтава Poltava|Чернігів Чернигов Chernihiv Chernigov
Катеринослав Екатеринослав Дніпро Дніпропетровськ Днепропетровск Днепр Dnipro Ekaterinoslav Katerynoslav|Херсон Kherson
Житомир Zhytomyr Zhitomir|Кам'янець-Подільський Каменец-Подольский Каменец-Подольск|Вінниця Винница Vinnytsia|Черкаси Черкассы Cherkasy
Суми Сумы Sumy|Рівне Ровно Rivne|Луцьк Луцк Lutsk|Львів Львов Lviv Lwów Lemberg|Тернопіль Тернополь Ternopil|Чернівці Черновцы Chernivtsi Czernowitz
Ужгород Uzhhorod|Івано-Франківськ Ивано-Франковск Станіслав Станиславов|Миколаїв Николаев Mykolaiv Nikolaev|Запоріжжя Запорожье Zaporizhzhia
Донецьк Донецк Donetsk|Луганськ Луганск Luhansk|Хмельницький Хмельницкий Khmelnytskyi|Кропивницький Єлисаветград Елисаветград Кіровоград Кировоград
Сімферополь Симферополь Simferopol|Москва Moscow Moskva|Санкт-Петербург Петербург Петроград Ленінград Ленинград Petersburg Leningrad Petrograd
Мінськ Минск Minsk|Вільно Вильно Вильна Вільнюс Вильнюс Vilna Vilnius Wilno|Гродно Grodno|Ковно Каунас Kovno Kaunas|Вітебськ Витебск Vitebsk
Могильов Могилев Mogilev|Гомель Gomel|Варшава Warsaw Warszawa|Люблін Люблин Lublin|Краків Краков Krakow Cracow|Лодзь Lodz|Рига Riga|Ревель Таллінн Таллин Tallinn Reval
Кишинів Кишинев Chisinau Kishinev|Тифліс Тифлис Тбілісі Тбилиси Tiflis Tbilisi|Баку Baku|Єреван Ереван Эривань Yerevan|Ташкент Tashkent
Курськ Курск Kursk|Воронеж Voronezh|Орел Орёл Orel|Тула Tula|Калуга Kaluga|Смоленськ Смоленск Smolensk|Твер Тверь Tver|Ярославль Yaroslavl|Кострома Kostroma
Володимир Владимир Vladimir|Рязань Ryazan|Тамбов Tambov|Пенза Penza|Саратов Saratov|Самара Куйбишев Куйбышев Samara|Симбірськ Симбирск Ульяновск Simbirsk
Казань Kazan|Вятка Vyatka|Перм Пермь Perm|Уфа Ufa|Оренбург Orenburg|Астрахань Astrakhan|Вологда Vologda|Архангельськ Архангельск Arkhangelsk|Новгород Novgorod
Псков Pskov|Петрозаводськ Петрозаводск Petrozavodsk|Нижній-Новгород Нижний-Новгород|Ростов-на-Дону Rostov-on-Don|Новочеркаськ Новочеркасск Novocherkassk
Катеринодар Екатеринодар Краснодар Krasnodar|Ставрополь Stavropol|Томськ Томск Tomsk|Тобольськ Тобольск Tobolsk|Іркутськ Иркутск Irkutsk
Красноярськ Красноярск Krasnoyarsk|Чита Chita|Омськ Омск Omsk|Катеринбург Екатеринбург Свердловськ Свердловск Yekaterinburg|Челябінськ Челябинск Chelyabinsk
Берлін Берлин Berlin|Відень Вена Vienna Wien|Будапешт Budapest|Бухарест Bucharest București|Прага Prague Praha|Париж Paris|Лондон London|Нью-Йорк New-York"""


def _key(word):
    """One key for the Ukrainian, Russian and pre-1918 spelling of a place: Васильків, Васильков → васил(ь)ков."""
    if names._cyr(word):
        w = re.sub(r"(?<=..)ое$", "е", re.sub(r"(?<=..)ая$", "а", names.fold(word)))   # Гатное, Гатне
        return re.sub(r"(?<=.)(?:ив|ев|ов)$", "ов", w)
    w = unicodedata.normalize("NFKD", word.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"(?<=.)(?:iv|ev|ov)$", "ov", w)


def _unit_key(word):
    """The name of a province or uezd without its adjective ending: Київська, Киевской → one key."""
    if not names._cyr(word):
        return _key(word)
    w = re.sub(r"[сцз]к(?:а|ая|ая|ои|ии|ого|ом|ому|ую|у)$", "", names.fold(word))
    return _key(re.sub(r"и[ие]", "и", w))


def _phrase(text):
    return " ".join(_key(w) for w in re.findall(r"[\w'’ʼ-]+", text))


_COUNTRY_KEYS = {_phrase(c) for c in _COUNTRIES}
_BIG_KEYS = {}
for _i, _city in enumerate(_BIG.replace("\n", "|").split("|")):
    for _name in _city.split():
        _BIG_KEYS[_phrase(_name)] = f"#{_i}"


def parse(value):
    """'с. Гатне, Київський повіт' → {"places": ["гатне"], "units": {"uezd": …}}. The settlement itself comes first."""
    marked, rest, units = [], [], {}
    for raw in re.split(r"[,;()]+", str(value or "")):
        if re.search(r"\d", raw):   # a house, a flat, a postcode
            continue
        words = re.findall(r"[\w'’ʼ-]+", raw)
        text = " ".join(names.fold(w) if names._cyr(w) else w.lower() for w in words)
        original = " ".join(words)
        for kind, pattern in _UNITS:
            tail = r"|у(?=$)" if kind == "uezd" else ""   # «у.» is an uezd only at the end of a part; elsewhere it is a preposition
            for m in reversed(list(re.finditer(rf"(?:^|(?<=\s))([\w'’ʼ-]+)\s+(?:{pattern}{tail})(?=\s|$)", text))):
                first = text[:m.start(1)].count(" ")
                units[kind] = _unit_key(original.split(" ")[first])
                count = m[0].count(" ") + 1
                original = " ".join(original.split(" ")[:first] + original.split(" ")[first + count:])
                text = " ".join(text.split(" ")[:first] + text.split(" ")[first + count:])
        explicit = re.match(rf"{_SETTLEMENT}\s+(?=\S)", text)
        if explicit:
            original = " ".join(original.split(" ")[1:])
        key = _phrase(original)
        for country in _COUNTRY_KEYS:   # «Київ Україна» without a comma
            key = re.sub(rf"(?:^|\s){re.escape(country)}$", "", key).strip()
        if not key or re.fullmatch(_SETTLEMENT, key) or any(re.fullmatch(p, key) for _, p in _UNITS):
            continue
        (marked if explicit else rest).append(_BIG_KEYS.get(key, key))
    return {"places": marked + rest, "units": units}


def _latin(key):
    return (_key(names.translit(key)) if names._cyr(key) else key).replace("y", "i")


def _same(a, b):
    """True, False, or None when it may be one name in another spelling: Біла Церква / Белая Церковь."""
    if a == b:
        return True
    if a.startswith("#") or b.startswith("#"):
        return False
    if names._cyr(a) != names._cyr(b):
        return True if _latin(a) == _latin(b) else None
    return None if difflib.SequenceMatcher(None, a, b).ratio() >= 0.7 else False


def compare(a, b):
    """'settlement' — one village or town, a strong fact; 'big_city' — one provincial capital, a weak fact; 'differs';
    None — nothing to compare, or only a country, a province or an uezd in common."""
    pa, pb = parse(a), parse(b)
    for kind in pa["units"].keys() & pb["units"].keys():
        if _same(pa["units"][kind], pb["units"][kind]) is False:   # Київський повіт, Васильківський повіт
            return "differs"
    if not pa["places"] or not pb["places"]:
        return None
    first_a, first_b = pa["places"][0], pb["places"][0]
    same = _same(first_a, first_b)
    if same:
        return "big_city" if first_a.startswith("#") else "settlement"
    # «Київ, Фастів» and «Фастів»: the larger place was written first
    for city, others, target in ((first_a, pa["places"][1:], first_b), (first_b, pb["places"][1:], first_a)):
        if city.startswith("#") and target in others:
            return "settlement"
    # one place may be a part of the other, or one name a longer form of the other: not proven, not disproved
    if first_a in pb["places"] or first_b in pa["places"] or set(first_a.split()) & set(first_b.split()):
        return None
    return None if same is None else "differs"
