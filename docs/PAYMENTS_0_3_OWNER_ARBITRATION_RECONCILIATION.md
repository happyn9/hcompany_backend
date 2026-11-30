# Mission 0.3 — Rapport de réconciliation documentaire après arbitrages du propriétaire (30/11/2026, version 3, synchronisée avec le blueprint v2.7)

**Statut : documentation uniquement.** Aucun code, migration, configuration, test modifiant des données, déploiement, fusion, paiement ou opération sur des fonds. H-Food et H-Money hors périmètre. **Aucun lot n'est autorisé.** Je ne décide rien à la place du propriétaire : les ambiguïtés (§3, §4) attendent son arbitrage.

**Sources** : demande du 30/11 (02:33) et **registre des décisions du propriétaire** `PAYMENTS_0_3_OWNER_DECISIONS_REGISTER_2026-11-30.md`, lus avec le blueprint (registre §9, lots, annexes), la matrice, la carte et la readiness.
**Correction de la version 1 de ce rapport** : le registre, reçu après coup, fournit le contenu des validations. Les 36 décisions « contenu non transmis » sont maintenant intégrées comme **principes validés, non clos**. M-1 repasse de « close » à « principe validé, non clos » (voir §2).

## 1. Documents modifiés
| Document | Modification |
|---|---|
| `PAYMENTS_MISSION_0_3_BLUEPRINT.md` | v2.7 : titre, statut, historique (v2.7), §9.2 (statuts du 30/11 avec validé / ouvert), **§9.6 principes transverses (37)**, **§9.7 collisions d'identifiants** |
| `..._DECISION_CLOSURE_MATRIX.md` | Colonne « État actuel » : statut du 30/11, ce qui est validé, ce qui reste ouvert, état antérieur en italique ; chiffres ; **§3 H** (37 principes transverses) |
| `..._DECISION_DEPENDENCY_MAP.md` | En-tête, lot L1, rappels ; graphe inchangé (50 nœuds, 9 grappes) |
| `..._PREDEVELOPMENT_READINESS.md` | Chiffres, lots L1/L2, étapes S0/S2, §10 (non prête) |
| `..._ALEMBIC_ISOLATED_ENV_ANALYSIS.md` | M-5 : information communiquée, non vérifiée ; décisions M-1/M-2/M-4 |
| `..._MIGRATION_TOPOLOGY.md` | §8 : M-1 principe validé non clos, M-2 close, M-4 (≠ séparation des accès) |
| `..._OWNER_ARBITRATION_RECONCILIATION.md` | Ce rapport |

Annexes Partenaires, Colis, Multidevises, Soldes historiques, Réconciliation : **non modifiées**. Leur contenu reste cohérent avec le registre sauf les points §3 et §4 ; leur mise en conformité détaillée est à décider (la matrice et le blueprint §9.2 portent les statuts). Historique conservé, aucune décision antérieure effacée.

## 2. Décisions correctement intégrées
Distinctions : **P** principe validé · **C** décision close · **F** information factuelle à vérifier · **E** preuve/dépendance externe en attente · **O** paramètre ouvert · **A** autorisation d'implémenter absente (vraie pour toutes, L0 à L7).

| ID | Statut | Intégré (résumé) | Ouvert |
|---|---|---|---|
| M-1 | P | Environnement Alembic Payments séparé ; ligne `entrypoint.sh` = élément distinct du diff de L1 | Cet élément n'existe qu'en L1 : **non clos** (la matrice le décrit comme critère). *Corrige ma version précédente qui le disait close* |
| M-2 | **C** | `alembic_payments/`, `alembic_version_payments` | Création/déploiement : A |
| M-4 | P | Payments indisponible si schéma absent ; API continue ; `payments_schema_ready` ; **≠ séparation des accès DB** | O : tests AC-34 |
| M-5 | P + **F** | Session Pooler 5432, pas 6543 (information du propriétaire) | F : configuration réelle et compatibilité du verrou non vérifiées |
| D-9 | **C** | Automatisation exclue ; manuel avec preuve conservé | — |
| D-15-NOM | **C** | `payments_simulation_enabled`, booléen, défaut `false`, n'active jamais de paiement réel | Cohérence `config.py` relue en lecture seule |
| P-1…P-7 | P | Selon registre §2.2 (P-7 : Partner Hub inclus, régime transitoire) | O : dates, délégué, rôles, échéance ; E : prestataire pour activation payante |
| C-1…C-9 (C-2a/b) | P | Selon registre §2.3 (C-5 = canaux de notification) | O : seuils, durées, montants, `T_max`, jours de rétention |
| CU-1…CU-7 | P | Selon registre §2.4 | O/E : CDF, canal RDC, avis ; CU-3 : confirmation comptable qualifiée |
| LB-1…LB-5, LB-7 | P | Selon registre §2.5 | O : seuil commun, approbateurs, liste de comptes |
| RC-3…RC-6 | P | Selon registre §2.6 | O : seuils, destinataires, délais |
| D-3 | P | Méthode ; fournisseur non choisi | E : fournisseur |
| D-11 | P | pawaPay prioritaire en Zambie ; RDC si couverture confirmée, sinon second prestataire ; interface commune | **E : contrat et sandbox absents ; non clos techniquement** |
| D-12 | P | Recette pilotée par Hcompany après sandbox ; plan écrit ; aucun test en fonds réels | O : plan ; dépend de D-11/DEP-1/DEP-5 |
| O2-IMPL | P | Évaluation seulement | Décision d'implémenter non prise |
| O1 (procédure) | — | Inventaire en lecture seule autorisé **sous conditions** | **L0 non commencé** : autorisation écrite et accès DEP-8 non prouvés |
| SEC, OPS, DATA, API, TEST, MIG, DOC (37) | P | Blueprint §9.6, matrice §3 H | Valeurs, outils, seuils ; **DOC-4 : revue non effectuée** |

### 2.1 Contrôle des 36 validations précédemment « non transmises »
Les 36 identifiants P-1…P-7 (7), C-1…C-9 (9), CU-1…CU-7 (7), LB-1…LB-7 (7), RC-1…RC-6 (6) ont été relus un à un contre le registre §2.2 à §2.6 :
| Résultat | Nombre | Détail |
|---|---|---|
| Intégrés comme **principe validé, non clos** | **33** | P-1…P-7 (7) ; C-1…C-9 (9) ; CU-1…CU-7 (7) ; LB-1…LB-5, LB-7 (6) ; RC-3…RC-6 (4) |
| **Identifiant en conflit** (contenus conservés séparément) | **3** | LB-6, RC-1, RC-2 |
| Transformés en **clôture** | **0** | aucun : tous ont des paramètres, preuves ou valeurs ouverts |
Statuts relus : aucun n'est « close » ; M-1 et D-3 (hors des 36) sont aussi **principes validés, non clos**. Les contenus sont cohérents entre registre, blueprint §9.2 et matrice (recomptage automatique de la matrice : 40 principes, 3 closes, 3 conflits, 3 inchangées).

## 3. Identifiants ambigus ou en collision (rien fusionné, rien renommé)
| # | Identifiant | Contenu A | Contenu B | Question au propriétaire |
|---|---|---|---|---|
| 1 | **LB-6** | Annulation des soldes simulés (blueprint v2.5, annexe soldes) | Fenêtre de réclamation des bénéficiaires (échanges) | Quel contenu garde LB-6 ? L'autre reçoit quel identifiant ? |
| 2 | **RC-1** | Barème des interrogations de statut | Remboursements | idem |
| 3 | **RC-2** | Seuils d'alerte et `T_max` d'un paiement incertain | Paiements en doublon | idem |
| 4 | **E-1 à E-3** | Preuves de livraison (annexe Colis, E-1..E-6) | Canaux de notification (registre ; rattachés à C-5) | Renommer l'une des nomenclatures ? |
| 5 | **MIG-1 à MIG-5** | Critères d'acceptation (annexe migrations, MIG-1..7) | Principes de gouvernance des migrations | Famille distincte ? |
| 6 | **LB-5 / RC-3** | Deux contextes (reclassement ; écarts) | Un mécanisme commun validé | Aucun conflit : contextes conservés, règle commune documentée (grappe {LB-5, RC-3}) |

Vérification dans le blueprint : LB-1 à LB-5, LB-7 et RC-3 à RC-6 **correspondent** au registre ; LB-6, RC-1, RC-2 **divergent**. LB-7 dépend de la clarification de LB-6 (déjà dit par le registre).

## 4. Contradictions et écarts détectés
| # | Écart | Traitement |
|---|---|---|
| K1 | **CU-2** : proposition blueprint « USD seul » ; registre « USD principal, CDF possible » | Le registre (propriétaire) fait foi ; proposition obsolète notée |
| K2 | **CU-3** : blueprint « aucune devise imposée » ; registre « USD proposée sous confirmation comptable » | idem ; confirmation comptable requise |
| K3 | **P-2** : « À examiner » (échanges) vs « à décider » (matrice) | Principe inchangé ; terminologie à harmoniser (ouvert) |
| K4 | **C-8** : formulation à vérifier | Blueprint « destinataire et expéditeur » cohérent ; aucune modalité ajoutée |
| K5 | **pawaPay** choisi pour la mission alors que H-Money en contient un module : H-Money hors périmètre, aucun import | Interface commune indépendante ; contrat à confirmer (même contrat ou non) |
| K6 | **D-15** vs code actuel (`config.py` simule en l'absence de clé) | Écart attendu, à lever en L2 (non autorisé) |
| K7 | **Registre : « M-1 principe validé »** vs matrice (clôture exige le diff de L1) | M-1 non clos |
| K8 | **LB-7 / RC-1** dépendent de choses non tranchées (LB-6) | Signalé |

## 5. Informations factuelles manquantes
1. Configuration réellement utilisée du pooler (Render/production) et compatibilité du verrou (M-5, MIG-4).
2. Contrat pawaPay, accès sandbox, couverture Zambie/RDC, licences, remboursements, relevés, devises, API.
3. Autorisation écrite et accès DEP-8 (O1/L0) ; rapport L0 ; liste des comptes/partenaires.
4. Avis juridique/fiscal Zambie et RDC ; confirmation comptable de la référence USD.
5. Responsables/délégués, seuil commun de double approbation, DSN Sentry, destinataires d'alertes.
6. RPO/RTO, sauvegardes, rétention ; fournisseur d'ordonnancement.

## 6. Nombre exact de décisions par statut et par classe
**Méthode de comptage** : on compte **49 décisions de clôture** (les 48 de la demande initiale + P-7) ; **C-2 est comptée une fois** (intitulé parent de C-2a et C-2b : 50 nœuds dans le graphe). Les **37 principes transverses** (SEC, OPS, DATA, API, TEST, MIG, DOC) sont comptés **à part** : validés en principe, **non classés** dans les quatre classes (classification à arbitrer). Total général de principes suivis : 49 + 37 = 86.

| Statut | Nombre | Décisions |
|---|---|---|
| **Décision close** | **3** | M-2, D-9, D-15-NOM |
| **Principe validé, non clos** | **40** | M-1, M-4, M-5, P-1…P-7, C-1…C-9 (C-2 = 1), CU-1…CU-7, LB-1…LB-5, LB-7, RC-3…RC-6, D-3, D-11, D-12, O2-IMPL |
| **Identifiant en conflit : arbitrage requis** | **3** | LB-6, RC-1, RC-2 |
| **En attente (inchangée, non citée)** | **3** | M-3, D-6, RC-7 |
| **Total** | **49** | |

| Statut × classe | Bloquante | Préalable | Différable | Dépendance externe | Total |
|---|---|---|---|---|---|
| Close | 2 (M-2, D-15-NOM) | 0 | 1 (D-9) | 0 | 3 |
| Principe validé, non clos | 4 (M-1, P-7, C-1, LB-5) | 21 | 5 (P-2, P-6, C-6, CU-4, O2-IMPL) | 10 (M-5, C-5, CU-2, CU-5, CU-7, LB-2, RC-6, D-3, D-11, D-12) | 40 |
| Conflit d'identifiant | 0 | 2 (LB-6, RC-2) | 0 | 1 (RC-1) | 3 |
| En attente (inchangée) | 0 | 2 (D-6, RC-7) | 1 (M-3) | 0 | 3 |
| **Total** | **6** | **25** | **7** | **11** | **49** |

**Non closes (46)** : Bloquantes **4**, Préalables **25**, Différables **6**, Dépendances externes **11**. Avant le 30/11 : 6/25/7/11.
Distinction statut ≠ classe : un principe validé peut rester « Bloquant » (ex. LB-5 : seuil ouvert).

## 7. Dépendances externes toujours ouvertes
Prestataire de paiement (contrat, sandbox, couverture ; DEP-1, DEP-5) ; avis juridique/fiscal (DEP-6) ; confirmation comptable (CU-3) ; hébergement (pooler, configuration réelle ; M-5) ; ordonnanceur (DEP-3) ; fournisseur SMS si retenu (DEP-7) ; accès en lecture et responsables (DEP-8, DEP-9) ; supervision (DSN Sentry).

## 8. Paramètres restant à arbitrer
Dates et durées (P-1, P-4, P-7, C-1, C-3, C-9, RC-4, RC-6, LB-6, LB-7) ; seuils (C-2b, LB-5/RC-3, RC-5) ; montants (C-4) ; jours de conservation des photos (C-7) ; rôles et personnes (P-3, P-5, SEC-1) ; sources de taux (CU-4) ; plan de recette (D-12) ; tests AC-34 ; et pour les 37 principes transverses : outils, seuils, durées, responsabilités. **Arbitrages d'identifiants** : §3.

## 9. Journal des corrections de la passe de synchronisation (30/11, après-midi)
| # | Document | Correction |
|---|---|---|
| 1 | Blueprint, historique | Ligne v2.6 marquée « remplacée par v2.7 » (elle disait M-1 close) ; ligne v2.7 complétée |
| 2 | Blueprint §9.2 | Statuts M-1 (principe validé, non clos) et D-3 (principe validé, non clos ; fournisseur ouvert) vérifiés et harmonisés avec la matrice |
| 3 | Readiness §5 | Questions du 29/11 transformées en tableau **historique** avec la réponse du 30/11 ; restent ouvertes : O1/L0, P-6 (échéance), identifiants LB-6/RC-1/RC-2, E-1..E-3, MIG-1..5 |
| 4 | Readiness §3, §7, S5 | D-9 marquée close (historique) ; vérifications « aucune décision présentée comme validée » et « chiffres 49 ouvertes, 6-25-7-11 » remplacées ; ligne LB-6 corrigée (conflit) ; §6 marqué historique |
| 5 | Carte des dépendances | Ajout §2.3 : statut des grappes au 30/11 ; G4 non validable tant que LB-6 est en conflit |
| 6 | Rapport | §2.1 (contrôle des 36), ce journal ; chiffres recalculés (§6) |
| 7 | Tous | Chiffres de v2.6 (4 closes, 5 principes, 36 non transmis) supprimés ; aucune occurrence active restante (grep) |

## 10. Cohérence et suite
- Recomptage automatique (analyse du tableau de la matrice, indépendamment du script générateur) : 3 + 40 + 3 + 3 = 49 ; 6 + 25 + 7 + 11 = 49 ; 4 + 25 + 6 + 11 = 46 non closes.
- **La documentation n'est pas déclarée prête.** DOC-4 (revue croisée, matrice finale de préparation) n'est pas effectuée ; le dossier consolidé doit être présenté au propriétaire.
- Avant toute proposition de passage au développement : arbitrer §3 ; vérifier M-5 ; obtenir contrat et sandbox (D-11) ; réaliser et présenter DOC-4 ; rapport précis final. **Aucun lot (L0 à L7) n'est autorisé ; O1/L0 n'est pas commencé.**
