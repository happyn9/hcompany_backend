"""Compteurs éphémères (`app.auth_core.store.increment`) sur un VRAI Redis/Valkey, toutes versions.

Ignoré sans `HC_TEST_REDIS_URL`. La base indiquée est VIDÉE (FLUSHDB) : n'utilisez qu'un Redis jetable local, ex.
    HC_TEST_REDIS_URL=redis://127.0.0.1:6379/15 python -m pytest tests/test_auth_store_redis.py -q
Vérifie la fenêtre fixe sans `EXPIRE … NX` (absent avant Redis 7.0 ; Render garde ses Redis historiques en 6.2.14)."""
import os
import tempfile

import pytest

URL = os.environ.get("HC_TEST_REDIS_URL", "").strip()
if not URL:
    pytest.skip("HC_TEST_REDIS_URL non défini : test Redis non exécuté", allow_module_level=True)
host = URL.split("://", 1)[-1].split("@")[-1].split("/")[0].split(":")[0]
if host not in ("127.0.0.1", "localhost", "::1"):
    pytest.fail("HC_TEST_REDIS_URL doit désigner un Redis local jetable (la base est vidée)")

os.environ.setdefault("DATABASE_URL", f"sqlite:///{os.path.join(tempfile.mkdtemp(), 'store.db')}")
os.environ["REDIS_URL"] = URL

import redis  # noqa: E402

from app.auth_core import store  # noqa: E402

r = redis.from_url(URL)


@pytest.fixture(autouse=True)
def clean():
    r.flushdb()
    yield
    r.flushdb()


def test_redis_backend_is_used():
    assert store._redis is not None


def test_increment_counts_and_sets_ttl_once():
    assert [store.increment("otp_sent:login:a@x.com", 900) for _ in range(3)] == [1, 2, 3]
    ttl = r.ttl("otp_sent:login:a@x.com")
    assert 0 < ttl <= 900


def test_increment_does_not_extend_window():
    store.increment("k", 900)
    r.expire("k", 5)  # fenêtre presque écoulée
    store.increment("k", 900)
    assert r.ttl("k") <= 5


def test_window_expires_and_restarts():
    store.increment("k2", 1)
    r.delete("k2")  # équivalent d'une expiration
    assert store.increment("k2", 900) == 1


def test_legacy_counter_without_ttl_gets_one():
    r.set("legacy", 7)  # laissé sans expiration par l'ancienne version (EXPIRE NX refusé en Redis 6)
    assert store.increment("legacy", 900) == 8
    assert 0 < r.ttl("legacy") <= 900
