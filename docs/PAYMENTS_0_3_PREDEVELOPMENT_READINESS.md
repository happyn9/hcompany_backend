# Mission 0.3 — État de préparation avant développement

**Statut : DOCUMENT D'AUDIT du 29/11/2026, corrigé le 29/11 (cohérence ; blueprint v2.4 ; commits antérieurs `1302550`, `b37d357`). Documentation uniquement : aucun code, aucune migration, aucune configuration, aucun déploiement, aucune fusion, aucun test modifiant des données. H-Food et H-Money hors périmètre.**
**Ce document n'autorise aucun lot. Il ne décide rien à la place du propriétaire. Aucun lot ne démarre sans votre autorisation écrite distincte.**

Documents associés : `PAYMENTS_0_3_DECISION_CLOSURE_MATRIX.md` (matrice complète), `PAYMENTS_0_3_DECISION_DEPENDENCY_MAP.md` (dépendances).

## 1. Chiffres
| Mesure | Valeur |
|---|---|
| Décisions ouvertes demandées | 48 |
| Décision ajoutée par l'audit (P-7, Partner Hub) | 1 |
| **Total ouvert** | **49** |
| Bloquantes | 6 : M-1, M-2, P-7, C-1, LB-5, D-15-NOM |
| Préalables | 25 |
| Différables | 7 : M-3, P-2, P-6, C-6, CU-4, D-9, O2-IMPL |
| Dépendances externes | 11 : M-5, C-5, CU-2, CU-5, CU-7, LB-2, RC-1, RC-6, D-3, D-11, D-12 |
| Décisions prises, non rouvertes | D-13, D-14, D-14b, D-15 |

## 2. État de préparation par lot
| Lot | Prêt à être autorisé ? | Ce qui manque (rien n'est supposé) |
|---|---|---|
| **L0** audit lecture seule | **Oui sous réserve** de votre autorisation écrite et d'un accès en lecture (DEP-8) | Aucune décision bloquante ; **seul producteur du rapport O1 et de l'évaluation O2** ; alimente 12 autres décisions (P-1, P-3, CU-6, C-1, C-2, C-3, C-9, RC-4, LB-1, LB-4, LB-7, O2-IMPL) |
| **L2** blocage du simulé | **Non** | **D-15-NOM** ; **RC-5** (canal d'alerte minimal ; Sentry inactif sans DSN, état en production à confirmer). **Aucun inventaire de fonds dans L2** (responsabilité de L0) |
| **L1** socle dormant | **Non** | **M-1, M-2, M-4, M-5** |
| **L3** services sur l'intent | **Non** | L1 ; RC-4, D-6, **C-2a** (preuves collectées), C-5 et C-7 selon les preuves retenues |
| **L4** partenaires | **Non** | L1 ; **P-7** (règle), P-1, P-3, P-4, P-5, CU-1, CU-6 ; liste issue de L0. **Pas de prestataire réel requis** (interface indépendante de L1 + fournisseur simulé hors production) |
| **L5** grand livre actif | **Non** | L1, L3 ; **C-1, LB-5** ; **C-2b**, C-3, C-4, C-8, C-9 ; confirmation de l'exclusion de D-9 ; CU-3, CU-7 (Zambie) ; LB-1 à LB-4, LB-6, LB-7 ; RC-3, RC-7 ; D-3 |
| **L6** remboursements, réconciliation, RDC | **Non** | L5 ; prestataire réel (D-11, DEP-1) ; D-12 ; CU-2, CU-5, CU-7 (RDC) ; RC-1, RC-2, RC-6 ; **P-6 et CU-4 (différables, à clore avant l'autorisation de L6)** |
| **L7** clôture | **Non** | L3 à L6 ; M-3, C-6 à clore (D-9 n'est **pas** une condition de L7) |

## 3. Décisions pouvant être différées (avec justification)
| ID | Pourquoi différable | Échéance |
|---|---|---|
| M-3 | L1 n'en dépend pas ; l'option 0 est réversible avant mise en production | Avant L7 (planification) |
| P-2 | Le défaut sûr (aucun retrait automatique, PT-8) protège tant qu'elle n'est pas prise | Avant la première échéance de revue |
| P-6 | Un accès payé prend fin à l'échéance ; aucun prélèvement possible sans prestataire réel | **À clore avant l'autorisation de L6** (« rappels manuels » sans prérequis ; « prélèvement » exige D-11) |
| C-6 | Aucune condition de libération ne dépend de la géolocalisation ; non collectée par défaut | Avant L7 |
| CU-4 | `fx_rate_id` nullable ; soldes par devise ; aucune conversion à l'encaissement ni au règlement | Avant L6 |
| D-9 | **Choix documentaire : exclue de la Mission 0.3** ; le versement manuel avec preuve suffit pour L5 et L6 ; l'automatisation relève d'une mission distincte | **Confirmation de l'exclusion avant L5** ; aucune clôture avant L7 n'est requise |
| O2-IMPL | Non autorisée par D-14b ; caduque à la livraison de L5 | Avant L5, après le rapport d'évaluation |

## 4. Dépendances externes (par fournisseur)
- **Prestataire de paiement (D-11, DEP-1)** : conditionne CU-2, CU-5, LB-2, RC-1, RC-6, D-12, P-6 (prélèvement) et **l'activation d'un accès payant en production** (P-7) ; **il ne conditionne ni la décision de la règle P-7 ni la livraison de L4** ; aucun prestataire réel n'est confirmé dans la documentation.
- **Accès et données (DEP-8)** : lecture seule ; aucune base de production n'a été consultée par cette mission.
- **Validation juridique et fiscale en Zambie et en RDC (DEP-6)** : **aucune conformité n'est acquise ni affirmée** ; avis non demandé à ma connaissance (à confirmer).
- **Fournisseur SMS (DEP-7)** : C-5.
- **Ordonnanceur et hébergement** : D-3 (aucun ordonnanceur n'existe dans le code : les nettoyages se font à l'ouverture des tableaux ou en arrière-plan), M-5, RC-7.
- **Décisions internes** : toutes les autres ; la fonction comptable pour CU-3 est à confirmer.

## 5. Points nécessitant toujours votre arbitrage
1. **P-7** : le Partner Hub (plans Standard/Pro, fonctions « Premium ») est-il dans le périmètre de la Mission 0.3, et quelle règle (soumission à R3/R4 avec reprise transitoire des accès existants) ?
2. **O1** : autorisez-vous **L0 seul** pour produire le rapport (inventaire des fonds), désignez-vous les responsables (DEP-9) et fixez-vous le seuil LB-5 ? Tant que ce n'est pas fait, la procédure O1 n'est pas applicable en pratique.
3. **D-9** : confirmez-vous l'**exclusion** de la Mission 0.3 (choix documentaire proposé, non validé) ?
4. **LB-5 / RC-3** : un seul mécanisme et un seul seuil de double approbation ?
5. **CU-3** : devise comptable de référence (aucune imposée ; justification comptable requise).
6. **Grappes** à valider conjointement (carte des dépendances §2) : G1 M-1/M-2/M-4 ; G2 C-1/C-3 (+ C-2b, C-7, C-8, C-9) ; G3 CU-3/CU-4 ; G4 LB-3/LB-6 (+ LB-7) ; et P-3/P-5, P-1/P-2, P-7/CU-6, CU-5/D-9, LB-5/RC-3.
7. **D-15-NOM** : valider ou remplacer `payments_simulation_enabled` (proposition seulement).
8. **P-6** : confirmez-vous l'échéance « avant l'autorisation de L6 » ?
9. **C-2** : confirmez-vous la distinction C-2a (collecte, L3) / C-2b (seuils de libération, L5) ?

## 6. Incohérences documentaires
| # | Incohérence | Traitement |
|---|---|---|
| I-A | **Collision d'identifiants** : l'annexe Colis utilisait `C-1` à `C-5` pour des **principes** et `C-1` à `C-9` pour des **décisions** | **Corrigé** : principes renommés `CG-P1` à `CG-P5` (annexe Colis §2 et §8) |
| I-B | Le Partner Hub (plans, fonctions Premium) n'était couvert par aucune annexe ; ses prix sont en USD, contrairement à R10 (Zambie ZMW) | **Signalé** : P-7 (non tranché) |
| I-C | Le blueprint recommandait « ZMW » pour CU-3 ; cet audit impose de ne pas fixer la devise sans justification comptable | **Corrigé** dans le blueprint (recommandation reformulée) |
| I-D | D-14b dit « O1 immédiatement » alors que O1 dépend de L0, DEP-8, DEP-9 et LB-5 | **Précisé** : inventaire = L0 ; procédure = responsables DEP-9 + LB-5 ; contrôles techniques = O2 (évaluation seulement) ; arbitrage n° 2 |
| I-E | LB-5 et RC-3 : doublon probable | **Signalé** (arbitrage n° 3) |
| I-F | AC-31 exige une alerte, or Sentry est inactif sans DSN | **Signalé** : RC-5 devient préalable du lot 2 |
| I-G | Lot de collecte des preuves colis (L3 ou L5) non fixé entre le blueprint §6.4 et l'annexe Colis | **Corrigé** : C-2a (collecte, L3) / C-2b (seuils de libération, L5) |
| I-H | Notation proche `E-1` à `E-6` (preuves de livraison) et `E1` à `E4` (étapes du pipeline soldes) | **Non corrigée**, risque faible ; à harmoniser si vous le souhaitez |
| I-I | Le blueprint v2.2 ne citait pas P-7 ni cette matrice | **Corrigé** : v2.3 puis v2.4 du blueprint |
| I-J | Le blueprint v2.3 faisait produire un script d'audit des fonds à la fois par L2 (point f) et par L0 | **Corrigé** : point f retiré de L2, déplacé dans L0 (v2.4) |
| I-K | D-9 tantôt « avant L7 », tantôt « hors mission » | **Corrigé** : exclusion de la Mission 0.3 (choix documentaire, confirmation avant L5) |
| I-L | P-6 : « avant L6 » (différables), absent des prérequis de L6, rangé en S7 | **Corrigé** : à clore avant l'autorisation de L6 partout ; retiré de S7 |
| I-M | P-7 : dépendance à D-11 et DEP-1 non explicite ; besoin d'un prestataire réel en L4 non précisé | **Corrigé** : règle décidable sans prestataire ; prestataire requis seulement pour l'activation payante en production |
| I-N | Écart L0 / extraction : liste des décisions alimentées par L0 incluait P-4 sans lien extrait | **Corrigé** : liste alignée sur les liens extraits (12) |


### 6.1 Tableau avant / après (corrections du 29/11, revue de cohérence)
| # | Sujet | Avant | Après |
|---|---|---|---|
| 1 | D-9 | « Avant L7 » (carte, état de préparation) et « hors mission » (blueprint) | **Exclue de la Mission 0.3** (choix documentaire, confirmation avant L5) ; plus de condition de L7 ; retirée de S7 |
| 2 | P-6 | « Avant L6 » (différables) ; absente des prérequis de L6 ; rangée en S7 | **À clore avant l'autorisation de L6** dans la matrice, la carte, l'état de préparation (différables, L6, S6) ; retirée de S7 |
| 3 | P-7 | Dépendance à D-11 et DEP-1 implicite ; besoin d'un prestataire réel en L4 non précisé | Dépendances explicites ; **L4 sans prestataire réel** (interface indépendante de L1 + simulé hors production) ; D-11/DEP-1 seulement pour l'activation payante en production |
| 4 | O1 | Rapport attribué à « L0 ou point f du lot 2 » | **L0 seul** produit le rapport ; point f retiré de L2 (blueprint v2.4) ; trois éléments distincts : inventaire (L0), procédure (DEP-9 + LB-5), contrôles techniques (O2 : évaluation, non implémentée) |
| 5 | C-2 | Une seule décision, lot de collecte à confirmer | **C-2a** collecte des preuves (L3, ne libère rien) ; **C-2b** seuils de validation financière (L5) |
| 6 | Grappes | Liste brute de cycles | G1 (M-1/M-2/M-4), G2 (C-1/C-3…), G3 (CU-3/CU-4), G4 (LB-3/LB-6/LB-7) : proposition, alternatives, conséquences, ordre ; cinq autres grappes résumées ; aucune dépendance supprimée |
| 7 | L0 | Liste incluant P-4 sans lien extrait | Alignée sur les 12 liens extraits |

## 7. Vérifications documentaires
| Vérification | Résultat |
|---|---|
| Chaque décision listée par vous a une ligne dans la matrice | Oui (48 + P-7 = 49 identifiants uniques) |
| D-13, D-14, D-14b, D-15 non traitées comme ouvertes | Oui : seules `D-15-NOM` et `O2-IMPL` sont ouvertes |
| Aucune décision en attente présentée comme validée | Oui : états « En attente », « Partiellement défini » ou « Prêt à valider » ; « Prêt à valider » ne vaut pas validation |
| Champs sans information marqués « à confirmer » | Oui |
| Aucune conformité juridique affirmée | Oui |
| Aucun solde fictif converti en argent réel | Oui (LB-6 : annulation par constat, jamais conversion) |
| Un statut inconnu n'est jamais un échec automatique | Oui (RC-6 : défaut = jamais un échec sans preuve négative) |
| Fichiers de code ou de configuration inchangés | Voir le rapport de livraison (diff limité à `docs/`) |
| Chiffres exacts après correction : 49 ouvertes ; 6 bloquantes, 25 préalables, 7 différables, 11 dépendances externes | Oui (recalculés par script à partir de la matrice) |
| Échéances des différables identiques dans les trois livrables | Oui |
| Aucune dépendance réelle supprimée pour simplifier les grappes | Oui (liens extraits de la matrice ; lien faible CU-3→CU-4 conservé et qualifié) |
| Tests exécutés | Aucun (documentation) |

## 8. Ordre recommandé des prochains travaux (recommandation, pas une décision)
| Étape | Décisions à fermer | Informations à obtenir | Qui valide | Documents à actualiser | Lot qui pourra ensuite être autorisé |
|---|---|---|---|---|---|
| **S0** cadrage immédiat | D-15-NOM ; RC-5 (minimum) ; autorisation de **L0 seul** pour le rapport O1 | État de Sentry en production ; accès en lecture (DEP-8) | Propriétaire | Blueprint §9 | **L2** ; **L0** (indépendants l'un de l'autre) |
| **S0b** application d'O1 (après le rapport de L0) | LB-5/RC-3 ; DEP-9 (responsables) | Rapport O1 de L0 | Propriétaire | Annexe soldes §4 | — (procédure, pas un lot) |
| **S1** faits à obtenir (parallèle) | — | M-5 (pooler) ; ordonnanceur ; sauvegardes ; shortlist de prestataires ; démarrage de l'avis juridique | Propriétaire, hébergeur, conseil (à confirmer) | Annexes Alembic, réconciliation | — |
| **S2** avant L1 | M-1, M-2, M-4, M-5 | — | Propriétaire | Annexe Alembic | **L1** |
| **S3** avant L3 | RC-4, D-6, **C-2a** (preuves collectées), C-5/C-7 selon retenue | Données L0 colis | Propriétaire | Annexe Colis | **L3** |
| **S4** avant L4 | P-7 (règle), P-1, P-3, P-4, P-5, CU-1, CU-6 | Liste des partenaires et devises (L0) ; **pas de prestataire réel nécessaire** | Propriétaire | Annexes partenaires, devises | **L4** |
| **S5** avant L5 | C-1, **C-2b**, C-3, C-4, C-8, C-9, CU-3, CU-7 (Zambie), LB-1 à LB-4, LB-6, LB-7, RC-3, RC-7, D-3, O2-IMPL ; confirmation de l'exclusion de D-9 | Rapport d'exposition (L0) ; relevés prestataire | Propriétaire, comptable, conseil (à confirmer) | Annexes Colis, soldes, réconciliation | **L5** |
| **S6** avant L6 | D-11, D-12, CU-2, CU-5, CU-7 (RDC), RC-1, RC-2, RC-6 ; différables **P-6**, CU-4 | Accès prestataire réel ; avis RDC | Propriétaire, prestataire, conseil (à confirmer) | Blueprint, devises | **L6** |
| **S7** avant L7 | M-3, C-6 | — | Propriétaire | Blueprint | **L7** |

Principe : **L2 (autonome) et L0 (lecture seule) peuvent précéder tout le reste** ; ils minimisent les retours en arrière en fournissant les données dont dépendent les décisions de L3 à L5.

## 9. Interdiction maintenue
Ce document ne démarre aucun lot. **L0, L1, L2 et tous les autres lots exigent votre autorisation écrite distincte.**
