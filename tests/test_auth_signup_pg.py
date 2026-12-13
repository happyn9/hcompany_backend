"""Inscription par code (BE-1) + adresses insensibles à la casse (BE-3) sur un VRAI PostgreSQL : validations et
inscriptions simultanées, casses mélangées, comptes historiques.

Test DESTRUCTIF PROTÉGÉ (tests/pg_safety.py) : crée puis supprime son propre schéma `hfood_a1_<hex>` ; ne touche ni à
`public` ni aux autres schémas. Il ne s'exécute que si toutes les conditions sont réunies, sinon il ÉCHOUE :
    HFOOD_TEST_PG_URL=postgresql://postgres@127.0.0.1:54331/hfood_test_xxx \\
    HFOOD_TEST_PG_CONFIRM=detruire-schema-test:hfood_test_xxx python -m pytest tests/test_auth_signup_pg.py -q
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
from fastapi import HTTPException  # noqa: E402
from sqlmodel import SQLModel, Session, func, select  # noqa: E402

import app.agents  # noqa: E402,F401  (tables)
import app.main  # noqa: E402,F401  (toutes les tables)
from app.auth_core import service as central  # noqa: E402
from app.auth_core.models import AuthUser  # noqa: E402
from app.config import settings  # noqa: E402
from app.database import engine  # noqa: E402

N = 16


@pytest.fixture(scope="module", autouse=True)
def schema():
    safety.create_schema(engine, SCHEMA)
    SQLModel.metadata.create_all(engine)
    saved = (settings.otp_max_attempts, settings.otp_email_max_per_window)
    settings.otp_max_attempts = 10 * N
    settings.otp_email_max_per_window = 10 * N
    try:
        yield
    finally:
        settings.otp_max_attempts, settings.otp_email_max_per_window = saved
        engine.dispose()
        e = sa.create_engine(safety.scoped_url(TARGET, SCHEMA))
        try:
            safety.drop_schema(e, SCHEMA)
        finally:
            e.dispose()


def _accounts(email: str) -> list[AuthUser]:
    with Session(engine) as s:
        return s.exec(select(AuthUser).where(func.lower(AuthUser.email) == email.strip().lower())).all()


def test_concurrent_signup_verifications_mixed_case_create_one_account():
    """Même code validé N fois en même temps avec des casses différentes : un seul compte, en minuscules."""
    with Session(engine) as s:
        code = central.create_otp(s, "Race.New@Example.com", "login")
    assert code
    variants = ["race.new@example.com", "RACE.NEW@example.com", "Race.New@Example.com", " race.new@EXAMPLE.com "]

    def verify(e):
        with Session(engine) as s:
            return central.verify_otp(s, e, "login", code)["user"]["id"]

    ids = run_parallel([lambda e=variants[i % 4]: verify(e) for i in range(N)])
    rows = _accounts("race.new@example.com")
    assert len(rows) == 1 and rows[0].email == "race.new@example.com" and rows[0].hashed_password is None
    assert set(ids) == {rows[0].id}


def test_concurrent_register_mixed_case_one_account_others_400():
    def reg(e):
        with Session(engine) as s:
            try:
                return central.register(s, e, "motdepasse1", None)["id"]
            except HTTPException as exc:
                return exc.status_code

    res = run_parallel([lambda e=("dup.reg@example.com", "DUP.REG@example.com")[i % 2]: reg(e) for i in range(N)])
    assert len(_accounts("dup.reg@example.com")) == 1
    assert sorted(r for r in res if r == 400) == [400] * (N - 1)


def test_legacy_mixed_case_account_found_not_rewritten_no_duplicate_by_code():
    with Session(engine) as s:
        s.add(AuthUser(email="Legacy.User@Example.com", hashed_password=central.hash_password("x1234567")))
        s.commit()
    with Session(engine) as s:
        assert {central._by_email(s, e).email for e in ("legacy.user@example.com", "LEGACY.USER@EXAMPLE.COM")} == {"Legacy.User@Example.com"}
        code = central.create_otp(s, "legacy.user@example.com", "login")
        central.verify_otp(s, "LEGACY.user@example.com", "login", code)
    rows = _accounts("legacy.user@example.com")
    assert len(rows) == 1 and rows[0].email == "Legacy.User@Example.com"
