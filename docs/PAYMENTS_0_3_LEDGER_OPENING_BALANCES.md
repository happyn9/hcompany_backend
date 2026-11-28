# Mission 0.3 — Stratégie de migration comptable des soldes historiques

**Statut : proposition (28/11/2026). Aucun code, aucune migration, aucun chiffre de production (la production n'est pas consultée).**
Règle directrice : **aucune reprise automatique de solde sans justification.** Aucune écriture d'ouverture ne peut créer de fonds retirables. Le gel conservatoire décidé (D-14) est **ciblé** : les fonds dont l'origine est démontrée ne sont pas bloqués ; ceux dont l'origine ne peut pas être établie restent **isolés** jusqu'à réconciliation.

## 1. Où se trouvent aujourd'hui les soldes (code relu)

| Service | Montants bénéficiaire | État de séquestre | Retraits | Indice de provenance |
|---|---|---|---|---|
| Shopping | `ShopOrder.seller_net` | `escrow_status` ∈ `none/held/released/refunded` | `ShopPayout` : `amount`, `status` (`requested/paid/rejected`), `admin_note`, `processed_at` | `CheckoutGroup.simulated` (défaut **`True`**) et `provider_reference`, via `ShopOrder.group_id` (`shopping/models.py` 177-178, 189) |
| Billets | `TransportBooking.operator_net` | idem | `TransportPayout` (mêmes champs) | `TransportCheckout.simulated` (défaut `True`), `provider_reference`, via `checkout_id` **nullable** (`transport/models.py` 97-98, 111) |
| Colis | `CargoBooking.operator_net` (agrège dans le portefeuille transport par `cargo_wallet`) | idem | via `TransportPayout` | **Aucun** (`payment_reference` = notre référence interne) |
| Logement | `Booking.host_net` | idem | `LodgePayout` (mêmes champs) | `LodgeCheckout.simulated` (défaut `True`), `provider_reference`, via `checkout_id` **nullable** (`lodging/models.py` 136-137, 150) |
| Partenaires | Pas de bénéficiaire (la plateforme encaisse) | — | — | `Payment` : aucun marqueur |

Formule actuelle du solde retirable : `libérés − retraits (demandés ou payés)` dans les trois `wallet()`.
**Constats qui structurent la migration** : (1) `simulated` vaut `True` par défaut, donc un défaut de renseignement est conservateur ; (2) Colis et Partenaires n'ont aucun marqueur ; (3) `checkout_id` nul = origine inconnue ; (4) les retraits n'ont **ni référence de versement ni identifiant d'administrateur** : un retrait « payé » n'est prouvé que par une note libre.
Ce qu'on ignore : si un vrai prestataire a **jamais** été utilisé en production (donc s'il existe des fonds vérifiables). L'audit du lot 0 le dira.

## 2. Principes
1. **Aucune reprise automatique** : chaque montant est repris dans un espace comptable qui dépend de sa **preuve**, jamais de son existence.
2. **Trois espaces étanches** (blueprint §1.2) : `REAL` (preuve du prestataire), `SIMULATED`, `LEGACY_UNVERIFIED`. **Les écritures d'ouverture n'écrivent jamais dans `REAL`** ; l'entrée dans `REAL` exige une preuve (§6).
3. **Les fonds retirables se calculent sur `REAL` uniquement** : aucune écriture d'ouverture ne peut donc en créer.
4. **Immuabilité** : instantané de départ daté et haché ; écritures liées à son empreinte.
5. **Rien n'est supprimé** : lignes existantes intactes ; ce qui est écarté est constaté par écritures, jamais par effacement.
6. **Double contrôle** : toute reclassification vers `REAL` est approuvée par une personne différente du demandeur.

## 3. Pipeline

### E1 — Identification des soldes existants (lecture seule)
Script d'inventaire (modèle `scripts/lessonprogress_uniqueness.py` : lecture par défaut, URL en argument, rejouable). Pour chaque bénéficiaire et chaque service : objets avec montant net, état de séquestre, retraits par statut. Sortie : fichier d'instantané immuable avec totaux de contrôle (nombre d'objets, somme par état, somme par devise), empreinte SHA-256, horodatage. Aucune écriture dans la base.

### E2 — Vérification de la provenance (classification)
| Classe | Définition | Espace |
|---|---|---|
| **V — vérifiable** | `simulated = false`, `provider_reference` non nul, et correspondance exacte avec une transaction du prestataire (E3) | `REAL` **seulement après E3 réussi** et approbation |
| **S — simulé** | `simulated = true` explicite | `SIMULATED` |
| **U — inconnu** | Aucun marqueur (Colis, Partenaires), `checkout_id` nul, ou `simulated = false` sans correspondance prestataire | `LEGACY_UNVERIFIED` |
| **D — démonstration** | Comptes de démonstration/test **désignés par le propriétaire** | `SIMULATED` (jamais dû à quiconque) |
Un doute classe toujours dans l'espace **le moins privilégié**.

### E3 — Réconciliation avec les transactions des prestataires
Entrées : relevés ou export de transactions du prestataire (API ou fichier) sur la période concernée. Appariement par `provider_reference` + montant + devise + date. Résultats : `apparié` ; `montant_divergent` ; `absent_chez_le_prestataire` ; `doublon`. **Seul un appariement exact** peut proposer la classe V. S'il n'existe aucun relevé (aucun vrai prestataire utilisé), V est vide et tout reste S/U : **résultat attendu, pas une erreur**.

### E4 — Traitement des soldes non vérifiables (S et U)
| Sort | Condition | Effet comptable |
|---|---|---|
| **Isolés** (par défaut) | Aucune preuve | Restent dans `LEGACY_UNVERIFIED`/`SIMULATED` ; affichés au bénéficiaire comme « en vérification », **jamais retirables** |
| **Justifiés** | Preuve apportée (relevé prestataire, justificatif de versement, décision admin motivée) | Écriture d'ajustement `T7` vers `REAL`, approuvée par un tiers, preuve jointe |
| **Annulés** | Montant simulé, sans dette réelle | Constat dans `SIMULATED` ; le bénéficiaire est informé ; rien n'est effacé |
| **Contestés** | Litige avec le bénéficiaire | Dossier de litige ; reste isolé |
Retraits **déjà `paid`** pour des fonds S/U : consignés en `DISBURSED` hors `REAL` (informatif) ; **liste d'exposition** produite pour le propriétaire ; **aucune action de recouvrement automatique** (décision LB-4). Retraits **`requested`** liés à S/U : restent en attente, marqués « origine non démontrée », notifiés sans accuser.

### E5 — Écritures d'ouverture du grand livre
- **Quand** : à la date de bascule (décision LB-7), lot 5, jamais avant l'instantané E1 validé.
- **Forme** : transactions `OPENING` à double entrée, dans les **seuls** espaces `LEGACY_UNVERIFIED`/`SIMULATED`, équilibrées par un compte technique de contrepartie `OPENING_EQUITY_LEGACY` (qui n'existe pas dans `REAL`).
- **Traçabilité** : chaque écriture porte l'empreinte de l'instantané, le service, l'objet (`service`, `subject_id`), la classe de provenance et l'identifiant de justification.
- **Idempotence** : unicité `(snapshot_hash, service, subject_id, type)` ; rejouer ne crée rien.
- **Exemple illustratif (valeurs inventées, pas des données)** : une commande `released` de 100 ; deux retraits, 40 `paid` et 30 `requested`. Ouverture en espace `LEGACY_UNVERIFIED` : `PAYABLE` 30, `PAYOUT_PENDING` 30, `DISBURSED` 40. **Retirable dans `REAL` : 0.** Contrôle : 30 + 30 + 40 = 100.

### E6 — Contrôles empêchant la création artificielle de fonds retirables

| # | Contrôle | Mécanisme |
|---|---|---|
| K-1 | Aucune écriture d'ouverture dans `REAL` | Test statique + contrainte applicative + requête de contrôle |
| K-2 | Loi de conservation par devise : `Σ REAL (ESCROW + PAYABLE + PAYOUT_PENDING + DISBURSED + COMMISSION) = Σ REAL PROVIDER_CLEARING` | Contrôle quotidien ; écart ⇒ alerte critique |
| K-3 | Tout crédit `REAL` remonte à un intent `confirmed` avec preuve prestataire | Contrôle d'intégrité quotidien |
| K-4 | Reclassification vers `REAL` : preuve jointe + approbateur ≠ demandeur + journal | Contrôle applicatif ; test |
| K-5 | Totaux de contrôle : Σ écritures d'ouverture = Σ instantané, au centime, par service et par devise | Rapport de dry-run bloquant |
| K-6 | `--apply` refusé sans le hash de l'instantané validé passé en argument | Contrôle du script |
| K-7 | Dry-run obligatoire avant application ; rapport validé par le propriétaire | Procédure |
| K-8 | Sauvegarde/archivée des lignes concernées avant écriture ; rejouable | Archive |
| K-9 | Test de propriété : aucune suite d'appels d'API ne peut augmenter `retirables` sans intent confirmé | Tests |
| K-10 | Séparation des devises : aucune somme entre devises | Test d'invariants |

## 4. Gel conservatoire ciblé (D-14)
- **Principe** : la partie **démontrée** du solde reste retirable ; la partie non démontrée est **isolée**. Un solde se présente en trois lignes : **vérifié** / **en vérification** / **simulé** (+ **versé**).
- **Avant le grand livre (lots 0 à 4)** : le ciblage est possible pour Shopping, Billets et Logement (marqueur `simulated` par commande/réservation via le lien checkout) ; il est **impossible** pour Colis et pour tout objet sans `checkout_id` : leur part est **isolée en bloc**. Il n'y a **pas** d'arrêt global des retraits : un bénéficiaire dont la part vérifiée est démontrée garde accès à cette part.
- **Modalité d'application avant le lot 5 — non décidée (D-14b)** :
  - **O1 — opérationnelle** : l'administrateur utilise le rapport d'audit en lecture seule (par bénéficiaire : vérifié / non démontré / inconnu) avant chaque validation de retrait ; il refuse ou met en attente la part non démontrée. Aucun code.
  - **O2 — garde technique minimale** : dans les trois `request_payout`, le solde disponible n'inclut que les objets dont l'origine est démontrée. C'est un **changement de code**, à valider séparément ; il ne fait pas partie du lot 2 tant que vous ne l'avez pas décidé.
- **Hypothèse à confirmer par le lot 0** : si aucun vrai prestataire n'a jamais été utilisé en production, la part vérifiée est nulle et tout est isolé ; le ciblage ne bloque alors « arbitrairement » aucun fonds vérifié car il n'y en a pas.
- **Réconciliation** : l'isolement dure jusqu'à E3/E4 ; sortie par justification ou annulation, jamais par expiration.

## 5. Cas particuliers
| Cas | Traitement |
|---|---|
| Colis libérés immédiatement par le passé | Classe U (aucun marqueur) ; `LEGACY_UNVERIFIED` |
| Partenaires : paiements `completed` | Pas de solde bénéficiaire ; mémo de revenus `LEGACY_UNVERIFIED` non comptabilisé comme revenu réel |
| `checkout_id` nul | Classe U |
| Montants à 0 (offres/logements « sur demande ») | Aucun solde ; aucune écriture |
| Devise inconnue | Isolée (`unknown`) tant qu'elle n'est pas confirmée (annexe devises) |
| Données de staging/démonstration | Jamais reprises dans la production ; staging = données fictives (D-13) |

## 6. Critères d'acceptation
| # | Critère | Vérification |
|---|---|---|
| LB-AC-1 | L'inventaire (E1) est en lecture seule : aucune ligne modifiée (comptages et sommes de contrôle identiques avant/après) | Test |
| LB-AC-2 | Les écritures d'ouverture ne touchent **jamais** `REAL` ; après ouverture `retirables(REAL) = 0` sauf montants justifiés | Test d'invariants |
| LB-AC-3 | Σ ouverture = Σ instantané, au centime, par service et par devise ; sinon l'application est refusée | Test |
| LB-AC-4 | Ouverture idempotente : une 2ᵉ exécution ne crée aucune écriture | Test |
| LB-AC-5 | `--apply` sans hash d'instantané validé est refusé ; dry-run produit un rapport sans écriture | Test |
| LB-AC-6 | Reclassification vers `REAL` impossible sans preuve et sans approbateur différent | Test |
| LB-AC-7 | Loi de conservation (K-2) vérifiée sur un jeu mélangeant vérifié + simulé + inconnu | Test |
| LB-AC-8 | Gel ciblé : sur un bénéficiaire ayant 100 vérifiés et 100 non démontrés, `retirables = 100` et 100 sont isolés (vérifié non bloqué) | Test |
| LB-AC-9 | Aucun solde n'est repris en `REAL` automatiquement (recherche de tout chemin de code) | Test statique |
| LB-AC-10 | Retraits `paid` historiques liés à S/U : liste d'exposition produite, aucune action automatique | Test |

## 7. Dépendances et risques
Dépend du grand livre (lot 1), des services branchés (lot 3), de l'audit (lot 0) ; relevés prestataire (DEP-1) ; **risque** : des bénéficiaires croient détenir des fonds réels (communication à prévoir, LB-3) ; **risque** : argent réel déjà versé pour des paiements fictifs (exposition, LB-4) ; **risque** : classification erronée vers un espace trop favorable (atténué par « le moins privilégié en cas de doute » et la double approbation).

## 8. Décisions attendues (registre §9 du blueprint)
LB-1 liste des comptes de démonstration/test (classe D) ; LB-2 source des relevés prestataire ; LB-3 communication aux bénéficiaires ; LB-4 traitement des retraits déjà versés contre des fonds non démontrés ; LB-5 seuil et approbateurs de la double approbation ; LB-6 politique d'annulation des soldes simulés ; LB-7 date de bascule ; **D-14b** modalité du gel avant le lot 5 (O1 ou O2).
