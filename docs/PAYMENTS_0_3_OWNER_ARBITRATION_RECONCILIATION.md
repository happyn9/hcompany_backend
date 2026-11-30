# Mission 0.3 — Rapport de réconciliation documentaire après arbitrages du propriétaire (30/11/2026)

**Statut : documentation uniquement.** Aucun code, aucune migration, aucune configuration, aucun test modifiant des données, aucun déploiement, aucune fusion, aucune opération sur des fonds. H-Food et H-Money hors périmètre. **Aucun lot n'est autorisé par ce rapport ni par la demande du 30/11.** Je ne prends aucune décision à la place du propriétaire : tout ce qui est ambigu est présenté en §3 à §7 et attend son arbitrage.

**Principe appliqué** : seuls les arbitrages dont le **contenu** figure dans la demande du 30/11 sont intégrés. Pour les familles dont seul le **sujet** est nommé, le contenu de la validation ne m'a pas été transmis ; je ne l'ai pas reconstitué. Leur statut devient « En attente : validation annoncée, contenu non transmis ». Le registre de validation (ou le texte des arbitrages) est à fournir pour les intégrer.

## 1. Documents modifiés
| Document | Modification |
|---|---|
| `PAYMENTS_MISSION_0_3_BLUEPRINT.md` | v2.5 → **v2.6** : titre, statut, historique, registre §9 (statuts du 30/11, définition des statuts), fiche §9.4 (D-14b/O2, D-15 nom) |
| `PAYMENTS_0_3_DECISION_CLOSURE_MATRIX.md` | Statut du 30/11 en tête de la colonne « État actuel » (état antérieur conservé en italique) ; chiffres recalculés ; distinctions |
| `PAYMENTS_0_3_DECISION_DEPENDENCY_MAP.md` | En-tête, lots L1 et L2, liste des différables ; graphe inchangé (50 nœuds, 9 grappes) |
| `PAYMENTS_0_3_PREDEVELOPMENT_READINESS.md` | Chiffres, lots L1/L2, §5 annoté, étapes S0/S2, **§10 (documentation non déclarée prête)** |
| `PAYMENTS_0_3_ALEMBIC_ISOLATED_ENV_ANALYSIS.md` | M-5 : décision Session Pooler 5432 ; vérification factuelle à confirmer ; risque reformulé |
| `PAYMENTS_0_3_MIGRATION_TOPOLOGY.md` | §8 : M-1, M-2 closes ; M-4 principe validé, **pas une séparation des accès** |
| **Nouveau** `PAYMENTS_0_3_OWNER_ARBITRATION_RECONCILIATION.md` | Ce rapport |

Annexes non modifiées (aucun contenu transmis les concernant) : Partenaires, Colis, Multidevises, Soldes historiques, Réconciliation. Historique conservé : aucune décision antérieure ni ligne d'historique n'a été supprimée.

## 2. Décisions correctement intégrées (contenu transmis)
Pour chacune, les six distinctions demandées. « — » = sans objet.

| ID | Contenu intégré | Principe validé | Décision close | Info. factuelle à confirmer | Dépendance externe en attente | Paramètre ouvert | Autorisation d'implémenter |
|---|---|---|---|---|---|---|---|
| **M-1** | Environnement Alembic séparé | Oui | **Oui** | — | — | — | **Absente** (L1 non autorisé) |
| **M-2** | `alembic_payments/`, `alembic_version_payments` | Oui | **Oui** | — | — | — | **Absente** |
| **M-4** | Paiements indisponibles si schéma absent ; reste de l'API actif ; `payments_schema_ready` | Oui | Non | — | — | Test AC-34 à définir et passer | **Absente** |
| **M-5** | Session Pooler, port 5432 (pas 6543) | Oui (décision du propriétaire) | Non | **Configuration réelle** (`.env` non lu) | Possiblement l'hébergeur (à confirmer) | — | **Absente** |
| **D-9** | Versements automatisés exclus ; manuels avec preuve conservés ; automatisation future hors mission | Oui | **Oui** | — | Conditionnelle (mission future : D-11, CU-5, CU-7) | — | Sans objet |
| **D-11** | pawaPay prioritaire en Zambie ; RDC à confirmer ; interface multi-prestataires commune | Oui | **Non** | Couverture RDC | **Contrat et accès sandbox vérifié** (DEP-1) | Prestataire RDC | **Absente** |
| **D-12** | Recette conduite par H-Company après tests sandbox, plan écrit ; aucun test en argent réel autorisé par cette décision seule | Oui | Non | — | Dépend de D-11 (sandbox) | **Plan écrit** (qui, quand, périmètre) | **Absente** |
| **D-15-NOM** | `payments_simulation_enabled`, booléen, défaut `false` | Oui | **Oui** | — | — | — | **Absente** (L2 non autorisé) |
| **O2-IMPL** | Évaluation seulement, aucune implémentation | Oui | Non (décision d'implémenter non prise) | — | — | — | **Absente** |

Points de vigilance respectés : **M-4 n'est pas une séparation d'accès à la base** (c'est un comportement applicatif si le schéma manque). **M-5** distingue la décision (prise) de la vérification de configuration réelle (à confirmer). **D-11** n'est pas close techniquement : ni contrat ni sandbox vérifié. Un principe validé n'est pas une preuve externe.

## 3. Identifiants ambigus (arbitrage requis)
| # | Ambiguïté | Ce que j'ai fait | Question au propriétaire |
|---|---|---|---|
| A1 | **E-1 à E-3** (canaux de notification : e-mail principal, SMS/WhatsApp optionnels) **collisionnent** avec **E-1 à E-6** = preuves de livraison de l'annexe Colis | Aucun intégré ; aucun identifiant créé | Nouvel identifiant (ex. famille distincte) ou renumérotation ? |
| A2 | **MIG-1 à MIG-5** (demande) vs **MIG-1 à MIG-7** existants (critères d'acceptation de la migration) | Aucun intégré | MIG-1..5 de la demande = les cinq premiers existants, ou une autre liste ? |
| A3 | **SEC, OPS, DATA, API, TEST, DOC** : familles absentes des documents actuels | Aucun intégré ; aucun identifiant créé | Fournir leur contenu, ou autoriser leur création avec justification |
| A4 | **LB-6, RC-1, RC-2, RC-3** : la correspondance avec le contenu validé ne peut pas être vérifiée sans le texte validé. Registre actuel : LB-6 = annulation des soldes simulés ; RC-1 = barème d'interrogation ; RC-2 = seuils d'alerte et `T_max` ; RC-3 = double approbation | Identifiants et sens actuels conservés ; statut « contenu non transmis » | Confirmer la correspondance (RC-3 recoupe LB-5 : un seul mécanisme ?) |
| A5 | **LB-1 à LB-7, RC-1 à RC-6, P-1 à P-7, C-1 à C-9, CU-1 à CU-7, C-2a/C-2b, CU-1 A/B** : le texte validé peut avoir changé l'objet de la décision | Aucun changement de fond | Fournir le registre de validation |
| A6 | **DOC-4** : méthode de validation finale (revue croisée) | Notée comme **méthode non appliquée**, pas comme validation faite | Programmer la présentation de la revue croisée |

## 4. Contradictions détectées (non tranchées)
| # | Contradiction | Documents concernés |
|---|---|---|
| K1 | **pawaPay choisi pour la Mission 0.3** alors que **H-Money contient déjà un module pawaPay** (`money_provider`, `pawapay_*` dans `config.py`) : H-Money est hors périmètre, aucun import autorisé (blueprint D-2, §2.1). Une interface multi-prestataires **indépendante** est donc nécessaire ; la réutilisation du code H-Money est exclue. À confirmer : même compte/contrat pawaPay ou contrat distinct ? | Blueprint §2.1, D-11 |
| K2 | **M-5** : l'ancienne annexe notait « pooler inconnu » ; la décision du propriétaire fixe Session Pooler 5432, mais la configuration réelle est invérifiée (`.env` non lisible) | Alembic annexe |
| K3 | **D-11** était « aucun prestataire réel confirmé » ; il est maintenant « pawaPay prioritaire » sans contrat ni sandbox | Matrice, blueprint, DEP-1 |
| K4 | **D-15** : le code actuel déclenche la simulation en l'absence de clé (`config.py` ~76-82) ; D-15 l'interdit. Contradiction code/décision **attendue**, à lever en L2 (non autorisé) | Blueprint §6.3 a2 |
| K5 | **LB-5 / RC-3** : deux décisions de double approbation (un mécanisme ou deux seuils ?) | Matrice, grappe {LB-5, RC-3} |

## 5. Informations factuelles manquantes
1. Configuration réelle de connexion à la base (pooler utilisé, port) : à vérifier par le propriétaire ou l'hébergeur ; je ne lis pas `.env`.
2. Contrat pawaPay et accès sandbox vérifié ; couverture RDC.
3. Contenu de toutes les validations des familles P, C, CU, LB, RC (36 décisions), SEC/OPS/DATA/API/TEST/DOC, MIG-1..5, E-1..E-3.
4. Existence d'un DSN Sentry en production (RC-5, à confirmer).
5. Responsables DEP-9 et seuil LB-5 (procédure O1) ; rapport O1 (L0, non produit).

## 6. Nombre exact de décisions par statut et par classe
Total suivi : **49** (C-2 comptée une fois ; 50 nœuds dans le graphe).

**Par statut au 30/11**
| Statut | Nombre | Décisions |
|---|---|---|
| Décision close | **4** | M-1, M-2, D-9, D-15-NOM |
| Principe validé, non clos | **5** | M-4, M-5, D-11, D-12, O2-IMPL |
| En attente : validation annoncée, contenu non transmis | **36** | P-1 à P-7 (7), C-1 à C-9 (9), CU-1 à CU-7 (7), LB-1 à LB-7 (7), RC-1 à RC-6 (6) |
| En attente (inchangée) | **4** | M-3, D-3, D-6, RC-7 |

**Statut × classe** (décompte généré à partir du registre ; la classe des décisions closes est leur classe d'origine)
| Statut | Bloquante | Préalable | Différable | Dépendance externe | Total |
|---|---|---|---|---|---|
| Décision close | 3 (M-1, M-2, D-15-NOM) | 0 | 1 (D-9) | 0 | **4** |
| Principe validé, non clos | 0 | 1 (M-4) | 1 (O2-IMPL) | 3 (M-5, D-11, D-12) | **5** |
| Validation annoncée, contenu non transmis | 3 (P-7, C-1, LB-5) | 22 | 4 (P-2, P-6, C-6, CU-4) | 7 (C-5, CU-2, CU-5, CU-7, LB-2, RC-1, RC-6) | **36** |
| En attente (inchangée) | 0 | 2 (D-6, RC-7) | 1 (M-3) | 1 (D-3) | **4** |
| **Total** | **6** | **25** | **7** | **11** | **49** |

**Non closes (45)** : Bloquantes **3** (P-7, C-1, LB-5) ; Préalables **25** ; Différables **6** (M-3, P-2, P-6, C-6, CU-4, O2-IMPL) ; Dépendances externes **11**. Avant le 30/11 : 6 / 25 / 7 / 11 = 49.

## 7. Dépendances externes toujours ouvertes
| Dépendance | Statut | Décisions concernées |
|---|---|---|
| Contrat pawaPay et accès sandbox vérifié (DEP-1) | **Absents** ; D-11 non close | D-11, D-12, CU-2, CU-5, LB-2, RC-1, RC-6, P-6 (prélèvement), P-7 (activation payante en production) |
| Couverture pawaPay en RDC | À confirmer | D-11, CU-1 étape B |
| Configuration réelle du pooler (hébergeur / Supabase) | À vérifier | M-5, L1 |
| Avis juridique/fiscal Zambie et RDC (DEP-6) | Non obtenu | CU-5, CU-7, LB-4, automatisation future (D-9) |
| Ordonnanceur (DEP-3) | Non choisi | D-3 (avant L5) |
| Fournisseur SMS (DEP-7) | Non identifié | C-5 |
| Accès en lecture (DEP-8) ; responsables (DEP-9) | Non donnés | L0, procédure O1 |
| Supervision (DSN Sentry) | À confirmer | RC-5 |

## 8. Paramètres restant à arbitrer
- **Plan de recette D-12** (qui, quand, périmètre, critères) ; **test AC-34** (M-4) à définir.
- Tous les paramètres chiffrés des familles non transmises (durées C-1, seuils LB-5/RC-2/RC-3, barèmes, taux CU-4, etc.).
- Identifiants à arbitrer : A1 à A6 (§3). **Aucun nouvel identifiant n'a été créé.**
- Existant non tranché : P-7, CU-3, grappes G1 à G4, scission CU-1 A/B (CU-1a/CU-1b non créés), C-2a/C-2b.

## 9. Cohérence et prochaines étapes
- Vérifié par recomptage automatique sur le registre : 4 + 5 + 36 + 4 = 49 ; 6 + 25 + 7 + 11 = 49 ; 3 + 25 + 6 + 11 = 45 non closes + 4 closes = 49.
- **La documentation n'est pas déclarée prête pour le développement.** **DOC-4** (revue croisée) est une méthode à présenter au propriétaire puis à valider ; elle n'est pas faite.
- Avant toute proposition de passage au développement : (1) fournir le registre de validation des 36 décisions et des familles SEC/OPS/DATA/API/TEST/DOC/MIG/E ; (2) arbitrer A1 à A6 et K1 à K5 ; (3) vérifier la configuration réelle (M-5) et obtenir contrat et sandbox (D-11) ; (4) présenter la revue croisée DOC-4. **Aucun lot (L0 à L7) n'est autorisé.**
