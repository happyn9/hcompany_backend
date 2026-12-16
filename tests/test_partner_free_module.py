"""Offre partenaire : un seul module gratuit pendant un délai, les autres payants ; l'admin contrôle tout."""
import os
import tempfile

_db = os.path.join(tempfile.mkdtemp(), "free_module.db")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_db}")
os.environ.setdefault("ENVIRONMENT", "development")

from datetime import datetime, timedelta  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import SQLModel, Session, select  # noqa: E402

from app.admin_security import require_admin_confirmed  # noqa: E402
from app.database import engine  # noqa: E402
from app.deps import get_current_user  # noqa: E402
from app.main import app  # noqa: E402
from app.models import PartnerApplication, PartnerModule, PartnerStatus, User, UserRole  # noqa: E402
from app.services.rate_limit import limiter  # noqa: E402

limiter.enabled = False
M = "/api/v1/partner/modules"
A = "/api/v1/partner/hub/admin"


@pytest.fixture(scope="module")
def c():
    SQLModel.metadata.create_all(engine)
    ids = {}
    with Session(engine) as s:
        for key, role in (("admin", UserRole.admin), ("p1", UserRole.client), ("old", UserRole.client)):
            u = User(email=f"{key}@free.test", full_name=key.title(), role=role, is_verified=True)
            s.add(u); s.commit(); s.refresh(u); ids[key] = u.id
        for key in ("p1", "old"):
            s.add(PartnerApplication(company=f"Maison {key}", contact_name=key, email=f"{key}@free.test", category="Commerce",
                                     phone="0970000000", status=PartnerStatus.approved, user_id=ids[key]))
        # partenaire d'avant l'offre : un module « legacy » (migration), sans échéance
        s.add(PartnerModule(user_id=ids["old"], module="lodging", billing="legacy"))
        s.commit()
    st = {"as": "p1"}

    def _u():
        with Session(engine) as s:
            return s.get(User, ids[st["as"]])

    app.dependency_overrides[get_current_user] = _u
    app.dependency_overrides[require_admin_confirmed] = lambda: Session(engine).get(User, ids["admin"])
    with TestClient(app) as client:
        client.st, client.ids = st, ids
        yield client
    app.dependency_overrides.clear()


def mod(state, key):
    return next(m for m in state["modules"] if m["key"] == key)


def row_id(uid, module):
    with Session(engine) as s:
        return s.exec(select(PartnerModule).where(PartnerModule.user_id == uid, PartnerModule.module == module)).one().id


def test_one_free_module_then_paid(c):
    c.st["as"] = "p1"
    st = c.get(M).json()
    assert st["offer"] == {"free_modules": 1, "trial_days": 30, "module_price_usd": 10, "per": "mois", "free_used": 0, "free_available": True}
    st = c.post(f"{M}/restaurant/activate").json()
    r = mod(st, "restaurant")
    assert r["state"] == "trial" and r["active"] and r["days_left"] == 30 and r["paid_until"]
    assert st["offer"]["free_available"] is False and st["offer"]["free_used"] == 1
    # 2e module : refusé, il faut une demande
    assert c.post(f"{M}/shopping/activate").status_code == 402
    st = c.get(M).json()
    assert mod(st, "restaurant")["can_activate"] and not mod(st, "shopping")["can_activate"]
    # le module gratuit ne se « déplace » pas : désactiver puis activer un autre reste payant
    c.post(f"{M}/restaurant/deactivate")
    assert c.post(f"{M}/shopping/activate").status_code == 402
    # réactiver le module gratuit garde la même échéance
    r2 = mod(c.post(f"{M}/restaurant/activate").json(), "restaurant")
    assert r2["state"] == "trial" and r2["paid_until"] == r["paid_until"]
    c.post(f"{M}/restaurant/deactivate")
    off = mod(c.get(M).json(), "restaurant")
    assert off["state"] == "off" and off["can_activate"]  # le module gratuit désactivé se rouvre sans demande
    c.post(f"{M}/restaurant/activate")


def test_request_extra_module(c):
    c.st["as"] = "p1"
    assert c.post(f"{M}/unknown/request").status_code == 404
    assert c.post(f"{M}/restaurant/request").status_code == 409  # déjà ouvert
    st = c.post(f"{M}/shopping/request")
    assert st.status_code == 202
    s = mod(st.json(), "shopping")
    assert s["state"] == "requested" and not s["active"] and s["requested_at"]
    # tant que l'admin n'a pas validé, la boutique ne peut pas être créée
    assert c.post("/api/v1/shopping/seller/shops", json={"name": "Boutique P1"}).status_code == 403
    req = c.get(f"{A}/requests").json()
    assert [(m["email"], m["module"]) for m in req["modules"]] == [("p1@free.test", "shopping")]
    assert [m["module"] for m in c.get(f"{A}/modules", params={"status": "requested"}).json()] == ["shopping"]


def test_admin_grant_extend_reject(c):
    uid = c.ids["p1"]
    sid = row_id(uid, "shopping")
    assert c.put(f"{A}/modules/{sid}", json={"action": "grant"}).status_code == 422  # durée obligatoire
    r = c.put(f"{A}/modules/{sid}", json={"action": "grant", "months": 2, "reference": "MPESA-123"}).json()
    assert r["state"] == "paid" and r["days_left"] == 60 and r["reference"] == "MPESA-123"
    c.st["as"] = "p1"
    s = mod(c.get(M).json(), "shopping")
    assert s["active"] and s["state"] == "paid" and s["has_profile"]  # boutique créée d'office
    # prolonger la période gratuite du restaurant de 15 jours
    rid = row_id(uid, "restaurant")
    assert c.put(f"{A}/modules/{rid}", json={"action": "extend", "days": 15}).json()["days_left"] == 45
    # refuser une demande
    c.post(f"{M}/transport/request")
    tid = row_id(uid, "transport")
    assert c.put(f"{A}/modules/{tid}", json={"action": "reject"}).json()["state"] == "rejected"
    assert c.put(f"{A}/modules/{tid}", json={"action": "reject"}).status_code == 409
    assert mod(c.get(M).json(), "transport")["state"] == "rejected"
    # une nouvelle demande reste possible
    assert c.post(f"{M}/transport/request").status_code == 202


def test_end_of_free_period_payment_due_not_cut(c):
    uid = c.ids["p1"]
    with Session(engine) as s:
        row = s.get(PartnerModule, row_id(uid, "restaurant"))
        row.paid_until = datetime.utcnow() - timedelta(days=3)
        s.add(row); s.commit()
    c.st["as"] = "p1"
    r = mod(c.get(M).json(), "restaurant")
    assert r["state"] == "payment_due" and r["active"] and r["days_left"] == 0
    # rien n'est coupé : les routes du module restent ouvertes
    assert c.get("/api/v1/restaurant/owner/restaurants").status_code == 200
    assert [m["module"] for m in c.get(f"{A}/modules", params={"status": "due"}).json()] == ["restaurant"]
    # l'admin encaisse : la nouvelle période part d'aujourd'hui
    rid = row_id(uid, "restaurant")
    assert c.put(f"{A}/modules/{rid}", json={"action": "grant", "months": 1}).json()["days_left"] == 30


def test_admin_suspend(c):
    uid = c.ids["p1"]
    rid = row_id(uid, "restaurant")
    assert c.put(f"{A}/modules/{rid}", json={"action": "suspend"}).json()["state"] == "suspended"
    c.st["as"] = "p1"
    r = mod(c.get(M).json(), "restaurant")
    assert r["state"] == "suspended" and not r["active"]
    # module fermé : plus d'envoi de photos ni de nouvelle fiche (la vérification du module passe avant le reste)
    up = lambda: c.post("/api/v1/restaurant/owner/uploads", files={"file": ("x.txt", b"x", "text/plain")}).status_code  # noqa: E731
    assert up() == 403
    assert c.post("/api/v1/restaurant/owner/restaurants", json={"name": "Autre"}).status_code == 403
    assert c.post(f"{M}/restaurant/activate").status_code == 403
    assert c.post(f"{M}/restaurant/request").status_code == 403
    assert [m["module"] for m in c.get(f"{A}/modules", params={"status": "suspended"}).json()] == ["restaurant"]
    # l'admin rouvre en enregistrant un paiement
    assert c.put(f"{A}/modules/{rid}", json={"action": "grant", "months": 1}).json()["state"] == "paid"
    assert up() == 400  # module rouvert : on arrive à la vérification du format


def test_legacy_partner_keeps_module_but_no_extra_free(c):
    c.st["as"] = "old"
    st = c.get(M).json()
    assert mod(st, "lodging")["state"] == "legacy" and mod(st, "lodging")["active"]
    assert st["offer"]["free_available"] is False
    assert c.post(f"{M}/transport/activate").status_code == 402
    all_rows = c.get(f"{A}/modules").json()
    assert {(r["email"], r["module"], r["state"]) for r in all_rows} >= {("old@free.test", "lodging", "legacy")}
    assert c.get(f"{A}/modules", params={"status": "nope"}).status_code == 422


def test_admin_routes_require_confirmation():
    """Sans surcharge : les routes admin des modules exigent la confirmation (X-Admin-Confirm)."""
    from app.partnerhub.routers import admin_modules, decide_module
    import inspect
    for fn in (admin_modules, decide_module):
        assert inspect.signature(fn).parameters["admin"].default.dependency is require_admin_confirmed
