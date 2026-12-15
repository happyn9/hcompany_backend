"""BE-P2 / BE-P3 : les actions admin sensibles exigent la confirmation
(en-tête X-Admin-Confirm, jeton de 10 minutes délivré par admin-security).

Routes couvertes :
- PATCH /api/v1/partners/admin/{id}/status (activer / refuser un partenaire) ;
- PATCH /api/v1/partners/admin/users/{id}/role (nommer / retirer un agent) ;
- POST  /api/v1/notifications/admin/send (notifier un utilisateur).

Ici, seule l'identité est simulée (get_current_user / get_current_admin) :
require_admin_confirmed n'est PAS remplacé, le vrai contrôle du jeton tourne.
"""
import os
import tempfile
from datetime import datetime, timedelta

_db = os.path.join(tempfile.mkdtemp(), "admin_confirm_sensitive.db")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_db}")
os.environ.setdefault("ENVIRONMENT", "development")

import pytest  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from jose import jwt  # noqa: E402
from sqlmodel import SQLModel, Session, select  # noqa: E402

import app.admin_security as admin_security  # noqa: E402
from app.admin_security import _issue  # noqa: E402
from app.auth_core import service as central_auth  # noqa: E402
from app.config import settings  # noqa: E402
from app.database import engine  # noqa: E402
from app.deps import get_current_admin, get_current_user  # noqa: E402
from app.main import app  # noqa: E402
from app.models import (  # noqa: E402
    AgentReviewStatus,
    Notification,
    PartnerApplication,
    PartnerStatus,
    User,
    UserRole,
)
from app.security import hash_password  # noqa: E402

PW = "motdepasse1"
HDR = "X-Admin-Confirm"


@pytest.fixture(scope="module")
def c():
    SQLModel.metadata.create_all(engine)
    ids = {}
    with Session(engine) as s:
        for key, role in (
            ("boss", UserRole.admin),
            ("other", UserRole.admin),
            ("ann", UserRole.client),
            ("cand", UserRole.client),
            ("cand2", UserRole.client),
        ):
            u = User(
                email=f"{key}@example.com",
                full_name=key.title(),
                role=role,
                is_verified=True,
                hashed_password=hash_password(PW),
            )
            s.add(u)
            s.commit()
            s.refresh(u)
            ids[key] = u.id
        # Compte d'authentification central de l'admin (mot de passe + OTP).
        central_auth.register(s, "boss@example.com", PW, "Boss")
        for key, review in (("fwd", AgentReviewStatus.forwarded), ("raw", AgentReviewStatus.pending)):
            owner = "cand" if key == "fwd" else "cand2"
            a = PartnerApplication(
                company=f"Société {key}",
                contact_name="Chanda",
                email=f"{owner}@example.com",
                category="shopping",
                user_id=ids[owner],
                agent_review_status=review,
            )
            s.add(a)
            s.commit()
            s.refresh(a)
            ids[key] = a.id
    state = {"as": "boss"}

    def _u():
        with Session(engine) as s:
            return s.get(User, ids[state["as"]])

    def _admin():
        u = _u()
        if u.role != UserRole.admin:
            raise HTTPException(403)
        return u

    app.dependency_overrides[get_current_user] = _u
    app.dependency_overrides[get_current_admin] = _admin
    with TestClient(app) as client:
        client.state, client.ids = state, ids
        yield client
    app.dependency_overrides.clear()


def as_(c, who):
    c.state["as"] = who


def token_for(c, who):
    with Session(engine) as s:
        return _issue(s.get(User, c.ids[who]))["confirm_token"]


def bad_tokens(c):
    expired = jwt.encode(
        {"type": "admin_confirm", "uid": c.ids["boss"], "exp": datetime.utcnow() - timedelta(minutes=1)},
        settings.secret_key,
        algorithm=settings.algorithm,
    )
    wrong_type = jwt.encode(
        {"type": "access", "uid": c.ids["boss"], "exp": datetime.utcnow() + timedelta(minutes=5)},
        settings.secret_key,
        algorithm=settings.algorithm,
    )
    return {
        "absent": None,
        "vide": "",
        "illisible": "pas-un-jeton",
        "expiré": expired,
        "autre type": wrong_type,
        "autre admin": token_for(c, "other"),
    }


def send(c, method, url, token=None, **kw):
    headers = {HDR: token} if token is not None else {}
    return c.request(method, url, headers=headers, **kw)


ROUTES = [
    ("PATCH", "/api/v1/partners/admin/{fwd}/status", {"status": "approved"}),
    ("PATCH", "/api/v1/partners/admin/users/{ann}/role", {"role": "agent"}),
    ("POST", "/api/v1/notifications/admin/send", {"user_id": "{ann}", "title": "Bonjour", "body": "Test"}),
]


def _fill(c, url, body):
    url = url.format(**c.ids)
    body = {k: (c.ids[v[1:-1]] if isinstance(v, str) and v.startswith("{") else v) for k, v in body.items()}
    return url, body


def test_sans_confirmation_les_trois_routes_sont_refusees_sans_effet(c):
    as_(c, "boss")
    for method, url, body in ROUTES:
        u, b = _fill(c, url, body)
        for label, tok in bad_tokens(c).items():
            r = send(c, method, u, tok, json=b)
            assert r.status_code == 428, (method, u, label, r.status_code, r.text)
    with Session(engine) as s:
        assert s.get(PartnerApplication, c.ids["fwd"]).status == PartnerStatus.pending
        assert s.get(User, c.ids["cand"]).role == UserRole.client
        assert s.get(User, c.ids["ann"]).role == UserRole.client
        assert s.exec(select(Notification).where(Notification.user_id == c.ids["ann"])).first() is None


def test_un_non_admin_reste_refuse_meme_avec_un_jeton(c):
    tok = token_for(c, "boss")
    as_(c, "ann")
    for method, url, body in ROUTES:
        u, b = _fill(c, url, body)
        assert send(c, method, u, tok, json=b).status_code == 403
    as_(c, "boss")


def test_jeton_obtenu_par_le_vrai_parcours_mot_de_passe(c):
    """Parcours légitime complet : admin-security/confirm délivre le jeton,
    qui ouvre ensuite les trois routes."""
    as_(c, "boss")
    r = c.post("/api/v1/admin-security/confirm", json={"password": PW})
    assert r.status_code == 200, r.text
    tok = r.json()["confirm_token"]
    assert r.json()["expires_in"] == 600

    r = send(c, "PATCH", f"/api/v1/partners/admin/{c.ids['fwd']}/status", tok, json={"status": "approved"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "approved"

    r = send(c, "PATCH", f"/api/v1/partners/admin/users/{c.ids['ann']}/role", tok, json={"role": "agent"})
    assert r.status_code == 200, r.text
    assert r.json()["role"] == "agent"

    r = send(
        c,
        "POST",
        "/api/v1/notifications/admin/send",
        tok,
        json={"user_id": c.ids["ann"], "title": "Bonjour", "body": "Bienvenue dans l'équipe"},
    )
    assert r.status_code == 200, r.text
    with Session(engine) as s:
        assert s.get(User, c.ids["cand"]).role == UserRole.partner
        assert s.get(User, c.ids["ann"]).role == UserRole.agent


def test_jeton_obtenu_par_le_parcours_code_email(c, monkeypatch):
    """Parcours utilisé par l'app Rafiki : code envoyé par e-mail, puis
    confirm-otp délivre le jeton."""
    import re

    sent = []
    monkeypatch.setattr(admin_security, "send_email", lambda to, subject, body: sent.append((to, body)))
    as_(c, "boss")
    assert c.post("/api/v1/admin-security/otp").status_code == 202
    assert sent and sent[0][0] == "boss@example.com"
    code = re.search(r"\b(\d{6})\b", str(sent[0][1])).group(1)
    r = c.post("/api/v1/admin-security/confirm-otp", json={"code": code})
    assert r.status_code == 200, r.text
    tok = r.json()["confirm_token"]
    r = send(
        c,
        "POST",
        "/api/v1/notifications/admin/send",
        tok,
        json={"user_id": c.ids["ann"], "title": "Code", "body": "Parcours OTP"},
    )
    assert r.status_code == 200, r.text


def test_regles_metier_inchangees_avec_confirmation(c):
    """Le jeton ne contourne aucune règle : dossier non transmis, rôle hors
    agent/client, son propre rôle, rôle d'un admin, destinataire inconnu."""
    as_(c, "boss")
    tok = token_for(c, "boss")
    r = send(c, "PATCH", f"/api/v1/partners/admin/{c.ids['raw']}/status", tok, json={"status": "approved"})
    assert r.status_code == 400
    assert send(c, "PATCH", f"/api/v1/partners/admin/users/{c.ids['cand2']}/role", tok, json={"role": "admin"}).status_code == 422
    assert send(c, "PATCH", f"/api/v1/partners/admin/users/{c.ids['boss']}/role", tok, json={"role": "client"}).status_code == 400
    assert send(c, "PATCH", f"/api/v1/partners/admin/users/{c.ids['other']}/role", tok, json={"role": "client"}).status_code == 400
    assert send(c, "PATCH", f"/api/v1/partners/admin/users/{c.ids['cand']}/role", tok, json={"role": "agent"}).status_code == 400
    r = send(c, "POST", "/api/v1/notifications/admin/send", tok, json={"user_id": 999999, "title": "x", "body": "y"})
    assert r.status_code == 404
    # Refuser un dossier reste possible (avec confirmation).
    r = send(c, "PATCH", f"/api/v1/partners/admin/{c.ids['raw']}/status", tok, json={"status": "rejected"})
    assert r.status_code == 200 and r.json()["status"] == "rejected"


def test_routes_de_lecture_admin_inchangees(c):
    """Pas de confirmation ajoutée ailleurs : lectures admin et recherche."""
    as_(c, "boss")
    assert c.get("/api/v1/partners/admin").status_code == 200
    assert c.get("/api/v1/partners/admin/agents").status_code == 200
    assert c.get(f"/api/v1/partners/admin/{c.ids['fwd']}").status_code == 200
    assert c.get("/api/v1/notifications/admin/users/search", params={"q": "ann"}).status_code == 200
