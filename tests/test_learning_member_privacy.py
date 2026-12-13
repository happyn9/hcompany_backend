"""H-Learning — confidentialité d'un bouquet équipe (revue Rafiki 13/12/2026).

Un simple membre voit son accès (bouquet, dates, places occupées) mais ne
reçoit ni la liste des autres membres, ni la référence, le montant, le moyen
de paiement, la date de paiement ou le motif d'échec. Le titulaire et
l'administration gardent la vue complète. Base SQLite jetable."""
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
from app.deps import get_current_admin, get_current_user  # noqa: E402
from app.main import app  # noqa: E402
from app.models import (  # noqa: E402
    LearningPlan, LearningSubscription, LearningSubscriptionMember, User, UserRole,
)

BASE = "/api/v1/learning"
PRIVATE = ("reference", "amount_pivot", "method", "paid_at", "failure_reason")


@pytest.fixture(scope="module")
def ctx():
    SQLModel.metadata.create_all(engine)
    ids = {}
    with Session(engine) as s:
        for key in ("owner", "member", "colleague", "admin"):
            u = User(
                email=f"{key}@priv.io", full_name=key, is_verified=True,
                role=UserRole.admin if key == "admin" else UserRole.client,
            )
            s.add(u)
            s.commit()
            s.refresh(u)
            ids[key] = u.id
    state = {"as": "owner"}

    def _u():
        with Session(engine) as s:
            return s.get(User, ids[state["as"]])

    app.dependency_overrides[get_current_user] = _u
    app.dependency_overrides[get_current_admin] = _u
    with TestClient(app) as c:  # le démarrage crée les bouquets par défaut
        with Session(engine) as s:
            plan = s.exec(select(LearningPlan).where(LearningPlan.code == "equipe")).one()
            now = datetime.utcnow()
            sub = LearningSubscription(
                reference="HL-PRIV0001", user_id=ids["owner"], plan_id=plan.id, plan_code=plan.code,
                plan_name=plan.name, period="month", seats=5, org_name="ACME", amount_pivot=600.0,
                pivot_currency="ZMW", method="mobile_money", status="active", simulated=False,
                paid_at=now - timedelta(days=1), starts_at=now - timedelta(days=1),
                ends_at=now + timedelta(days=29),
            )
            s.add(sub)
            s.commit()
            s.refresh(sub)
            for email in ("member@priv.io", "colleague@priv.io"):
                s.add(LearningSubscriptionMember(subscription_id=sub.id, email=email))
            s.commit()
            ids["sub"] = sub.id
        yield c, state, ids
    app.dependency_overrides.clear()


def _me(c, state, who):
    state["as"] = who
    r = c.get(f"{BASE}/me/subscription")
    assert r.status_code == 200, r.text
    return r.json()


def test_owner_keeps_full_view(ctx):
    c, state, ids = ctx
    body = _me(c, state, "owner")
    active = body["active"]
    assert active["id"] == ids["sub"] and active["is_owner"] is True
    assert sorted(m["email"] for m in active["members"]) == ["colleague@priv.io", "member@priv.io"]
    assert active["members_count"] == 2
    assert active["reference"] == "HL-PRIV0001"
    assert active["amount_pivot"] == 600.0 and active["method"] == "mobile_money"
    assert active["paid_at"] is not None
    assert [h["reference"] for h in body["history"]] == ["HL-PRIV0001"]


def test_member_sees_access_but_no_other_members_nor_purchase(ctx):
    c, state, ids = ctx
    body = _me(c, state, "member")
    active = body["active"]
    assert active["id"] == ids["sub"] and active["is_owner"] is False
    # Accès : toujours visible.
    assert active["plan_code"] == "equipe" and active["status"] == "active"
    assert active["seats"] == 5 and active["org_name"] == "ACME"
    assert active["days_left"] is not None and active["ends_at"] is not None
    assert active["members_count"] == 2  # places occupées, sans les e-mails
    # Confidentiel : rien sur les autres membres ni sur l'achat du titulaire.
    assert active["members"] == []
    for field in PRIVATE:
        assert active[field] is None, field
    raw = c.get(f"{BASE}/me/subscription").text
    assert "colleague@priv.io" not in raw and "HL-PRIV0001" not in raw
    # Un membre n'a pas d'historique d'achat (bouquets achetés par lui seulement).
    assert body["history"] == []


def test_member_still_cannot_manage_members(ctx):
    c, state, ids = ctx
    state["as"] = "member"
    assert c.post(f"{BASE}/me/subscription/{ids['sub']}/members", json={"email": "x@priv.io"}).status_code == 404
    with Session(engine) as s:
        m = s.exec(select(LearningSubscriptionMember).where(
            LearningSubscriptionMember.email == "colleague@priv.io")).one()
    assert c.delete(f"{BASE}/me/subscription/{ids['sub']}/members/{m.id}").status_code == 404
    state["as"] = "owner"


def test_owner_member_routes_still_return_full_view(ctx):
    c, state, ids = ctx
    state["as"] = "owner"
    r = c.post(f"{BASE}/me/subscription/{ids['sub']}/members", json={"email": "Third@Priv.io"})
    assert r.status_code == 201, r.text
    assert r.json()["members_count"] == 3 and r.json()["reference"] == "HL-PRIV0001"
    third = next(m for m in r.json()["members"] if m["email"] == "third@priv.io")
    r = c.delete(f"{BASE}/me/subscription/{ids['sub']}/members/{third['id']}")
    assert r.status_code == 200 and r.json()["members_count"] == 2


def test_admin_list_keeps_full_view(ctx):
    c, state, ids = ctx
    state["as"] = "admin"
    r = c.get(f"{BASE}/admin/subscriptions")
    assert r.status_code == 200, r.text
    row = next(x for x in r.json() if x["id"] == ids["sub"])
    assert row["reference"] == "HL-PRIV0001" and row["amount_pivot"] == 600.0
    assert len(row["members"]) == 2 and row["members_count"] == 2
    state["as"] = "owner"
