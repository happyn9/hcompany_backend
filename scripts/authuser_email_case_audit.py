#!/usr/bin/env python
"""Comptes centraux (`authuser`) : audit des adresses e-mail selon la casse — LECTURE SEULE.

Depuis la normalisation des adresses (BE-3), les nouveaux comptes sont enregistrés en minuscules et toutes les
recherches ignorent la casse. Les comptes plus anciens ne sont PAS modifiés : ce script dit seulement
1. combien d'adresses contiennent encore des majuscules (sans effet : elles restent trouvées) ;
2. s'il existe des groupes de comptes qui ne diffèrent QUE par la casse (« Awa@x.com » et « awa@x.com »).
   Dans ce cas, la connexion choisit l'adresse exacte saisie, sinon le compte le plus ancien ; une fusion éventuelle
   relève d'une décision humaine (profils, commandes, soldes liés), jamais de ce script.

Pourquoi pas de révision Alembic : une nouvelle révision ajouterait une tête Alembic et casserait l'invariant de
topologie vérifié par les tests HFood (voir scripts/lessonprogress_uniqueness.py). Un index unique sur lower(email)
pourra être proposé séparément, une fois cet audit à zéro groupe sur la base réelle.

Usage (rien n'est lu dans l'environnement ni dans un .env : l'URL est passée explicitement) :
    python scripts/authuser_email_case_audit.py --url postgresql://...
Sortie : compteurs et identifiants de comptes uniquement, adresses masquées. Code de sortie 0 si aucun groupe, 1 sinon."""
import argparse
import sys

import sqlalchemy as sa


def mask(email: str) -> str:
    local, _, domain = (email or "").partition("@")
    return f"{local[:1]}***@{domain}" if domain else "***"


def audit(engine) -> dict:
    with engine.connect() as cx:
        mixed = cx.execute(sa.text("SELECT COUNT(*) FROM authuser WHERE email <> lower(email)")).scalar_one()
        groups = cx.execute(sa.text(
            "SELECT lower(email) AS k, COUNT(*) AS n FROM authuser GROUP BY lower(email) HAVING COUNT(*) > 1 ORDER BY k"
        )).fetchall()
        detail = []
        for key, _n in groups:
            rows = cx.execute(sa.text("SELECT id, email, created_at FROM authuser WHERE lower(email) = :k ORDER BY id"),
                              {"k": key}).fetchall()
            detail.append([(r.id, mask(r.email), r.created_at) for r in rows])
    return {"mixed_case": int(mixed), "duplicate_groups": detail}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--url", required=True, help="URL SQLAlchemy de la base à auditer (lecture seule)")
    args = p.parse_args(argv)
    result = audit(sa.create_engine(args.url))
    print(f"Adresses contenant des majuscules : {result['mixed_case']} (toujours trouvées, aucune action requise)")
    print(f"Groupes ne différant que par la casse : {len(result['duplicate_groups'])}")
    for group in result["duplicate_groups"]:
        print("  - " + " | ".join(f"id={i} {m} créé {c}" for i, m, c in group))
    return 1 if result["duplicate_groups"] else 0


if __name__ == "__main__":
    sys.exit(main())
