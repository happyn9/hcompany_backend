"""Centralisation du partenariat : un seul dossier partenaire, puis le partenaire
débloque lui-même ses modules (H-Logement, H-Transport, H-Shopping, H-Learning)
depuis son dashboard — plus d'inscription séparée."""
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.config import settings
from app.database import get_session
from app.deps import get_current_user
from app.lodging.models import LodgeHost
from app.models import PartnerApplication, PartnerModule, PartnerStatus, User
from app.restaurant.models import Restaurant
from app.tourism.models import Tour
from app.shopping.models import Shop
from app.transport.models import TransportOperator

router = APIRouter(prefix="/api/v1/partner/modules", tags=["partner-modules"])

MODULES = ("lodging", "transport", "shopping", "learning", "restaurant", "tourism")


def _application(session: Session, user: User) -> Optional[PartnerApplication]:
    return session.exec(select(PartnerApplication).where(PartnerApplication.user_id == user.id)).first()


def _row(session: Session, user: User, module: str) -> Optional[PartnerModule]:
    return session.exec(select(PartnerModule).where(PartnerModule.user_id == user.id, PartnerModule.module == module)).first()


def module_active(session: Session, user: User, module: str) -> bool:
    """Module ouvert : gratuit, payé, inclus dans Pro, ancien régime, ou en « paiement dû »
    (l'admin décide de la suite). Fermé s'il est désactivé, demandé, refusé ou suspendu."""
    from app.partnerhub.services import get_plan, is_pro, module_usable
    row = _row(session, user, module)
    return bool(row) and module_usable(row, is_pro(get_plan(session, user.id)))


def require_module(session: Session, user: User, module: str) -> None:
    """Création d'un profil (hôte, agence, boutique) : réservée aux partenaires
    qui ont débloqué le module depuis leur dashboard."""
    if not module_active(session, user, module):
        raise HTTPException(status_code=403, detail="Activez d'abord ce module depuis votre tableau de bord partenaire.")


def _profile_exists(session: Session, user: User, module: str) -> bool:
    if module == "lodging":
        return session.exec(select(LodgeHost).where(LodgeHost.user_id == user.id)).first() is not None
    if module == "transport":
        return session.exec(select(TransportOperator).where(TransportOperator.user_id == user.id)).first() is not None
    if module == "shopping":
        return session.exec(select(Shop).where(Shop.owner_id == user.id)).first() is not None
    if module == "restaurant":
        return session.exec(select(Restaurant).where(Restaurant.owner_id == user.id)).first() is not None
    if module == "tourism":
        return session.exec(select(Tour).where(Tour.owner_id == user.id)).first() is not None
    return False


def _state(session: Session, user: User) -> dict:
    from app.partnerhub import services as svc
    app = _application(session, user)
    pro = svc.is_pro(svc.get_plan(session, user.id))
    rows = {r.module: r for r in session.exec(select(PartnerModule).where(PartnerModule.user_id == user.id)).all()}
    now = datetime.utcnow()
    used = svc.free_used(session, user.id)
    modules = []
    for m in MODULES:
        row = rows.get(m)
        state = svc.module_state(row, pro, now)
        until = row.paid_until if row and state in ("trial", "paid", "payment_due") else None
        modules.append({
            "key": m,
            "active": state in svc.USABLE_STATES,
            "state": state,
            "activated_at": row.activated_at.isoformat() if row and state in svc.USABLE_STATES else None,
            "paid_until": until.isoformat() if until else None,
            "days_left": svc.days_left(until, now),
            "requested_at": row.requested_at.isoformat() if row and row.requested_at and state == "requested" else None,
            # le partenaire peut l'ouvrir lui-même (gratuit, déjà payé, Pro) ; sinon : demande payante
            "can_activate": state in svc.USABLE_STATES or svc.can_self_activate(session, user, row),
            "has_profile": _profile_exists(session, user, m),
        })
    return {
        "partner_status": app.status.value if app else "none",
        "plan": "pro" if pro else "standard",
        "offer": {**svc.offer(), "free_used": min(used, svc.free_slots()), "free_available": (not pro) and used < svc.free_slots()},
        "modules": modules,
    }


def _bootstrap(session: Session, user: User, app: PartnerApplication, module: str) -> None:
    """Crée d'office le profil à partir du dossier partenaire (déjà vérifié) :
    pas de second formulaire pour le logement et le transport."""
    if module == "lodging" and not _profile_exists(session, user, module):
        session.add(LodgeHost(user_id=user.id, display_name=app.company[:120], phone=app.phone or "", whatsapp=app.phone or "", partner_application_id=app.id))
    elif module == "transport" and not _profile_exists(session, user, module):
        session.add(TransportOperator(
            user_id=user.id, name=app.company[:120], phone=app.phone or "", whatsapp=app.phone or "", city="",
            partner_application_id=app.id, status="approved", is_verified=True, approved_at=datetime.utcnow(),
        ))
    elif module == "shopping" and not _profile_exists(session, user, module):
        from app.shopping.services import unique_slug as shop_slug
        session.add(Shop(slug=shop_slug(session, Shop, app.company), owner_id=user.id, name=app.company[:120], phone=app.phone or "", whatsapp=app.phone or "",
                         email=app.email, address=app.address or "", partner_application_id=app.id, status="approved", approved_at=datetime.utcnow()))
    elif module == "restaurant" and not _profile_exists(session, user, module):
        from app.shopping.services import unique_slug as rest_slug
        session.add(Restaurant(slug=rest_slug(session, Restaurant, app.company), owner_id=user.id, partner_application_id=app.id, name=app.company[:120],
                               phone=app.phone or "", whatsapp=app.phone or "", address=app.address or ""))


@router.get("")
def list_modules(session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    return _state(session, user)


def _approved(session: Session, user: User, module: str) -> PartnerApplication:
    if module not in MODULES:
        raise HTTPException(status_code=404, detail="Module inconnu.")
    app = _application(session, user)
    if not app or app.status != PartnerStatus.approved:
        raise HTTPException(status_code=403, detail="Votre partenariat doit d'abord être accepté par H-Company.")
    return app


@router.post("/{module}/activate")
def activate(module: str, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    """Le partenaire active lui-même son module gratuit (ou un module déjà payé / inclus dans Pro).
    Au-delà : 402, il faut passer par une demande que l'admin valide après paiement."""
    from app.partnerhub.services import activation_billing
    app = _approved(session, user, module)
    row = _row(session, user, module)
    billing = activation_billing(session, user, row)
    now = datetime.utcnow()
    is_new = row is None
    if row is None:
        row = PartnerModule(user_id=user.id, module=module)
    elif not row.activated_at:
        row.activated_at = now
    if billing == "trial" and (is_new or row.billing != "trial"):
        row.paid_until = now + timedelta(days=settings.partner_free_trial_days)
    row.active, row.deactivated_at, row.billing, row.requested_at = True, None, billing, None
    session.add(row)
    _bootstrap(session, user, app, module)
    session.commit()
    return _state(session, user)


@router.post("/{module}/request", status_code=202)
def request_module(module: str, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    """Demande d'un module payant : en attente jusqu'à ce que l'admin enregistre le paiement."""
    from app.partnerhub import services as svc
    _approved(session, user, module)
    row = _row(session, user, module)
    pro = svc.is_pro(svc.get_plan(session, user.id))
    if row is not None and row.billing == "suspended":
        raise HTTPException(status_code=403, detail="Ce module a été suspendu par H-Company. Contactez l'équipe pour le réactiver.")
    if row is not None and svc.module_usable(row, pro):
        raise HTTPException(status_code=409, detail="Ce module est déjà ouvert.")
    if (row is not None and row.billing in ("trial", "paid", "legacy")) or pro or svc.free_used(session, user.id) < svc.free_slots():
        raise HTTPException(status_code=409, detail="Ce module peut être activé directement, sans demande.")
    if row is None:
        row = PartnerModule(user_id=user.id, module=module)
    row.active, row.billing, row.requested_at = False, "requested", datetime.utcnow()
    session.add(row)
    session.commit()
    return _state(session, user)


@router.post("/{module}/deactivate")
def deactivate(module: str, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    row = _row(session, user, module)
    if not row or not row.active:
        raise HTTPException(status_code=404, detail="Module non activé.")
    row.active, row.deactivated_at = False, datetime.utcnow()
    session.add(row)
    session.commit()
    return _state(session, user)
