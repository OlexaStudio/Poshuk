"""A research plan: which records exist for this country and period, in which order to search them, and where."""
import datetime

from . import guides, sources, workflow
from .lang import idx, pick

PERIOD_RECORDS = [   # (from, to, countries or "*", kinds, guide) — what to look at, oldest last
    (1918, 9999, "RU UA BY MD", ["vital", "household", "military", "repression"], "household_book"),
    (1941, 1945, "RU UA BY MD LT LV EE", ["military"], "wwii"),
    (1914, 1918, "RU UA BY MD PL LT LV EE", ["military"], "wwi"),
    (1897, 1897, "RU UA BY MD PL LT LV EE", ["census"], "census"),
    (1720, 1920, "RU UA BY MD", ["church", "confession"], "metric_book"),
    (1719, 1858, "RU UA BY", ["revision"], "revision_list"),
    (1812, 1858, "MD", ["revision"], "revision_list"),
    (1790, 1960, "*", ["census"], "census"),
    (1820, 1960, "US CA AR BR UY CL MX", ["emigration"], "passenger_list"),
    (1792, 9999, "FR BE NL IT DE GB IE ES PT PL AT HU RO", ["vital"], "civil_registration_europe"),
    (1500, 1950, "MX BR AR CL PE CO CU UY PY VE EC BO GT CR", ["church", "vital"], "latin_america"),
]

FIRST_STEPS = [   # → (en, ru, uk)
    ("Ask the oldest relatives first and collect the home archive (documents, photos with inscriptions, letters, military papers).",
     "Сначала расспросите старших родственников и соберите домашний архив (документы, фото с надписями, письма, военные бумаги).",
     "Спершу розпитайте старших родичів і зберіть домашній архів (документи, фото з написами, листи, військові папери)."),
    ("Write down what is known as facts with their source; set one question (e.g. «who were the parents of X, born about 1890 in Y»).",
     "Запишите известное как факты с источником; поставьте один вопрос («кто родители X, родившегося около 1890 г. в Y»).",
     "Запишіть відоме як факти з джерелом; поставте одне запитання («хто батьки X, який народився близько 1890 р. в Y»)."),
    ("Pin the place down: what the village/town was called then, its province and district, and its parish.",
     "Уточните место: как называлось село/город тогда, в какой губернии и уезде, к какому приходу относилось.",
     "Уточніть місце: як тоді називалося село чи місто, у якій губернії та повіті, до якої парафії належало."),
    ("Make the list of name variants (name_variants) and search every source with all of them.",
     "Составьте варианты имён (name_variants) и ищите во всех источниках по всем вариантам.",
     "Складіть варіанти імен (name_variants) і шукайте в усіх джерелах за всіма варіантами."),
]
PRIORITY = [   # what comes before any new search → (en, ru, uk)
    ("Fully transcribe the documents already held, including parents, godparents, marriage witnesses and siblings, before a new search.",
     "До нового поиска полностью выпишите уже найденные документы: родителей, восприемников, поручителей, братьев и сестёр.",
     "До нового пошуку повністю випишіть уже знайдені документи: батьків, хрещених, поручителів, братів і сестер."),
    ("Find the bride's parish for the marriage; search births of all children, not only the direct ancestor. If registers have gaps, check confession and revision lists household by household.",
     "Венчание ищите прежде всего в приходе невесты; рождения — по всем детям. При пробелах метрик проверьте весь двор по исповедным ведомостям и ревизиям.",
     "Вінчання шукайте насамперед у парафії нареченої; народження — за всіма дітьми. Якщо в метриках прогалини, перевірте весь двір за сповідними відомостями та ревізіями."),
    ("Finish and log each stage before the next; consult project_coverage before reading images. Secondary publications and other trees are pointers to originals, never proof of kinship.",
     "Каждый этап завершите и запишите до следующего; перед сканами вызовите project_coverage. Публикации и чужие деревья — подсказки к оригиналам, а не доказательство родства.",
     "Кожен етап завершіть і запишіть до наступного; перед сканами викличте project_coverage. Публікації та чужі дерева — підказки до оригіналів, а не доказ спорідненості."),
]


def plan(country="", year_from=None, year_to=None, known="", lang="en", limit=20, context=None, lead_id=""):
    context = context or workflow.context({})
    settings = context['policy']
    codes = sources.countries(country)
    y1, y2 = int(year_from or 1700), int(year_to or 2000)
    steps = [pick(lang, *row) for row in FIRST_STEPS]
    priority = []
    if codes & {'RU', 'UA', 'BY', 'MD'} and y2 >= (1919 if codes == {'MD'} else 1918):
        priority.append(pick(
            lang, "For civil-registration events, first ask the owner for family certificates or an eligible registry-office request; verify local dates and custody. If the owner must act, pause this line and save a waiting_owner lead.",
            "Для событий гражданской регистрации сначала нужны семейные свидетельства или действие владельца через ЗАГС/ДРАЦС/ASP; уточните местные сроки и держателя. Для Бессарабии проверьте гражданские акты с 1919 года. Если нужны действия владельца, приостановите линию: waiting_owner, blocked_by, next.",
            "Для подій цивільної реєстрації спершу потрібні родинні свідоцтва або дія власника через ДРАЦС/ЗАГС/ASP; уточніть місцеві строки й зберігача. Для Бессарабії перевірте цивільні акти з 1919 року. Якщо потрібна дія власника, призупиніть лінію: waiting_owner, blocked_by, next."))
    priority += [pick(lang, *row) for row in PRIORITY]
    steps[2:2] = priority
    records, guide_keys = [], []
    for a, b, where, kinds, gk in PERIOD_RECORDS:
        if b < y1 or a > y2:
            continue
        if where != "*" and codes and not codes & set(where.split()):
            continue
        records += kinds
        if gk not in guide_keys:
            guide_keys.append(gk)
    # Reference works and trees complement the primary record types; they are searched
    # only after the preceding workflow stages, not silently dropped by kind filtering.
    records = list(dict.fromkeys(records + ["books", "directories", "newspapers", "catalogs", "trees"]))
    found = sources.find(country, y1, y2, records or None)
    by_access = sorted(found, key=lambda s: (0 if codes & set(s["countries"]) else 1, {"free": 0, "free_account": 1, "mixed": 2, "paid": 3, "request": 4}.get(s["access"], 5)))
    steps.append(pick(
        lang, "Search the free online sources (country first), newest records first — they lead back:",
        "Пройдите бесплатные базы (сначала по стране), от новых записей к старым — они ведут назад:",
        "Пройдіть безкоштовні бази (спершу за країною), від новіших записів до старіших — вони ведуть углиб:"))
    steps.append(pick(
        lang, "Check a find against what you know (check_match) before attaching it; keep a log of negative results.",
        "Каждую находку проверяйте (check_match), прежде чем добавить в древо; записывайте и отрицательные результаты.",
        "Кожну знахідку перевіряйте (check_match), перш ніж додати до дерева; записуйте й негативні результати."))
    if settings['allow_archive_requests'] and not context.get('policy_review_required'):
        steps.append(pick(
            lang, "For files unavailable online, keep the reference and consider a reading-room visit. Draft a request only if the owner wants one; never send it yourself.",
            "Для неоцифрованного дела сохраните шифр и шаг «читальный зал». Черновик запроса готовьте только по желанию владельца; сами не отправляйте.",
            "Для неоцифрованої справи збережіть шифр і крок «читальний зал». Чернетку запиту готуйте лише за бажанням власника; самі не надсилайте."))
    else:
        steps.append(pick(
            lang, "Project policy prohibits archive requests: use online scans, family documents or an owner task; otherwise save a reading_room lead with the reference.",
            "Политика проекта запрещает запросы в архивы: онлайн-сканы, семейные документы, задача владельцу; иначе наводка reading_room с шифром дела.",
            "Політика проєкту забороняє запити до архівів: онлайн-скани, родинні документи, завдання власнику; інакше зачіпка reading_room із шифром справи."))
    if not settings['allow_living_research']:
        steps.append(pick(
            lang, "Do not investigate the current lives of living relatives; ask them directly. Do not publish their private data.",
            "Не исследуйте нынешнюю жизнь живых родственников; спрашивайте их самих. Не публикуйте личные сведения.",
            "Не досліджуйте теперішнє життя живих родичів; питайте їх самих. Не публікуйте особисті відомості."))
    waiting = [x for x in context.get('waiting_questions', []) if lead_id and x.get('id') == lead_id]
    active = context.get('active_questions', [])
    stop = bool(context.get('policy_review_required')) or bool(waiting) or bool(len(active) >= settings['max_active_questions'] and not any(x.get('id') == lead_id for x in active))
    question_stage = next((x.get('stage', 'family') for x in context.get('questions', active) if x.get('id') == lead_id), 'family')
    latest_checks = {x['source_id']: x for x in context.get('source_checks', []) if lead_id and x.get('lead_id') == lead_id and x.get('stage') == question_stage}
    stop_reason = ('review_project_policy' if context.get('policy_review_required') else 'question_blocked' if waiting else 'active_question_limit' if stop else '')
    if stop:
        steps.insert(0, pick(lang, 'STOP: ' + stop_reason + '. Resolve this before another search.', 'СТОП: ' + stop_reason + '. Устраните причину до нового поиска.',
                             'СТОП: ' + stop_reason + '. Усуньте причину до нового пошуку.'))
    catalogue_ids = {s['id'] for s in by_access}
    local = [r for r in context.get('resources', []) if r.get('id') not in catalogue_ids]
    checklist = [{'id': s['id'], 'name': s.get('name', s['id']), 'url': s.get('url', ''),
                  'outcome': latest_checks.get(s['id'], {}).get('outcome', 'unchecked')} for s in by_access + local]
    titles = guides.topics(lang)
    return {
        "question": known,
        'status': 'review_project_policy' if context.get('policy_review_required') else 'waiting' if stop else 'ready',
        'stop_reason': stop_reason,
        'waiting_on': waiting,
        'policy': settings,
        'overdue_owner_tasks': context.get('overdue_owner_tasks', []),
        'stages': list(workflow.STAGES),
        'project_instructions': context.get('project_instructions', ''),
        'source_checklist': checklist,
        'project_resources': local,
        'as_of': datetime.date.today().isoformat(),
        "steps": steps,
        "record_kinds": {k: sources.RECORD_KINDS.get(k, (k,) * 3)[idx(lang)] for k in records},
        "guides": {k: titles[k] for k in guide_keys},
        "sources": [] if stop else [{"id": s["id"], "name": s["name"], "url": s["url"], "access": s["access"], "years": s["years"] if s.get("coverage_known", True) else None,
                     "coverage_known": s.get("coverage_known", True),
                     **({"availability_note": sources.text(s, "availability_note", lang)} if s.get("availability_note") else {}),
                     "how": sources.text(s, "how", lang)} for s in by_access[:limit]],
        "more_sources": max(0, len(by_access) - limit),
    }
