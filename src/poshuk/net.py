"""What the live searches share: certificates, and an honest name for every answer that is not a result."""
import os
import ssl
from functools import lru_cache

from .lang import idx

STATES = {   # what a database did → (en, ru, uk). Only "answered" may ever be read as "nothing found".
    "answered": ("answered", "ответила", "відповіла"),
    "too_many_requests": ("too many requests", "слишком много запросов", "забагато запитів"),
    "captcha": ("asks to prove you are human: open it in the browser", "просит пройти проверку на робота: откройте в браузере",
                "просить пройти перевірку на робота: відкрийте в браузері"),
    "login": ("needs a sign-in", "нужен вход", "потрібен вхід"),
    "unavailable": ("unavailable", "недоступна", "недоступна"),
}


@lru_cache(maxsize=1)
def context():
    """The default TLS context; Python from python.org on a Mac comes without root certificates, so there the system's are loaded."""
    ctx = ssl.create_default_context()
    paths = ssl.get_default_verify_paths()
    if not paths.cafile and not (paths.capath and os.listdir(paths.capath)):
        if os.path.exists("/etc/ssl/cert.pem"):
            ctx.load_verify_locations("/etc/ssl/cert.pem")
        else:
            try:
                import certifi
                ctx.load_verify_locations(certifi.where())
            except ImportError:
                pass   # Windows and Linux keep their own store; without one the request fails with a certificate error
    return ctx


def http_state(error):
    """An HTTPError → its state."""
    if (error.headers or {}).get("cf-mitigated") == "challenge":
        return "captcha"
    return {429: "too_many_requests", 401: "login"}.get(error.code, "unavailable")


def with_state(result, lang="en"):
    """Adds the state of the database to a search result; an error without one means the site gave nothing usable."""
    state = result.setdefault("state", "unavailable" if result.get("error") else "answered")
    result["state_text"] = STATES[state][idx(lang)]
    return result
