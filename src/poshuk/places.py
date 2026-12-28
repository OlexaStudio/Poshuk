"""Where the records of a historical province are kept now. Borders moved (Bessarabia, Galicia, Volhynia, Poland,
the Baltics), so the archive is decided by where the parish, the consistory or the treasury chamber was — not by
today's address. Archive names, not fond numbers: check the fond in the archive's guide (guides.rusarchives.ru,
archives.gov.ua, archives.gov.by) or the FamilySearch catalogue.
"""
import re

from .i18n import places_uk
from .lang import pick

P = []   # every entry: id, names (ru, en, other forms), then (empire), now: [(country, region)], archives, note


def add(id, names, then, now, archives, note=""):
    P.append({"id": id, "names": names.split("|"), "then": then, "now": [dict(zip(("country", "region"), x.split(":", 1))) for x in now.split(";")],
              "archives": archives.split(";"), "note": note})


RE = "Russian Empire"
THEN = {   # whose land it was → (ru, uk)
    RE: ("Российская империя", "Російська імперія"),
    RE + " (Kingdom of Poland)": ("Российская империя (Царство Польское)", "Російська імперія (Царство Польське)"),
    "Austria-Hungary": ("Австро-Венгрия", "Австро-Угорщина"), "Prussia": ("Пруссия", "Пруссія"),
}
GA = "Государственный архив {} области"
# ---------- European Russia
add("arkhangelsk", "Архангельская губерния|Arkhangelsk|Archangel", RE, "RU:Архангельская область;RU:Республика Коми", GA.format("Архангельской") + ";Национальный архив Республики Коми")
add("astrakhan", "Астраханская губерния|Astrakhan", RE, "RU:Астраханская область;RU:Республика Калмыкия", GA.format("Астраханской"))
add("vladimir", "Владимирская губерния|Vladimir", RE, "RU:Владимирская область;RU:Ивановская область", GA.format("Владимирской") + ";" + GA.format("Ивановской"), "Шуйский, Иваново-Вознесенский и соседние уезды — в Иванове.")
add("vologda", "Вологодская губерния|Vologda", RE, "RU:Вологодская область;RU:Республика Коми;RU:Архангельская область", GA.format("Вологодской") + ";Национальный архив Республики Коми")
add("voronezh", "Воронежская губерния|Voronezh", RE, "RU:Воронежская область;RU:Белгородская область;RU:Липецкая область", GA.format("Воронежской") + ";" + GA.format("Белгородской"))
add("vyatka", "Вятская губерния|Vyatka|Viatka", RE, "RU:Кировская область;RU:Удмуртская Республика", "Центральный государственный архив Кировской области;Центральный государственный архив Удмуртской Республики")
add("don", "Область Войска Донского|Don Host Oblast|Don Cossack", RE, "RU:Ростовская область;RU:Волгоградская область", GA.format("Ростовской") + ";" + GA.format("Волгоградской"), "Казачьи станицы: метрики в фонде Донской духовной консистории (Ростов).")
add("kazan", "Казанская губерния|Kazan", RE, "RU:Республика Татарстан;RU:Чувашская Республика;RU:Республика Марий Эл", "Государственный архив Республики Татарстан;Государственный исторический архив Чувашской Республики")
add("kaluga", "Калужская губерния|Kaluga", RE, "RU:Калужская область", GA.format("Калужской"))
add("kostroma", "Костромская губерния|Kostroma", RE, "RU:Костромская область;RU:Ивановская область", GA.format("Костромской"))
add("kursk", "Курская губерния|Kursk", RE, "RU:Курская область;RU:Белгородская область", GA.format("Курской") + ";" + GA.format("Белгородской"))
add("moscow", "Московская губерния|Moscow|Moskva", RE, "RU:Москва;RU:Московская область", "Центральный государственный архив города Москвы (ЦГИАМ, ф. 203 — метрики консистории);Центральный государственный архив Московской области", "Метрики Москвы частично распознаны в Яндекс Архиве.")
add("nizhny", "Нижегородская губерния|Nizhny Novgorod|Nizhegorod", RE, "RU:Нижегородская область", "Центральный архив Нижегородской области")
add("novgorod", "Новгородская губерния|Novgorod", RE, "RU:Новгородская область;RU:Вологодская область;RU:Ленинградская область;RU:Тверская область", GA.format("Новгородской") + ";" + GA.format("Вологодской"), "Череповецкий и Белозерский уезды — в Вологде.")
add("olonets", "Олонецкая губерния|Olonets", RE, "RU:Республика Карелия;RU:Вологодская область;RU:Ленинградская область", "Национальный архив Республики Карелия")
add("orenburg", "Оренбургская губерния|Orenburg", RE, "RU:Оренбургская область;RU:Челябинская область;RU:Республика Башкортостан", "Объединённый государственный архив Оренбургской области;Объединённый государственный архив Челябинской области;Национальный архив Республики Башкортостан")
add("oryol", "Орловская губерния|Oryol|Orel", RE, "RU:Орловская область;RU:Брянская область;RU:Липецкая область", GA.format("Орловской") + ";" + GA.format("Брянской"))
add("penza", "Пензенская губерния|Penza", RE, "RU:Пензенская область;RU:Республика Мордовия", GA.format("Пензенской") + ";Центральный государственный архив Республики Мордовия")
add("perm", "Пермская губерния|Perm", RE, "RU:Пермский край;RU:Свердловская область", "Государственный архив Пермского края;Государственный архив Свердловской области", "Екатеринбургский, Верхотурский, Камышловский, Ирбитский, Шадринский уезды — Екатеринбург (и Курган для Шадринского).")
add("pskov", "Псковская губерния|Pskov", RE, "RU:Псковская область", GA.format("Псковской"))
add("ryazan", "Рязанская губерния|Ryazan", RE, "RU:Рязанская область;RU:Липецкая область", GA.format("Рязанской"))
add("samara", "Самарская губерния|Samara", RE, "RU:Самарская область;RU:Оренбургская область;RU:Ульяновская область", "Центральный государственный архив Самарской области;" + GA.format("Оренбургской"))
add("spb", "Санкт-Петербургская губерния|Saint Petersburg|Petrograd", RE, "RU:Санкт-Петербург;RU:Ленинградская область", "Центральный государственный исторический архив Санкт-Петербурга (ЦГИА СПб, ф. 19 — метрики консистории)")
add("saratov", "Саратовская губерния|Saratov", RE, "RU:Саратовская область;RU:Волгоградская область", GA.format("Саратовской") + ";" + GA.format("Волгоградской"), "Колонии поволжских немцев: метрики лютеранской консистории — ЦГИА СПб и Энгельс (филиал саратовского архива).")
add("simbirsk", "Симбирская губерния|Simbirsk", RE, "RU:Ульяновская область;RU:Чувашская Республика", GA.format("Ульяновской"))
add("smolensk", "Смоленская губерния|Smolensk", RE, "RU:Смоленская область", GA.format("Смоленской"))
add("tambov", "Тамбовская губерния|Tambov", RE, "RU:Тамбовская область;RU:Липецкая область;RU:Республика Мордовия", GA.format("Тамбовской") + ";" + GA.format("Липецкой"))
add("tver", "Тверская губерния|Tver", RE, "RU:Тверская область", GA.format("Тверской"))
add("tula", "Тульская губерния|Tula", RE, "RU:Тульская область", GA.format("Тульской") + " (ГАТО)", "Ревизские сказки Богородицкого уезда расшифрованы энтузиастами (petrovy.su).")
add("ufa", "Уфимская губерния|Ufa", RE, "RU:Республика Башкортостан;RU:Челябинская область", "Национальный архив Республики Башкортостан")
add("yaroslavl", "Ярославская губерния|Yaroslavl", RE, "RU:Ярославская область", GA.format("Ярославской"))
add("stavropol", "Ставропольская губерния|Stavropol", RE, "RU:Ставропольский край", "Государственный архив Ставропольского края")
add("kuban", "Кубанская область|Kuban", RE, "RU:Краснодарский край;RU:Республика Адыгея", "Государственный архив Краснодарского края")
add("tobolsk", "Тобольская губерния|Tobolsk", RE, "RU:Тюменская область;RU:Курганская область;RU:Омская область", "Государственный архив в г. Тобольске;" + GA.format("Курганской") + ";Исторический архив Омской области")
add("tomsk", "Томская губерния|Tomsk", RE, "RU:Томская область;RU:Новосибирская область;RU:Алтайский край;RU:Кемеровская область", GA.format("Томской") + ";Государственный архив Алтайского края")
add("yeniseisk", "Енисейская губерния|Yeniseysk|Yenisei", RE, "RU:Красноярский край;RU:Республика Хакасия", "Государственный архив Красноярского края")
add("irkutsk", "Иркутская губерния|Irkutsk", RE, "RU:Иркутская область", GA.format("Иркутской"))
# ---------- Ukraine
DA = "Державний архів {} області"
add("kiev", "Киевская губерния|Kiev|Kyiv", RE, "UA:Київська область;UA:Черкаська область;UA:Київ", "ЦДІАК України (Київ: метрики консисторії, ревізькі казки);" + DA.format("Київської") + ";" + DA.format("Черкаської"))
add("chernigov", "Черниговская губерния|Chernigov|Chernihiv", RE, "UA:Чернігівська область;UA:Сумська область;RU:Брянская область", DA.format("Чернігівської") + ";" + GA.format("Брянской"), "Стародубский, Новозыбковский, Мглинский, Суражский уезды — сейчас Брянская область.")
add("poltava", "Полтавская губерния|Poltava", RE, "UA:Полтавська область;UA:Черкаська область;UA:Сумська область", DA.format("Полтавської"))
add("kharkov", "Харьковская губерния|Kharkov|Kharkiv", RE, "UA:Харківська область;UA:Сумська область;RU:Белгородская область", DA.format("Харківської"))
add("ekaterinoslav", "Екатеринославская губерния|Ekaterinoslav|Yekaterinoslav|Dnipro", RE, "UA:Дніпропетровська область;UA:Запорізька область;UA:Донецька область", DA.format("Дніпропетровської") + ";" + DA.format("Запорізької") + ";" + DA.format("Донецької"))
add("kherson", "Херсонская губерния|Kherson", RE, "UA:Херсонська область;UA:Миколаївська область;UA:Одеська область;UA:Кіровоградська область", DA.format("Херсонської") + ";" + DA.format("Одеської") + ";" + DA.format("Миколаївської") + ";" + DA.format("Кіровоградської"), "Одесса и немецкие колонии — Одесса.")
add("taurida", "Таврическая губерния|Taurida|Tavria|Crimea", RE, "UA:Автономна Республіка Крим;UA:Запорізька область;UA:Херсонська область", "Державний архів Автономної Республіки Крим;" + DA.format("Запорізької") + ";" + DA.format("Херсонської"))
add("podolia", "Подольская губерния|Podolia|Podillia", RE, "UA:Хмельницька область;UA:Вінницька область;MD:Придністров'я", DA.format("Хмельницької") + ";" + DA.format("Вінницької"), "Подольская консистория была в Каменце-Подольском — метрики в Хмельницком.")
add("volhynia", "Волынская губерния|Volhynia|Volyn", RE, "UA:Житомирська область;UA:Рівненська область;UA:Волинська область;UA:Хмельницька область", DA.format("Житомирської") + ";" + DA.format("Рівненської") + ";" + DA.format("Волинської"), "Волынская консистория — в Житомире; западные уезды в 1921–1939 гг. были в Польше.")
add("galicia", "Галиция|Galicia|Galizien|Galicja", "Austria-Hungary", "UA:Львівська область;UA:Тернопільська область;UA:Івано-Франківська область;PL:Małopolskie;PL:Podkarpackie", "ЦДІАЛ України (Львів: греко-католицькі метрики);Archiwum Główne Akt Dawnych (Warszawa: Zabużański zbiór);Archiwa Państwowe w Przemyślu, Rzeszowie, Krakowie", "Римо-католические книги восточной Галиции — в AGAD (Варшава); греко-католические — в ЦДІАЛ (Львов), а также в AGAD (ф. 298).")
add("bukovina", "Буковина|Bukovina|Bukowina", "Austria-Hungary", "UA:Чернівецька область;RO:Suceava", DA.format("Чернівецької") + ";Arhivele Naționale, Suceava")
add("transcarpathia", "Закарпатье|Подкарпатская Русь|Transcarpathia|Subcarpathian Ruthenia", "Austria-Hungary", "UA:Закарпатська область", DA.format("Закарпатської"), "Записи на венгерском и латыни; см. также Hungaricana.")
# ---------- Belarus, Lithuania, Latvia, Estonia, Moldova
add("minsk", "Минская губерния|Minsk", RE, "BY:Минская область;BY:Гомельская область;BY:Брестская область", "Национальный исторический архив Беларуси (Минск)")
add("vitebsk", "Витебская губерния|Vitebsk|Viciebsk", RE, "BY:Витебская область;LV:Latgale;RU:Псковская область", "Национальный исторический архив Беларуси (Минск);Latvijas Valsts vēstures arhīvs (Rīga) — Латгалия", "Двинский, Режицкий, Люцинский уезды — Латвия (raduraksti).")
add("mogilev", "Могилёвская губерния|Mogilev|Mahilyow", RE, "BY:Могилёвская область;BY:Гомельская область;RU:Смоленская область;RU:Брянская область", "Национальный исторический архив Беларуси (Минск)")
add("grodno", "Гродненская губерния|Grodno|Hrodna", RE, "BY:Гродненская область;BY:Брестская область;PL:Podlaskie", "Национальный исторический архив Беларуси в г. Гродно;Archiwum Państwowe w Białymstoku")
add("vilna", "Виленская губерния|Vilna|Wilno|Vilnius", RE, "LT:Vilniaus apskritis;BY:Гродненская область;BY:Минская область;BY:Витебская область", "Lietuvos valstybės istorijos archyvas (LVIA, Vilnius);Национальный исторический архив Беларуси")
add("kovno", "Ковенская губерния|Kovno|Kaunas", RE, "LT:Lietuva", "Lietuvos valstybės istorijos archyvas (LVIA, Vilnius);Kauno regioninis valstybės archyvas", "Метрики — epaveldas.lt.")
add("courland", "Курляндская губерния|Courland|Kurland", RE, "LV:Kurzeme;LV:Zemgale", "Latvijas Valsts vēstures arhīvs (Rīga)", "Лютеранские и католические книги — raduraksti.arhivi.lv.")
add("livonia", "Лифляндская губерния|Livonia|Livland", RE, "LV:Vidzeme;EE:Lõuna-Eesti", "Latvijas Valsts vēstures arhīvs (Rīga);Rahvusarhiiv (Tartu)", "Северная (эстонская) часть — архив в Тарту (ais.ra.ee).")
add("estland", "Эстляндская губерния|Estland|Estonia", RE, "EE:Eesti", "Rahvusarhiiv (Tallinn, Tartu)")
add("bessarabia", "Бессарабская губерния|Bessarabia|Basarabia", RE, "MD:Moldova;UA:Одеська область", "Agenția Națională a Arhivelor, Chișinău (ф. 211 — Кишинёвская консистория);" + DA.format("Одеської") + " (Ізмаїл, Аккерман)", "Юг (Кагул, Измаил, Болград) в 1857–1878 гг. — в Молдавском княжестве, затем Румынии (Парижский мир 1856 г. — Берлинский конгресс 1878 г.); вся Бессарабия в 1918–1940 и 1941–1944 гг. — под Румынией: записи этих лет — также в румынских архивах. Укажите год (year), чтобы узнать страну и архив.")
# ---------- Kingdom of Poland and other Polish lands
for gid, ru, en, ap in (("warsaw", "Варшавская", "Warsaw", "Warszawie"), ("lublin", "Люблинская", "Lublin", "Lublinie"), ("radom", "Радомская", "Radom", "Radomiu"),
                        ("kielce", "Келецкая", "Kielce", "Kielcach"), ("piotrkow", "Петроковская", "Piotrków", "Piotrkowie Trybunalskim"),
                        ("kalisz", "Калишская", "Kalisz", "Kaliszu"), ("plock", "Плоцкая", "Płock", "Płocku"), ("lomza", "Ломжинская", "Łomża", "Łomży"),
                        ("siedlce", "Седлецкая", "Siedlce", "Siedlcach"), ("suwalki", "Сувалкская", "Suwałki", "Suwałkach")):
    add(gid, f"{ru} губерния|{en}", RE + " (Kingdom of Poland)", "PL:Polska" + (";LT:Lietuva" if gid == "suwalki" else ""),
        f"Archiwum Państwowe w {ap};parish archives (the second copy)" + (";Lietuvos valstybės istorijos archyvas" if gid == "suwalki" else ""),
        "Акты гражданского состояния с 1808/1826 г. ведали священники — две копии: в приходе и в государственном архиве. Индекс — Geneteka, сканы — szukajwarchiwach.gov.pl.")
add("posen", "Познанская провинция|Posen|Poznań", "Prussia", "PL:Wielkopolskie", "Archiwum Państwowe w Poznaniu;Archiwum Archidiecezjalne w Poznaniu", "Индекс браков — Poznań Project.")
add("east_prussia", "Восточная Пруссия|East Prussia|Ostpreußen", "Prussia", "RU:Калининградская область;PL:Warmińsko-mazurskie;LT:Klaipėdos apskritis", "Evangelisches Zentralarchiv in Berlin (церковные книги, Archion);Geheimes Staatsarchiv Preußischer Kulturbesitz;Archiwum Państwowe w Olsztynie", "Многие книги вывезены в Германию; ищите в Archion и каталоге FamilySearch.")
# ---------- Caucasus
add("tiflis", "Тифлисская губерния|Tiflis|Tbilisi", RE, "GE:Georgia", "Национальный архив Грузии (Центральный исторический архив, Тбилиси)", "Метрики армянских церквей — также Национальный архив Армении.")
add("erivan", "Эриванская губерния|Erivan|Yerevan", RE, "AM:Armenia;AZ:Naxçıvan;TR:Iğdır", "Национальный архив Армении (Ереван)")
add("baku", "Бакинская губерния|Baku", RE, "AZ:Azerbaijan", "Государственный исторический архив Азербайджанской Республики (Баку)")

# ---------- Siberia and the Far East
add("transbaikal", "Забайкальская область|Transbaikal|Zabaykalsky", RE, "RU:Забайкальский край;RU:Республика Бурятия", "Государственный архив Забайкальского края;Государственный архив Республики Бурятия", "Забайкальские казаки — в фонде войскового хозяйственного правления.")
add("amur", "Амурская область|Amur", RE, "RU:Амурская область", GA.format("Амурской") + ";Российский государственный исторический архив Дальнего Востока (Владивосток)")
add("primorye", "Приморская область|Primorye|Maritime oblast", RE, "RU:Приморский край;RU:Хабаровский край", "Государственный архив Приморского края;Государственный архив Хабаровского края;Российский государственный исторический архив Дальнего Востока (Владивосток)")
add("yakutsk", "Якутская область|Yakutsk|Yakutia", RE, "RU:Республика Саха (Якутия)", "Национальный архив Республики Саха (Якутия)")
# ---------- Central Asia (Steppe and Turkestan governorates-general)
CA = "Центральный государственный архив Республики {}"
add("akmolinsk", "Акмолинская область|Akmolinsk|Akmola", RE, "KZ:Акмолинская, Северо-Казахстанская, Карагандинская области;RU:Омская область", CA.format("Казахстан") + " (Алматы);Исторический архив Омской области", "Управление Степного генерал-губернаторства было в Омске — часть дел в Омске.")
add("semipalatinsk", "Семипалатинская область|Semipalatinsk|Semey", RE, "KZ:Абайская и Восточно-Казахстанская области", CA.format("Казахстан") + " (Алматы);Государственный архив области Абай (Семей)")
add("turgai", "Тургайская область|Turgai|Torgay", RE, "KZ:Костанайская и Актюбинская области", CA.format("Казахстан") + " (Алматы);Объединённый государственный архив Оренбургской области", "Управление области было в Оренбурге.")
add("uralsk", "Уральская область|Uralsk|Oral", RE, "KZ:Западно-Казахстанская и Атырауская области", CA.format("Казахстан") + " (Алматы);Государственный архив Западно-Казахстанской области", "Уральские казаки — в фондах Уральского казачьего войска.")
add("semirechye", "Семиреченская область|Semirechye|Zhetysu", RE, "KZ:Алматинская и Жетысуская области;KG:Чуйская и Иссык-Кульская области", CA.format("Казахстан") + " (Алматы);Центральный государственный архив Кыргызской Республики (Бишкек)", "Метрики переселенческих сёл частично на FamilySearch.")
add("syr_darya", "Сырдарьинская область|Syr-Darya|Syr Darya", RE, "UZ:Ташкент и Ташкентская область;KZ:Туркестанская и Кызылординская области", "Национальный архив Узбекистана (Ташкент)", "Туркестанская епархия и генерал-губернаторство — в Ташкенте.")
add("fergana", "Ферганская область|Fergana", RE, "UZ:Ферганская долина;KG:Ошская и Джалал-Абадская области;TJ:Согдийская область", "Национальный архив Узбекистана (Ташкент)")
add("samarkand", "Самаркандская область|Samarkand", RE, "UZ:Самаркандская, Джизакская области;TJ:Согдийская область", "Национальный архив Узбекистана (Ташкент)")
add("transcaspian", "Закаспийская область|Transcaspian|Zakaspiyskaya", RE, "TM:Туркменистан;KZ:Мангистауская область", "Центральный государственный архив Туркменистана (Ашхабад);" + "Национальный архив Узбекистана (Ташкент)", "Ашхабадский архив пострадал при землетрясении 1948 г.; ищите дубликаты в Ташкенте и РГВИА.")

for e in P:   # the Ukrainian name also finds the province
    if places_uk.PLACES[e["id"]][0] not in e["names"]:
        e["names"].append(places_uk.PLACES[e["id"]][0])


def title(e, lang="en"):
    return places_uk.PLACES[e["id"]][0] if lang == "uk" else e["names"][0]


def note(e, lang="en"):
    return places_uk.PLACES[e["id"]][1] if lang == "uk" else e["note"]


def then(e, lang="en"):
    return pick(lang, e["then"], *THEN[e["then"]])


def archives(e, lang="en"):
    """Archive names stay in the language of their country; the explanations next to them are translated."""
    out = []
    for a in e["archives"]:
        for word, uk in places_uk.ARCHIVE_WORDS.items() if lang == "uk" else ():
            a = a.replace(word, uk)
        out.append(a)
    return out


INDEX = {}
for e in P:
    for n in e["names"] + [x["region"] for x in e["now"]]:
        INDEX.setdefault(n.lower(), []).append(e)


def _norm(s):
    s = s.lower().replace("ё", "е").strip()
    s = re.sub(r"\b(губерния|губернія|губ\.|gubernia|guberniya|governorate|province|область|обл\.|oblast|край|республика|voivodeship)\b", "", s)
    return " ".join(s.split())


def find(place):
    """'Тульская губерния', 'Tula', 'Бессарабия', 'Хмельницька область' → matching entries."""
    q = _norm(place)
    if not q:
        return []
    out = []
    for e in P:
        keys = [_norm(n) for n in e["names"]] + [_norm(x["region"]) for x in e["now"]]
        if any(q == k or (len(q) >= 4 and (k.startswith(q[:max(4, len(q) - 3)]) or q.startswith(k[:max(4, len(k) - 3)]))) for k in keys if k):
            out.append(e)
    if not out:   # a whole country: every province now (partly) in it
        from .sources import COUNTRY_NAMES
        code = COUNTRY_NAMES.get(q) or (q.upper() if re.fullmatch(r"[a-z]{2}", q) else None)
        if code and len(code) == 2:
            out = [e for e in P if any(x["country"] == code for x in e["now"])]
    return out


# ---------------------------------------------------------------- Bessarabia: whose land it was in a given year
# Treaty of Paris (30 March 1856): the south of Bessarabia went to the Principality of Moldavia (handed over in 1857),
# from 1859 the United Principalities, later Romania; Treaty of Berlin (13 July 1878): back to Russia (taken over in
# October 1878). Bessarabia as a whole: Romania 1918–1940 and 1941–1944, the USSR from 28 June 1940 and from 1944.
ANRM = (   # archives and offices → (en, ru, uk)
    "Agenția Națională a Arhivelor — Arhiva Națională a Republicii Moldova (Chișinău): fond of the Kishinev consistory (f. 211), uezd and volost fonds",
    "Agenția Națională a Arhivelor — Arhiva Națională a Republicii Moldova (Кишинёв): фонд Кишинёвской консистории (ф. 211), уездные и волостные фонды",
    "Agenția Națională a Arhivelor — Arhiva Națională a Republicii Moldova (Кишинів): фонд Кишинівської консисторії (ф. 211), повітові та волосні фонди")
IZMAIL = ("Izmail branch of the State Archive of Odesa Region (Ізмаїл; the former archive of Izmail oblast, 1940–1954)",
          "Измаильский филиал Государственного архива Одесской области (бывший архив Измаильской области, 1940–1954)",
          "Ізмаїльська філія Державного архіву Одеської області (колишній архів Ізмаїльської області, 1940–1954)")
ODESA = ("Державний архів Одеської області (Odesa)", "Державний архів Одеської області (Одесса)", "Державний архів Одеської області (Одеса)")
RO_ARCH = ("Arhivele Naționale ale României — county directorates (Galați for the Lower Danube diocese, Iași for the central institutions of Moldavia)",
           "Arhivele Naționale ale României — уездные управления (Галац — Нижнедунайская епархия, Яссы — центральные учреждения Молдавии)",
           "Arhivele Naționale ale României — повітові управління (Галац — Нижньодунайська єпархія, Ясси — центральні установи Молдавії)")
RO_EVACUATED = ("Arhivele Naționale ale României (records evacuated in 1940 and 1944)",
                "Arhivele Naționale ale României (документы, вывезенные в 1940 и 1944 гг.)",
                "Arhivele Naționale ale României (документи, вивезені в 1940 і 1944 рр.)")
CIVIL_MD = ("Civil registry (stare civilă) of the Republic of Moldova — records younger than about 100 years",
            "Органы записи гражданского состояния (stare civilă) Республики Молдова — записи моложе примерно 100 лет",
            "Органи реєстрації цивільного стану (stare civilă) Республіки Молдова — записи, молодші приблизно за 100 років")
CIVIL_UA = ("Civil registry offices of Ukraine (відділи ДРАЦС) — records younger than about 75–100 years",
            "Отделы ДРАЦС (ЗАГС) Украины — записи моложе примерно 75–100 лет",
            "Відділи ДРАЦС України — записи, молодші приблизно за 75–100 років")

SOUTH = {   # district → names, country, today (en, ru, uk), archives now
    "cahul": ("Cahul|Кагул|Кагульский|Кагульский уезд|Kagul|Кахул", "MD",
              ("Cahul district, Moldova", "Кагульский район, Молдова", "Кагульський район, Молдова"), [ANRM]),
    "ismail": ("Ismail|Izmail|Измаил|Измаильский|Измаильский уезд|Ізмаїл|Ізмаїльський|Reni|Рени|Рені|Kiliya|Chilia|Килия|Кілія|Vylkove|Вилково",
               "UA", ("Izmail district, Odesa region, Ukraine", "Измаильский район, Одесская область, Украина",
                      "Ізмаїльський район, Одеська область, Україна"), [IZMAIL, ANRM]),
    "bolgrad": ("Bolgrad|Bolhrad|Болград|Болградский|Болградський", "UA",
                ("Bolhrad district, Odesa region, Ukraine", "Болградский район, Одесская область, Украина",
                 "Болградський район, Одеська область, Україна"), [IZMAIL, ODESA, ANRM]),
}
SOUTH_UK = {"cahul": "Кагул", "ismail": "Ізмаїл", "bolgrad": "Болград"}
EMPIRE = ("Russian Empire", "Российская империя", "Російська імперія")
ROMANIA = ("Romania", "Румыния", "Румунія")
OBLAST = ("Bessarabia oblast", "Бессарабская область", "Бессарабська область")
NONE = ("", "", "")
PERIODS = [   # (from, to, south only, state, unit in the south, unit elsewhere in Bessarabia, note); texts are (en, ru, uk)
    (1812, 1856, False, EMPIRE, OBLAST, OBLAST, (
        "Orthodox registers: the Kishinev consistory. The Bulgarian and Gagauz colonies of the south (Bolgrad and its colonies) "
        "were run by the Guardianship Committee for Foreign Settlers of Southern Russia, whose papers are in Odesa.",
        "Православные метрики: Кишинёвская консистория. Болгарскими и гагаузскими колониями юга (Болград и его колонии) "
        "управлял Попечительный комитет об иностранных поселенцах Южного края России, его документы — в Одессе.",
        "Православні метрики: Кишинівська консисторія. Болгарськими та гагаузькими колоніями півдня (Болград і його колонії) "
        "керував Опікунський комітет про іноземних поселенців Південного краю Росії, його документи — в Одесі.")),
    (1857, 1878, True, (
        "Principality of Moldavia (1857–1859), then the United Principalities / Romania",
        "Молдавское княжество (1857–1859), затем Соединённые княжества / Румыния",
        "Молдавське князівство (1857–1859), потім Об'єднані князівства / Румунія"), (
        "counties of Cahul and Ismail, from the 1860s also Bolgrad",
        "уезды Кагул и Измаил, с 1860-х также Болград",
        "повіти Кагул та Ізмаїл, з 1860-х також Болград"), NONE, (
        "Ceded by the Treaty of Paris (1856), handed over in 1857, returned to Russia by the Treaty of Berlin (1878; taken over "
        "in October 1878). The churches came under the Moldavian church, from 1864 the Diocese of the Lower Danube (seat in "
        "Ismail, after 1878 in Galați); civil registration by the town halls began with the Romanian Civil Code (December 1865). "
        "Registers of these years are usually not in the Kishinev consistory's fond: look in the archives of the territory "
        "(Chișinău, Izmail) and in the Romanian National Archives.",
        "Уступлен по Парижскому миру (1856), передан в 1857 г., возвращён России по Берлинскому трактату (1878; принят в октябре "
        "1878 г.). Церкви перешли к молдавской церкви, с 1864 г. — Нижнедунайская епархия (кафедра в Измаиле, после 1878 г. в "
        "Галаце); гражданская регистрация в примэриях началась с румынским Гражданским кодексом (декабрь 1865 г.). Метрик этих лет "
        "обычно нет в фонде Кишинёвской консистории: ищите в архивах территории (Кишинёв, Измаил) и в Национальных архивах Румынии.",
        "Відійшов за Паризьким миром (1856), переданий у 1857 р., повернутий Росії за Берлінським трактатом (1878; прийнятий у жовтні "
        "1878 р.). Церкви перейшли до молдавської церкви, з 1864 р. — Нижньодунайська єпархія (кафедра в Ізмаїлі, після 1878 р. в "
        "Галаці); цивільна реєстрація в примаріях почалася з румунським Цивільним кодексом (грудень 1865 р.). Метрик цих років "
        "зазвичай немає у фонді Кишинівської консисторії: шукайте в архівах території (Кишинів, Ізмаїл) і в Національних архівах Румунії.")),
    (1857, 1917, False, EMPIRE, NONE, (
        "Bessarabia oblast, from 1873 Bessarabia governorate", "Бессарабская область, с 1873 г. Бессарабская губерния",
        "Бессарабська область, з 1873 р. Бессарабська губернія"), (
        "Orthodox registers: the second copies in the Kishinev consistory's fond.",
        "Православные метрики: вторые экземпляры — в фонде Кишинёвской консистории.",
        "Православні метрики: другі примірники — у фонді Кишинівської консисторії.")),
    (1878, 1917, True, EMPIRE, (
        "Izmail uezd of Bessarabia governorate (Cahul and Bolgrad were in it)",
        "Измаильский уезд Бессарабской губернии (в него входили Кагул и Болград)",
        "Ізмаїльський повіт Бессарабської губернії (до нього входили Кагул і Болград)"), NONE, (
        "Orthodox registers: the second copies in the Kishinev consistory's fond; the first copies stayed in the churches.",
        "Православные метрики: вторые экземпляры — в фонде Кишинёвской консистории; первые оставались в церквях.",
        "Православні метрики: другі примірники — у фонді Кишинівської консисторії; перші лишалися в церквах.")),
    (1918, 1940, False, ROMANIA, (
        "counties of Cahul and Ismail (Bolgrad in Ismail county)", "уезды Кагул и Измаил (Болград — в уезде Измаил)",
        "повіти Кагул та Ізмаїл (Болград — у повіті Ізмаїл)"), (
        "Romanian counties (județe) of Bessarabia", "румынские уезды (județe) Бессарабии", "румунські повіти (județe) Бессарабії"), (
        "Romanian civil registration (stare civilă) at the town halls, in Romanian; the churches kept registers too. Part of "
        "the archives was evacuated to Romania in 1940 and 1944.",
        "Румынская гражданская регистрация (stare civilă) в примэриях, на румынском; церкви тоже вели метрики. Часть архивов "
        "вывезена в Румынию в 1940 и 1944 гг.",
        "Румунська цивільна реєстрація (stare civilă) в примаріях, румунською; церкви теж вели метрики. Частину архівів "
        "вивезено до Румунії в 1940 і 1944 рр.")),
    (1940, 1941, False, ("USSR (from 28 June 1940)", "СССР (с 28 июня 1940 г.)", "СРСР (з 28 червня 1940 р.)"), (
        "Cahul: Moldavian SSR; Izmail and Bolgrad: Akkerman oblast, renamed Izmail oblast in December 1940 (Ukrainian SSR)",
        "Кагул: Молдавская ССР; Измаил и Болград: Аккерманская область, с декабря 1940 г. Измаильская (Украинская ССР)",
        "Кагул: Молдавська РСР; Ізмаїл і Болград: Аккерманська область, з грудня 1940 р. Ізмаїльська (Українська РСР)"), (
        "Moldavian SSR; the north (Khotin) and the south (Akkerman, Izmail): Ukrainian SSR",
        "Молдавская ССР; север (Хотин) и юг (Аккерман, Измаил): Украинская ССР",
        "Молдавська РСР; північ (Хотин) і південь (Аккерман, Ізмаїл): Українська РСР"), (
        "Soviet civil registration (ZAGS); the deportations of June 1941.",
        "Советская гражданская регистрация (ЗАГС); депортации июня 1941 г.",
        "Радянська цивільна реєстрація (ЗАГС); депортації червня 1941 р.")),
    (1941, 1944, False, ROMANIA, (
        "counties of Cahul and Ismail (Governorate of Bessarabia)", "уезды Кагул и Измаил (губернаторство Бессарабия)",
        "повіти Кагул та Ізмаїл (губернаторство Бессарабія)"), (
        "Governorate of Bessarabia (Romanian counties)", "губернаторство Бессарабия (румынские уезды)",
        "губернаторство Бессарабія (румунські повіти)"), (
        "Romanian civil registration again; for war losses look in Romanian as well as Soviet military records.",
        "Снова румынская гражданская регистрация; военные потери ищите и в румынских, и в советских военных документах.",
        "Знову румунська цивільна реєстрація; воєнні втрати шукайте і в румунських, і в радянських військових документах.")),
    (1944, 1991, False, ("USSR", "СССР", "СРСР"), (
        "Cahul: Moldavian SSR; Izmail and Bolgrad: Izmail oblast (to 1954), then Odesa oblast (Ukrainian SSR)",
        "Кагул: Молдавская ССР; Измаил и Болград: Измаильская область (до 1954 г.), затем Одесская (Украинская ССР)",
        "Кагул: Молдавська РСР; Ізмаїл і Болград: Ізмаїльська область (до 1954 р.), потім Одеська (Українська РСР)"), (
        "Moldavian SSR; the north and the south: Ukrainian SSR", "Молдавская ССР; север и юг: Украинская ССР",
        "Молдавська РСР; північ і південь: Українська РСР"), (
        "Soviet civil registration (ZAGS); the deportations of 1949 and 1951.",
        "Советская гражданская регистрация (ЗАГС); депортации 1949 и 1951 гг.",
        "Радянська цивільна реєстрація (ЗАГС); депортації 1949 і 1951 рр.")),
    (1992, 2100, False, ("Moldova / Ukraine", "Молдова / Украина", "Молдова / Україна"), (
        "Cahul: Republic of Moldova; Izmail and Bolgrad: Odesa region of Ukraine",
        "Кагул: Республика Молдова; Измаил и Болград: Одесская область Украины",
        "Кагул: Республіка Молдова; Ізмаїл і Болград: Одеська область України"), (
        "Republic of Moldova; the north and the south: Ukraine", "Республика Молдова; север и юг: Украина",
        "Республіка Молдова; північ і південь: Україна"), NONE),
]
BORDER_YEARS = {   # year → (en, ru, uk)
    1856: ("the Treaty of Paris (30 March 1856); the handover came in 1857", "Парижский мир (30 марта 1856 г.); передача — в 1857 г.",
           "Паризький мир (30 березня 1856 р.); передача — у 1857 р."),
    1857: ("the south was handed over to Moldavia during 1857", "юг передан Молдавии в течение 1857 г.", "південь передано Молдавії протягом 1857 р."),
    1878: ("the Treaty of Berlin (13 July 1878); Russia took the south over in October 1878",
           "Берлинский трактат (13 июля 1878 г.); Россия приняла юг в октябре 1878 г.",
           "Берлінський трактат (13 липня 1878 р.); Росія прийняла південь у жовтні 1878 р."),
    1918: ("union with Romania (spring 1918)", "объединение с Румынией (весна 1918 г.)", "об'єднання з Румунією (весна 1918 р.)"),
    1940: ("the Soviet annexation on 28 June 1940", "советская аннексия 28 июня 1940 г.", "радянська анексія 28 червня 1940 р."),
    1941: ("Romanian rule again from July 1941", "снова румынская власть с июля 1941 г.", "знову румунська влада з липня 1941 р."),
    1944: ("the Soviet army returned in spring–summer 1944", "советская армия вернулась весной–летом 1944 г.",
           "радянська армія повернулася навесні–влітку 1944 р."),
}


def _plain(s):
    s = str(s or "").lower().replace("ё", "е")
    for a, b in (("ă", "a"), ("â", "a"), ("î", "i"), ("ș", "s"), ("ş", "s"), ("ț", "t"), ("ţ", "t")):
        s = s.replace(a, b)
    return s


def south_district(*texts):
    """'Болград', 'Izmail district', 'Кагульский уезд' → 'bolgrad' / 'ismail' / 'cahul' (or None)."""
    words = re.findall(r"\w+", " ".join(_plain(t) for t in texts))
    for key, (names, *_rest) in SOUTH.items():
        for n in names.split("|"):
            name = _plain(n).split()[0]
            stem = name[:-1] if len(name) >= 6 else name
            if any(w.startswith(stem) and len(w) <= len(name) + 7 for w in words):
                return key
    return None


def bessarabia_in(year, district=None, lang="en"):
    """Whose land a place of Bessarabia was in a year, its unit then, and the archives to look in now."""
    y = int(year)
    if y < 1812:
        return {"year": y, "state": pick(lang, "Principality of Moldavia (the Budjak in the south: Ottoman)",
                                         "Молдавское княжество (Буджак на юге — османский)", "Молдавське князівство (Буджак на півдні — османський)"),
                "note": pick(lang, "Before 1812: Moldavian and Ottoman administration; the earliest name lists are the Moldavian "
                             "censuses of 1772–1774 (find_sources: dmitriev_1772).",
                             "До 1812 г.: молдавское и османское управление; самые ранние поимённые списки — молдавские "
                             "переписи 1772–1774 гг. (find_sources: dmitriev_1772).",
                             "До 1812 р.: молдавське й османське управління; найдавніші поіменні списки — молдавські "
                             "переписи 1772–1774 рр. (find_sources: dmitriev_1772).")}
    south = district in SOUTH
    rows = [r for r in PERIODS if r[0] <= y <= r[1]]
    special = [r for r in rows if r[2]]
    general = [r for r in rows if not r[2]]
    r = special[0] if south and special else general[-1]
    out = {"year": y, "state": pick(lang, *r[3]), "unit": pick(lang, *(r[4] if south else r[5])), "note": pick(lang, *r[6])}
    if y in BORDER_YEARS and (south or y not in (1856, 1857, 1878)):
        why = pick(lang, *BORDER_YEARS[y])
        out["border_year"] = pick(
            lang, f"{y} is a border year — {why}. Check in the record itself which authority, language and calendar it uses.",
            f"{y} — пограничный год: {why.rstrip('.')}. Проверьте по самой записи, какая в ней власть, язык и календарь.",
            f"{y} — межовий рік: {why.rstrip('.')}. Перевірте за самим записом, яка в ньому влада, мова та календар.")
    arch = []
    if south:
        names, country, now, archives_now = SOUTH[district]
        arch = list(archives_now)
        if 1857 <= y <= 1878:
            arch.append(RO_ARCH)
        if 1918 <= y <= 1944:
            arch.append(RO_EVACUATED)
        if y >= 1920:
            arch.append(CIVIL_MD if country == "MD" else CIVIL_UA)
        out.update({"district": SOUTH_UK[district] if lang == "uk" else names.split("|")[0], "now": pick(lang, *now)})
    elif 1918 <= y <= 1944:
        arch = [ANRM, RO_EVACUATED]
    if arch:
        out["archives"] = [pick(lang, *a) for a in arch]
    return out


# ---------------------------------------------------------------- which church kept a village's books
# Only attachments with a source. A village without its own church was recorded in a neighbouring village's church,
# and the attachment changed when churches were built or parishes reorganised: always give the years and the source.
YEARS_UNKNOWN = ("Years not established: check the clergy registers and the consistory inventory for the period you need.",
                 "Годы не установлены: проверьте клировые ведомости и опись консистории за нужный период.",
                 "Роки не встановлено: перевірте клірові відомості й опис консисторії за потрібний період.")
PARISHES = [   # source and note are (en, ru, uk)
    {"village": ["Porumbești", "Porumbeşti", "Porumbesti", "Порумбешть"], "church_village": "Leca", "church_village_ru": "Лека",
     "years": None, "region": "Bessarabia",
     "source": ("Registers of the church of Leca record Porumbești (reported from family research; not yet checked against an inventory or clergy register)",
                "В метриках церкви села Лека записан Порумбешть (по сведениям семейного поиска; с описью и клировыми ведомостями ещё не сверено)",
                "У метриках церкви села Лека записано Порумбешть (за відомостями родинного пошуку; з описом і кліровими відомостями ще не звірено)"),
     "note": YEARS_UNKNOWN},
    {"village": ["Sadâc", "Sadîc", "Sadac", "Садык"], "church_village": "Capaclia Nouă", "church_village_ru": "Капаклия-Ноуэ",
     "years": None, "region": "Bessarabia",
     "source": ("Registers of the church of Capaclia Nouă record Sadâc (reported from family research; not yet checked against an inventory or clergy register)",
                "В метриках церкви села Капаклия-Ноуэ записан Садык (по сведениям семейного поиска; с описью и клировыми ведомостями ещё не сверено)",
                "У метриках церкви села Капаклія-Ноуе записано Садик (за відомостями родинного пошуку; з описом і кліровими відомостями ще не звірено)"),
     "note": YEARS_UNKNOWN},
]


def parish_of(village, year=None):
    """Recorded attachments of a village to a church (with years and source)."""
    q = _plain(village).strip()
    q = re.sub(r"^(с\.|село|д\.|деревня|satul|village of)\s+", "", q)
    q = q.split(",")[0].split()[0] if q else ""
    out = []
    for e in PARISHES:
        if any(_plain(n) == q for n in e["village"]):
            y = e.get("years")
            if year and y and not (y[0] <= int(year) <= y[1]):
                continue
            out.append(e)
    return out


def attachment(e, lang="en"):
    """An entry of PARISHES with its source and note in the language."""
    return {**e, "source": pick(lang, *e["source"]), "note": pick(lang, *e["note"])}


def parish_guide(lang="en"):
    if lang == "uk":
        return [
            "Метрики веде церква, а не село: якщо в селі не було свого храму, записи — у книгах церкви сусіднього села (приписне село), "
            "і приписка змінювалася, коли будували церкви чи перекроювали парафії. Шукайте парафію на потрібний рік.",
            "Клірові відомості: за кожен рік — церква й усі приписані до неї села.",
            "Описи фонду духовної консисторії (для Бессарабії — Національний архів Молдови, ф. 211, описи за повітами): книги "
            "за церквами з переліком сіл.",
            "Довідники: «Списки населённых мест», єпархіальні довідники та «Кишинёвские епархиальные ведомости», "
            "праці І. М. Халіппи про села Бессарабії.",
            "Сама книга: у підсумковій відомості наприкінці року та в кожному записі названо село батьків — читайте записи "
            "приписного села в книзі сусідньої церкви.",
            "Запишіть приписку з роками та джерелом (project_coverage: поле villages у книги парафії).",
        ]
    if lang == "ru":
        return [
            "Метрики ведёт церковь, а не село: в селе без своего храма записи — в книгах церкви соседнего села (приписное село), "
            "и приписка менялась, когда строили церкви или перекраивали приходы. Ищите приход на нужный год.",
            "Клировые ведомости: за каждый год — церковь и все приписанные к ней сёла.",
            "Описи фонда духовной консистории (для Бессарабии — Национальный архив Молдовы, ф. 211, описи по уездам): книги "
            "по церквям с перечнем сёл.",
            "Справочники: «Списки населённых мест», епархиальные справочники и «Кишинёвские епархиальные ведомости», "
            "работы И. Н. Халиппы о сёлах Бессарабии.",
            "Сама книга: в итоговой ведомости в конце года и в каждой записи названо село родителей — читайте записи "
            "приписного села в книге соседней церкви.",
            "Запишите приписку с годами и источником (project_coverage: поле villages у книги прихода).",
        ]
    return [
        "Registers were kept by the church, not the village: a village without its own church was recorded in the books of a "
        "neighbouring village's church, and the attachment changed as churches were built and parishes reorganised. Find the "
        "parish for the year you need.",
        "Clergy registers (клировые ведомости) list, year by year, each church and the villages attached to it.",
        "Inventories of the consistory fond (for Bessarabia: National Archives of Moldova, f. 211, inventories by uezd) list "
        "the books by church with their villages.",
        "Gazetteers: lists of settlements (Списки населённых мест), diocesan reference books and the Kishinev diocesan gazette, "
        "I. N. Halippa's works on the villages of Bessarabia.",
        "The book itself: the end-of-year summary and every entry name the parents' village — read the attached village's "
        "entries in the neighbouring church's book.",
        "Record the attachment with its years and source (project_coverage: the villages field of the parish's book).",
    ]
