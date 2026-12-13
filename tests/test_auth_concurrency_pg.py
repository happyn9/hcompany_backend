"""Authentification sur un VRAI PostgreSQL : premières connexions simultanées (threads) et index uniques.

Test DESTRUCTIF PROTÉGÉ (tests/pg_safety.py) : crée puis supprime son propre schéma `hfood_a1_<hex>` ; ne touche ni à
`public` ni aux autres schémas. Il ne s'exécute que si toutes les conditions sont réunies, sinon il ÉCHOUE :
    HFOOD_TEST_PG_URL=postgresql://postgres@127.0.0.1:54331/hfood_test_xxx \\
    HFOOD_TEST_PG_CONFIRM=detruire-schema-test:hfood_test_xxx python -m pytest tests/test_auth_concurrency_pg.py -q
Sans HFOOD_TEST_PG_URL, le fichier est ignoré. Il doit tourner dans son propre processus (cf. run_tests.sh)."""
import atexit
import os

import pytest

from tests import pg_safety as safety
from tests.threads_util import run_parallel

PG = os.environ.get(safety.ENV_URL, "").strip()
if not PG:
    pytest.skip("HFOOD_TEST_PG_URL non défini : test PostgreSQL non exécuté", allow_module_level=True)

_ENV_BEFORE = dict(os.environ)
_RESTORE = safety.EnvRestore("DATABASE_URL", "ENVIRONMENT")
atexit.register(_RESTORE.restore)
TARGET = safety.check_test_url(PG, environ=_ENV_BEFORE)
safety.require_confirmation(TARGET, environ=_ENV_BEFORE)
SCHEMA = safety.new_schema_name()
os.environ["DATABASE_URL"] = safety.scoped_url(TARGET, SCHEMA)
os.environ.setdefault("ENVIRONMENT", "development")

import sqlalchemy as sa  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import SQLModel, Session, func, select  # noqa: E402

import app.agents  # noqa: E402,F401  (tables)
from app.auth_core import service as central  # noqa: E402
from app.auth_core.models import AuthUser  # noqa: E402
from app.config import settings  # noqa: E402
from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402
from app.services.identity import resolve_local_user  # noqa: E402
from app.services.rate_limit import limiter  # noqa: E402

N = 12


@pytest.fixture(scope="module")
def client():
    safety.create_schema(engine, SCHEMA)
    SQLModel.metadata.create_all(engine)
    limiter.enabled = False
    attempts = settings.otp_max_attempts
    settings.otp_max_attempts = 10 * N  # chaque validation consomme un essai : on teste la concurrence, pas la limite
    try:
        with TestClient(app) as c:
            yield c
    finally:
        settings.otp_max_attempts = attempts
        limiter.enabled = True
        engine.dispose()
        e = sa.create_engine(safety.scoped_url(TARGET, SCHEMA))
        try:
            safety.drop_schema(e, SCHEMA)
        finally:
            e.dispose()


def _central_account(email: str) -> int:
    with Session(engine) as s:
        u = AuthUser(email=email, hashed_password=central.hash_password("motdepasse1"), is_verified=True)
        s.add(u)
        s.commit()
        s.refresh(u)
        return u.id


def _count(model, email: str) -> int:
    with Session(engine) as s:
        return len(s.exec(select(model).where(func.lower(model.email) == email.lower())).all())


def test_concurrent_resolve_local_user_creates_one_profile_without_error(client):
    uid = _central_account("resolve.race@example.com")

    def resolve():
        with Session(engine) as s:
            return resolve_local_user(s, uid=uid, email="resolve.race@example.com").id

    ids = run_parallel([resolve for _ in range(N)])
    assert len(set(ids)) == 1
    assert _count(User, "resolve.race@example.com") == 1


def test_concurrent_first_otp_verify_never_500(client):
    """Double clic sur « Valider » à la première connexion : toutes les réponses sont 200, un seul profil local."""
    email = "double.clic@example.com"
    _central_account(email)
    with Session(engine) as s:
        code = central.create_otp(s, email, "login")
    assert code

    def verify():
        return client.post("/api/v1/auth/otp/verify", json={"identifier": email, "channel": "email", "purpose": "login", "code": code},
                           headers={"x-client-type": "mobile"})

    res = run_parallel([verify for _ in range(N)])
    assert [r.status_code for r in res] == [200] * N, [r.text[:120] for r in res if r.status_code != 200]
    assert len({r.json()["user"]["id"] for r in res}) == 1
    assert _count(User, email) == 1 and _count(AuthUser, email) == 1
