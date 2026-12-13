"""Stockage éphémère (compteurs anti brute-force, `state` OAuth). Redis si REDIS_URL, sinon mémoire du process."""
import time
from typing import Optional

from app.config import settings

try:
    import redis as redis_lib

    _redis = redis_lib.from_url(settings.redis_url) if settings.redis_url else None
except ImportError:  # pragma: no cover
    _redis = None

_mem: dict[str, tuple[str, float]] = {}


def set_value(key: str, value: str, ttl_seconds: int) -> None:
    if _redis:
        _redis.set(key, value, ex=ttl_seconds)
        return
    _mem[key] = (value, time.time() + ttl_seconds)


def get_value(key: str) -> Optional[str]:
    if _redis:
        v = _redis.get(key)
        return v.decode() if v else None
    entry = _mem.get(key)
    if not entry:
        return None
    if time.time() > entry[1]:
        _mem.pop(key, None)
        return None
    return entry[0]


def delete_value(key: str) -> None:
    if _redis:
        _redis.delete(key)
        return
    _mem.pop(key, None)


def increment(key: str, ttl_seconds: int) -> int:
    if _redis:
        # Fenêtre fixe compatible avec toutes les versions de Redis/Valkey. `EXPIRE … NX` exige Redis >= 7.0 :
        # les instances Redis historiques de Render restent en 6.2.14, où il échouait (erreur 500 et compteur
        # sans expiration). `SET … NX EX` crée le compteur avec sa durée une seule fois, puis `INCR` l'augmente
        # sans toucher à l'expiration ; les deux commandes partent dans une transaction MULTI/EXEC.
        pipe = _redis.pipeline(transaction=True)
        pipe.set(key, 0, ex=ttl_seconds, nx=True)
        pipe.incr(key)
        pipe.ttl(key)
        _, count, ttl = pipe.execute()
        if ttl == -1:  # compteur laissé sans expiration par l'ancienne version sur Redis 6 : on la repose
            _redis.expire(key, ttl_seconds)
        return int(count)
    entry = _mem.get(key)
    now = time.time()
    if not entry or now > entry[1]:
        _mem[key] = ("1", now + ttl_seconds)
        return 1
    count = int(entry[0]) + 1
    _mem[key] = (str(count), entry[1])
    return count
