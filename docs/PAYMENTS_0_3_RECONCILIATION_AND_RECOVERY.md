# Mission 0.3 — Réconciliation et reprise des paiements (annexe du blueprint v2.1)

**Statut : PROPOSITION documentaire du 28/11/2026. Aucun code, aucune migration, aucune configuration, aucun déploiement, aucune fusion.** H-Food et H-Money hors périmètre. Toutes les valeurs numériques ci-dessous sont des **propositions à valider avec le prestataire** (décisions RC-*), pas des faits.

## 0. Principe directeur (R5 / I-4)
Une transaction **incertaine** n'est **jamais** considérée comme payée ni comme échouée **sans preuve suffisante**. Tant que la preuve manque, l'intent reste `uncertain`, la ressource reste **conservée** (pas de remise en vente définitive), aucun service n'est activé, aucun remboursement ni écriture de grand livre n'est émis.

## 1. Preuve suffisante
| Conclusion | Preuve exigée (toutes les conditions) |
|---|---|
| **Payé** (`confirmed`) | Statut final **SUCCESS** du prestataire, **montant et devise identiques** à l'intent, **référence prestataire** (jamais la référence interne), obtenu par **callback signé valide ET interrogation directe du statut** (les deux concordent) ; ou ligne de **relevé prestataire** concordante |
| **Échoué** (`failed`) | Statut final explicite **FAILED / EXPIRED / REJECTED** du prestataire, par interrogation directe (ou callback signé confirmé par interrogation) |
| **Rien de prouvé** | Absence de réponse, délai dépassé, erreur réseau, HTTP 5xx, « introuvable » (sauf si le prestataire documente que « introuvable après T_nf » vaut échec : décision RC-6), callback à signature invalide ⇒ **reste `uncertain`** |

Un callback seul ne suffit pas (il peut être forgé ou rejoué) ; une interrogation seule contredisant un callback ouvre un **écart** (`needs_review`), pas une décision automatique.

## 2. Modes de défaillance et conduite
| # | Situation | Conduite |
|---|---|---|
| F-1 | Requête d'initiation **non partie** (échec local avant envoi) | `failed` (preuve : aucune trace d'envoi, journal d'envoi absent) |
| F-2 | Initiation **ambiguë** (délai dépassé, connexion coupée après envoi) | `uncertain` ; la reprise interroge par **clé d'idempotence prestataire = notre référence** |
| F-3 | Interrogation de statut indisponible | `uncertain` conservé ; nouvelle tentative planifiée (§4) |
| F-4 | Callback perdu | Rattrapage par interrogation planifiée et par relevé |
| F-5 | Callback en double / hors ordre | Sans effet (clé unique d'événement) ; l'ordre n'est jamais supposé |
| F-6 | Callbacks contradictoires (SUCCESS puis FAILED) | Écart critique, `needs_review`, alerte ; aucune écriture avant décision humaine |
| F-7 | Callback SUCCESS **après** un `failed` prouvé | Écart `paid_at_provider_after_failed` ; aucune activation automatique ; file admin ; remboursement manuel documenté |
| F-8 | Notre base indisponible pendant un callback | Le prestataire rejoue ; réponse non-2xx tant que non persisté ; rattrapage ensuite |
| F-9 | Panne du prestataire prolongée | Disjoncteur (§5) ; nouveaux paiements refusés proprement (« indisponible ») ; incertains en attente |
| F-10 | Client payé mais ressource plus disponible (stock/créneau/colis expiré) | `confirmed_but_unfulfillable` → file admin → remboursement **décidé par un humain** |

## 3. Idempotence
1. **Client → nous** : en-tête `Idempotency-Key` ; même clé ⇒ même intent, même réponse.
2. **Nous → prestataire** : la **référence interne** sert de clé d'idempotence côté prestataire ; une relance après F-2 ne peut pas créer un second débit.
3. **Effets** : clé unique sur l'événement prestataire et sur l'écriture de grand livre `T1` ; un seul intent ouvert par objet (index unique partiel). Le rejeu d'un callback, d'un travail de reprise ou d'un rattrapage ne produit **aucun** second effet.

## 4. Délais et tentatives (paramètres, valeurs proposées)
| Paramètre | Valeur proposée | Sens |
|---|---|---|
| `T_pending` | 10 min (à valider selon le mobile money) | Fenêtre d'approbation par le client : état `pending_provider` (attente normale, **pas** une incertitude) |
| Premières interrogations | à 30 s, 1 min, 2 min, 5 min | Après `T_pending` ou après une initiation ambiguë |
| Ensuite | toutes les 10 min, **avec gigue** (±20 %) | Jusqu'à `T_uncertain_alert` |
| `T_uncertain_alert` | 30 min | Premier niveau d'alerte |
| `T_escalate` | 4 h | Passage `needs_review` + alerte critique |
| `T_max` | 72 h (à valider) | Plafond de l'automatique ; au-delà, **seul un humain** tranche |
| Après `T_max` | interrogation quotidienne + rapprochement du relevé | On n'arrête jamais de chercher la preuve |
| Plafond de tentatives parallèles | 5 interrogations simultanées, débit limité | Protège le prestataire |

**Pendant l'attente** : ressource conservée (stock réservé, créneau retenu, colis en attente de paiement) jusqu'à `T_hold_max` (décision RC-4). Si `T_hold_max` expire avec un intent encore `uncertain`, la ressource n'est pas remise en vente définitivement : elle est **marquée « contestée »** ; si le paiement est ensuite prouvé ⇒ F-10.

## 5. Reprise après indisponibilité du prestataire
1. **Détection** : taux d'erreurs/délais sur une fenêtre glissante ⇒ **disjoncteur ouvert** ; nouvelles initiations refusées avec message « paiement momentanément indisponible » (aucun succès simulé, I-2).
2. **Pendant la panne** : les intents `uncertain` ne sont ni confirmés ni échoués ; les interrogations sont suspendues (demi-ouvert toutes les minutes pour sonder).
3. **Retour** : **vidange de l'arriéré**, du plus ancien au plus récent, **à débit limité** (pas d'avalanche), chaque intent interrogé par référence ; résultats appliqués selon §1 uniquement.
4. **Rattrapage par relevé** : à la reprise, import du relevé de la période de panne ; rapprochement ligne à ligne (référence, montant, devise, date) ; tout paiement du relevé sans intent, ou intent confirmé sans ligne, devient un **écart**.
5. **Après reprise** : rapport d'incident listant intents résolus, écarts, montants en `needs_review`.

## 6. Exécution et verrous
- Travaux planifiés par un ordonnanceur externe (D-3, DEP-3) avec **battement de cœur** (alerte si absent). **Échéance** : D-3 est à décider **avant L5** (premier besoin réel : libération automatique des colis) ; la réconciliation périodique en dépend dès L6 ; L1 n'en a pas besoin ; en L3, l'expiration des intents et `T_hold_max` peuvent être évalués à la demande (à confirmer).
- Une ligne d'intent est traitée par un seul travailleur à la fois : PostgreSQL `SELECT … FOR UPDATE SKIP LOCKED` ; SQLite (tests) : bail avec compare-and-set.
- Chaque tentative est consignée (horodatage, résultat brut résumé, décision) dans une table de tentatives en ajout seul.
- **Aucun travail de reprise ne confirme ou ne rejette sans satisfaire §1.**

## 7. Alertes
| Alerte | Déclencheur | Gravité |
|---|---|---|
| A-1 | `uncertain` > `T_uncertain_alert` | Moyenne |
| A-2 | `needs_review` créé / > `T_escalate` | Haute |
| A-3 | Écart critique (F-6, F-7, montant ≠) | Critique |
| A-4 | Prestataire indisponible (disjoncteur ouvert) | Haute |
| A-5 | Pic d'échecs de signature de callback | Haute (sécurité) |
| A-6 | Intents en attente mais **aucun callback** reçu depuis N min | Moyenne |
| A-7 | Battement de cœur du travail de reprise absent | Haute |
| A-8 | Invariant du grand livre ou projection ≠ grand livre | Critique |
| A-9 | **Tentative simulée détectée en production** (y compris avec un paramètre d'activation présent) | Critique (D-13, D-15) |
| A-10 | **Configuration prestataire absente en production** (refus de paiement propre actif ; aucune simulation de repli) | Haute (D-13, D-15) |
| A-11 | Relevé non importé > 24 h | Moyenne |
| A-12 | **Configuration d'environnement incohérente ou ambiguë** (environnement inconnu/vide, paramètre d'activation non booléen, activation présente en production) ⇒ refus sûr actif | Haute (D-15) |

Canaux proposés : journal applicatif structuré + Sentry (déjà présent) ; notification interne à l'administrateur ; e-mail ; pager externe laissé ouvert (RC-5). Les alertes ne contiennent **ni numéro de carte/téléphone complet ni secret**.

## 8. File d'administration
Écrans en lecture : intents `uncertain`/`needs_review`, écarts, `confirmed_but_unfulfillable`. Action « résoudre » : exige une **preuve jointe** (capture/relevé/référence) et un motif ; **double approbation** au-dessus d'un seuil (RC-3) ; l'auteur ne peut pas être l'approbateur ; chaque décision écrit un événement en ajout seul (le journal d'audit admin complet reste en P1 : risque RK-12).

## 9. Réconciliation (passes)
| Passe | Fréquence | Contenu |
|---|---|---|
| En ligne | À chaque callback/interrogation | Contrôles §1 |
| Planifiée | Selon §4 | Intents `uncertain`/`pending_provider` |
| Quotidienne | 1×/jour | Relevé prestataire ↔ intents ↔ grand livre (`PROVIDER_CLEARING`) |
| Hebdomadaire | 1×/semaine | Invariants I-1..I-7, projections ↔ grand livre, âge des incertains |

Écarts typés : `paid_at_provider_not_confirmed`, `confirmed_not_at_provider`, `amount_mismatch`, `currency_mismatch`, `duplicate_provider_ref`, `paid_after_failed`, `unfulfillable_after_confirm`. Le grand livre prévaut ; une correction passe par un ajustement approuvé (T7).

## 10. Tests (fournisseur de test scripté, hors production)
Un fournisseur simulé **scriptable** (réponses programmées : succès tardif, échec, introuvable, 5xx, callback doublé/hors ordre/contradictoire, signature invalide) est livré en lot 1 **uniquement hors production**, désactivé par défaut et sur activation explicite (D-15).

| # | Critère d'acceptation |
|---|---|
| RC-AC-1 | Initiation ambiguë ⇒ `uncertain` ; jamais `failed` sans preuve négative |
| RC-AC-2 | « Introuvable » / 5xx / délai ⇒ reste `uncertain` (sauf RC-6 validée) |
| RC-AC-3 | Succès prouvé tardif ⇒ service activé **une seule fois**, une seule `T1` |
| RC-AC-4 | Callback seul sans interrogation concordante ⇒ pas de confirmation |
| RC-AC-5 | Callbacks doublés/hors ordre/rejoués ⇒ aucun second effet |
| RC-AC-6 | SUCCESS après `failed` ⇒ écart critique, aucune activation, alerte A-3 |
| RC-AC-7 | Panne puis retour ⇒ arriéré vidangé du plus ancien, débit limité, aucun doublon |
| RC-AC-8 | Deux travailleurs concurrents ⇒ un seul traite l'intent (test PostgreSQL) |
| RC-AC-9 | Dépassement de `T_max` ⇒ `needs_review`, jamais d'échec/remboursement automatique |
| RC-AC-10 | Alertes A-1..A-11 émises aux seuils ; aucune donnée sensible dans leur contenu |
| RC-AC-11 | Relevé : intent sans ligne / ligne sans intent ⇒ écart typé |
| RC-AC-12 | Recherche statique : aucun code ne passe `uncertain → failed` ou ne rembourse sans preuve |
| RC-AC-13 | D-15 : alertes A-9, A-10, A-12 émises dans les cas correspondants ; **la reprise ne s'appuie jamais sur le fournisseur simulé en production** ; le fournisseur de test scripté n'est constructible qu'avec activation explicite hors production |

## 11. Décisions attendues (registre §9)
RC-1 barème d'interrogation (§4) ; RC-2 `T_uncertain_alert`, `T_escalate`, `T_max` ; RC-3 seuil et approbateurs de la double approbation ; RC-4 `T_hold_max` (durée maximale de conservation d'une ressource en attente) ; RC-5 canaux d'alerte (pager externe ?) ; RC-6 sémantique « introuvable » du prestataire (valant échec après combien de temps, ou jamais) ; RC-7 objectifs de sauvegarde RPO/RTO et conservation des exports du grand livre (annexe Alembic).
