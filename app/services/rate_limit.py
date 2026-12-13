"""Limitation de débit (anti brute-force sur login/OTP).

Utilise Redis si `REDIS_URL` est défini (recommandé en production, partagé
entre plusieurs instances de l'API) ; retombe sur un stockage en mémoire du
process sinon (suffisant en dev local, pas fiable derrière plusieurs workers).
"""

import ipaddress

from fastapi import Request
from slowapi import Limiter

from app.config import settings

storage_uri = settings.redis_url or "memory://"


def _valid_ip(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def client_ip(request: Request) -> str:
    """IP réelle du visiteur, telle que l'a vue le proxy de Render.

    Derrière le proxy de Render, `request.client.host` est l'adresse du proxy (la même pour tout le monde) — et
    uvicorn, lancé avec `--forwarded-allow-ips="*"`, la remplace par la PREMIÈRE adresse de `X-Forwarded-For`.
    Or le proxy de Render n'efface pas un `X-Forwarded-For` envoyé par le client : il AJOUTE l'adresse réelle à
    la fin. Mesuré en production le 13/12/2026 : avec une fausse adresse différente à chaque demande, la limite
    de `/auth/otp/request` (6/min) ne se déclenchait jamais ; avec la même ou sans en-tête, 429 dès la 7e.

    On lit donc l'en-tête par la DROITE : les `TRUSTED_PROXY_HOPS` dernières entrées sont celles ajoutées par
    l'infrastructure (1 = le proxy Render seul) ; l'adresse du visiteur est la `TRUSTED_PROXY_HOPS`-ième en
    partant de la fin. Tout ce qui est à sa gauche vient du client et est ignoré. Une entrée qui n'est pas une
    adresse IP valide (en-tête trafiqué) n'est jamais utilisée comme clé : toutes ces requêtes partagent un seul
    compteur. Sans en-tête (développement local, appel direct), on garde l'adresse de connexion."""
    fwd = request.headers.get("x-forwarded-for")
    if fwd is None:
        return request.client.host if request.client else "unknown"
    hops = max(1, settings.trusted_proxy_hops)
    entries = [e.strip() for e in fwd.split(",")]
    if len(entries) < hops:
        return "invalid-forwarded-for"
    candidate = entries[-hops]
    return candidate if _valid_ip(candidate) else "invalid-forwarded-for"


limiter = Limiter(key_func=client_ip, storage_uri=storage_uri)
