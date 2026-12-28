"""Drafts of requests to archives and registry offices. A draft only: the user reads, completes and sends it."""

KINDS = {   # kind → (en, ru)
    "dracs_ua": ("Civil registry of Ukraine (ДРАЦС), in Ukrainian: an extract about a birth, marriage or death", "ДРАЦС (ЗАГС) Украины, по-украински: выписка о рождении, браке, смерти"),
    "state_archive_ua": ("State archive in Ukraine, in Ukrainian: genealogical search", "Государственный архив Украины, по-украински: генеалогический поиск"),
    "sbu_ua": ("SBU archive in Ukraine, in Ukrainian: a file of a victim of Soviet repression", "Архив СБУ, по-украински: дело репрессированного"),
    "zags": ("Registry office (ZAGS): a copy of a birth/marriage/death record", "ЗАГС: повторное свидетельство или архивная справка"),
    "state_archive": ("State (regional) archive: genealogical search in parish registers, revision lists, etc.", "Госархив: генеалогический поиск по метрикам, ревизиям и др."),
    "military": ("Military archive (TsAMO, RGVA, RGVIA): service and losses", "Военный архив (ЦАМО, РГВА, РГВИА): служба и потери"),
    "repression": ("FSB / MVD / SBU archive: investigation or deportation file", "Архив ФСБ / МВД / СБУ: следственное дело или дело о выселении"),
    "generic_en": ("Any archive, in English", "Любой архив, по-английски"),
    "generic_es": ("Any archive, in Spanish (Latin America, Spain)", "Любой архив, по-испански"),
    "generic_pt": ("Any archive, in Portuguese (Brazil, Portugal)", "Любой архив, по-португальски"),
}


def _v(x, placeholder):
    return str(x).strip() if x not in (None, "") else f"[{placeholder}]"


def draft(kind, requester="", requester_address="", relation="", person="", born="", birth_place="", died="", death_place="",
          parents="", spouse="", what="", years="", place="", details="", archive=""):
    """Returns {"subject", "body", "attach", "notes"}."""
    kind = kind if kind in KINDS else "generic_en"
    p = _v(person, "ПІБ" if kind.endswith("_ua") else "ФИО" if kind in ("zags", "state_archive", "military", "repression") else "full name")
    if kind == "dracs_ua":
        subject = "Заява про видачу витягу з Державного реєстру актів цивільного стану громадян"
        body = f"""До: {_v(archive, "відділ державної реєстрації актів цивільного стану …")}
від {_v(requester, "ваше ПІБ")}, {_v(requester_address, "поштова адреса, телефон, e-mail")}

ЗАЯВА

Прошу видати {_v(what, "витяг з Державного реєстру актів цивільного стану громадян про народження (шлюб, смерть)")}
щодо особи: {p}, дата народження: {_v(born, "дата або рік")}, місце народження: {_v(birth_place, "місце")}.
Батьки: {_v(parents, "ПІБ батьків, якщо відомі")}.
{("Дата і місце смерті: " + died + (", " + death_place if death_place else "") + ".") if died else ""}
Імовірні роки й місце реєстрації: {_v(years, "роки")}, {_v(place, "населений пункт, район")}.

Ким я довожуся цій особі: {_v(relation, "онук / онука …")}. Родинні стосунки підтверджують додані документи.
{details}

Додаю: копію паспорта; копії документів, що підтверджують родинні стосунки.

{_v(requester, "ПІБ")}, дата, підпис"""
        attach = ["паспорт (копія, якщо заява поштою)", "документи, що підтверджують родинні стосунки ланка за ланкою (свідоцтва про народження, шлюб)"]
        notes = ["Книги зберігаються у відділах ДРАЦС 75 років, далі їх передають до державного архіву (наказ Мін'юсту № 2804/5 від 30.12.2013): "
                 "для старіших записів пишіть до архіву (kind='state_archive_ua').",
                 "Просіть саме витяг: повторне свідоцтво про смерть видають другому з подружжя та близьким родичам, а повторні свідоцтва про "
                 "народження і шлюб — насамперед самій особі та її батькам (ст. 19 Закону № 2398-VI).",
                 "Якщо надсилаєте заяву поштою, підпис і копії документів має засвідчити нотаріус (п. 3.10 Інструкції № 1269/5); "
                 "під час особистого подання вистачає оригіналів."]
    elif kind == "state_archive_ua":
        subject = "Запит генеалогічного характеру"
        body = f"""До: {_v(archive, "Державний архів … області")}
від {_v(requester, "ваше ПІБ")}, {_v(requester_address, "поштова адреса, e-mail, телефон")}

Прошу провести пошук і видати архівну довідку (копії документів) про {_v(what, "народження / шлюб / склад родини за ревізькими казками …")}
щодо особи: {p}, {_v(born, "рік народження або період")}, {_v(birth_place, "губернія, повіт, волость, село / парафія")}.

Відомі дані: батьки — {_v(parents, "ПІБ")}; чоловік / дружина — {_v(spouse, "ПІБ")}; стан і заняття — {_v(details, "селянин / міщанин …")}.
Прошу переглянути: метричні книги церкви {_v(place, "назва церкви, село")} за {_v(years, "роки")} рр.;
за наявності — сповідні відомості та ревізькі казки за ті самі роки.

Ким я довожуся цій особі: {_v(relation, "правнук / правнучка …")}. Мета — складання родоводу. Прошу заздалегідь повідомити
вартість пошуку; оплату за цінами архіву гарантую.

{_v(requester, "ПІБ")}, дата, підпис"""
        attach = ["копія паспорта (якщо архів вимагає)", "для документів, молодших за 75 років, — підтвердження родинних стосунків або права на спадщину"]
        notes = ["Доступ до документів із конфіденційною інформацією про особу обмежено на 75 років від їх створення; раніше — з дозволу самої особи, "
                 "а після її смерті — спадкоємців (ст. 16 Закону № 3814-XII).",
                 "У читальному залі державного архіву документами користуються безоплатно; за пошук на замовлення архів може брати плату "
                 "(ст. 35 того самого закону). Спершу перевірте, чи книгу вже викладено на сайті архіву або на FamilySearch.",
                 "Що точніші парафія та роки, то дешевший і швидший пошук: назвіть церкву, якщо знаєте."]
    elif kind == "sbu_ua":
        subject = "Запит на доступ до архівної інформації репресивних органів"
        body = f"""До: {_v(archive, "Галузевий державний архів Служби безпеки України / архівний підрозділ управління СБУ в … області")}
від {_v(requester, "ваше ПІБ")}, {_v(requester_address, "поштова адреса, e-mail")}

Відповідно до Закону України «Про доступ до архівів репресивних органів комуністичного тоталітарного режиму
1917–1991 років» прошу повідомити, чи зберігаються в архіві документи щодо особи:
{p}, рік народження: {_v(born, "рік")}, місце народження: {_v(birth_place, "місце")}.
Відомі обставини: {_v(details, "арешт … / виселення … / вирок …, номер справи, якщо відомий")}.

Якщо документи є, прошу {_v(what, "надіслати їхні електронні копії, зокрема фотографії, або надати справу для ознайомлення в читальному залі")}.
Якщо справу передано до іншого архіву, прошу повідомити, до якого саме.
{("Ким я довожуся цій особі: " + str(relation).strip() + ".") if relation else ""}

{_v(requester, "ПІБ")}, дата, підпис"""
        attach = ["нічого обов'язкового: право на доступ не залежить від спорідненості"]
        notes = ["Доступ має кожен, спорідненість доводити не потрібно; обмежити його може лише сама жертва, а родичі та інші особи — частково, "
                 "щодо відомостей про себе, на строк до 25 років (ст. 8–9 Закону № 316-VIII).",
                 "Читальний зал і самостійне фотографування — безоплатні.",
                 "Частина справ реабілітованих зберігається в державних архівах областей: якщо СБУ справи не має, запитайте там. "
                 "Номер справи пошукайте в «Національному банку даних жертв політичних репресій» і в «Открытом списке»."]
    elif kind == "zags":
        subject = "Заявление о выдаче повторного свидетельства / архивной справки"
        body = f"""В {_v(archive, "отдел ЗАГС … (по месту регистрации) / архив ЗАГС области")}
от {_v(requester, "ваши ФИО")}, {_v(requester_address, "почтовый адрес, телефон, e-mail")}

ЗАЯВЛЕНИЕ

Прошу выдать {_v(what, "повторное свидетельство о рождении / архивную справку о рождении (браке, смерти)")} в отношении
{p}, {_v(born, "дата рождения")} г. р., место рождения: {_v(birth_place, "место")}.
Родители: {_v(parents, "ФИО родителей, если известны")}.
{("Дата и место смерти: " + died + (", " + death_place if death_place else "") + ".") if died else ""}
Предполагаемые годы и место регистрации: {_v(years, "годы")}, {_v(place, "населённый пункт, район")}.

Я прихожусь {p}: {_v(relation, "кем (внук/внучка …)")}. Родство подтверждают прилагаемые документы.
{details}

Прилагаю: копию паспорта; копии свидетельств о рождении (браке), подтверждающих родство по цепочке.

{_v(requester, "ФИО")}, дата, подпись"""
        attach = ["копия паспорта", "свидетельства о рождении/браке, подтверждающие родство по цепочке", "для умерших — свидетельство о смерти"]
        notes = ["Повторное свидетельство на умершего родственника выдают только наследникам и при подтверждении родства; "
                 "архивная справка — шире. Записи старше 100 лет обычно переданы в госархив — тогда пишите туда.",
                 "Через Госуслуги можно подать запрос в ЗАГС о повторном документе."]
    elif kind == "state_archive":
        subject = "Запрос генеалогического характера"
        body = f"""В {_v(archive, "Государственный архив … области")}
от {_v(requester, "ваши ФИО")}, {_v(requester_address, "почтовый адрес, e-mail, телефон")}

Прошу провести поиск и выдать архивную справку (копии документов) о {_v(what, "рождении / браке / составе семьи по ревизским сказкам …")}
в отношении {p}, {_v(born, "год рождения или период")}, {_v(birth_place, "губерния, уезд, волость, село / приход")}.

Известные сведения: родители — {_v(parents, "ФИО")}; супруг(а) — {_v(spouse, "ФИО")}; сословие и занятие — {_v(details, "крестьянин / мещанин …")}.
Прошу просмотреть: метрические книги церкви {_v(place, "название церкви, село")} за {_v(years, "годы")} гг.;
при наличии — исповедные ведомости и ревизские сказки за те же годы.

Я прихожусь {p}: {_v(relation, "правнук / правнучка …")}. Цель — составление родословной. Оплату по прейскуранту архива
гарантирую; прошу сообщить предварительную стоимость.

{_v(requester, "ФИО")}, дата"""
        attach = ["копия паспорта (если архив требует)"]
        notes = ["Сначала проверьте путеводитель архива (guides.rusarchives.ru) и сайт: многие архивы принимают запросы онлайн и называют "
                 "стоимость. Для документов старше 75 лет родство обычно доказывать не нужно.",
                 "Чем точнее приход и годы, тем дешевле и быстрее поиск: назовите церковь, если знаете."]
    elif kind == "military":
        subject = "Запрос о прохождении службы / судьбе военнослужащего"
        body = f"""В {_v(archive, "Центральный архив Министерства обороны РФ (ЦАМО), 142100, г. Подольск, ул. Кирова, 74")}
от {_v(requester, "ваши ФИО")}, {_v(requester_address, "почтовый адрес")}

Прошу сообщить сведения о прохождении военной службы {_v(what, "и судьбе (место гибели, захоронения) / награждениях")}
{p}, {_v(born, "год рождения")} г. р., уроженца {_v(birth_place, "место рождения")}, призванного {_v(details, "кем (… РВК) и когда")}.
Известные сведения: {_v(years, "годы службы, часть, звание, номер полевой почты из писем")}.

Я прихожусь ему {_v(relation, "внуком / внучкой …")}. Прилагаю копии документов о родстве.

{_v(requester, "ФИО")}, дата, подпись"""
        attach = ["копии документов о родстве", "копии писем с фронта, справок, извещений (если есть)"]
        notes = ["Сначала найдите все записи в «Памяти народа» и ОБД «Мемориал»: они дают номер части, а с ним архив ответит точнее.",
                 "Первая мировая — РГВИА (Москва); РККА 1918–1940 — РГВА."]
    elif kind == "repression":
        subject = "Заявление об ознакомлении с архивным уголовным делом"
        body = f"""В {_v(archive, "Управление ФСБ России по … области / Информационный центр МВД / архив СБУ")}
от {_v(requester, "ваши ФИО")}, {_v(requester_address, "почтовый адрес")}

Прошу ознакомить меня с архивным уголовным делом (делом о выселении) в отношении моего родственника —
{p}, {_v(born, "год рождения")} г. р., уроженца {_v(birth_place, "место")}, {_v(details, "арестован … / выселен … (по данным базы «Открытый список» / «Жертвы политического террора»)")},
и выдать копии документов, включая фотографии, и справку о реабилитации.

Я прихожусь ему {_v(relation, "внуком / правнучкой …")}; родство подтверждают прилагаемые документы.

{_v(requester, "ФИО")}, дата, подпись"""
        attach = ["копия паспорта", "цепочка свидетельств о рождении/браке от заявителя до репрессированного", "свидетельство о смерти (если есть)"]
        notes = ["Дела реабилитированных выдают родственникам; без родства — через 75 лет после создания дела.",
                 "Номер дела и архив часто указаны в «Открытом списке» и базе «Мемориала» — укажите их."]
    elif kind == "generic_es":
        subject = "Solicitud de búsqueda genealógica"
        body = f"""A: {_v(archive, "Archivo / Registro Civil / Parroquia …")}

Estimados señores:

Me dirijo a ustedes para solicitar {_v(what, "una copia (o transcripción) del acta de bautismo / nacimiento / matrimonio / defunción")}
de {p}, nacido(a) {_v(born, "fecha o año aproximado")} en {_v(birth_place, "lugar")}.
Padres: {_v(parents, "nombres")}. Cónyuge: {_v(spouse, "nombre")}.
Años y lugar a revisar: {_v(years, "años")}, {_v(place, "parroquia / municipio")}. {details}

Soy {_v(relation, "bisnieto(a)")} de la persona mencionada; la información es para una investigación genealógica familiar.
Les agradecería que me indicaran el costo y la forma de pago.

Atentamente,
{_v(requester, "nombre")}
{_v(requester_address, "dirección, correo electrónico")}"""
        attach = ["copia de documento de identidad (si lo piden)"]
        notes = ["Before writing, check FamilySearch: most Latin American parish and civil registers are filmed and free to view."]
    elif kind == "generic_pt":
        subject = "Pedido de pesquisa genealógica"
        body = f"""Para: {_v(archive, "Arquivo / Cartório de Registro Civil / Paróquia …")}

Prezados senhores,

Venho solicitar {_v(what, "uma certidão de inteiro teor (ou cópia) do registro de batismo / nascimento / casamento / óbito")}
de {p}, nascido(a) em {_v(born, "data ou ano aproximado")}, em {_v(birth_place, "local")}.
Pais: {_v(parents, "nomes")}. Cônjuge: {_v(spouse, "nome")}.
Anos e local a pesquisar: {_v(years, "anos")}, {_v(place, "paróquia / município")}. {details}

Sou {_v(relation, "bisneto(a)")} da pessoa mencionada; a pesquisa é para fins genealógicos familiares.
Agradeço se puderem informar o custo e a forma de pagamento.

Atenciosamente,
{_v(requester, "nome")}
{_v(requester_address, "endereço, e-mail")}"""
        attach = ["cópia de documento de identidade (se exigido)"]
        notes = ["In Brazil a «certidão de inteiro teor» copies the whole record, including the parents and grandparents."]
    else:
        subject = "Genealogical research request"
        body = f"""To: {_v(archive, "Archive / Registry office / Parish …")}

Dear Sir or Madam,

I am researching my family history and would be grateful for {_v(what, "a copy of the birth (baptism) / marriage / death record")}
of {p}, born {_v(born, "date or approximate year")} in {_v(birth_place, "place")}.
Parents: {_v(parents, "names")}. Spouse: {_v(spouse, "name")}.
Years and place to search: {_v(years, "years")}, {_v(place, "parish / town")}. {details}

I am {_v(relation, "the great-grandson / great-granddaughter")} of this person. Please let me know the fee and how to pay.

Yours faithfully,
{_v(requester, "name")}
{_v(requester_address, "address, e-mail")}"""
        attach = ["a copy of an ID (if required)", "documents proving the relationship (for records under privacy rules)"]
        notes = ["Most archives publish a request form and fees on their website — use the form when there is one."]
    body = "\n".join(line.rstrip() for line in body.splitlines())
    return {"kind": kind, "subject": subject, "body": body, "attach": attach, "notes": notes,
            "warning": "Це чернетка: перевірте кожну [дужку], допишіть відоме й надішліть самі." if kind.endswith("_ua") else
                       "A draft: check every [bracket], add what you know, and send it yourself."}
