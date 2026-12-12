"""H-Learning — correctifs de sécurité de l'audit (12/12/2026) :
A. `POST /company-enrollment` limité par IP (comme `POST /registrations`) ;
B. pas d'ajout de membre sur un bouquet expiré, même encore marqué « active ».
Base SQLite jetable, limiteur en mémoire."""
import os
import tempfile
from datetime import datetime, timedelta

_db = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_db}"
os.environ.setdefault("ENVIRONMENT", "development")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import SQLModel, Session, select  # noqa: E402

from app.database import engine  # noqa: E402
from app.deps import get_current_user  # noqa: E402
from app.main import app  # noqa: E402
from app.models import (  # noqa: E402
    CompanyTrainingRequest, LearningPlan, LearningSubscription, LearningSubscriptionMember, User, UserRole,
)
from app.routers import learning as learning_router  # noqa: E402
from app.services.rate_limit import limiter  # noqa: E402

BASE = "/api/v1/learning"
ENROLL = {
    "company": "ACME SARL", "contact_name": "Mwila", "contact_email": "rh@acme-sarl.com",
    "employee_count": 4, "domains": ["Excel", "Gestion"], "plan": "6",
}


@pytest.fixture(scope="module")
def ctx():
    SQLModel.metadata.create_all(engine)
    ids = {}
    with Session(engine) as s:
        for key in ("owner", "other"):
            u = User(email=f"{key}@sec.io", full_name=key, role=UserRole.client, is_verified=True)
            s.add(u)
            s.commit()
            s.refresh(u)
            ids[key] = u.id
    state = {"as": "owner"}

    def _u():
        with Session(engine) as s:
            return s.get(User, ids[state["as"]])

    app.dependency_overrides[get_current_user] = _u
    with TestClient(app) as c:  # le démarrage crée les bouquets par défaut
        yield c, state, ids
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def _fresh_limiter(monkeypatch):
    limiter.reset()
    monkeypatch.setattr(learning_router, "send_email", lambda *a, **k: None)
    yield
    limiter.reset()


def _enroll(c, ip, **over):
    return c.post(f"{BASE}/company-enrollment", json={**ENROLL, **over}, headers={"X-Forwarded-For": ip})


# --------------------------------------------------------------------------
# A. Limitation de POST /company-enrollment
# --------------------------------------------------------------------------

def test_company_enrollment_form_still_works(ctx):
    c, _, _ = ctx
    r = _enroll(c, "198.51.100.1")
    assert r.status_code == 201, r.text
    body = r.json()
    # Prix toujours recalculé côté serveur (grille inchangée : formule 6 mois = 250 $).
    assert body["monthly_price_per_employee"] == 250.0 and body["estimated_total"] == 1000.0
    assert body["status"] == "new"
    assert _enroll(c, "198.51.100.1", plan="99").status_code == 422


def test_company_enrollment_is_rate_limited_per_ip(ctx):
    c, _, _ = ctx
    with Session(engine) as s:
        before = len(s.exec(select(CompanyTrainingRequest)).all())
    for i in range(10):
        assert _enroll(c, "203.0.113.7", company=f"Spam {i}").status_code == 201
    blocked = _enroll(c, "203.0.113.7", company="Spam 11")
    assert blocked.status_code == 429
    with Session(engine) as s:  # la requête refusée n'a rien écrit
        assert len(s.exec(select(CompanyTrainingRequest)).all()) == before + 10
    # Un autre visiteur (autre IP réelle derrière le proxy) n'est pas bloqué.
    assert _enroll(c, "203.0.113.8").status_code == 201


def test_rejected_payloads_count_towards_the_limit(ctx):
    """Le limiteur passe avant le traitement : des requêtes invalides en rafale sont aussi freinées."""
    c, _, _ = ctx
    for _ in range(10):
        assert _enroll(c, "192.0.2.50", plan="nope").status_code == 422
    assert _enroll(c, "192.0.2.50").status_code == 429


# --------------------------------------------------------------------------
# B. Ajout de membres : bouquet actif ET non échu
# --------------------------------------------------------------------------

def _sub(owner_id, *, status="active", ends_in=timedelta(days=30), no_end=False, seats=6):
    with Session(engine) as s:
        plan = s.exec(select(LearningPlan).where(LearningPlan.code == "equipe")).one()
        now = datetime.utcnow()
        sub = LearningSubscription(
            reference=f"SEC-{now.timestamp()}-{status}-{ends_in}-{no_end}",
            user_id=owner_id, plan_id=plan.id, plan_code=plan.code, plan_name=plan.name,
            seats=seats, org_name="ACME", status=status,
            starts_at=now - timedelta(days=1), ends_at=None if no_end else now + ends_in,
        )
        s.add(sub)
        s.commit()
        s.refresh(sub)
        return sub.id


def _members(sid):
    with Session(engine) as s:
        return [m.email for m in s.exec(
            select(LearningSubscriptionMember).where(LearningSubscriptionMember.subscription_id == sid))]


def _add(c, sid, email):
    return c.post(f"{BASE}/me/subscription/{sid}/members", json={"email": email})


def test_add_member_on_active_unexpired_subscription(ctx):
    c, state, ids = ctx
    state["as"] = "owner"
    sid = _sub(ids["owner"])
    r = _add(c, sid, "Collegue@Sec.io")
    assert r.status_code == 201, r.text
    assert r.json()["members"][0]["email"] == "collegue@sec.io"
    assert _members(sid) == ["collegue@sec.io"]


def test_add_member_refused_on_expired_subscription_still_marked_active(ctx):
    c, state, ids = ctx
    state["as"] = "owner"
    sid = _sub(ids["owner"], ends_in=timedelta(minutes=-5))
    r = _add(c, sid, "tard@sec.io")
    assert r.status_code == 409 and r.json()["detail"] == "Ce bouquet n'est pas actif."
    assert _members(sid) == []
    with Session(engine) as s:  # le refus ne modifie pas le bouquet
        assert s.get(LearningSubscription, sid).status == "active"


@pytest.mark.parametrize("status", ["expired", "pending", "cancelled", "failed"])
def test_add_member_refused_on_inactive_subscription(ctx, status):
    c, state, ids = ctx
    state["as"] = "owner"
    sid = _sub(ids["owner"], status=status)  # date de fin pourtant dans le futur
    r = _add(c, sid, f"x-{status}@sec.io")
    assert r.status_code == 409
    assert _members(sid) == []


def test_add_member_without_end_date_follows_status(ctx):
    """`ends_at` absent : seul le statut compte (consigne : « absent ou strictement postérieur »)."""
    c, state, ids = ctx
    state["as"] = "owner"
    assert _add(c, _sub(ids["owner"], no_end=True), "sansfin@sec.io").status_code == 201
    assert _add(c, _sub(ids["owner"], no_end=True, status="cancelled"), "sansfin2@sec.io").status_code == 409


def test_owner_check_still_applies(ctx):
    c, state, ids = ctx
    sid = _sub(ids["owner"])
    state["as"] = "other"
    assert _add(c, sid, "intrus@sec.io").status_code == 404
    assert c.delete(f"{BASE}/me/subscription/{sid}/members/1").status_code == 404
    expired = _sub(ids["owner"], ends_in=timedelta(days=-1))
    assert _add(c, expired, "intrus@sec.io").status_code == 404  # 404 avant tout test d'expiration
    assert _members(sid) == [] and _members(expired) == []
    state["as"] = "owner"


def test_seat_and_self_rules_unchanged(ctx):
    c, state, ids = ctx
    state["as"] = "owner"
    sid = _sub(ids["owner"], seats=2)
    assert _add(c, sid, "owner@sec.io").status_code == 422  # le titulaire a déjà accès
    assert _add(c, sid, "un@sec.io").status_code == 201
    assert _add(c, sid, "deux@sec.io").status_code == 409  # places - 1 atteintes
