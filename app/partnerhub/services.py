import hashlib
import re
from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from sqlmodel import Session, func, select

from app.config import settings
from app.models import PartnerModule, User
from app.partnerhub.models import PartnerBranding, PartnerFeature, PartnerPlan


# Fonctions gratuites : toujours disponibles (publier, inventaire, commandes, revenus).
FREE_FEATURES = ["publish", "inventory", "orders", "revenue"]
# Fonctions payantes : prix de départ à valider par H-Company. Incluses dans le plan Pro.
PAID_FEATURES = {
    "promotion": {"label": "Promotions & mise en avant", "price_usd": 15, "per": "mois"},
    "branding": {"label": "Dashboard à votre nom (splash, logo, couleur)", "price_usd": 10, "per": "mois"},
    "lodge_boost": {"label": "H-Logement Premium : vos annonces en tête et badge « Recommandé »", "price_usd": 12, "per": "mois"},
    "transport_boost": {"label": "H-Transport Premium : vos départs en tête et badge « Recommandé »", "price_usd": 12, "per": "mois"},
}
PLAN_PRO_PRICE_USD = 29  # par mois — à valider


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def get_plan(session: Session, user_id: int) -> PartnerPlan:
    row = session.get(PartnerPlan, user_id)
    if row is None:
        row = PartnerPlan(user_id=user_id)
        session.add(row)
        session.commit()
        session.refresh(row)
    return row


def is_pro(plan: PartnerPlan) -> bool:
    return plan.plan == "pro" and (plan.pro_until is None or plan.pro_until > datetime.utcnow())


def active_module_count(session: Session, user_id: int) -> int:
    return session.exec(select(func.count(PartnerModule.id)).where(PartnerModule.user_id == user_id, PartnerModule.active == True)).one()  # noqa: E712


# --- Offre modules : 1 module gratuit pendant un délai, les autres payants, l'admin décide ---

FREE_BILLINGS = ("trial", "legacy")  # occupent la place gratuite
USABLE_STATES = ("trial", "paid", "pro", "legacy", "payment_due")


def free_slots() -> int:
    return max(0, settings.partner_free_modules)


def limit_for(session: Session, user_id: int) -> Optional[int]:
    """Nombre de modules gratuits (None = illimité, plan Pro)."""
    return None if is_pro(get_plan(session, user_id)) else free_slots()


def free_used(session: Session, user_id: int) -> int:
    return session.exec(select(func.count(PartnerModule.id)).where(PartnerModule.user_id == user_id, PartnerModule.billing.in_(FREE_BILLINGS))).one()


def module_state(row: Optional[PartnerModule], pro: bool, now: Optional[datetime] = None) -> str:
    """off | requested | rejected | suspended | trial | paid | pro | legacy | payment_due.
    `payment_due` : période terminée, le module reste ouvert jusqu'à la décision de l'admin."""
    now = now or datetime.utcnow()
    if row is None:
        return "off"
    if row.billing in ("requested", "rejected", "suspended"):
        return row.billing
    if not row.active:
        return "off"
    if row.billing == "pro":
        return "pro" if pro else "payment_due"
    if row.billing in ("trial", "paid") and row.paid_until and row.paid_until < now:
        return "payment_due"
    return row.billing


def days_left(until: Optional[datetime], now: Optional[datetime] = None) -> Optional[int]:
    """Jours restants arrondis au jour supérieur (30 juste après l'activation, 0 une fois échu)."""
    if until is None:
        return None
    secs = (until - (now or datetime.utcnow())).total_seconds()
    return max(0, -int(-secs // 86400))


def module_usable(row: Optional[PartnerModule], pro: bool) -> bool:
    return module_state(row, pro) in USABLE_STATES


def activation_billing(session: Session, user: User, row: Optional[PartnerModule]) -> str:
    """Facturation à appliquer quand le partenaire active lui-même un module, ou refus.
    - déjà ouvert, ou déjà payé / gratuit puis désactivé : on garde ses dates ;
    - plan Pro : inclus ;
    - place gratuite libre : période gratuite ;
    - sinon 402 : module payant, à demander (l'admin l'active après paiement)."""
    if row is not None and row.billing == "suspended":
        raise HTTPException(status_code=403, detail="Ce module a été suspendu par H-Company. Contactez l'équipe pour le réactiver.")
    if row is not None and row.billing in ("trial", "paid", "legacy", "pro"):
        if row.billing != "pro" or is_pro(get_plan(session, user.id)):
            return row.billing
    if is_pro(get_plan(session, user.id)):
        return "pro"
    if free_used(session, user.id) < free_slots():
        return "trial"
    raise HTTPException(
        status_code=402,
        detail="Votre module gratuit est déjà utilisé. Les modules supplémentaires sont payants : "
               "envoyez une demande, H-Company l'active après paiement.",
    )


def can_self_activate(session: Session, user: User, row: Optional[PartnerModule]) -> bool:
    try:
        activation_billing(session, user, row)
        return True
    except HTTPException:
        return False


def check_can_activate(session: Session, user: User, module: str) -> str:
    row = session.exec(select(PartnerModule).where(PartnerModule.user_id == user.id, PartnerModule.module == module)).first()
    return activation_billing(session, user, row)


def offer() -> dict:
    return {"free_modules": free_slots(), "trial_days": settings.partner_free_trial_days, "module_price_usd": settings.partner_module_price_usd, "per": "mois"}


def feature_active(session: Session, user_id: int, key: str) -> bool:
    if key in FREE_FEATURES:
        return True
    if key not in PAID_FEATURES:
        return False
    if is_pro(get_plan(session, user_id)):
        return True
    row = session.exec(select(PartnerFeature).where(PartnerFeature.user_id == user_id, PartnerFeature.key == key)).first()
    return bool(row and row.status == "active")


def require_feature(session: Session, user: User, key: str) -> None:
    if not feature_active(session, user.id, key):
        raise HTTPException(status_code=402, detail="Fonction payante : débloquez-la depuis votre dashboard.")


HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def branding_of(session: Session, user_id: int) -> Optional[PartnerBranding]:
    return session.get(PartnerBranding, user_id)


def boosted_users(session: Session, key: str) -> set:
    """Utilisateurs dont la fonction premium `key` est active (ou qui sont en plan Pro, qui inclut tout)."""
    ids = {r.user_id for r in session.exec(select(PartnerFeature).where(PartnerFeature.key == key, PartnerFeature.status == "active")).all()}
    for plan in session.exec(select(PartnerPlan).where(PartnerPlan.plan == "pro")).all():
        if is_pro(plan):
            ids.add(plan.user_id)
    return ids
