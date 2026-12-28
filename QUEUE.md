# Черга робіт Poshuk

ТЗ: Claude Doc https://claude.ai/artifact/RKQ5kSao8bk5hDLjQdh2Xs (читається лише через конектор Claude Docs).
Репозиторій публічний: справжніх родинних імен тут не писати, навіть у цьому файлі.

## Етап 1. Рушій

- [x] Правила незалежних фактів і рівнів: `src/poshuk/evidence.py`, місця — `src/poshuk/settlements.py`, тести — `tests/test_levels.py`.
- [x] Живий пошук на 6 базах з Mac, 28.12.2026: Internet Archive, WikiTree, Open Archives, «Открытый список» відповіли;
      Chronicling America — перевірка на робота (Cloudflare), Gallica — 403. Не обходимо. Зразки: `tests/samples/`.
- [x] Приватний набір поза репозиторієм (`.poshuk-local.json` → тека з `cases.json`, `surnames.txt`), перевірка перед комітом.
- [ ] **Українські тексти (`lang="uk"`).** Готово: `check_match`, стан баз, довідники записів (`i18n/guides_uk.py`). Інші інструменти
      приймають `uk`, але поки відповідають англійською. Таблиці робити трійками (en, ru, uk), вибір — `lang.idx` / `lang.pick`:
      1. `audit.py` (TEXT, EVENTS), `coverage.py`, `dna.py`, `estimate.py`, `films.py`, `hypothesis.py`, `plan.py`, `places.parish_guide`,
         `guides.GLOSSARY`, `sources.py` (RECORD_KINDS, MODES, ACCESS, describe), вирази `lang == "ru"` у `server.py`;
      2. `kinship.py`: функція `uk`, українські слова у STEPS і GENITIVE («онука» — і називний, і родовий від «онук»), ключ `uk` у `describe`;
      3. `letters.py`: листи українською до ДРАЦС, держархіву України, архіву СБУ; додати види в `draft_archive_request`;
      4. каталог: 198 джерел (близько 43 тис. знаків) — окремий `i18n/sources_uk.py` {id: (about, how)}, бо `sources.json` генерує
         `tools/make_sources.py` і CI їх звіряє;
      5. тест: для кожного інструмента з `lang="uk"` у тексті немає ы, э, ъ, ё поза цитатами й назвами, і кожне джерело має переклад.
- [ ] Коли з'явиться експорт дерева: покласти як `tree.ged` у приватний набір — запрацюють ще два контрольні випадки.

Етап 1 прийнято, коли обидва пункти закрито. Етап 2 до того не починати.

## Граблі

- `hypothesis.assess` вирішує, чи кандидат неможливий, шукаючи слова «outside» / «вне» у власному тексті. З українським текстом це
  мовчки зламається: спершу замінити на прапорець.
- Середовище: `~/.venvs/poshuk` (Python 3.12, разом із gene-archive). Тести: `~/.venvs/poshuk/bin/python -m pytest -q`,
  `evals/check_tools.py`, pyflakes. Після зміни опису інструментів — `tools/make_mcpb.py`, інакше CI впаде.
- Internet Archive повертає у відповіді IP того, хто питає. `record_samples.py` його вирізає, тест перевіряє.
- Кілька копій одного запису як одне джерело рахуються на рівні бази (таблиця `sources`), це етап 3: `check_match` бачить один запис.
