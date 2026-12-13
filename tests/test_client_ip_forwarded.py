"""Adresse du visiteur derrière le proxy Render (`app.services.rate_limit.client_ip`).

Reproduit les trois séries mesurées en production le 13/12/2026 sur `POST /api/v1/auth/otp/request` (limite 6/min) :
le proxy Render n'efface pas un `X-Forwarded-For` envoyé par le client, il AJOUTE l'adresse réelle à la fin.
  1. même fausse adresse à chaque demande          → 6 × 202 puis 429
  2. fausse adresse différente à chaque demande    → AVANT : 8 × 202 (contournement) ; MAINTENANT : 6 × 202 puis 429
  3. sans en-tête                                   → 6 × 202 puis 429
Les règles OTP elles-mêmes (limites, réponses neutres) ne changent pas."""
import os
import tempfile

_dir = tempfile.mkdtemp()
os.environ.setdefault("DATABASE_URL", f"sqlite:///{os.path.join(_dir, 'xff.db')}")
os.environ.setdefault("ENVIRONMENT", "development")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import SQLModel  # noqa: E402
from starlette.requests import Request  # noqa: E402

from app.config import settings  # noqa: E402
from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.services.rate_limit import client_ip, limiter  # noqa: E402

URL = "/api/v1/auth/otp/request"
BODY = {"identifier": "xff-test@example.invalid", "channel": "email", "purpose": "login"}
REAL = "203.0.113.50"  # adresse réelle du visiteur, ajoutée par le proxy Render
EXPECTED = [202] * 6 + [429, 429]


@pytest.fixture(scope="module")
def client():
    SQLModel.metadata.create_all(engine)
    enabled = limiter.enabled
    limiter.enabled = True
    try:
        with TestClient(app) as c:
            yield c
    finally:
        limiter.enabled = enabled


@pytest.fixture(autouse=True)
def fresh_limits():
    limiter.reset()
    yield
    limiter.reset()


def _render(client_header: str | None, real: str = REAL) -> dict:
    """En-têtes tels que l'application les reçoit : le proxy Render ajoute l'adresse réelle à la fin."""
    return {"X-Forwarded-For": f"{client_header}, {real}" if client_header else real}


def _series(client, headers_for):
    return [client.post(URL, json=BODY, headers=headers_for(i)).status_code for i in range(1, 9)]


def test_series_1_same_forged_address(client):
    assert _series(client, lambda i: _render("198.51.100.7")) == EXPECTED


def test_series_2_different_forged_address_each_time_no_longer_bypasses(client):
    assert _series(client, lambda i: _render(f"198.51.100.{i}")) == EXPECTED


def test_series_3_without_client_header(client):
    assert _series(client, lambda i: _render(None)) == EXPECTED


def test_forged_chain_of_several_addresses_is_ignored(client):
    assert _series(client, lambda i: _render(f"10.0.0.{i}, 192.0.2.{i}, 198.51.100.{i}")) == EXPECTED


def test_two_real_visitors_do_not_share_a_counter(client):
    a = [client.post(URL, json=BODY, headers=_render(None, "203.0.113.10")).status_code for _ in range(6)]
    b = client.post(URL, json=BODY, headers=_render(None, "203.0.113.11")).status_code
    assert a == [202] * 6 and b == 202


def _req(xff: str | None, peer: str = "10.1.2.3") -> Request:
    headers = [(b"x-forwarded-for", xff.encode())] if xff is not None else []
    return Request({"type": "http", "method": "GET", "path": "/", "headers": headers, "client": (peer, 1234)})


@pytest.mark.parametrize("xff,expected", [
    ("203.0.113.50", "203.0.113.50"),
    ("198.51.100.7, 203.0.113.50", "203.0.113.50"),
    ("  198.51.100.7 ,203.0.113.50  ", "203.0.113.50"),
    ("198.51.100.7, 2001:db8::1", "2001:db8::1"),
    ("198.51.100.7, pas-une-ip", "invalid-forwarded-for"),
    ("198.51.100.7, ", "invalid-forwarded-for"),
    ("", "invalid-forwarded-for"),
])
def test_client_ip_reads_from_the_right(xff, expected):
    assert client_ip(_req(xff)) == expected


def test_without_header_uses_connection_address():
    assert client_ip(_req(None, "127.0.0.1")) == "127.0.0.1"


def test_two_trusted_hops(monkeypatch):
    monkeypatch.setattr(settings, "trusted_proxy_hops", 2)
    assert client_ip(_req("198.51.100.7, 203.0.113.50, 172.16.0.9")) == "203.0.113.50"
    assert client_ip(_req("203.0.113.50")) == "invalid-forwarded-for"  # moins d'entrées que de proxys de confiance
