"""Authentification intégrée : inscription, connexion, rafraîchissement, OTP, mots de passe,
verrouillage anti brute-force, reprise des comptes de l'ancien service."""
import os
import tempfile

_dir = tempfile.mkdtemp()
os.environ.setdefault("DATABASE_URL", f"sqlite:///{os.path.join(_dir, 'auth.db')}")
os.environ.setdefault("ENVIRONMENT", "development")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402
from sqlmodel import SQLModel, Session, select  # noqa: E402

from app.auth_core import service as central  # noqa: E402
from app.auth_core.legacy_import import import_legacy_users  # noqa: E402
from app.auth_core.models import AuthOTP, AuthUser  # noqa: E402
from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402
from app.services.rate_limit import limiter  # noqa: E402

import sys  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

limiter.enabled = False
sent = []


@pytest.fixture(scope="module")
def client(monkeypatch_module=None):
    SQLModel.metadata.create_all(engine)
    import app.routers.auth as auth_router
    auth_router.send_email = lambda to, subject, body: sent.append((to, body))
    with TestClient(app) as c:
        yield c


def _login(client, email, password):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def test_register_login_refresh_and_me(client):
    r = client.post("/api/v1/auth/register", json={"email": "ana@example.com", "password": "motdepasse1", "full_name": "Ana"})
    assert r.status_code == 201
    assert client.post("/api/v1/auth/register", json={"email": "ana@example.com", "password": "motdepasse1"}).status_code == 400
    r = _login(client, "ana@example.com", "motdepasse1")
    assert r.status_code == 200
    body = r.json()
    assert body["refresh_token"] and body["user"]["email"] == "ana@example.com"
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200 and me.json()["email"] == "ana@example.com"
    hdr = {"Authorization": f"Bearer {body['access_token']}"}
    up = client.patch("/api/v1/auth/me", json={"full_name": "  Ana   Maria "}, headers=hdr)
    assert up.status_code == 200 and up.json()["full_name"] == "Ana Maria"
    assert client.patch("/api/v1/auth/me", json={"full_name": "A"}, headers=hdr).status_code == 422
    rf = client.post("/api/v1/auth/refresh", json={"refresh_token": body["refresh_token"]}, headers={"x-client-type": "mobile"})
    assert rf.status_code == 200
    # un jeton d'accès n'est pas un jeton de rafraîchissement (le cookie posé à la connexion est retiré)
    client.cookies.clear()
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": body["access_token"]}, headers={"x-client-type": "mobile"}).status_code == 401
    with Session(engine) as s:
        local = s.exec(select(User).where(User.email == "ana@example.com")).one()
        assert local.auth_uid == s.exec(select(AuthUser).where(AuthUser.email == "ana@example.com")).one().id


def test_wrong_password_then_lockout(client):
    client.post("/api/v1/auth/register", json={"email": "bob@example.com", "password": "motdepasse1"})
    for _ in range(5):
        assert _login(client, "bob@example.com", "mauvais").status_code == 401
    assert _login(client, "bob@example.com", "motdepasse1").status_code == 429


def test_otp_login_and_password_reset(client):
    client.post("/api/v1/auth/register", json={"email": "cleo@example.com", "password": "motdepasse1"})
    sent.clear()
    r = client.post("/api/v1/auth/otp/request", json={"identifier": "cleo@example.com", "channel": "email", "purpose": "reset_password"})
    assert r.status_code == 202 and len(sent) == 1
    code = [c for c in sent[0][1].split() if c.rstrip(".").isdigit()][0].rstrip(".")
    bad = client.post("/api/v1/auth/otp/verify", json={"identifier": "cleo@example.com", "channel": "email", "purpose": "reset_password", "code": "000000"})
    assert bad.status_code == 400
    ok = client.post("/api/v1/auth/otp/verify", json={"identifier": "cleo@example.com", "channel": "email", "purpose": "reset_password", "code": code})
    assert ok.status_code == 200
    tok = ok.json()["access_token"]
    assert client.post("/api/v1/auth/reset-password", json={"new_password": "nouveau123"}, headers={"Authorization": f"Bearer {tok}"}).status_code == 200
    assert _login(client, "cleo@example.com", "nouveau123").status_code == 200
    # compte inconnu : réponse neutre, aucun e-mail pour reset_password / register
    # (pour `login`, voir test_otp_login_creates_account_after_verification)
    sent.clear()
    for purpose in ("reset_password", "register"):
        assert client.post("/api/v1/auth/otp/request", json={"identifier": "nobody@example.com", "channel": "email", "purpose": purpose}).status_code == 202
    assert sent == []


def _otp(client, email, purpose="login"):
    sent.clear()
    r = client.post("/api/v1/auth/otp/request", json={"identifier": email, "channel": "email", "purpose": purpose})
    assert r.status_code == 202
    if not sent:
        return None
    return [c for c in sent[0][1].split() if c.rstrip(".").isdigit()][0].rstrip(".")


def _verify(client, email, code, purpose="login", mobile=True):
    headers = {"x-client-type": "mobile"} if mobile else {}
    return client.post("/api/v1/auth/otp/verify", json={"identifier": email, "channel": "email", "purpose": purpose, "code": code}, headers=headers)


def _auth_user(email):
    with Session(engine) as s:
        return s.exec(select(AuthUser).where(AuthUser.email == email)).first()


def test_otp_login_creates_account_after_verification(client):
    """BE-1 (Rafiki) : connexion par code sans compte préalable ni mot de passe."""
    email = "nouvelle@example.com"
    code = _otp(client, email)
    assert code is not None and sent[0][0] == email
    # demander un code ne crée aucun compte
    assert _auth_user(email) is None
    # mauvais code : toujours aucun compte
    assert _verify(client, email, "000000").status_code == 400
    assert _auth_user(email) is None

    client.cookies.clear()
    r = _verify(client, email, code)
    assert r.status_code == 200
    body = r.json()
    assert body["refresh_token"] and body["user"]["email"] == email
    assert body["user"]["is_verified"] is True and body["user"]["role"] == "client"
    assert "refresh_token" not in r.cookies  # client mobile : pas de cookie
    a = _auth_user(email)
    assert a is not None and a.is_verified and a.hashed_password is None
    with Session(engine) as s:
        assert s.exec(select(User).where(User.email == email)).one().auth_uid == a.id
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200 and me.json()["email"] == email
    # pas de mot de passe : la connexion par mot de passe échoue
    assert _login(client, email, "nimportequoi1").status_code == 401

    # reconnexion par code : même compte, aucun doublon
    code2 = _otp(client, email)
    r2 = _verify(client, email, code2)
    assert r2.status_code == 200 and r2.json()["user"]["id"] == body["user"]["id"]
    with Session(engine) as s:
        assert len(s.exec(select(AuthUser).where(AuthUser.email == email)).all()) == 1


def test_otp_login_existing_password_account_unchanged(client):
    client.post("/api/v1/auth/register", json={"email": "fanny@example.com", "password": "motdepasse1"})
    before = _auth_user("fanny@example.com")
    code = _otp(client, "fanny@example.com")
    r = _verify(client, "fanny@example.com", code)
    assert r.status_code == 200
    after = _auth_user("fanny@example.com")
    assert after.id == before.id and after.hashed_password == before.hashed_password
    assert _login(client, "fanny@example.com", "motdepasse1").status_code == 200


def test_otp_login_rejects_invalid_address(client):
    for bad in ("x@", "@example.com", "a b@example.com"):
        assert _otp(client, bad) is None


def test_otp_email_quota(client):
    from app.config import settings
    email = "quota@example.com"
    codes = [_otp(client, email) for _ in range(settings.otp_email_max_per_window)]
    assert all(codes)
    # au-delà : réponse toujours neutre (202), mais plus aucun code
    assert _otp(client, email) is None
    # la limite est par adresse : une autre adresse n'est pas touchée
    assert _otp(client, "autre-quota@example.com") is not None


def _otp_code(client, email, purpose="login"):
    sent.clear()
    assert client.post("/api/v1/auth/otp/request", json={"identifier": email, "channel": "email", "purpose": purpose}).status_code == 202
    return [c for c in sent[0][1].split() if c.rstrip(".").isdigit()][0].rstrip(".") if sent else None


def _otp_verify(client, email, code, purpose="login"):
    return client.post("/api/v1/auth/otp/verify", json={"identifier": email, "channel": "email", "purpose": purpose, "code": code},
                       headers={"x-client-type": "mobile"})


def _set_active(email, *, central=None, local=None):
    with Session(engine) as s:
        if central is not None:
            a = s.exec(select(AuthUser).where(AuthUser.email == email)).one()
            a.is_active = central
            s.add(a)
        if local is not None:
            u = s.exec(select(User).where(User.email == email)).one()
            u.is_active = local
            s.add(u)
        s.commit()


def test_otp_disabled_central_account_gets_no_code_and_no_session(client):
    """BE-4 : compte central désactivé → aucun code envoyé, aucune session par OTP."""
    client.post("/api/v1/auth/register", json={"email": "gaby@example.com", "password": "motdepasse1"})
    _set_active("gaby@example.com", central=False)
    for purpose in ("login", "reset_password"):
        assert _otp_code(client, "gaby@example.com", purpose) is None  # réponse 202 neutre, aucun e-mail
    # compte désactivé APRÈS l'envoi du code : le code valide ne donne pas de session
    _set_active("gaby@example.com", central=True)
    code = _otp_code(client, "gaby@example.com")
    _set_active("gaby@example.com", central=False)
    assert _otp_verify(client, "gaby@example.com", "000000").status_code == 400  # mauvais code : réponse inchangée
    r = _otp_verify(client, "gaby@example.com", code)
    assert r.status_code == 403 and "access_token" not in r.json()
    assert "refresh_token" not in r.cookies


def test_otp_disabled_local_profile_gets_no_session(client):
    """BE-4 : profil local H-Company désactivé → même refus que /auth/login."""
    client.post("/api/v1/auth/register", json={"email": "hugo@example.com", "password": "motdepasse1"})
    _set_active("hugo@example.com", local=False)
    assert _login(client, "hugo@example.com", "motdepasse1").status_code == 403
    code = _otp_code(client, "hugo@example.com")
    r = _otp_verify(client, "hugo@example.com", code)
    assert r.status_code == 403 and "access_token" not in r.json()


def test_otp_active_account_unchanged(client):
    client.post("/api/v1/auth/register", json={"email": "ines@example.com", "password": "motdepasse1"})
    code = _otp_code(client, "ines@example.com")
    r = _otp_verify(client, "ines@example.com", code)
    assert r.status_code == 200 and r.json()["refresh_token"] and r.json()["user"]["is_verified"] is True


def _insert_legacy(email, password="ancien1234", **kw):
    """Compte créé AVANT la normalisation : adresse enregistrée telle que saisie."""
    with Session(engine) as s:
        u = AuthUser(email=email, hashed_password=central.hash_password(password), **kw)
        s.add(u)
        s.commit()
        s.refresh(u)
        return u.id


def _code_from_sent():
    return [c for c in sent[0][1].split() if c.rstrip(".").isdigit()][0].rstrip(".")


def test_new_accounts_stored_normalized_and_case_insensitive(client):
    """BE-3 : un nouveau compte est enregistré en minuscules ; aucune variante de casse ne crée de doublon."""
    r = client.post("/api/v1/auth/register", json={"email": "  Mixte.Case@Example.COM ", "password": "motdepasse1"})
    assert r.status_code == 201 and r.json()["email"] == "mixte.case@example.com"
    for variant in ("mixte.case@example.com", "MIXTE.CASE@EXAMPLE.COM"):
        assert client.post("/api/v1/auth/register", json={"email": variant, "password": "motdepasse1"}).status_code == 400
    assert _login(client, "MIXTE.case@example.com", "motdepasse1").status_code == 200
    with Session(engine) as s:
        rows = s.exec(select(AuthUser).where(AuthUser.email.ilike("mixte.case@example.com"))).all()
        assert [u.email for u in rows] == ["mixte.case@example.com"]
        assert len(s.exec(select(User).where(User.email.ilike("mixte.case@example.com"))).all()) == 1


def test_legacy_mixed_case_account_still_works(client):
    """BE-3 : un compte existant enregistré avec des majuscules est trouvé sans migration et n'est pas modifié."""
    uid = _insert_legacy("Legacy.User@Example.com")
    assert _login(client, "legacy.user@example.com", "ancien1234").status_code == 200
    assert client.post("/api/v1/auth/register", json={"email": "legacy.user@example.com", "password": "motdepasse1"}).status_code == 400
    sent.clear()
    assert client.post("/api/v1/auth/otp/request", json={"identifier": "LEGACY.USER@example.com", "channel": "email", "purpose": "login"}).status_code == 202
    assert len(sent) == 1
    r = client.post("/api/v1/auth/otp/verify", json={"identifier": "legacy.user@EXAMPLE.com", "channel": "email", "purpose": "login", "code": _code_from_sent()},
                    headers={"x-client-type": "mobile"})
    assert r.status_code == 200 and r.json()["user"]["email"].lower() == "legacy.user@example.com"
    with Session(engine) as s:
        assert s.get(AuthUser, uid).email == "Legacy.User@Example.com"  # rien n'est réécrit


def test_pending_otp_issued_before_normalization_still_valid(client):
    from datetime import datetime, timedelta
    _insert_legacy("Pending@Example.com")
    with Session(engine) as s:
        s.add(AuthOTP(identifier="Pending@Example.com", purpose="login", code_hash=central._hash_otp("424242"),
                      expires_at=datetime.utcnow() + timedelta(minutes=5)))
        s.commit()
    r = client.post("/api/v1/auth/otp/verify", json={"identifier": "pending@example.com", "channel": "email", "purpose": "login", "code": "424242"})
    assert r.status_code == 200


def test_existing_case_duplicates_resolved_deterministically(client):
    """BE-3 : deux comptes existants ne différant que par la casse → choix stable, jamais d'erreur."""
    older = _insert_legacy("Dup@Example.com", password="premier123")
    newer = _insert_legacy("dup@example.com", password="second1234")
    with Session(engine) as s:
        assert central._by_email(s, "dup@example.com").id == newer   # adresse exacte
        assert central._by_email(s, "Dup@Example.com").id == older   # adresse exacte
        assert central._by_email(s, "DUP@EXAMPLE.COM").id == older   # sinon le plus ancien
    assert _login(client, "dup@example.com", "second1234").status_code == 200
    import authuser_email_case_audit as audit  # scripts/ (lecture seule)
    result = audit.audit(engine)
    groups = [g for g in result["duplicate_groups"] if {i for i, _m, _c in g} == {older, newer}]
    assert len(groups) == 1 and all("***@" in m for _i, m, _c in groups[0])


def test_concurrent_registration_same_address_different_case(client, monkeypatch):
    """BE-3 : deux inscriptions simultanées (« Race@… » et « race@… ») : une seule réussit, l'autre reçoit 400, pas 500."""
    assert client.post("/api/v1/auth/register", json={"email": "Race@Example.com", "password": "motdepasse1"}).status_code == 201
    # la seconde requête a passé la vérification d'existence avant que la première ne soit enregistrée
    monkeypatch.setattr(central, "_by_email", lambda session, email: None)
    r = client.post("/api/v1/auth/register", json={"email": "race@EXAMPLE.com", "password": "motdepasse1"})
    assert r.status_code == 400
    monkeypatch.undo()
    with Session(engine) as s:
        assert len(s.exec(select(AuthUser).where(AuthUser.email.ilike("race@example.com"))).all()) == 1


def test_upsert_credentials_case_insensitive(client):
    with Session(engine) as s:
        a = central.upsert_credentials(s, "Partenaire@Example.com", "premier123")
        b = central.upsert_credentials(s, "partenaire@example.com", "second1234")
        assert a["id"] == b["id"] and a["email"] == "partenaire@example.com"


def test_change_password(client):
    client.post("/api/v1/auth/register", json={"email": "dan@example.com", "password": "motdepasse1"})
    tok = _login(client, "dan@example.com", "motdepasse1").json()["access_token"]
    h = {"Authorization": f"Bearer {tok}"}
    assert client.post("/api/v1/auth/change-password", json={"current_password": "faux", "new_password": "autre12345"}, headers=h).status_code == 400
    assert client.post("/api/v1/auth/change-password", json={"current_password": "motdepasse1", "new_password": "autre12345"}, headers=h).status_code == 200
    assert _login(client, "dan@example.com", "autre12345").status_code == 200


def test_upsert_credentials_and_google_unconfigured(client):
    with Session(engine) as s:
        a = central.upsert_credentials(s, "eve@example.com", "premier123", "Eve")
        b = central.upsert_credentials(s, "eve@example.com", "second1234")
        assert a["id"] == b["id"]
    assert _login(client, "eve@example.com", "second1234").status_code == 200
    assert client.get("/api/v1/auth/google/login").status_code == 503


def test_legacy_import_keeps_ids_and_is_idempotent():
    src = os.path.join(_dir, "legacy.db")
    e = create_engine(f"sqlite:///{src}")
    with e.begin() as c:
        c.execute(text('CREATE TABLE "user" (id INTEGER PRIMARY KEY, email TEXT, phone TEXT, hashed_password TEXT, google_id TEXT, full_name TEXT, is_verified BOOLEAN, is_active BOOLEAN, created_at TIMESTAMP)'))
        c.execute(text("INSERT INTO \"user\" VALUES (41, 'old@example.com', NULL, :h, NULL, 'Old', 1, 1, '2026-01-01 10:00:00')"), {"h": central.hash_password("ancien1234")})
    target = create_engine(f"sqlite:///{os.path.join(_dir, 'target.db')}")
    SQLModel.metadata.create_all(target, tables=[AuthUser.__table__, AuthOTP.__table__])
    with Session(target) as s:
        assert import_legacy_users(s, f"sqlite:///{src}") == 1
        u = s.exec(select(AuthUser)).one()
        assert u.id == 41 and central.verify_password("ancien1234", u.hashed_password)
        assert import_legacy_users(s, f"sqlite:///{src}") == 0


def test_integration_otp_signup_normalized_and_inactive_refused(client):
    """BE-1 + BE-3 + BE-4 ensemble : inscription par code en casse mixte → un seul compte en minuscules ;
    une autre casse retrouve ce compte ; une fois désactivé, plus de code ni de session."""
    code = _otp(client, "Combo.User@Example.com")
    r = _verify(client, "COMBO.user@example.com", code)
    assert r.status_code == 200
    a = _auth_user("combo.user@example.com")
    assert a is not None and a.hashed_password is None
    r2 = _verify(client, "combo.user@example.com", _otp(client, "combo.USER@example.com"))
    assert r2.status_code == 200 and r2.json()["user"]["id"] == r.json()["user"]["id"]
    _set_active("combo.user@example.com", central=False)
    assert _otp(client, "Combo.User@Example.com") is None
