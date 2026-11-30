# Mission 0.3 — Blueprint de sécurisation des paiements et des flux financiers (version 2.7)

**Statut : PROPOSITION, version 2.7 du 30/11/2026 (architecture v2 validée comme base ; D-13, D-14, D-14b et D-15 tranchées ; registre des décisions du propriétaire du 30/11 intégré). Aucun développement, aucune migration, aucun déploiement, aucune fusion. En attente de validation écrite avant le premier lot.**
Exclus et non modifiés : **H-Food** (totalement), **H-Money** (architecture, réserves, règles de change, grand livre), Flutter/Rafiki, variables de production.

**Documents liés (annexes de ce blueprint)**
| Annexe | Contenu |
|---|---|
| `docs/PAYMENTS_0_3_MIGRATION_TOPOLOGY.md` | Analyse complète du graphe Alembic et stratégie de compatibilité |
| `docs/PAYMENTS_0_3_PARTNER_TRANSITION.md` | Types d'accès partenaires et régime transitoire |
| `docs/PAYMENTS_0_3_CARGO_FINANCIAL_LIFECYCLE.md` | Colis : cycle financier, preuves, litiges, conditions de libération |
| `docs/PAYMENTS_0_3_MULTICURRENCY_POLICY.md` | Marchés Zambie/RDC et quatre notions de devise |
| `docs/PAYMENTS_0_3_ALEMBIC_ISOLATED_ENV_ANALYSIS.md` | Analyse technique de l'environnement Alembic indépendant (PostgreSQL, tables de version, déploiements, sauvegardes, restaurations, tests ; comparaison avec la fusion classique) |
| `docs/PAYMENTS_0_3_LEDGER_OPENING_BALANCES.md` | Migration comptable des soldes historiques (provenance, réconciliation, écritures d'ouverture, gel ciblé D-14) |
| `docs/PAYMENTS_0_3_RECONCILIATION_AND_RECOVERY.md` | Réconciliation et reprise (preuve suffisante, reprise après panne, délais, idempotence, alertes) |
| `docs/PAYMENTS_0_3_OWNER_ARBITRATION_RECONCILIATION.md` | Rapport de réconciliation après arbitrages du 30/11 (intégrés, ambigus, contradictions, comptes) |
| `docs/PAYMENTS_0_3_OWNER_DECISIONS_REGISTER_2026-11-30.md` | Registre des décisions du propriétaire (source des arbitrages du 30/11, reproduit tel que transmis) |
| `docs/PAYMENTS_0_3_DECISION_CLOSURE_MATRIX.md` | Matrice de clôture de toutes les décisions ouvertes (49) : proposition, alternatives, risque, dépendances, lot, échéance, critère de clôture |
| `docs/PAYMENTS_0_3_DECISION_DEPENDENCY_MAP.md` | Dépendances entre décisions et lots, grappes, dépendances externes |
| `docs/PAYMENTS_0_3_PREDEVELOPMENT_READINESS.md` | État de préparation par lot, arbitrages demandés, incohérences, ordre recommandé |
| `docs/PAYMENTS_SIMULATION_DEEP_AUDIT.md` | Preuves (constats PA-*, CG-*, SH-*, BIL-*, LOG-*, X-*, ROOT-*) |

## Historique des versions
| Version | Changements |
|---|---|
| v1 (28/11) | Six états, paquet `app/payments/`, grand livre, matrice par service |
| **v2 (28/11)** | **Quatre machines indépendantes** (paiement, service, comptabilité, versement) + litige ; grand livre source de vérité ; matrice des états financiers ; régime transitoire des partenaires ; cycle de vie des colis (libération immédiate refusée) ; politique multidevise par marché ; analyse des migrations (aucune fusion, aucun test H-Food modifié) ; **lot 2 prioritaire et autonome** ; dépendances réelles entre les huit lots ; H-Money exclu (plus d'import) |
| **v2.1 (28/11 soir)** | v2 **validée comme base d'architecture**. **D-13** (environnements) et **D-14** (gel conservateur des retraits) **tranchées** → règles R11, R12. Trois annexes ajoutées (Alembic isolé, soldes historiques, réconciliation). §9 réécrit en **registre des décisions** (prise / en attente). Risques RK-14, RK-15 ; critères AC-31 à AC-34. Aucun développement autorisé |
| **v2.2 (28/11 nuit)** | **D-14b** (gel : O1 puis O2 = évaluation seulement) et **D-15** (simulations désactivées par défaut, activation explicite, refus absolu en production) **tranchées** → règles R13, R14. Critères AC-35 à AC-38 ajoutés (AC-31 et AC-32 inchangés). Risques RK-14 précisé, RK-16 à RK-18 ; dépendances DEP-8, DEP-9 ; §9 complété (fiches de décision et traçabilité). Lot 2 : activation explicite, L2-4 reformulé. Documentation uniquement |
| **v2.3 (29/11)** | Audit de clôture des décisions : matrice, carte des dépendances, état de préparation. **P-7** (Partner Hub) ajoutée au registre ; recommandation CU-3 reformulée (aucune devise comptable imposée sans justification) ; identifiants `CG-P1` à `CG-P5` dans l'annexe Colis. **Aucune décision prise par ce document** |
| **v2.4 (29/11)** | Corrections de cohérence : rapport O1 attribué à **L0 seul** (point f retiré du lot 2) ; D-9 : exclusion de la Mission 0.3 proposée (à confirmer) ; P-6 : échéance « avant l'autorisation de L6 » ; P-7 : dépendance à D-11/DEP-1 précisée (L4 sans prestataire réel) ; C-2 scindée en C-2a (collecte, L3) et C-2b (seuils, L5) ; grappes G1 à G4 détaillées dans la carte des dépendances. **Aucune décision prise** |
| **v2.5 (29/11)** | Dernière passe de cohérence : graphe de dépendances corrigé (P-7 : décision avant L4, sans cycle avec L4 ; D-11/DEP-1 **conditionnelles** pour P-6 prélèvement et P-7 activation en production) ; **D-3 : avant L5** (registre et DEP-3 alignés) ; **C-2 = intitulé général** de C-2a et C-2b ; **D-9** : confirmation de l'exclusion sans dépendance, régime manuel conservé, automatisation future hors mission ; formulations **O1** corrigées (le rapport n'existe pas encore ; D-14 reste applicable en attendant) ; titre aligné. **Aucune décision prise** |
| **v2.6 (30/11)** | Réconciliation documentaire après arbitrages du propriétaire. **Closes** : M-1, M-2 (environnement `alembic_payments/`, table `alembic_version_payments`), D-9 (versements automatisés exclus, manuels avec preuve conservés), D-15-NOM (`payments_simulation_enabled`, booléen, défaut faux). **Principes validés, non clos** : M-4 (`payments_schema_ready`, test AC-34 à passer), M-5 (Session Pooler 5432 ; configuration réelle à vérifier), D-11 (pawaPay prioritaire en Zambie, RDC à confirmer, interface multi-prestataires ; contrat et sandbox absents), D-12 (recette après sandbox, plan écrit, aucun test en argent réel), O2-IMPL (évaluation seulement). **36 décisions** annoncées validées dont le contenu n'a pas été transmis : statut « En attente : validation annoncée, contenu non transmis ». Aucun identifiant créé ; ambiguïtés signalées (rapport de réconciliation). Aucune autorisation de lot. **[Remplacée par v2.7 : M-1 n'est pas close (principe validé, non clos) et les chiffres de cette ligne sont caducs.]** |
| **v2.7 (30/11)** | Intégration du **registre des décisions du propriétaire** (`PAYMENTS_0_3_OWNER_DECISIONS_REGISTER_2026-11-30.md`). Corrige v2.6 : les 36 « contenus non transmis » sont désormais intégrés comme **principes validés, non clos** (paramètres, preuves et autorisations restent ouverts). **M-1** repasse de « close » à « principe validé, non clos » (l'élément distinct du diff de L1 n'existe qu'en L1). **Closes** : M-2, D-9, D-15-NOM. **Identifiants en conflit non fusionnés** : LB-6, RC-1, RC-2. Ajout au registre des principes **SEC-1..6, OPS-1..6, DATA-1..6, API-1..5, TEST-1..5, MIG-1..5, DOC-1..4** (§9.6). Collisions signalées : E-1..E-3 / E-1..E-6 ; MIG-1..5 / MIG-1..7. M-5 : information factuelle du propriétaire, non vérifiée. Aucune autorisation de lot ; DOC-4 non effectuée. **Passe de synchronisation (30/11, après-midi)** : rapport de réconciliation, matrice, carte, blueprint et état de préparation resynchronisés ; statuts M-1 et D-3 harmonisés ; questions du 29/11 marquées historiques ; chiffres recalculés à partir de la matrice. |

## 0. Règles et décisions intégrées

| # | Règle définitive | Invariant |
|---|---|---|
| R1 | Aucun paiement simulé ne peut générer un solde retirable | I-1 |
| R2 | Aucun paiement simulé ne peut confirmer une commande, un colis ou une réservation payante en production | I-2 |
| R3 | Aucun abonnement partenaire payant sans confirmation réelle du prestataire | I-3 |
| R4 | Approbation admin et signature du contrat ne remplacent pas le paiement | I-3 |
| R5 | Un paiement incertain reste en attente de réconciliation, jamais refus définitif | I-4 |
| R6 | Aucun montant nul ou négatif n'est un paiement réussi ; gratuit = explicite | I-5 |
| R7 | **(28/11 14h)** Paiement, service, comptabilité et versement ont des **états indépendants** ; **le grand livre est la source de vérité** | I-6, I-7 |
| R8 | **(28/11 14h)** Pas de libération automatique des fonds de colis immédiatement après livraison sans contestation | annexe Colis |
| R9 | **(28/11 14h)** Aucune fusion des têtes Alembic, aucun test H-Food modifié | annexe migrations |
| R10 | **(28/11 14h)** Tarification par marché : Zambie ZMW, RDC USD | annexe devises |
| R11 | **(D-13, définitive)** Environnements : **développement** = simulations permises ; **staging/démonstration** = permises avec données **fictives** ; **production** = simulations **strictement interdites** ; configuration prestataire absente en production ⇒ **refus de paiement propre** (pas d'arrêt de l'API) | I-2, AC-31 |
| R12 | **(D-14, définitive)** Gel **conservateur** des retraits dont l'origine financière n'est pas démontrée ; fonds **ciblés et vérifiés** non bloqués arbitrairement ; montants **indéterminables isolés** jusqu'à réconciliation | annexe soldes historiques, AC-32 |
| R13 | **(D-14b, définitive)** Gel appliqué par la procédure **O1** : le **rapport en lecture seule est à produire par L0 (il n'existe pas encore)** ; la procédure provisoire n'est **applicable** qu'une fois le rapport disponible, les responsables désignés (DEP-9) et le seuil LB-5 fixé ; **dans l'attente, la protection conservatoire D-14 reste applicable** (aucun inventaire n'est supposé réalisé) ; **O2** (contrôle technique) = **évaluation de l'exposition seulement**, **aucune implémentation** sans nouvelle validation écrite ; jamais de reclassement automatique d'un montant incertain en solde disponible | annexe soldes historiques §4, AC-37, AC-38 |
| R14 | **(D-15, définitive)** Simulations **désactivées par défaut** ; dev et staging/démo : **activation explicite** (staging : données fictives uniquement) ; production : **interdites même si un paramètre d'activation est présent** ; configuration absente, incohérente ou ambiguë ⇒ **échec sûr** (refus) ; la valeur par défaut de `environment` ne suffit jamais à autoriser une simulation | I-2, AC-35, AC-36 |

Invariants techniques :
- **I-1** Un solde retirable ne se calcule qu'à partir d'écritures de l'espace comptable `REAL`, issues d'un paiement confirmé par le prestataire.
- **I-2** En production, le fournisseur simulé n'existe pas ; sans fournisseur réel, toute initiation répond « indisponible ».
- **I-3** « Service payant actif » n'est écrit que par un gestionnaire déclenché par une confirmation de paiement (ou un octroi explicite non payant).
- **I-4** Aucun code ne transforme un paiement `uncertain` en échec, ne libère définitivement une ressource ni ne rembourse avant réconciliation.
- **I-5** `amount > 0` à trois niveaux : schéma d'entrée, service de paiement, contrainte sur les tables de paiement.
- **I-6** Les quatre machines **ne s'écrivent pas entre elles** : elles communiquent par **événements** traités par des gestionnaires idempotents ; seul le module de paiement écrit dans le grand livre.
- **I-7** Les colonnes d'état historiques (`escrow_status`, soldes, `paid_at`) sont des **caches dérivés** du grand livre ; en cas d'écart, **le grand livre prévaut** et un écart de réconciliation est créé.

## 1. Architecture : quatre machines indépendantes et un grand livre

```
        événements                     événements                      événements
 [PAIEMENT]  ───────▶  [SERVICE]   [PAIEMENT] ───────▶ [COMPTABILITÉ]   [COMPTABILITÉ] ───────▶ [VERSEMENT]
 (prestataire)        (commande,    confirmé/échoué     (GRAND LIVRE,    dû/retirable            (retrait,
                       billet, …)                       source de        réservé                 preuve de
                                                        vérité)                                  versement)
                          ▲                                  ▲
                          └────── [LITIGE] (domaine) ────────┘  gel / décision → écritures
```

| Machine | Propriétaire | Question à laquelle elle répond | États | Qui peut la faire avancer |
|---|---|---|---|---|
| **Paiement** (`payment_intent`) | `app/payments` | Le prestataire a-t-il encaissé ? | `initialized` → `pending_provider` → `confirmed` / `failed` / `uncertain` → `needs_review` ; `unavailable` ; remboursement : `refund_pending` → `refunded` / `refund_failed` | **Prestataire seul** (callback signé, interrogation) |
| **Service** | chaque service | Le service est-il rendu, actif, livré ? | statuts métier existants (`confirmed`, `in_transit`, `delivered`…) | Règles métier ; passe à « payé/confirmé » **uniquement** via le gestionnaire de l'événement `payment.confirmed` |
| **Comptabilité** (grand livre) | `app/payments/ledger` | À qui appartient quel argent, dans quel état ? | **Pas d'états : des écritures** immuables ; les compartiments se **calculent** | Événements validés ; jamais saisie libre |
| **Versement** (`payout`) | `app/payments` + écrans de retrait | L'argent est-il réellement parti vers le bénéficiaire ? | `requested` → `approved` → `sent` → `confirmed` ; `rejected` / `failed` / `reversed` | Admin (preuve de versement obligatoire) ; plus tard le prestataire |
| **Litige** (domaine) | chaque service | Un désaccord bloque-t-il la libération ? | `opened` → `evidence` → `decided` → `executed` / `closed` | Parties, système, admin |

### 1.1 Matrice des états financiers (les cinq notions demandées)

| Notion | Machine propriétaire | Nature | Source de vérité | Condition d'entrée | Preuve exigée | Réversible ? | Écriture type |
|---|---|---|---|---|---|---|---|
| **Paiement confirmé** | Paiement | **Fait** attesté par le prestataire | `payment_intent.state = confirmed` + preuve | Callback signé **et** vérification auprès du prestataire (statut, montant, devise) | `provider_reference` du prestataire, horodatage de vérification | Non (un remboursement est une opération distincte) | Événement `payment.confirmed` |
| **Fonds détenus en séquestre** | Comptabilité | **Solde** calculé | Grand livre, compartiment `ESCROW` (espace `REAL`) | Paiement confirmé | Lien `intent_id` | Oui : par `release` ou `refund` | `T1` : Dr `PROVIDER_CLEARING` / Cr `ESCROW` |
| **Fonds libérés et dus au bénéficiaire** | Comptabilité | **Solde** calculé | Compartiment `PAYABLE:{bénéficiaire}` | Événement métier + conditions de libération du service (ex. colis : fenêtre écoulée, §annexe Colis) | `hold` existant, aucun gel | Non, sauf contre-passation d'administration (`adjustment`) | `T2` : Dr `ESCROW` / Cr `PAYABLE` + Cr `COMMISSION` |
| **Fonds retirables** | Comptabilité (calcul) | **Dérivé**, jamais saisi | `PAYABLE:{b}` − `PAYOUT_PENDING:{b}` − gels, **espace `REAL` uniquement** | Libérés, non simulés, non gelés, devise unique | Provenance `REAL` | Oui (un gel retire de ce solde) | Aucune écriture : lecture |
| **Fonds effectivement versés** | Versement | **Fait** attesté | `payout.state = confirmed` + écriture `DISBURSED` | Retrait approuvé **et** preuve de versement | `provider_reference` du versement ou justificatif admin daté et signé | Non (annulation = nouvelle écriture `payout_reversed`) | `T4` : Dr `PAYOUT_PENDING` / Cr `PROVIDER_CLEARING` |

Autres notions : **service confirmé** = machine Service (jamais déduit d'un solde) ; **fonds gelés** = marqueur de litige sur le séquestre (blocage de `T2`), pas un déplacement d'argent.

### 1.2 Grand livre : source de vérité
- **Double entrée** : chaque transaction comporte au moins deux lignes de somme nulle ; **append-only** (aucune modification, aucune suppression) ; contrainte d'unicité `(intent_id, type, objet)` pour l'idempotence.
- **Comptes** : `PROVIDER_CLEARING` (argent chez le prestataire), `ESCROW`, `PAYABLE:{bénéficiaire}`, `COMMISSION`, `PAYOUT_PENDING:{bénéficiaire}`, `REFUND_DUE`, par **devise** (jamais de somme entre devises).
- **Trois espaces** étanches : **`REAL`** (preuve du prestataire), **`SIMULATED`** (paiement simulé hors production), **`LEGACY_UNVERIFIED`** (existant non prouvé). **Seul `REAL` alimente les fonds retirables** (R1). Le passage de `LEGACY_UNVERIFIED` vers `REAL` n'est possible que par une écriture d'ajustement **approuvée par un admin avec preuve du prestataire**.
- **Transactions** : `T1` confirmation ; `T2` libération (net + commission) ; `T3` réservation de retrait (`PAYABLE` → `PAYOUT_PENDING`) ; `T4` versement confirmé ; `T5` remboursement ; `T6` contre-passation de retrait refusé ; `T7` ajustement approuvé.
- **Caches** (I-7) : `escrow_status`, soldes de portefeuille et `paid_at` sont des projections ; un travail de réconciliation compare projections et grand livre ; l'écart ouvre un `payment_discrepancy`.

### 1.3 Matrice événements × machines (qui change quoi)

| Événement | Paiement | Service | Grand livre | Versement | Litige |
|---|---|---|---|---|---|
| Paiement initialisé | `initialized` → `pending_provider` | reste en attente, ressources retenues jusqu'à `expires_at` | — | — | — |
| Prestataire indisponible (production sans clés) | `unavailable` | **non** confirmé, ressources libérées | — | — | — |
| Paiement incertain | `uncertain` | en attente, **ressources conservées** | — | — | — |
| Paiement confirmé | `confirmed` | gestionnaire : confirmé/actif, notifications | `T1` | — | — |
| Paiement refusé | `failed` | gestionnaire : ressources libérées | — | — | — |
| Callback tardif après `failed` | `failed` (inchangé) | **inchangé** | — | — | **écart** de réconciliation (client débité) |
| Service rendu (livraison, arrivée…) | inchangé | statut métier | — (jamais de libération à cet instant pour les colis) | — | fenêtre ouverte |
| Conditions de libération remplies | inchangé | inchangé | `T2` | — | — |
| Litige ouvert | inchangé | drapeau litige | gel (blocage de `T2`) | — | `opened` |
| Litige tranché | inchangé | statut selon décision | `T2` / `T5` / partage | — | `decided` → `executed` |
| Retrait demandé | — | — | `T3` (réservation atomique) | `requested` | — |
| Retrait approuvé | — | — | — | `approved` | — |
| Versement envoyé / confirmé | — | — | `T4` à la confirmation | `sent` → `confirmed` | — |
| Retrait rejeté | — | — | `T6` | `rejected` | — |
| Remboursement | `refund_pending` → `refunded` | statut annulé | `T5` à la confirmation du prestataire | — | — |

## 2. Composants communs

### 2.1 Paquet `app/payments/` (nouveau, **sans aucune dépendance vers `app/money`**)
| Module | Rôle |
|---|---|
| `models.py` | `PaymentIntent`, `PaymentEvent`, `LedgerTransaction`/`LedgerEntry`, `Payout` (suivi de versement), `PaymentDiscrepancy`, `ReconciliationRun`, `PartnerAccessGrant`, `PartnerOfferTerms`, `PaymentFxRate` (métadonnées propres, environnement Alembic dédié) |
| `state.py` | Transitions par comparaison-et-échange ; matrice des transitions autorisées |
| `providers/` | Interface (`initiate`, `check`, `refund`, `verify_signature`, `parse_callback`), `SimulatedProvider` **hors production uniquement**, adaptateurs réels. **Conception inspirée** du module de paiement de H-Money (lecture) mais **copie indépendante** : H-Money n'est pas importé |
| `service.py` | `create_intent`, `confirm_from_callback`, `sync_intent`, `mark_uncertain`, `expire_intent` |
| `handlers.py` | Registre des gestionnaires par service : seul endroit qui active un service payant (I-3) |
| `ledger.py` | `post(transaction)`, `balances()`, `reserve_payout()`, `settle_payout()` |
| `reconcile.py` | Interrogation des intents en attente, rapprochement avec le relevé du prestataire, projection ↔ grand livre |
| `router.py` | `GET /payments/{reference}` (+`?refresh=true`), `POST /payments/webhooks/provider` (signé) |

### 2.2 Preuve de paiement
`confirmed` n'est écrit que si **(a)** le callback est signé, dédoublonné par `(provider, provider_event_id)`, **et (b)** le prestataire confirme par interrogation statut, montant et devise. `provider_reference` = identifiant du prestataire, **jamais** notre référence interne (cas Colis, CG-2). Une réponse synchrone d'initiation signifie « accepté pour traitement », jamais « payé » (le mobile money est asynchrone).

### 2.3 Idempotence (trois niveaux)
1. En-tête `Idempotency-Key` obligatoire sur les initiations ; unique `(payeur, service, clé)` ; corps différent avec la même clé ⇒ 422.
2. Un seul intent non terminal par `(payeur, service, objet)` (index unique partiel) ⇒ 409 avec la référence existante.
3. Effets : callbacks dédoublonnés ; gestionnaires et grand livre protégés par unicité : une confirmation reçue deux fois produit **un** service confirmé et **une** transaction `T1`.

### 2.4 Paiement incertain
Déclencheurs : exception, délai, réponse illisible, statut inconnu. Effet : `uncertain`, ressources (stock, sièges, capacité, dates) **conservées** jusqu'à `reconcile_deadline` (paramètre), message « ne payez pas une seconde fois ». Sortie : réconciliation ⇒ `confirmed` ou `failed` ; au-delà de l'échéance ⇒ `needs_review` (humain). Jamais de remboursement ni de libération automatique d'un incertain.

### 2.5 Réconciliation
En ligne (`?refresh=true`) ; planifiée (`scripts/reconcile_payments.py`, toutes les N minutes) ; quotidienne (relevé prestataire ↔ intents, projections ↔ grand livre). Classes d'écart : `paid_at_provider_not_confirmed` (critique : client débité sans service), `confirmed_not_found_at_provider` (critique : service sans argent), `amount_mismatch`, `duplicate`, `callback_after_failed`, `projection_mismatch`. Aucun correctif automatique des fonds. **Dépendance** : l'application n'a aucun ordonnanceur (`lifespan`, `main.py` 171-174) : cron externe nécessaire (D-3).

### 2.6 Gratuité, montants, devises
Total ≤ 0 : jamais de paiement. Gratuit = **état explicite** (offre `free`, logement « sur demande » sans réservation payante directe) ; détail : annexe Partenaires et §4.7. Devises, marchés : annexe multidevise.

### 2.7 API uniforme des initiations
`202 Accepted` + `{reference, state, next_action, poll_url}` ; jamais « payé » en réponse ; échec définitif 402 ; indisponible 503 ; incertain 202 + message dédié.

## 3. Matrice des changements par service

Les tables existantes **ne reçoivent aucune nouvelle colonne** (stratégie de migration : voir §5 et l'annexe) ; les liens se font par `(service, objet)` côté paiements.

### 3.1 Passerelle commune
| Domaine | Changements |
|---|---|
| Backend | `app/payments/` (§2.1) ; l'actuelle `services/payments/gateway.py` reste un adaptateur de compatibilité (durcie au **lot 2**) puis est retirée (lot 7) ; refus des montants ≤ 0 |
| Frontend | Composant `PaymentStatus` + hook de polling `usePaymentStatus(reference)` ; `Idempotency-Key` dans `lib/api.js` ; aucune mention « confirmé » hors état `confirmed` |
| BDD | Environnement Alembic dédié (annexe migrations) : `payment_intent`, `payment_event`, `ledger_*`, `payout_settlement`, `payment_discrepancy`, `payment_reconciliation_run`, `payment_fx_rate` |
| Migration | Option 0 : environnement séparé, graphe principal inchangé |
| Tests | État, callbacks, idempotence, incertain, production sans clés, montants, SQLite + PostgreSQL |

### 3.2 Shopping (`app/shopping`, `pages/shop/ShopCheckout.jsx`, `SellerDashboard.jsx`, `ShoppingAdminPanel.jsx`)
| Domaine | Changements |
|---|---|
| Backend | `buyer.py` 29-69 : intent + 202 ; `mark_group_paid` (`services.py` 437-459) devient le gestionnaire `payment.confirmed` (stock, notifications vendeur/acheteur **après** confirmation) ; `payment.failed` libère le stock ; `wallet()` (594-612), `request_payout` (`seller.py` 415-430), `update_payout` (`admin.py` 266-282) sur le grand livre |
| Frontend | Écran d'attente/incertain/échec ; trois compartiments dans `SellerDashboard.jsx` 259-274 (séquestre / dus / retirables) + versés ; provenance et preuve dans `ShoppingAdminPanel.jsx` 60-132 |
| BDD | Tables annexes uniquement (`payout_settlement`) |
| Tests | Production sans clés ⇒ 503, 0 commande payée, stock restitué, 0 notification ; callback ⇒ commande payée une fois ; double clic ; incertain garde le stock ; retraits concurrents (PG) |

### 3.3 Transport — Billets (`app/transport`, `TransportBook.jsx`, `OperatorTabs.jsx` 350-359, `TransportAdminPanel.jsx`)
| Domaine | Changements |
|---|---|
| Backend | `public.py` `book` 104-133 : intent + 202 ; `mark_paid` (`services.py` 221-232) → gestionnaire (billet confirmé, QR, notifications **après** confirmation) ; `fail_booking` → `payment.failed` ; sièges conservés pendant l'attente/incertain (`expire_overdue` 313 ne libère pas un incertain) ; `wallet` 346-358, retraits (`operator.py` 346-361, `admin.py` 155-165) sur le grand livre ; litiges existants (`public.py` 175-182, `admin.py` 124-140) inchangés dans leur principe, branchés sur gel/libération |
| Frontend | `TransportBook.jsx` : attente, polling, incertain ; billet « en attente de paiement » tant que non confirmé ; compartiments et provenance côté agence/admin |
| BDD | Tables annexes |
| Tests | Production simulée ⇒ jamais `confirmed`, sièges restitués ; incertain garde les sièges ; QR/notification seulement après confirmation ; wallet exclut simulé ; régression transport |

### 3.4 Transport — Colis (`app/transport/cargo.py`, `CargoBook.jsx`) — voir annexe Colis
| Domaine | Changements |
|---|---|
| Backend | `book` 345-402 : intent + 202 ; confirmation, **émission du code de livraison**, notifications 387-393 → gestionnaire ; expiration des colis `pending_payment` (CG-3) ; **`deliver` (585-596) ne libère plus les fonds** : démarre la fenêtre ; libération par règle (annexe, lot 5) ; mécanisme de litige et preuves ; `cargo_wallet` 305-308 supprimé au profit du grand livre ; limite de tentatives sur le code (hypothèse à confirmer) |
| Frontend | `CargoBook.jsx` : attente/polling ; code affiché seulement après confirmation ; suivi de la fenêtre et du litige ; confirmation destinataire (lien) |
| BDD | Tables annexes : litiges, preuves, paramètres de fenêtre |
| Tests | Annexe Colis (CG-AC-1 à 10) |

### 3.5 H-Lodging (`app/lodging`, `LodgeBook.jsx`, `HostTabs.jsx` 218-230, `LodgeAdminPanel.jsx`)
| Domaine | Changements |
|---|---|
| Backend | `guest.py` `book` 27-68 : intent + 202 ; `mark_paid` (`services.py` 312-330) → gestionnaire (séquestre, `_confirm` si instantanée, **notification hôte après confirmation**) ; dates retenues jusqu'à échec confirmé ; `quote_stay` (216-221) refuse `total ≤ 0` ; flux « sur demande » pour `price_per_night = 0` (ferme LOG-2 par un test d'exécution) ; `wallet` 462-472, retraits (`host.py` 452-466) sur le grand livre |
| Frontend | `LodgeBook.jsx` : attente/polling ; bouton « Demander un prix » pour les annonces à 0 ; compartiments ; provenance admin |
| Tests | Production simulée ⇒ réservation jamais payée, dates libres, hôte non notifié ; annonce à 0 ; instantanée vs demande ; incertain |

### 3.6 Partenaires (`app/routers/partners.py`, `Payment.jsx`, `AllRequestsPanel.jsx`) — voir annexe Partenaires
| Domaine | Changements |
|---|---|
| Backend | `create_payment` 1038-1088 : offre `accepted` exigée (PA-5), un seul intent non terminal par offre, 202/402/503 (plus de 201 inconditionnel, PA-4) ; **accès calculé à partir des octrois** (`my_billing` 942) : `paid_subscription`, `free_offer`, `trial`, `admin_authorization`, `legacy_transitional` ; bascule transitoire sans perte d'accès ; devise et marché par offre ; journal d'activité du résultat du paiement |
| Frontend | `Payment.jsx` 248-249, 357 : lecture de l'état, « Paiement confirmé » seulement si `confirmed` ; affichage du type d'accès ; écran admin « Accès partenaires » |
| BDD | `partner_access_grant`, `partner_offer_terms` (tables annexes) |
| Tests | PT-1 à PT-9 (annexe) |

### 3.7 Séquestres, soldes et retraits (transversal)
| Domaine | Changements |
|---|---|
| Backend | Les trois `wallet()` et `cargo_wallet()` deviennent des lectures du grand livre (par bénéficiaire et par devise) ; libérations rebranchées : Shopping `services.py` 555, Billets 266/276, Colis 594 (remplacé par la règle de fenêtre), Logement 385/430 ; `T3` atomique pour les retraits (verrou PG, CAS ailleurs) ; validation admin avec contrôle de provenance et preuve de versement obligatoire ; remboursements via le prestataire |
| Frontend | Quatre compartiments (séquestre, dus, retirables, versés) dans `SellerDashboard`, `OperatorTabs`, `HostTabs` ; vue admin des écarts de réconciliation ; provenance par retrait |
| Tests | Invariants du grand livre, retraits concurrents (PG), simulé = 0 retirable en tout environnement, libération sans `hold` = no-op |

### 3.8 Exclusions
H-Learning : durci en Mission 0.1, migrera plus tard vers l'intent commun. Tourisme : n'appelle pas la passerelle. **H-Food** (`app/restaurant`, `api.resto.checkout`) et **H-Money** (`app/money`) : hors périmètre, non modifiés, non importés.

## 4. Stratégie de tests
| Famille | Contenu | Environnement |
|---|---|---|
| Unitaires | Transitions d'état, CAS, validations de montant et de devise | SQLite |
| Invariants du grand livre | Somme nulle par transaction, aucun solde négatif, `retirables ≤ dus`, espaces étanches, aucune somme entre devises | SQLite + PG |
| Callback prestataire | Signature valide/invalide, rejeu, hors-ordre, doublon, montant/devise divergents, callback après `failed` | SQLite + PG |
| Matrice « production » | Pour chacun des 5 flux (+ non-régression H-Learning) : sans clés ⇒ 503, aucun service confirmé, aucune notification de succès, ressources libérées, aucun solde | SQLite |
| Incertain | Exception/timeout ⇒ `uncertain`, ressources conservées, pas de remboursement, réconciliation ⇒ `confirmed`/`failed`, `needs_review` | SQLite + PG |
| Concurrence | Double clic, webhook + polling, deux retraits, webhook vs réconciliation, job de libération + clic (`tests/threads_util.run_parallel`) | **PostgreSQL** jetable |
| Migration | Environnement paiements : up/down/up, aucune table existante modifiée, graphe principal inchangé (MIG-1 à 7) | SQLite + PG jetable |
| Architecture | Test statique : aucune écriture de statuts « payé »/`escrow` ou de lignes de grand livre hors `app/payments/` ; **aucun import de `app/money`** | SQLite |
| Frontend | vitest (états, polling, `Idempotency-Key`, aucun « confirmé » hors `confirmed`) + navigateur aux 4 tailles (1366×768, 768×1024, 390×844, 360×800) | vitest + Playwright |
| Régression | Suite complète fichier par fichier (`run_tests.sh`), décompte exact avant/après ; **tests H-Food/H-Money rejoués sans modification** | SQLite |
| Contrat prestataire | Fixtures enregistrées ; **non exécutable par moi sans réseau sortant** : recette par le propriétaire | à valider par vous |

Règle de compte rendu : aucun test déclaré réussi sans exécution ; les tests non exécutés sont listés comme tels.

## 5. Stratégie de migration (résumé ; détail : annexe)
- **Aucune fusion des têtes, aucun test H-Food modifié.** Les tests H-Food n'acceptent que `{a1d5c8e2f4b7, c6e3d4f5a7b8}` comme têtes ; toute nouvelle révision du graphe actuel les fait échouer (analyse statique, à confirmer par exécution).
- **Option 0 recommandée** : environnement Alembic dédié aux paiements (table de version propre, métadonnées propres), tables **annexes** seulement, aucune colonne sur les tables existantes ; fail-closed si le schéma de paiement est absent ; coût : une ligne dans `entrypoint.sh` (décision M-1 du propriétaire).
- Le **lot 2 n'a besoin d'aucune migration**.
- Rétro-classification des données existantes par script en lecture seule par défaut, archive, rejouable, **sans modifier les tables existantes**.
- Migrations jouées uniquement sur bases jetables ; la production n'est jamais touchée par cette mission.

## 6. Les huit lots (ordre conservé ; lot 2 = priorité immédiate)

### 6.1 Graphe des dépendances réelles
```
L0 ─────────────────────────────────────────────────────────────┐ (données pour L3, L4, L5)
L2 ── autonome (aucune dépendance) ── à faire EN PREMIER ───────┤
L1 ──(décision M-1)── L3 ──┐                                    │
 │                         ├──▶ L5 ──(prestataire réel DEP-1)──▶ L6 ──▶ L7
 └─────────────── L4 ──────┘      (L4 : décisions partenaires P-*, devises CU-*)
```
| Lot | Dépend durement de | Dépend mollement de | Peut avancer en parallèle de |
|---|---|---|---|
| **L0** Audit et décisions | — | — | tous |
| **L2** Blocage du simulé en production | **rien** (aucune migration, aucune table) ; une décision : où tournent les démonstrations (§6.3) | L0 (chiffrer l'existant) | L0, L1 |
| **L1** Socle `app/payments/` dormant | décision **M-1** (environnement Alembic séparé) | L2 (même zone de code) | L0, L2 |
| **L3** Services sur l'intent | **L1** | L2 (filet qui reste jusqu'au lot 7) ; L0 (paramètres colis) | L4 |
| **L4** Partenaires | **L1** ; décisions P-1 à P-6 et CU-1, CU-6 | L0 (liste des partenaires) | L3 |
| **L5** Grand livre actif, retraits, libérations | **L1**, **L3** (les services émettent les `hold`) ; décisions colis C-1 à C-9 | L4 ; L0 (rétro-classification) | — |
| **L6** Remboursements réels, réconciliation quotidienne, RDC | **L5** et **prestataire réel (DEP-1)** ; décisions CU-2 à CU-5 | L4 | — |
| **L7** Clôture (retrait de l'ancien chemin) | **L3, L4, L5, L6** terminés, écarts résolus | — | — |

Corrections par rapport à la v1 : le lot 2 **ne dépend plus** du lot 1 ; le lot 4 **ne dépend plus** du lot 3 ; le lot 5 dépend du lot 3 (il faut des `hold` avant de calculer des soldes).

### 6.2 Principe commun à chaque lot
Chaque lot : branche dédiée, PR **non fusionnée**, aucun déploiement, rapport avec comptes de tests exacts (exécutés / non exécutés), `git diff --stat`, vérification navigateur aux 4 tailles pour toute interface, puis **point de validation écrit du propriétaire** avant le lot suivant. Retour arrière : annulation de la PR (aucune donnée de production n'est touchée par un lot).

### 6.3 Lot 2 — PRIORITÉ IMMÉDIATE : bloquer les paiements simulés en production

**Objectif** : fermer la faille « un paiement simulé confirme un service en production » avec le **plus petit changement possible**, sans nouvelle table ni migration, sans dépendre du socle.

**Contenu proposé (rien n'est fait)**
| # | Changement | Fichier(s) |
|---|---|---|
| a | En production, `charge()` ne renvoie **jamais** un succès simulé, **quelle que soit la configuration** (y compris un paramètre d'activation présent) : résultat `success=False, unavailable=True` avec message clair | `services/payments/gateway.py` (37-61, 77-78) |
| a2 | **(D-15)** Hors production, le simulé n'est utilisé que sur **activation explicite** ; sans activation, ou si l'environnement est inconnu, vide ou ambigu : refus propre. Aujourd'hui l'absence de clé **déclenche** la simulation (`config.py` 76-82) : ce comportement par défaut est **supprimé**. Le nom du paramètre est une **proposition documentaire** (§9.4) | `config.py` (paramètre d'activation ; le nom exact reste à valider), `gateway.py` |
| b | Montant ≤ 0 ou non numérique ⇒ jamais un succès | idem |
| c | Les cinq appels traduisent « indisponible » en **503** avec libération des ressources (déjà prévue par leur branche d'échec) | `shopping/routers/buyer.py` 54-58 ; `transport/routers/public.py` 123-127 ; `transport/cargo.py` 380-386 ; `lodging/routers/guest.py` 51-55 ; `routers/partners.py` 1081-1088 |
| d | **Partenaires : honnêteté de l'état** — un paiement `failed`/indisponible ne renvoie plus 201 et la page n'affiche plus « Paiement confirmé » (sans cela, le lot 2 ferait croire à tous les partenaires qu'ils ont payé : PA-4) | `partners.py` 1038-1088 ; site `pages/Payment.jsx` 248-249, 357 |
| e | Pas d'échec de démarrage en production sans clés (cela arrêterait toute l'API) : mode « paiements indisponibles » seulement | `config.py` : aucun changement bloquant |

**Hors lot 2** : **inventaire des fonds existants et rapport O1 (responsabilité de L0, lecture seule)**, grand livre, retraits (X-1 reste ouvert jusqu'au lot 5), intents, nouvelles tables, partenaires/accès, colis (libération), multidevise.
**Mesure opérationnelle associée (D-14 et D-14b, tranchées ; pas du code)** : tant que le lot 5 n'est pas livré, trois éléments **distincts** : (1) l'**inventaire des fonds** (rapport en lecture seule par bénéficiaire) est **à produire par L0 ; il n'existe pas encore** ; (2) la **procédure O1** (annexe soldes historiques §4) interdit le retrait des seuls montants non vérifiés sans bloquer arbitrairement les montants démontrés, mais **n'est applicable qu'avec le rapport, les responsables (DEP-9) et le seuil LB-5** ; (3) **O2**, évaluation sans implémentation. **Dans l'attente du rapport, la protection conservatoire D-14 reste applicable** : un retrait n'est validé que pour la part dont l'origine est démontrée par une pièce individuelle consignée ; à défaut, il est mis en attente avec motif (modalités à confirmer par vous). **O2** : évaluation de l'exposition seulement ; **aucune implémentation** n'est comprise dans le lot 2 ni autorisée par cette mission. Un rapport en lecture seule n'est **pas** un blocage technique : la protection repose sur la procédure et ses responsables (RK-17).

**Critères d'acceptation du lot 2**
| # | Critère | Vérification |
|---|---|---|
| L2-1 | En production sans clés, chacun des 5 flux répond 503 ; 0 commande/billet/colis/réservation payés ; ressources restituées ; 0 notification de succès | Test paramétré par flux (SQLite) |
| L2-2 | `charge()` ne renvoie jamais `success=True` avec `simulated=True` quand `is_production` est vrai (toutes les méthodes) | Test unitaire |
| L2-3 | Montants 0, négatifs, NaN ⇒ pas de succès | Test unitaire |
| L2-4 | Hors production, **avec activation explicite** (D-15), comportement de simulation inchangé (la démonstration fonctionne) ; **sans activation**, refus propre. Tout test existant qui repose sur la simulation par défaut est adapté **en activant explicitement** la simulation dans sa propre configuration de test ; un test H-Food ou H-Money qui en dépendrait ne serait **pas modifié** : arrêt et signalement | Tests existants + test dédié |
| L2-5 | Partenaires : paiement non réussi ⇒ erreur d'API (jamais 201) et aucune mention « Paiement confirmé » à l'écran | Test API + vitest + navigateur aux 4 tailles |
| L2-6 | L'API démarre en production sans clés | Test de configuration |
| L2-7 | Aucune migration, aucune table, aucune modification de H-Food/H-Money ; `git diff --stat` limité aux fichiers listés | Revue du diff |
| L2-8 | H-Learning inchangé (tests existants verts, décompte exact) | Suite complète |

**Tests** : unitaires passerelle ; matrice « production » des 5 flux ; vitest `Payment.jsx` ; régression complète fichier par fichier.
**Effet de bord (D-13, tranchée)** : après le lot 2, **toute démonstration qui tourne sur un environnement « production » cessera de simuler les paiements**. Les démonstrations tournent sur **staging/démonstration avec données fictives** ; le staging n'est **jamais** alimenté par une restauration de production non anonymisée (RK-15). Voir aussi RK-14 : la valeur par défaut de `environment` est « development » (échec ouvert), donc le lot 2 doit être **prouvé sur la valeur réelle de production par un test**, et la décision **D-15 (tranchée)** s'applique : simulations désactivées par défaut, activation explicite, refus absolu en production. **Conséquence** : un environnement de développement, d'intégration continue ou de démonstration qui simulait « automatiquement » doit désormais activer explicitement la simulation (RK-16).
**Point de validation** : rapport + PR + vérification que la production refuse bien le simulé sur une base jetable ; votre validation écrite avant le lot 1 ou 3.

### 6.4 Les autres lots (contenu, critères, tests, validation)

| Lot | Contenu | Critères d'acceptation (IDs) | Tests clés | Point de validation |
|---|---|---|---|---|
| **L0** Audit et décisions (lecture seule) | **Seul producteur du rapport O1** (inventaire des fonds par bénéficiaire : vérifié / non démontré / inconnu, ex-point f du lot 2, X-1) et du rapport d'évaluation O2 ; requêtes d'audit des données existantes (fonds simulés/non vérifiés, retraits déjà payés, partenaires abonnés, durées et valeurs des colis, offres sans devise) ; fixation des paramètres ; réponses aux décisions §9 | AC-21 | Aucun (lecture) | Rapport chiffré validé par vous |
| **L1** Socle dormant | `app/payments/` + environnement Alembic séparé + fournisseur simulé hors production ; **non branché** aux services | AC-09, 10, 11, 12, 13, 14, 15, 16, 30 ; MIG-1 à 7 ; FX-1, 3, 7 | Machine d'états, callbacks, idempotence, grand livre, migration up/down, tests H-Food inchangés | Code dormant revu ; confirmation que les tests H-Food passent sans modification |
| **L3** Services sur l'intent | Colis, Billets, Shopping, Logement : intents, gestionnaires, 202, attente/polling côté site ; **Colis : `deliver` ne libère plus** (fonds conservés en attendant L5, échec sûr) | AC-01 à 03, 17, 18, 19, 24 | Matrice production, concurrence PG, incertain, expiration colis, annonce à 0 | Parcours de bout en bout en recette simulée hors production |
| **L4** Partenaires | Octrois d'accès, bascule transitoire, activation payante liée au paiement confirmé, offres gratuites explicites, marché/devise des offres | AC-06, 07, 27 ; PT-1 à 9 ; FX-2, 6 | Bascule sans perte (comptage), paiement simulé, essai unique, autorisation admin | Liste des partenaires et conversions validée par vous |
| **L5** Grand livre actif | Écritures `T1` à `T7`, soldes en lecture du grand livre, retraits atomiques avec provenance, **libération des colis par fenêtre + preuves + litiges**, rétro-classification `LEGACY_UNVERIFIED` | AC-04, 05, 13, 25, 26, 28 ; CG-AC-1 à 10 ; FX-3, 8 | Invariants, retraits concurrents PG, libération unique, litiges | Revue des soldes existants reclassés ; paramètres de fenêtre fixés par vous |
| **L6** Remboursements et réconciliation | Remboursements réels via prestataire, réconciliation quotidienne, file d'écarts, ouverture du marché RDC/USD, alignement H-Learning | AC-08, 16 ; FX-4, 5 | Réconciliation, remboursements, écarts, USD | Recette prestataire réelle par vos soins (DEP-1) |
| **L7** Clôture | Retrait de l'ancien chemin `gateway.charge`, mode strict, revue finale, clôture du chantier paiements | AC-22, 23 (+ tous) | Régression complète, test d'architecture | Bilan final et votre clôture |

## 7. Dépendances (réelles) et risques

### 7.1 Dépendances externes
| # | Dépendance | Effet si absente |
|---|---|---|
| DEP-1 | Prestataire(s) réel(s) et compte marchand (Zambie ; RDC/USD), API statut/remboursement/relevé/versement | Aucune preuve réelle : la production reste « indisponible » ; L6 bloqué |
| DEP-2 | URL publique de webhook et secret (variables de production : jamais lues ni modifiées par moi) | Pas de confirmation asynchrone |
| DEP-3 | Ordonnanceur externe : **premier besoin réel en L5** (libération automatique des colis), puis L6 (réconciliation) ; L1 n'en a pas besoin, L3 peut évaluer à la demande (à confirmer) | Libérations et incertains résolus à la main |
| DEP-4 | Décision M-1 (environnement Alembic séparé, ligne dans `entrypoint.sh`) | L1 et tout ce qui suit bloqués |
| DEP-5 | Accès réseau sortant pour tester un prestataire | Contrats prestataire non exécutés par moi |
| DEP-6 | Avis juridique : détention de fonds clients, séquestre, change, versement (Zambie, RDC) | Risque réglementaire non évalué ici |
| DEP-7 | Prestataire SMS (confirmation destinataire des colis) | Preuve E-2 indisponible |
| DEP-8 | Données pour le rapport O1 et l'évaluation O2 : lecture seule des soldes, commandes, réservations, billets, retraits (copie ou accès en lecture fourni par vous ; aucune base de production touchée par moi) | Rapport O1 impossible ; procédure provisoire sans base chiffrée |
| DEP-9 | **Désignation par vous** des responsables de la procédure O1 (qui contrôle, qui valide, qui archive) | La procédure O1 reste inapplicable |

### 7.2 Risques
| # | Risque | Gravité | Atténuation |
|---|---|---|---|
| RK-1 | Cinq corrections incohérentes | Haute | Architecture unique, test d'architecture, lots séquencés |
| RK-2 | Le lot 2 arrête les démonstrations en « production » | Moyenne | Décision D-13 avant le lot ; environnement de démonstration non production |
| RK-3 | Coupure d'accès à de vrais partenaires | Haute | Bascule `legacy_transitional`, aucun retrait automatique |
| RK-4 | Client payé mais service refusé (callback tardif, incertain) | Haute | `uncertain`/`needs_review`, écarts, aucun échec automatique |
| RK-5 | Fonds simulés ou non vérifiés déjà retirés ou retirables | Moyenne (à chiffrer en L0) | Audit, `LEGACY_UNVERIFIED`, gel opérationnel des retraits jusqu'à L5 |
| RK-6 | Aucun prestataire réel : rien de prouvable en conditions réelles | Haute | Livraison avec simulé hors production ; recette par vous |
| RK-7 | Courses (retraits, confirmations, libérations) | Haute | CAS, verrous PG, tests de concurrence PG |
| RK-8 | Devises : offres existantes sans devise, RDC sans moyen de paiement codé | Moyenne | `unknown` ⇒ paiement refusé jusqu'à confirmation ; annexe devises |
| RK-9 | Deux environnements Alembic à exploiter | Moyenne | Un script d'entrée, tests MIG, plan de convergence |
| RK-10 | Colis : fenêtre trop courte ou trop longue (litiges vs trésorerie des agences) | Moyenne | Durées issues de données (L0), paramètres administrables, échec sûr |
| RK-11 | UX asynchrone du mobile money (attente de validation sur le téléphone) | Moyenne | Écran d'attente, polling, message d'incertitude |
| RK-12 | Journal d'audit admin reporté en P1 : validations de retraits non journalisées complètement | Moyenne | `processed_by_user_id`, provenance et preuve conservés dans `payout_settlement` |
| RK-13 | Régression sur les modules existants | Moyenne | Régression complète, H-Food/H-Money non touchés |
| RK-14 | `environment` vaut « development » par défaut : une production mal configurée **simule** (échec ouvert) | Haute | **D-15 tranchée** : activation explicite requise ; la valeur par défaut ne suffit jamais ; production = refus même avec activation ; échec sûr si configuration ambiguë ; test sur la valeur réelle de production (AC-35, AC-36) ; alerte A-9, A-12 |
| RK-15 | Staging alimenté par des données de production (fuite de données ; paiements réels ou simulés confondus) | Moyenne | Interdiction de restauration non anonymisée ; données fictives ; annexe Alembic §5 |
| RK-16 | Environnements de développement, CI et démonstration qui comptaient sur la simulation par défaut cessent de fonctionner tant que l'activation explicite n'est pas posée | Moyenne | Documenter l'activation par environnement ; adapter les tests concernés en lot 2 ; ne modifier aucun test H-Food/H-Money (arrêt et signalement) |
| RK-17 | **O1 n'est pas un blocage technique** : le gel avant le lot 5 repose sur la discipline humaine (oubli, erreur, retrait validé sans contrôle) | Haute | Responsables nommés, contrôle obligatoire avant chaque retrait, journal de décision, revue périodique ; évaluation O2 pour juger si un contrôle technique est nécessaire ; durée la plus courte possible |
| RK-18 | Le rapport O1 est incomplet ou périmé (objets sans `checkout_id`, colis) : un montant incertain est pris pour vérifié | Moyenne | Règle « le moins privilégié en cas de doute » : tout montant non démontré est classé non vérifié ; rapport daté, avec empreinte, relancé avant chaque série de validations |

## 8. Critères d'acceptation globaux (vérifiables)
| # | Critère | Vérification | Lot |
|---|---|---|---|
| AC-01 | R2 : en production sans clés, les 5 flux répondent 503 ; 0 service confirmé | Test paramétré ; SQL `count(*) where status in (paid, confirmed)` = 0 | L2, L3 |
| AC-02 | 0 notification de succès dans ces cas | Table des notifications vide ; 0 e-mail | L2, L3 |
| AC-03 | Ressources restituées après échec, **conservées** après incertain | Tests de disponibilité | L2 (échec), L3 (incertain) |
| AC-04 | R1 : solde alimenté uniquement par `SIMULATED`/`LEGACY_UNVERIFIED` ⇒ `retirables = 0` en tout environnement ; retrait ⇒ 422 | Tests wallet + retrait | L5 |
| AC-05 | Validation admin d'un retrait de provenance non `REAL` refusée techniquement | Test API admin | L5 |
| AC-06 | R3/R4 : partenaire avec offre payante, contrat signé, approbation, **sans paiement confirmé** ⇒ non abonné (hors octroi transitoire) | Test `my_billing` | L4 |
| AC-07 | Offre `free` explicite ⇒ accès ; offre à prix 0 non marquée ⇒ refus | Tests | L4 |
| AC-08 | R5 : un `uncertain` n'est jamais passé en `failed` ni remboursé par le code ; sortie seulement par prestataire ou `needs_review` | Tests d'état + recherche statique | L1, L6 |
| AC-09 | R6 : montants 0, négatif, NaN, arrondi à 0,00 refusés (entrée, service, contrainte) | Tests unitaires + contrainte | L1, L2 |
| AC-10 | Idempotence : même clé ⇒ un intent, un service, une transaction `T1`, y compris webhook doublé + polling concurrent | Tests PG | L1, L3 |
| AC-11 | Aucun intent `confirmed` sans `provider_reference` du prestataire et `proof_verified_at` ; ≠ référence interne | Contrainte + test | L1 |
| AC-12 | Le fournisseur simulé est impossible en production (construction et exécution) | Tests de configuration | L1, L2 |
| AC-13 | Séparation : service confirmé impossible sans intent confirmé ; `T2` impossible sans `T1` ; `retirables` jamais saisi | Tests + contraintes | L1, L5 |
| AC-14 | Test d'architecture : aucune écriture d'état « payé »/`escrow`/grand livre hors `app/payments/` ; aucun import de `app/money` | Test statique | L1, L7 |
| AC-15 | Callback : signature invalide rejetée ; rejeu sans effet ; callback après `failed` ⇒ écart, aucune activation | Tests | L1 |
| AC-16 | Réconciliation : un incertain confirmé active le service **une seule fois** ; un écart `paid_at_provider_not_confirmed` apparaît en file admin | Tests avec fournisseur de test | L1, L6 |
| AC-17 | Frontend : « Paiement confirmé » seulement si `confirmed` ; états attente/incertain/échec ; `Idempotency-Key` envoyé | vitest + navigateur 4 tailles | L2 (partenaires), L3 |
| AC-18 | Colis `pending_payment` expire selon l'état de l'intent ; aucun code de livraison avant confirmation | Tests Colis | L3 |
| AC-19 | Logement à prix 0 : aucune réservation payante directe ; flux « sur demande » | Test d'exécution (ferme LOG-2) | L3 |
| AC-20 | Migration sans perte : up/down/up de l'environnement paiements sur PG jetable ; comptages identiques | Tests de migration | L1 |
| AC-21 | Données existantes : aucune ligne supprimée ; rapport chiffré ; fonds existants classés `SIMULATED`/`LEGACY_UNVERIFIED` | Audit + comptages | L0, L5 |
| AC-22 | Régression : suite complète fichier par fichier, décompte exact ; **tests H-Food/H-Money sans modification de code ni de migration** | `run_tests.sh` | tous |
| AC-23 | Aucun `.env` lu ou commité, aucune variable ni base de production touchée, aucun déploiement, aucune fusion | Revue de diff + déclaration | tous |
| AC-24 | Indépendance des machines : le service ne peut pas écrire le grand livre ; le paiement ne peut pas écrire le statut métier hors gestionnaire | Test statique + tests d'événements | L1, L3 |
| AC-25 | Grand livre source de vérité : toute projection (`escrow_status`, solde, `paid_at`) écartée du grand livre ouvre un écart et **le grand livre prévaut** | Test de réconciliation | L5 |
| AC-26 | Espaces `REAL`/`SIMULATED`/`LEGACY_UNVERIFIED` étanches ; seule `REAL` alimente les retirables ; reclassement seulement par ajustement approuvé avec preuve | Tests d'invariants | L5 |
| AC-27 | Régime partenaires : PT-1 à PT-9 (annexe) | Tests de l'annexe | L4 |
| AC-28 | Colis : CG-AC-1 à 10 (annexe) | Tests de l'annexe | L3, L5 |
| AC-29 | Devises : FX-1 à FX-8 (annexe) | Tests de l'annexe | L1, L4, L6 |
| AC-30 | Migrations : MIG-1 à 7 (annexe) ; têtes principales inchangées | Tests de l'annexe | L1 |
| AC-31 | D-13 : production ⇒ 0 simulation (construction et exécution) ; configuration prestataire absente ⇒ refus propre 503 + alerte, API démarre ; staging ⇒ simulation permise, données fictives | Tests de configuration par environnement | L2 |
| AC-32 | D-14 : bénéficiaire avec fonds vérifiés + non démontrés ⇒ retirable = vérifiés, non démontrés isolés ; aucun solde repris en `REAL` automatiquement (LB-AC-1 à 10) | Tests de l'annexe | L0, L5 |
| AC-33 | Réconciliation : RC-AC-1 à 12 (annexe) ; un incertain n'est jamais payé ni échoué sans preuve suffisante | Tests de l'annexe | L1, L6 |
| AC-34 | Alembic indépendant : sauvegarde/restauration couvrent les deux tables de version ; schéma absent ⇒ paiements « indisponibles » (M-4) | Tests de l'annexe Alembic | L1 |
| AC-35 | **D-15 (activation)** : matrice environnement × activation × clés : **dev sans activation ⇒ refus** ; dev avec activation ⇒ simulation ; staging avec activation ⇒ simulation (données fictives) ; **production, avec ou sans activation ⇒ refus propre, 0 simulation, alerte A-9** ; environnement inconnu, vide, mal orthographié ou paramètre non booléen ⇒ refus ; la valeur par défaut de `environment` seule ⇒ refus | Test paramétré sur toute la matrice, y compris la valeur réelle de production | L2 |
| AC-36 | **D-15 (étanchéité)** : aucun chemin de code n'atteint le fournisseur simulé quand l'environnement est « production », quelle que soit la configuration ; construction et exécution | Test unitaire + recherche statique de tous les appels au chemin simulé | L1, L2 |
| AC-37 | **D-14b (O1)** : rapport lecture seule par bénéficiaire (vérifié / non démontré / inconnu), daté, avec empreinte ; aucune ligne modifiée (comptages et sommes identiques avant/après) ; **aucun reclassement automatique** d'un montant incertain en disponible ; procédure écrite avec responsables, contrôle avant chaque retrait et journal de décision ; un bénéficiaire ayant 100 vérifiés et 100 non démontrés peut retirer 100 (vérifié non bloqué), les 100 non démontrés sont refusés ou mis en attente avec motif consigné | Rapport d'essai sur jeu de données jetable ; revue de la procédure par vous ; LB-AC-1, 8, 9, 11 | L0 |
| AC-38 | **D-14b (O2)** : rapport d'évaluation de l'exposition (volume, nombre de bénéficiaires, risque de retrait indu, contrôle opérationnel possible, coût et risques d'une solution technique) livré ; **aucune implémentation O2** dans le dépôt sans validation écrite distincte | Revue du rapport ; `git diff --stat` sans fichier de retrait modifié | L0 |

## 9. Registre des décisions

**Lecture (mise à jour 30/11, registre du propriétaire)** : voir §9.2 et §9.6. « **Prise** » = validée explicitement par le propriétaire par écrit. « **En attente** » = proposition seulement. **Statuts au 30/11** : **Close** (décision tranchée, critère de clôture documentaire satisfait) ; **Principe validé, non clos** (validé, mais un paramètre, une information factuelle, un test, un contrat ou un plan manque) ; **Identifiant en conflit : arbitrage requis** (LB-6, RC-1, RC-2) ; **En attente** (inchangée, non citée : M-3, D-6, RC-7). Un principe validé n'est pas une preuve externe. **Aucune autorisation d'implémenter n'existe pour aucun lot.** **Aucune décision en attente n'est supposée approuvée** ; les recommandations ci-dessous ne valent pas autorisation.

### 9.1 Décisions prises
| Décision | Proposition | Risque | Recommandation | Statut |
|---|---|---|---|---|
| R1–R6 règles métier (simulé jamais retirable ni confirmant ; abonnement sans paiement refusé ; incertain ≠ échec ; montant ≤ 0 jamais payé) | §0 | — | Appliquer | **Prise** (08:03) |
| R7 machines indépendantes, grand livre source de vérité | §1 | Complexité | Appliquer | **Prise** (v2 validée comme base d'architecture) |
| R8 pas de libération immédiate des colis ; R9 aucune fusion Alembic, tests H-Food intacts ; R10 ZMW/USD par marché | §0 | — | Appliquer | **Prise** (08:14) |
| D-2 H-Money hors périmètre, aucun import | §1 | — | Copie indépendante du modèle | **Prise** |
| **D-13** Environnements : dev = simulations ; staging/démo = simulations avec données fictives ; **production = simulations interdites** ; configuration prestataire absente en production ⇒ refus de paiement propre | §0 R11 | Production mal configurée qui simule (RK-14) ; démonstrations sur « production » arrêtées (RK-2) ; staging alimenté par de vraies données (RK-15) | Test sur la valeur de production ; D-15 ; staging à données fictives | **Prise** (28/11 14h46) |
| **D-14** Gel conservateur des retraits d'origine non démontrée ; fonds ciblés et vérifiés non bloqués arbitrairement ; montants indéterminables isolés | §0 R12 ; annexe soldes historiques | Bloquer à tort des fonds réels ; laisser sortir des fonds fictifs | Modalité D-14b ci-dessous | **Prise** (28/11 14h46) |
| **D-14b** Application du gel : **O1** (rapport en lecture seule **à produire par L0**, procédure provisoire applicable avec DEP-9 et LB-5 ; **D-14 reste applicable dans l'attente**) ; **O2 après évaluation de l'exposition** (aucune implémentation dans cette mission) | §0 R13 ; annexe soldes historiques §4 | O1 sans blocage technique (RK-17) ; rapport incomplet (RK-18) | Appliquer O1 ; évaluer O2 | **Prise** (28/11 soir ; implémentation O2 : **non autorisée**) |
| **D-15** Simulations : désactivées par défaut ; activation explicite en dev et staging/démo (données fictives) ; **interdites en production même avec activation** ; configuration absente/incohérente/ambiguë ⇒ échec sûr ; la valeur par défaut de `environment` ne suffit jamais | §0 R14 ; §6.3 a, a2 | Environnements habitués à la simulation par défaut (RK-16) ; production mal configurée (RK-14) | Appliquer en lot 2 avec test sur la valeur de production | **Prise** (28/11 soir) |
| D-10 aucune fusion des têtes, aucun test H-Food modifié | annexe migrations | — | Appliquer | **Prise** |
| D-5 libération immédiate des colis refusée | annexe Colis | — | Fenêtre de contestation (C-1) | **Prise** (durées : C-1, en attente) |

### 9.2 Décisions en attente (aucune n'est présumée approuvée)
| # | Proposition | Risque | Recommandation | Statut |
|---|---|---|---|---|
| **M-1** | Environnement Alembic séparé `alembic_payments/` (une ligne dans `entrypoint.sh`) | Deux environnements à exploiter (RK-9) ; sans lui, L1 bloqué (DEP-4) | Oui (option 0) | **Principe validé (30/11), non clos** — validé : environnement Alembic Payments distinct (option 0) ; ligne `entrypoint.sh` = élément distinct du diff de L1 ; pas de fusion des historiques ; ouvert : l'élément distinct du diff de L1 n'existe pas avant L1 ; aucun fichier, script, migration ni configuration autorisé |
| M-2 | Emplacement et nom `alembic_payments/`, table `alembic_version_payments` | Collision de noms | Valider | **Close (30/11)** — validé : noms validés : `alembic_payments/`, `alembic_version_payments` (fixation documentaire) ; ouvert : création et déploiement non autorisés |
| M-3 | Convergence ultérieure vers un graphe unique | Dette durable si jamais planifiée | À planifier après clôture du P0 | **En attente** (inchangée ; non cité le 30/11) — validé : non cité dans le registre du 30/11 ; ouvert : convergence ultérieure : planifier ou jamais |
| M-4 | Schéma de paiement absent en production : paiements « indisponibles », le reste de l'API continue | Refuser le démarrage couperait toute l'API | Mode « indisponible » | **Principe validé (30/11), non clos** — validé : Payments indisponible si le schéma est absent ou non prêt ; reste de l'API actif lorsque sûr ; contrôle `payments_schema_ready` ; **M-4 n'est pas une séparation des accès à la base** ; ouvert : tests d'acceptation (AC-34) et vérification technique à réaliser plus tard |
| M-5 | Pooler de connexions utilisé au déploiement (verrou consultatif) | Verrou perdu en mode transaction | Répondre avant L1 | **Principe validé (30/11), non clos** — validé : information factuelle communiquée par le propriétaire : **Supabase Session Pooler, port 5432** (pas le Transaction Pooler 6543) ; ouvert : configuration réellement utilisée (Render/production) et compatibilité du verrou **non vérifiées** ; ce n'est pas une vérification indépendante |
| **P-1** | Date et durée de la revue transitoire des partenaires | Coupure ou laxisme prolongé | Durée courte fixée après liste L0 | **Principe validé (30/11), non clos** — validé : report validé : date et durée fixées après l'inventaire L0 et P-3/P-2 ; ouvert : date et durée |
| P-2 | À l'échéance : file « à décider » (ou coupure après préavis) | Coupure d'accès à de vrais partenaires (RK-3) | File « à décider », aucune coupure automatique | **Principe validé (30/11), non clos** — validé : file humaine pour cas incomplets ou incertains (« À examiner » dans les échanges ; « à décider » dans la matrice) ; aucun retrait ni désactivation automatique ; décision humaine motivée et tracée ; ouvert : terminologie à harmoniser |
| P-3 | Qui valide la liste et chaque conversion | Conversions injustifiées | Le propriétaire | **Principe validé (30/11), non clos** — validé : inventaire individuel, preuves, statut réel, nouvelles règles, traçabilité ; validation finale par le propriétaire ou un délégué désigné ; ouvert : identité d'un éventuel délégué |
| P-4 | Durée et périmètre de l'essai (aujourd'hui 7 jours) | Essais répétés | Essai unique, 7 jours | **Principe validé (30/11), non clos** — validé : essai provisoire de 7 jours, un seul essai par partenaire ; ouvert : confirmation finale après L0 (durée non définitive) |
| P-5 | Qui peut accorder une autorisation administrative | Accès sans paiement | Rôle restreint, motif obligatoire | **Principe validé (30/11), non clos** — validé : `admin_authorization` réservée à un rôle d'administration autorisé ; motif obligatoire ; limitée dans le temps ; traçabilité complète ; ouvert : rôles exacts, expirations, personnes habilitées |
| P-6 | Renouvellements : rappels manuels ou prélèvement | Expiration silencieuse | Rappels manuels d'abord (aucun prestataire réel) ; **prélèvement conditionné par D-11 et DEP-1** ; à clore avant l'autorisation de L6 | **Principe validé (30/11), non clos** — validé : renouvellement manuel avec rappels ; aucun prélèvement automatique ; aucun débit automatique autorisé ; ouvert : réévaluation future avec prestataire réel compatible |
| P-7 | **(identifiée par l'audit du 29/11)** Plans Standard/Pro et fonctions « Premium » du Partner Hub activés par un administrateur sans paiement : dans ou hors périmètre, et règle | Accès payant sans paiement confirmé (R3/R4 non couvertes pour ce module) | Soumettre ces activations à R3/R4 avec reprise transitoire ; à arbitrer ; **décision à prendre avant L4** ; **L4 sans prestataire réel** (interface indépendante) ; D-11 et DEP-1 **conditionnent seulement l'activation effective** d'un accès payant en production | **Principe validé (30/11), non clos** — validé : Partner Hub inclus dans la Mission 0.3 ; aucun nouvel accès payant sans paiement confirmé ; accès manuels existants conservés temporairement sous statut transitoire explicite, non preuve de paiement ; pas de retrait brutal ; ouvert : échéance de régularisation (après L0 et P-1/P-3/P-2) ; preuves de paiement et prestataire réel pour toute activation payante en production |
| **C-1** | Durées de contestation par catégorie/palier (après données L0) | Trop court : litiges ; trop long : trésorerie des agences (RK-10) | Aucune valeur par défaut ; rien libéré tant que non fixé | **Principe validé (30/11), non clos** — validé : fenêtres de contestation différenciées par paliers de valeur ; libération anticipée possible sous conditions ; ouvert : seuils et durées après L0, cohérents avec C-2b/C-3/C-8 |
| C-2 | **Intitulé général**, non une décision distincte : **C-2a** (L3) preuves collectées et stockées ; **C-2b** (L5) seuils de valeur et preuves conditionnant la libération financière | Fraude vs friction | Preuves E-1..E-6 par palier ; seuils après L0 | **Principe validé (30/11), non clos** — validé : intitulé parent : C-2a (collecte et stockage des preuves : ne libère aucun fonds) et C-2b (preuves et seuils avant toute libération financière) validés en principe ; ouvert : seuils exacts et grille détaillée de C-2b après L0 |
| C-3 | SLA de réponse de l'agence et délai de décision admin | Dossiers bloqués | À fixer après L0 | **Principe validé (30/11), non clos** — validé : SLA du premier retour de l'agence et délai de décision administrative ; escalade ; traçabilité ; ouvert : durées après L0, cohérentes avec C-1 |
| C-4 | Retour à l'expéditeur et frais | Litiges de coûts | À fixer | **Principe validé (30/11), non clos** — validé : frais de retour : agence si erreur de l'agence ; expéditeur si demande ou erreur de l'expéditeur ; répartition documentée si partagée ; examen administratif avant facturation si incertaine ; ouvert : montants exacts |
| C-5 | SMS au destinataire (coût, prestataire DEP-7) | Preuve E-2 indisponible | Oui si prestataire disponible | **Principe validé (30/11), non clos** — validé : e-mail canal principal ; SMS et WhatsApp facultatifs, jamais bloquants ; un message envoyé n'est pas une preuve de paiement ni de livraison (correspond aux « E-1 à E-3 » du registre) ; ouvert : fournisseur SMS (DEP-7) si retenu ; collision de nomenclature E-1..E-3 |
| C-6 | Géolocalisation de l'agent (consentement) | Vie privée | Optionnelle, avec consentement | **Principe validé (30/11), non clos** — validé : géolocalisation facultative avec consentement ; jamais prérequis à la libération ; ouvert : modalités du consentement |
| C-7 | Durée de conservation des photos | Vie privée / stockage | Courte, bornée | **Principe validé (30/11), non clos** — validé : durée de conservation des photos bornée ; ouvert : nombre de jours |
| C-8 | Libération anticipée : qui confirme | Fraude | Destinataire et expéditeur | **Principe validé (30/11), non clos** — validé : expéditeur et destinataire peuvent confirmer la libération anticipée (sous réserve d'harmonisation de la formulation source) ; ouvert : formulation exacte à vérifier ; aucune modalité supplémentaire déduite |
| C-9 | T_max d'absence de preuve | Fonds bloqués indéfiniment | Escalade humaine, jamais libération auto | **Principe validé (30/11), non clos** — validé : `T_max` déclenchant le traitement de l'absence de preuve ; ouvert : valeur après L0, cohérente avec C-3 |
| **CU-1** | Services ouverts par marché et calendrier | Ouverture prématurée de la RDC | Zambie d'abord | **Principe validé (30/11), non clos** — validé : étape A : architecture multi-marchés et champ marché sans ouvrir la RDC ; étape B : ouverture RDC seulement après prérequis réglementaires, opérationnels et partenaires ; aucun lancement autorisé ; ouvert : CU-1a/CU-1b non adoptés (CU-1 conservé) |
| CU-2 | Encaissement RDC (USD seul ou autre) | Moyen de paiement non codé (RK-8) | USD seul | **Principe validé (30/11), non clos** — validé : préférence : USD principal en RDC ; CDF possible si prestataire et règles le permettent ; montant, devise d'origine et taux conservés ; ouvert : acceptation réelle du CDF ; ne remplace pas l'avis de l'ancienne proposition « USD seul » : le propriétaire fait foi |
| CU-3 | Devise comptable de référence | Écarts de conversion ; rapports incohérents | Aucune devise imposée sans justification comptable et validation explicite (ZMW est le pivot d'affichage actuel, pas une décision comptable) | **Principe validé (30/11), non clos** — validé : USD comme devise de référence de gestion/consolidation proposée ; montants et devises d'origine (ZMW, USD) conservés ; soldes réels dans leur devise ; ne remplace pas les obligations locales ; ouvert : confirmation par un professionnel comptable (Zambie, RDC) requise |
| CU-4 | Source des taux et qui les saisit | Taux erronés | Table propre `payment_fx_rate`, saisie par rôle restreint | **Principe validé (30/11), non clos** — validé : source de taux identifiable ; taux, date/heure, source et validateur conservés ; jamais modifié rétroactivement ; ouvert : sources exactes et responsables |
| CU-5 | Règlement des bénéficiaires congolais en USD : canal | Réglementaire | Après avis DEP-6 | **Principe validé (30/11), non clos** — validé : canal définitif non choisi ; architecture ouverte à un prestataire autorisé ; aucun paiement réel en RDC avant validations ; cohérent avec D-9 ; ouvert : disponibilité, conditions et conformité en RDC |
| CU-6 | Devise historique des offres partenaires existantes | Offres sans devise | `unknown` ⇒ refus jusqu'à confirmation | **Principe validé (30/11), non clos** — validé : devise historique jamais supposée ; `unknown` ; paiement bloqué jusqu'à confirmation par un administrateur ; traçabilité (L0/P-3/P-7) ; ouvert : — |
| CU-7 | Traitement fiscal et réglementaire | Hors périmètre | Avis juridique (DEP-6) | **Principe validé (30/11), non clos** — validé : méthode : le prestataire de paiement est le premier interlocuteur ; Hcompany identifie ses obligations ; professionnel indépendant si incertitude importante ou obligation légale ; démarche proportionnée ; ouvert : avis éventuels ; aucune ouverture RDC avant validations |
| LB-1..LB-7 | Comptes de démonstration ; source des relevés ; communication aux bénéficiaires ; retraits déjà versés ; double approbation ; annulation des soldes simulés ; date de bascule (annexe soldes) | Exposition financière ; bénéficiaires trompés | Voir annexe | **Principes validés (30/11), non clos** pour LB-1 à LB-5 et LB-7 (voir matrice) ; **LB-6 : identifiant en conflit** (annulation des soldes simulés / fenêtre de réclamation des bénéficiaires, contenus non fusionnés) |
| RC-1..RC-7 | Barème d'interrogation ; seuils d'alerte et `T_max` ; double approbation ; `T_hold_max` ; canaux d'alerte ; sémantique « introuvable » ; RPO/RTO | Écarts non résolus ; ressources bloquées | Valeurs proposées dans l'annexe | **Principes validés (30/11), non clos** pour RC-3 à RC-6 ; **RC-1 et RC-2 : identifiants en conflit** (barème d'interrogation / remboursements ; seuils d'alerte et `T_max` / doublons, contenus non fusionnés) ; **RC-7 non cité, en attente** |
| D-3 | Ordonnanceur externe (besoin réel : L5, puis L6 ; ni L1 ni, à confirmer, L3) | Libérations et reprises non exécutées (DEP-3) | Choisir **avant L5** | **Principe validé (30/11), non clos** — validé : méthode : ordonnanceur adapté, testé hors production, sans exécution en double, journalisé, respectant les conditions de libération ; destiné à L5 et L6 ; aucun traitement réel sans autorisation distincte ; ouvert : fournisseur exact |
| D-6 | Logement « sur demande » | Réservation payante à 0 | Flux « demander un prix » | **En attente** (inchangée ; non cité le 30/11) — validé : non cité dans le registre du 30/11 ; ouvert : logement « sur demande » |
| D-9 | **Confirmer l'exclusion de l'automatisation des versements** de la Mission 0.3 ; régime **manuel avec preuve** conservé ; automatisation future hors mission (conditionnelle à D-11, CU-5, CU-7) | Blanc dans le registre si non confirmée | Confirmer avant L5, sans dépendance à D-11, CU-5 ni CU-7 | **Close (30/11)** — validé : versements automatisés exclus de la Mission 0.3 ; versements manuels avec preuve et leurs contrôles conservés ; automatisation = mission future distincte ; ouvert : — |
| D-11 | Choix du prestataire de paiement | Aucune preuve réelle (DEP-1) | À fixer par le propriétaire | **Principe validé (30/11), non clos** — validé : orientation : pawaPay candidat prioritaire en Zambie ; RDC : pawaPay si couverture confirmée, sinon second prestataire ; interface commune multi-prestataires ; ouvert : **non clos techniquement** : contrat réel et accès sandbox absents ; couverture, licences, remboursements, relevés, devises, API à vérifier ; aucun paiement réel ni L6 |
| D-12 | Recette en conditions réelles | Non prouvé sans elle | Par le propriétaire, L6 | **Principe validé (30/11), non clos** — validé : méthode : Hcompany pilote la recette après les tests sandbox ; plan écrit (réussis, échoués, incertains, remboursements, réconciliation) avant toute activation réelle ; aucun test en fonds réels autorisé ; ouvert : plan écrit ; dépend de D-11/DEP-1 et DEP-5 |

### 9.3 Ce qui est requis avant tout lot
La **matrice de clôture** (`PAYMENTS_0_3_DECISION_CLOSURE_MATRIX.md`) détaille chaque décision ouverte (proposition, alternatives, risque, dépendances, échéance, critère de clôture) ; elle ne décide rien.

Votre **validation écrite** pour chaque lot. Le **lot 2 n'est pas commencé** : D-13, D-14, D-14b et D-15 sont tranchées, mais **aucun lot ne démarre sans autorisation écrite**, et **O2 n'est pas autorisé à l'implémentation**.

### 9.4 Fiches des décisions D-13, D-14, D-14b, D-15
| | **D-13 Environnements** | **D-14 Gel conservatoire** | **D-14b Application du gel** | **D-15 Activation des simulations** |
|---|---|---|---|---|
| **Choix retenu** | Dev : simulations ; staging/démo : simulations, données fictives ; production : simulations interdites ; prestataire absent en production ⇒ refus propre | Geler de façon conservatrice les retraits d'origine non démontrée ; ne pas bloquer arbitrairement les fonds ciblés et vérifiés ; isoler les montants indéterminables | **O1** (rapport par L0 ; procédure applicable avec DEP-9 et LB-5 ; D-14 applicable dans l'attente) ; **O2 : évaluation de l'exposition** seulement | Simulations désactivées par défaut ; activation explicite ; refus absolu en production ; échec sûr en cas d'ambiguïté |
| **Justification** | Un paiement simulé ne doit jamais confirmer un service réel ni créer de fonds retirables | Protéger contre le retrait de fonds fictifs sans pénaliser des fonds réels prouvés | Obtenir une protection sans code (D-14 applicable sans attendre, procédure O1 dès que le rapport existe) ; ne décider un contrôle technique qu'après avoir chiffré l'exposition | La valeur par défaut `environment = development` est un échec ouvert ; la sécurité ne doit pas dépendre d'un oubli |
| **Conséquences opérationnelles** | Démonstrations sur staging ; staging jamais restauré depuis la production sans anonymisation | Soldes présentés en vérifié / en vérification / simulé ; retraits partiels possibles | Une fois le rapport de L0 disponible : rapport lecture seule avant chaque validation ; responsables nommés (DEP-9) ; journal des décisions ; données de lecture (DEP-8). **Avant** : D-14 applicable, sans inventaire supposé | Dev/CI/démo doivent activer explicitement la simulation (RK-16) ; production : alerte A-9 si tentative |
| **Conséquences techniques** | Lot 2 : refus 503 propre en production sans clés ; l'API démarre | Aucune au lot 2 ; grand livre `REAL`/`SIMULATED`/`LEGACY_UNVERIFIED` au lot 5 | Aucune (documentaire) ; O2 si décidé plus tard : changement de code séparé, validé par écrit | Lot 2 : suppression du déclenchement par absence de clé ; paramètre d'activation ; test de matrice |
| **Limites** | « Données fictives » en staging n'est pas vérifiable par le code : repose sur la procédure et la séparation des bases (RK-15) | Le ciblage par objet est impossible pour les colis et les objets sans `checkout_id` : isolés en bloc | Un rapport n'est **pas** un blocage technique (RK-17) ; fiabilité limitée par la qualité des données (RK-18) | Le nom du paramètre n'est **pas** fixé (proposition : `payments_simulation_enabled`, booléen, défaut faux — à vérifier avec l'architecture existante) ; une valeur d'`environment` nouvelle (ex. staging) reste à définir |
| **Statut** | Prise | Prise | Prise ; **O2 = évaluation seulement (confirmé le 30/11, `O2-IMPL` principe validé, non clos)** ; implémentation **non autorisée** | Prise ; **nom du paramètre tranché le 30/11 : `payments_simulation_enabled`, booléen, défaut `false` (`D-15-NOM` close)** |
| **Critères de vérification** | AC-31 | AC-32 ; LB-AC-1 à 10 | AC-37, AC-38 ; LB-AC-11, 12 | AC-35, AC-36 ; alertes A-9, A-10, A-12 |

**Cohérence** : D-15 précise D-13 sans l'affaiblir (D-13 : production interdite ; D-15 : même avec paramètre d'activation). D-14b applique D-14 sans blocage arbitraire. AC-31 et AC-32 restent inchangés ; AC-35 à AC-38 les complètent. Dans AC-31, « simulation permise » (dev, staging) s'entend **sous activation explicite** (AC-35).

### 9.5 Traçabilité décision → exigences
| Décision | Règle | Critères | Risques | Dépendances | Annexes |
|---|---|---|---|---|---|
| D-13 | R11 | AC-31 | RK-2, RK-14, RK-15 | — | Alembic §5, soldes §5, réconciliation (A-9, A-10) |
| D-14 | R12 | AC-32 | RK-5, RK-12 | DEP-1 (relevés) | Soldes historiques |
| D-14b | R13 | AC-37, AC-38 | RK-5, RK-17, RK-18 | DEP-8, DEP-9 | Soldes historiques §4 |
| D-15 | R14 | AC-35, AC-36 (+ AC-31) | RK-14, RK-16 | — | Réconciliation (A-9, A-10, A-12) |

### 9.6 Principes transverses du registre du 30/11 (SEC, OPS, DATA, API, TEST, MIG, DOC)
Validés **en principe** par le propriétaire ; aucune valeur, aucun outil, aucun seuil, aucune autorisation d'implémenter. Non classés (classe à arbitrer). **MIG-1 à MIG-5** (principes) coexistent avec **MIG-1 à MIG-7** (critères d'acceptation de l'annexe migrations) : collision de nomenclature, aucun n'est renommé.
| # | Principe | Statut | Ouvert |
|---|---|---|---|
| **SEC-1** | Accès et rôles (moindre privilège, authentification renforcée, traçabilité, révocation) | Principe validé, non clos | rôles et mécanismes exacts |
| **SEC-2** | Secrets (jamais dans le code, séparés test/production, rotation) | Principe validé, non clos | outils et méthodes |
| **SEC-3** | Protection des données (minimisation, chiffrement, conservation légale) | Principe validé, non clos | durées et détails réglementaires |
| **SEC-4** | Sauvegardes (chiffrées, restauration testée ; ne prouve pas la validité financière) | Principe validé, non clos | fréquence, rétention, objectifs de reprise |
| **SEC-5** | Journaux d'audit (acteur, date, action, résultat, motif ; jamais de secrets) | Principe validé, non clos | rétention et accès |
| **SEC-6** | Incidents de sécurité (gravité, escalade, preuves, communication) | Principe validé, non clos | niveaux, délais, responsables |
| **OPS-1** | Environnements séparés (dev, staging fictif/anonymisé, production isolée) | Principe validé, non clos | — |
| **OPS-2** | Déploiement (revue, staging, retour arrière, santé) | Principe validé, non clos | responsabilités et processus |
| **OPS-3** | Supervision opérationnelle (une alerte ne déclenche jamais un mouvement de fonds) | Principe validé, non clos | outils, seuils, délais |
| **OPS-4** | Continuité de service (mode dégradé sûr) | Principe validé, non clos | priorités et objectifs chiffrés |
| **OPS-5** | Traitements planifiés (cohérent avec D-3) | Principe validé, non clos | ordonnanceur exact |
| **OPS-6** | Gestion des erreurs (réessais bornés, pas de répétition financière) | Principe validé, non clos | limites et délais |
| **DATA-1** | Intégrité (transactions, pas de correction silencieuse) | Principe validé, non clos | contraintes exactes |
| **DATA-2** | Historique financier (écritures correctives, jamais de suppression) | Principe validé, non clos | détails comptables et durées (professionnel Zambie/RDC) |
| **DATA-3** | Données multidevises (cohérent avec CU-3 ; aucune ouverture RDC) | Principe validé, non clos | sources et modalités |
| **DATA-4** | Identifiants (internes vs prestataire, sans collision) | Principe validé, non clos | format exact |
| **DATA-5** | Réconciliation (écarts en analyse jusqu'à décision) | Principe validé, non clos | fréquence et formats selon DEP-1 |
| **DATA-6** | Archivage et suppression (jamais pour masquer l'historique) | Principe validé, non clos | durées exactes |
| **API-1** | Contrats API (versionnés, entrées validées) | Principe validé, non clos | conventions |
| **API-2** | Idempotence des opérations financières | Principe validé, non clos | durée de conservation et règles |
| **API-3** | Webhooks et sécurité (un webhook non vérifié n'est pas une preuve) | Principe validé, non clos | mécanisme selon DEP-1 |
| **API-4** | Limitation de débit | Principe validé, non clos | seuils et durées |
| **API-5** | Documentation et tests de contrat | Principe validé, non clos | outils et scénarios |
| **TEST-1** | Stratégie de tests (fictifs, simulé/sandbox) | Principe validé, non clos | outils, couverture, seuils |
| **TEST-2** | Scénarios financiers | Principe validé, non clos | critères détaillés |
| **TEST-3** | Tests de sécurité (environnement autorisé) | Principe validé, non clos | outils et critères |
| **TEST-4** | Charge et performance (hors production) | Principe validé, non clos | volumes et objectifs |
| **TEST-5** | Porte de préproduction (ne vaut pas autorisation de déploiement) | Principe validé, non clos | seuils et approbateurs |
| **MIG-1** | Préparation des migrations (aucune migration autorisée) | Principe validé, non clos | — |
| **MIG-2** | Compatibilité progressive (aucune migration autorisée) | Principe validé, non clos | — |
| **MIG-3** | Contrôle de l'état des migrations (cohérent avec `payments_schema_ready`, M-4) | Principe validé, non clos | aucune configuration ni activation autorisée |
| **MIG-4** | Concurrence des migrations (verrou de session ; M-5 : Session Pooler 5432) | Principe validé, non clos | compatibilité réelle du verrou à vérifier |
| **MIG-5** | Vérification du schéma (non destructive) | Principe validé, non clos | aucune modification de base autorisée |
| **DOC-1** | Documentation technique synchronisée avec les décisions et l'implémentation autorisée | Principe validé, non clos | — |
| **DOC-2** | Registre central unique, statuts distincts | Principe validé, non clos | — |
| **DOC-3** | Historique des modifications documentaires | Principe validé, non clos | conventions de versionnement à formaliser |
| **DOC-4** | Validation finale : revue croisée, matrice finale, présentation au propriétaire | Principe validé, non clos | **revue non effectuée** ; ne déclare pas la documentation prête |

### 9.7 Collisions d'identifiants (non résolues)
| Identifiant | Contenu A | Contenu B | Traitement |
|---|---|---|---|
| LB-6 | Annulation des soldes simulés (blueprint, matrice) | Fenêtre de réclamation des bénéficiaires (échanges) | Non fusionnés ; arbitrage requis |
| RC-1 | Barème des interrogations de statut | Remboursements | idem |
| RC-2 | Seuils d'alerte et `T_max` d'un paiement incertain | Paiements en doublon | idem |
| E-1..E-3 | Preuves de livraison (annexe Colis, E-1..E-6) | Canaux de notification (registre ; contenu rattaché à C-5) | Non fusionnés |
| MIG-1..MIG-5 | Critères d'acceptation (annexe migrations, MIG-1..7) | Principes de gouvernance des migrations | Non fusionnés |

## 10. Contraintes respectées dans ce document
Aucun code, aucune migration, aucune configuration, aucun test modifiant des données (l'analyse du graphe Alembic a utilisé l'API de lecture sans base), aucun déploiement, aucune fusion. H-Food et H-Money non touchés. Le P1 n'est pas commencé. **Aucun lot ne démarre sans votre validation écrite.**
