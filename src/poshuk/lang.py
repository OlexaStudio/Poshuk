"""The three languages of the texts the tools return: English, Russian, Ukrainian. Tables hold them in this order."""
LANGS = ("en", "ru", "uk")


def idx(lang):
    """The position of a language in a (en, ru, uk) table; an unknown language reads English."""
    return LANGS.index(lang) if lang in LANGS else 0


def pick(lang, en, ru, uk):
    return (en, ru, uk)[idx(lang)]
