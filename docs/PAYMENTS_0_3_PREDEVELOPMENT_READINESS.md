# Mission 0.3 — État de préparation avant développement

**Statut : DOCUMENT D'AUDIT du 29/11/2026 (référence : commit `1302550`, blueprint v2.2). Documentation uniquement : aucun code, aucune migration, aucune configuration, aucun déploiement, aucune fusion, aucun test modifiant des données. H-Food et H-Money hors périmètre.**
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
| **L0** audit lecture seule | **Oui sous réserve** de votre autorisation écrite et d'un accès en lecture (DEP-8) | Aucune décision bloquante ; il alimente 12 autres décisions |
| **L2** blocage du simulé | **Non** | **D-15-NOM** ; **RC-5** (canal d'alerte minimal ; Sentry inactif sans DSN, état en production à confirmer) |
| **L1** socle dormant | **Non** | **M-1, M-2, M-4, M-5** |
| **L3** services sur l'intent | **Non** | L1 ; RC-4, D-6, C-2 (preuves collectées), C-5 et C-7 selon les preuves retenues |
| **L4** partenaires | **Non** | L1 ; **P-7**, P-1, P-3, P-4, P-5, CU-1, CU-6 ; liste issue de L0 |
| **L5** grand livre actif | **Non** | L1, L3 ; **C-1, LB-5** ; C-2 à C-4, C-8, C-9 ; CU-3, CU-7 (Zambie) ; LB-1 à LB-4, LB-6, LB-7 ; RC-3, RC-7 ; D-3 |
| **L6** remboursements, réconciliation, RDC | **Non** | L5 ; prestataire réel (D-11, DEP-1) ; D-12 ; CU-2, CU-5, CU-7 (RDC) ; RC-1, RC-2, RC-6 |
| **L7** clôture | **Non** | L3 à L6 ; M-3, C-6, D-9 à clore |

## 3. Décisions pouvant être différées (avec justification)
| ID | Pourquoi différable | Échéance |
|---|---|---|
| M-3 | L1 n'en dépend pas ; l'option 0 est réversible avant mise en production | Avant L7 (planification) |
| P-2 | Le défaut sûr (aucun retrait automatique, PT-8) protège tant qu'elle n'est pas prise | Avant la première échéance de revue |
| P-6 | Un accès payé prend fin à l'échéance ; aucun prélèvement possible sans prestataire réel | Avant L6 |
| C-6 | Aucune condition de libération ne dépend de la géolocalisation ; non collectée par défaut | Avant L7 |
| CU-4 | `fx_rate_id` nullable ; soldes par devise ; aucune conversion à l'encaissement ni au règlement | Avant L6 |
| D-9 | Le versement manuel avec preuve suffit pour L5 ; l'automatisation est hors mission | Hors mission |
| O2-IMPL | Non autorisée par D-14b ; caduque à la livraison de L5 | Avant L5, après le rapport d'évaluation |

## 4. Dépendances externes (par fournisseur)
- **Prestataire de paiement (D-11, DEP-1)** : conditionne CU-2, CU-5, LB-2, RC-1, RC-6, D-12 ; aucun prestataire réel n'est confirmé dans la documentation.
- **Accès et données (DEP-8)** : lecture seule ; aucune base de production n'a été consultée par cette mission.
- **Validation juridique et fiscale en Zambie et en RDC (DEP-6)** : **aucune conformité n'est acquise ni affirmée** ; avis non demandé à ma connaissance (à confirmer).
- **Fournisseur SMS (DEP-7)** : C-5.
- **Ordonnanceur et hébergement** : D-3 (aucun ordonnanceur n'existe dans le code : les nettoyages se font à l'ouverture des tableaux ou en arrière-plan), M-5, RC-7.
- **Décisions internes** : toutes les autres ; la fonction comptable pour CU-3 est à confirmer.

## 5. Points nécessitant votre arbitrage
1. **P-7** : le Partner Hub (plans Standard/Pro, fonctions « Premium ») est-il dans le périmètre ? Aujourd'hui un administrateur les active sans paiement (lecture du code) et les prix sont en USD « à valider ».
2. **O1 « immédiat »** : le rapport O1 exige l'audit lecture seule (L0 ou le point f du lot 2, qui est un script), l'accès DEP-8, les responsables (DEP-9) et le seuil LB-5. Tant que ces éléments manquent, **O1 n'est pas applicable en pratique**. Autorisez-vous L0 seul, ou demandez-vous une autre voie ?
3. **LB-5 / RC-3** : un seul mécanisme de double approbation ?
4. **CU-3** : devise comptable de référence : aucune imposée ici (ZMW est le pivot d'affichage actuel, pas une décision comptable).
5. **Grappes** à décider ensemble (carte des dépendances §2) : M-1/M-2/M-4 ; C-1/C-2/C-3/C-7/C-8 ; P-1/P-2 ; P-3/P-5 ; CU-3/CU-4 ; CU-5/D-9 ; LB-3/LB-6/LB-7 ; LB-5/RC-3 ; P-7/CU-6.
6. **D-15-NOM** : valider ou remplacer `payments_simulation_enabled` (proposition seulement).

## 6. Incohérences documentaires
| # | Incohérence | Traitement |
|---|---|---|
| I-A | **Collision d'identifiants** : l'annexe Colis utilisait `C-1` à `C-5` pour des **principes** et `C-1` à `C-9` pour des **décisions** | **Corrigé** : principes renommés `CG-P1` à `CG-P5` (annexe Colis §2 et §8) |
| I-B | Le Partner Hub (plans, fonctions Premium) n'était couvert par aucune annexe ; ses prix sont en USD, contrairement à R10 (Zambie ZMW) | **Signalé** : P-7 (non tranché) |
| I-C | Le blueprint recommandait « ZMW » pour CU-3 ; cet audit impose de ne pas fixer la devise sans justification comptable | **Corrigé** dans le blueprint (recommandation reformulée) |
| I-D | D-14b dit « O1 immédiatement » alors que O1 dépend de L0, DEP-8, DEP-9 et LB-5 | **Signalé** (arbitrage n° 2) |
| I-E | LB-5 et RC-3 : doublon probable | **Signalé** (arbitrage n° 3) |
| I-F | AC-31 exige une alerte, or Sentry est inactif sans DSN | **Signalé** : RC-5 devient préalable du lot 2 |
| I-G | Lot de collecte des preuves colis (L3 ou L5) non fixé entre le blueprint §6.4 et l'annexe Colis | **Signalé** : « à confirmer » dans C-2 |
| I-H | Notation proche `E-1` à `E-6` (preuves de livraison) et `E1` à `E4` (étapes du pipeline soldes) | **Non corrigée**, risque faible ; à harmoniser si vous le souhaitez |
| I-I | Le blueprint v2.2 ne citait pas P-7 ni cette matrice | **Corrigé** : v2.3 du blueprint |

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
| Tests exécutés | Aucun (documentation) |

## 8. Ordre recommandé des prochains travaux (recommandation, pas une décision)
| Étape | Décisions à fermer | Informations à obtenir | Qui valide | Documents à actualiser | Lot qui pourra ensuite être autorisé |
|---|---|---|---|---|---|
| **S0** cadrage immédiat | D-15-NOM ; RC-5 (minimum) ; LB-5/RC-3 ; DEP-9 (responsables O1) ; arbitrage n° 2 | État de Sentry en production | Propriétaire | Blueprint §9 | **L2** ; **L0** |
| **S1** faits à obtenir (parallèle) | — | M-5 (pooler) ; ordonnanceur ; sauvegardes ; shortlist de prestataires ; démarrage de l'avis juridique | Propriétaire, hébergeur, conseil (à confirmer) | Annexes Alembic, réconciliation | — |
| **S2** avant L1 | M-1, M-2, M-4, M-5 | — | Propriétaire | Annexe Alembic | **L1** |
| **S3** avant L3 | RC-4, D-6, C-2 (preuves collectées), C-5/C-7 selon retenue | Données L0 colis | Propriétaire | Annexe Colis | **L3** |
| **S4** avant L4 | P-7, P-1, P-3, P-4, P-5, CU-1, CU-6 | Liste des partenaires et devises (L0) | Propriétaire | Annexes partenaires, devises | **L4** |
| **S5** avant L5 | C-1, C-3, C-4, C-8, C-9, CU-3, CU-7 (Zambie), LB-1 à LB-4, LB-6, LB-7, RC-3, RC-7, D-3, O2-IMPL | Rapport d'exposition (L0) ; relevés prestataire | Propriétaire, comptable, conseil (à confirmer) | Annexes Colis, soldes, réconciliation | **L5** |
| **S6** avant L6 | D-11, D-12, CU-2, CU-5, CU-7 (RDC), RC-1, RC-2, RC-6 | Accès prestataire réel ; avis RDC | Propriétaire, prestataire, conseil (à confirmer) | Blueprint, devises | **L6** |
| **S7** avant L7 | M-3, C-6, D-9, P-6 | — | Propriétaire | Blueprint | **L7** |

Principe : **L2 (autonome) et L0 (lecture seule) peuvent précéder tout le reste** ; ils minimisent les retours en arrière en fournissant les données dont dépendent les décisions de L3 à L5.

## 9. Interdiction maintenue
Ce document ne démarre aucun lot. **L0, L1, L2 et tous les autres lots exigent votre autorisation écrite distincte.**
