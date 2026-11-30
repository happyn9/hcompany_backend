# Mission 0.3 — État de préparation avant développement

**Statut : DOCUMENT D'AUDIT du 29/11/2026 ; les §6 et §6.1 à 6.3 sont des journaux **historiques** du 29/11 ; corrigé deux fois le 29/11 (cohérence), mis à jour le 30/11/2026 après arbitrages du propriétaire (blueprint v2.7 ; registre des décisions du propriétaire ; voir §10 et `PAYMENTS_0_3_OWNER_ARBITRATION_RECONCILIATION.md`) ; commits antérieurs `1302550`, `b37d357`, `7fbf26d`, `5dde7f9`). Documentation uniquement : aucun code, aucune migration, aucune configuration, aucun déploiement, aucune fusion, aucun test modifiant des données. H-Food et H-Money hors périmètre.**
**Ce document n'autorise aucun lot. Il ne décide rien à la place du propriétaire. Aucun lot ne démarre sans votre autorisation écrite distincte.**

Documents associés : `PAYMENTS_0_3_DECISION_CLOSURE_MATRIX.md` (matrice complète), `PAYMENTS_0_3_DECISION_DEPENDENCY_MAP.md` (dépendances).

## 1. Chiffres
| Mesure | Valeur |
|---|---|
| Décisions suivies (demandées + P-7 de l'audit) | **49** (C-2 comptée **une fois** ; 50 nœuds) |
| **Closes au 30/11** | **3** : M-2, D-9, D-15-NOM |
| **Principes validés, non clos** | **40** (dont M-1, M-4, M-5, D-3, D-11, D-12, O2-IMPL, P-1 à P-7, C-1 à C-9, CU-1 à CU-7, LB-1 à LB-5 et LB-7, RC-3 à RC-6) |
| **Identifiants en conflit : arbitrage requis** | **3** : LB-6, RC-1, RC-2 |
| **En attente, inchangées (non citées)** | **3** : M-3, D-6, RC-7 |
| Non closes par classe (46) | Bloquantes **4** (M-1, P-7, C-1, LB-5) ; Préalables **25** ; Différables **6** ; Dépendances externes **11** |
| Closes (3), classe d'origine | M-2, D-15-NOM : Bloquantes ; D-9 : Différable |
| **Principes transverses** (hors des 49) | **37** : SEC 6, OPS 6, DATA 6, API 5, TEST 5, MIG 5, DOC 4 ; validés en principe, non classés |
| Décisions prises, non rouvertes | D-13, D-14, D-14b, D-15 |

## 2. État de préparation par lot
| Lot | Prêt à être autorisé ? | Ce qui manque (rien n'est supposé) |
|---|---|---|
| **L0** audit lecture seule | **Oui sous réserve** de votre autorisation écrite et d'un accès en lecture (DEP-8) | Aucune décision bloquante ; **seul producteur du rapport O1 et de l'évaluation O2** ; alimente 12 autres décisions (P-1, P-3, CU-6, C-1, C-2b, C-3, C-9, RC-4, LB-1, LB-4, LB-7, O2-IMPL) |
| **L2** blocage du simulé | **Non** (aucune autorisation écrite de lot) | D-15-NOM **close le 30/11** ; **RC-5** principe validé (destinataires, seuils, DSN à vérifier) (canal d'alerte minimal ; Sentry inactif sans DSN, état en production à confirmer). **Aucun inventaire de fonds dans L2** (responsabilité de L0) |
| **L1** socle dormant | **Non** (aucune autorisation écrite de lot) | M-1 principe validé, non clos ; M-2 **close le 30/11** ; **M-4** (principe validé : AC-34 plus tard) ; **M-5** (Session Pooler 5432 communiqué ; **configuration réelle non vérifiée**) |
| **L3** services sur l'intent | **Non** | L1 ; RC-4, D-6, **C-2a** (preuves collectées), C-5 et C-7 selon les preuves retenues |
| **L4** partenaires | **Non** | L1 ; **P-7** (règle), P-1, P-3, P-4, P-5, **CU-1 étape A** (structure et champ marché des offres), CU-6 ; liste issue de L0. **Pas de prestataire réel requis** (interface indépendante de L1 + fournisseur simulé hors production) |
| **L5** grand livre actif | **Non** | L1, L3 ; **C-1, LB-5** ; **C-2b**, C-3, C-4, C-8, C-9 ; D-9 close le 30/11 ; CU-3, CU-7 (Zambie) ; LB-1 à LB-4, LB-6, LB-7 ; RC-3, RC-7 ; **D-3 (ordonnanceur : premier besoin réel en L5)** |
| **L6** remboursements, réconciliation, RDC | **Non** | L5 ; prestataire réel (D-11, DEP-1) ; D-12 ; CU-2, CU-5, CU-7 (RDC) ; RC-1, RC-2, RC-6 ; **CU-1 étape B** (ouverture effective de la RDC) ; **P-6 et CU-4 (différables, à clore avant l'autorisation de L6)** |
| **L7** clôture | **Non** | L3 à L6 ; M-3, C-6 à clore (D-9 n'est **pas** une condition de L7) |

## 3. Décisions pouvant être différées (avec justification ; raisonnement du 29/11, D-9 désormais close)
| ID | Pourquoi différable | Échéance |
|---|---|---|
| M-3 | L1 n'en dépend pas ; l'option 0 est réversible avant mise en production | Avant L7 (planification) |
| P-2 | Le défaut sûr (aucun retrait automatique, PT-8) protège tant qu'elle n'est pas prise | Avant la première échéance de revue |
| P-6 | Un accès payé prend fin à l'échéance ; **rappels manuels : aucun prestataire réel requis** ; **prélèvement automatique : conditionné par D-11 et DEP-1** (dépendance conditionnelle) | **À clore avant l'autorisation de L6** |
| C-6 | Aucune condition de libération ne dépend de la géolocalisation ; non collectée par défaut | Avant L7 |
| CU-4 | `fx_rate_id` nullable ; soldes par devise ; aucune conversion à l'encaissement ni au règlement | Avant L6 |
| D-9 | **Close le 30/11 (historique)** : exclusion de l'automatisation validée ; le **régime manuel avec preuve** est conservé dans la mission ; une **automatisation future** est hors mission et seule elle dépend de D-11, CU-5, CU-7 | ~~Confirmation avant L5~~ (faite), sans dépendre de D-11, CU-5 ni CU-7 ; aucune clôture avant L7 n'est requise |
| O2-IMPL | Non autorisée par D-14b ; caduque à la livraison de L5 | Avant L5, après le rapport d'évaluation |

## 4. Dépendances externes (par fournisseur)
- **Prestataire de paiement (D-11, DEP-1)** : conditionne CU-2, CU-5, LB-2, RC-1, RC-6, D-12, P-6 (**prélèvement seulement**, dépendance conditionnelle) et **l'activation effective d'un accès payant en production** (P-7, dépendance conditionnelle) ; **il ne conditionne ni la décision de la règle P-7, ni la livraison de L4, ni les rappels manuels de P-6, ni la confirmation de l'exclusion de D-9** ; aucun prestataire réel n'est confirmé dans la documentation.
- **Accès et données (DEP-8)** : lecture seule ; aucune base de production n'a été consultée par cette mission.
- **Validation juridique et fiscale en Zambie et en RDC (DEP-6)** : **aucune conformité n'est acquise ni affirmée** ; avis non demandé à ma connaissance (à confirmer).
- **Fournisseur SMS (DEP-7)** : C-5.
- **Ordonnanceur et hébergement** : D-3 à choisir **avant L5** (aucun ordonnanceur n'existe dans le code : les nettoyages se font à l'ouverture des tableaux ou en arrière-plan ; besoin réel : L5 pour la libération automatique des colis, L6 pour la réconciliation ; ni L1 ni, sous réserve de confirmation, L3), M-5, RC-7.
- **Décisions internes** : toutes les autres ; la fonction comptable pour CU-3 est à confirmer.

## 5. Points d'arbitrage (questions du 29/11 : **historiques**, état au 30/11)
Ces questions ont été posées le 29/11. Celles que le registre du propriétaire du 30/11 tranche sont marquées **historique** ; elles sont conservées pour la traçabilité et ne sont plus à poser. « Tranché en principe » ne signifie pas clos techniquement.

| # | Question du 29/11 | Réponse du 30/11 (registre) | Statut |
|---|---|---|---|
| 1 | P-7 : Partner Hub dans le périmètre ? règle ? | Inclus ; régime transitoire ; pas de nouvel accès payant sans paiement confirmé | **Historique** (principe tranché ; échéance et prestataire ouverts) |
| 2 | O1 : autoriser **L0 seul** ; responsables DEP-9 ; seuil LB-5 | Inventaire en lecture seule autorisé **sous conditions** ; autorisation écrite et accès DEP-8 **non prouvés** ; seuil et approbateurs ouverts | **Ouvert** (conditions non remplies ; L0 non commencé) |
| 3 | D-9 : exclusion de l'automatisation ? | Exclusion validée ; manuel avec preuve conservé | **Historique, close** |
| 4 | LB-5 / RC-3 : un seul mécanisme et un seul seuil ? | Mécanisme commun validé ; demandeur ≠ approbateur | **Historique** pour le mécanisme ; **seuil et approbateurs ouverts** |
| 5 | CU-3 : devise comptable de référence | USD proposée (gestion/consolidation), sous confirmation comptable qualifiée | **Historique** pour la proposition ; **confirmation comptable ouverte** |
| 6 | Grappes à valider conjointement | M-2 close ; M-1, M-4 principes validés ; autres grappes : principes validés ; **grappe G4 non validable tant que LB-6 est en conflit** | **Partiellement historique** (voir carte des dépendances §2.2) |
| 7 | D-15-NOM : valider ou remplacer `payments_simulation_enabled` | Nom validé | **Historique, close** |
| 8 | P-6 : échéance « avant l'autorisation de L6 » | Le registre valide le principe (manuel, rappels, pas de prélèvement) mais **ne mentionne pas l'échéance** | **Ouvert** (échéance non confirmée) |
| 9 | C-2 : distinction C-2a / C-2b, C-2 intitulé parent | Confirmé par le registre (§4.2) | **Historique** |
| 10 | D-3 : ordonnanceur requis avant L5 ? | Méthode validée ; « destiné à L5 et L6 » ; fournisseur non choisi ; l'échéance exacte n'est pas reprise | **Partiellement historique** : fournisseur **ouvert** ; D-3 reste **Dépendance externe** |
| 11 | CU-1 : scission CU-1a / CU-1b | Étapes A et B validées en principe ; **CU-1a/CU-1b non adoptés** (CU-1 conservé) | **Historique** pour les étapes ; identifiants **non créés** |

**Questions encore ouvertes au 30/11** : arbitrage des identifiants LB-6, RC-1, RC-2 (conflit) ; collisions E-1..E-3 et MIG-1..5 ; échéance de P-6 ; conditions de O1/L0 ; paramètres, preuves externes et vérifications factuelles listés dans le rapport de réconciliation.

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
| I-O | Cycle artificiel P-7 → L4 → P-7 ; dépendances de D-9 et P-6 bloquantes à tort ; D-3 : échéances discordantes (L1/L6 vs L5) ; C-2 traité comme nœud unique ; formulation O1 « immédiate » ; titre « version 2.1 » | **Corrigés** (§6.2) |
| I-P | CU-1 mêlait la structure du champ marché (avant L4) et l'ouverture effective de la RDC (L6) | **Corrigé** : étapes A et B distinguées ; dépendances D-11, CU-2, CU-7 conservées pour B, non bloquantes pour A (§6.3) |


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

### 6.2 Tableau avant / après (dernière passe)
| # | Sujet | Avant | Après |
|---|---|---|---|
| 1 | P-7 | La dépendance « pour livrer L4 » était extraite comme arête P-7 → L4 alors que L4 dépend de P-7 (cycle artificiel) ; D-11 et DEP-1 comptés comme dépendances bloquantes | P-7 est une décision **avant L4** ; ses dépendances bloquantes : P-1, P-3, CU-6 ; **D-11 et DEP-1 : conditionnelles** (activation effective en production seulement) ; L4 sans prestataire réel ; plus d'arête vers L4 |
| 2 | D-3 | Matrice et état de préparation : avant L5 ; registre du blueprint : « L1/L6 » | **Avant L5** partout (besoin réel analysé : L1 aucun ; L3 évaluation à la demande, à confirmer ; L5 requis ; L6 requis) ; DEP-3 et registre alignés |
| 3 | C-2 | Traité comme un nœud unique mêlant C-2a et C-2b ; C-7 pris dans le cycle de G2 | C-2 = intitulé général ; nœuds **C-2a** et **C-2b** ; C-1 dépend de C-2b ; C-6 et C-7 dépendent de C-2a ; G2 = {C-1, C-2b, C-3, C-8} ; nouvelle grappe {C-2a, C-7} |
| 4 | D-9 | Dépendait de D-11, CU-5, CU-7 ; grappe CU-5/D-9 | Distinction : (1) **confirmation de l'exclusion** (aucune dépendance) ; (2) **régime manuel** conservé ; (3) **automatisation future** (conditionnelle à D-11, CU-5, CU-7). CU-5 → D-9 conservé ; D-9 → CU-5 retiré ; grappe CU-5/D-9 supprimée parce qu'artificielle |
| 5 | O1 | Blueprint : « la procédure O1 s'applique immédiatement », « O1 immédiatement » (laisse croire que rapport et procédure existent) | Reformulé : **L0 produit le rapport** ; **DEP-9 et LB-5 conditionnent l'application** ; **O2 : évaluation sans implémentation** ; **D-14 reste applicable dans l'attente du rapport**, sans prétendre que l'inventaire est réalisé |
| 6 | P-6 | Dépendance à D-11/DEP-1 unique | **Conditionnelle** : rappels manuels sans prestataire réel ; prélèvement conditionné par D-11 et DEP-1 |
| 7 | Titre du blueprint | « version 2.1 » dans le titre, v2.4 dans le statut | Titre et statut : **v2.5** |

### 6.3 Tableau avant / après (passe finale)
| # | Sujet | Avant | Après |
|---|---|---|---|
| 1 | Références de version | Matrice et carte : « blueprint v2.4 » ; blueprint v2.5 | Les quatre documents désignent le **blueprint v2.5** comme référence actuelle ; dates, commits et historiques inchangés |
| 2 | D-3 | Citée dans la phrase « Différables (7) » de la carte (8 éléments énumérés) | Retirée de la liste des différables ; **D-3 reste Dépendance externe**, échéance **avant L5** ; 6 / 25 / 7 / 11 = 49 |
| 3 | CU-1 | Une seule échéance et des dépendances D-11, CU-2, CU-7 présentées comme bloquantes pour L4 | **Étape A** (structure, champ marché, avant L4 ; aucun prestataire requis) ; **étape B** (ouverture effective de la RDC, avant L6 ; D-11, CU-2, CU-7 conservées). Scission **CU-1a/CU-1b proposée**, identifiants non créés, classe inchangée (Préalable) |

## 7. Vérifications documentaires
| Vérification | Résultat |
|---|---|
| Chaque décision listée par vous a une ligne dans la matrice | Oui (48 + P-7 = 49 identifiants uniques ; C-2 comptée une fois) |
| D-13, D-14, D-14b, D-15 non traitées comme ouvertes | Oui : `D-15-NOM` est close depuis le 30/11 ; seule `O2-IMPL` reste non close (principe validé : évaluation seulement) |
| Aucun principe validé présenté comme clôture technique | Oui : seules M-2, D-9, D-15-NOM sont closes ; 40 principes restent non clos ; 3 conflits d'identifiants ; 3 inchangées (recomptage à partir de la matrice) |
| Champs sans information marqués « à confirmer » | Oui |
| Aucune conformité juridique affirmée | Oui |
| Aucun solde fictif converti en argent réel | Oui (aucun contenu LB-6 n'est tranché : **LB-6 est en conflit d'identifiant** ; la règle « jamais de conversion » vient des lots et du registre LB-1/LB-4) |
| Un statut inconnu n'est jamais un échec automatique | Oui (RC-6 : défaut = jamais un échec sans preuve négative) |
| Fichiers de code ou de configuration inchangés | Voir le rapport de livraison (diff limité à `docs/`) |
| Chiffres au 30/11 (v2.7) : 49 suivies = 3 closes + 40 principes validés non clos + 3 conflits + 3 inchangées ; non closes (46) : 4 bloquantes, 25 préalables, 6 différables, 11 dépendances externes ; 37 principes transverses à part. *Les chiffres 49 ouvertes / 6-25-7-11 du 29/11 sont historiques* | Oui (recalculés par script à partir de la matrice) |
| Échéances des différables identiques dans les trois livrables | Oui |
| Aucune dépendance réelle supprimée pour simplifier les grappes | Oui (liens extraits de la matrice ; lien faible CU-3→CU-4 conservé et qualifié) |
| Tests exécutés | Aucun (documentation) |

## 8. Ordre recommandé des prochains travaux (recommandation, pas une décision)
| Étape | Décisions à fermer | Informations à obtenir | Qui valide | Documents à actualiser | Lot qui pourra ensuite être autorisé |
|---|---|---|---|---|---|
| **S0** cadrage immédiat | ~~D-15-NOM~~ (close le 30/11) ; RC-5 (minimum) ; autorisation de **L0 seul** pour le rapport O1 | État de Sentry en production ; accès en lecture (DEP-8) | Propriétaire | Blueprint §9 | **L2** ; **L0** (indépendants l'un de l'autre) |
| **S0b** application d'O1 (après le rapport de L0) | LB-5/RC-3 ; DEP-9 (responsables) | Rapport O1 de L0 | Propriétaire | Annexe soldes §4 | — (procédure, pas un lot) |
| **S1** faits à obtenir (parallèle) | — | M-5 (pooler) ; ordonnanceur ; sauvegardes ; shortlist de prestataires ; démarrage de l'avis juridique | Propriétaire, hébergeur, conseil (à confirmer) | Annexes Alembic, réconciliation | — |
| **S2** avant L1 | M-1 (diff de L1) ; ~~M-2~~ (close le 30/11) ; M-4 (AC-34) ; M-5 (vérification factuelle) | — | Propriétaire | Annexe Alembic | **L1** |
| **S3** avant L3 | RC-4, D-6, **C-2a** (preuves collectées), C-5/C-7 selon retenue | Données L0 colis | Propriétaire | Annexe Colis | **L3** |
| **S4** avant L4 | P-7 (règle), P-1, P-3, P-4, P-5, **CU-1 étape A**, CU-6 | Liste des partenaires et devises (L0) ; **pas de prestataire réel nécessaire** | Propriétaire | Annexes partenaires, devises | **L4** |
| **S5** avant L5 | C-1, **C-2b**, C-3, C-4, C-8, C-9, CU-3, CU-7 (Zambie), LB-1 à LB-4, LB-6, LB-7, RC-3, RC-7, **D-3**, O2-IMPL ; D-9 (close le 30/11) | Rapport d'exposition (L0) ; relevés prestataire | Propriétaire, comptable, conseil (à confirmer) | Annexes Colis, soldes, réconciliation | **L5** |
| **S6** avant L6 | D-11, D-12, CU-2, CU-5, CU-7 (RDC), **CU-1 étape B**, RC-1, RC-2, RC-6 ; différables **P-6**, CU-4 | Accès prestataire réel ; avis RDC | Propriétaire, prestataire, conseil (à confirmer) | Blueprint, devises | **L6** |
| **S7** avant L7 | M-3, C-6 | — | Propriétaire | Blueprint | **L7** |

Principe : **L2 (autonome) et L0 (lecture seule) peuvent précéder tout le reste** ; ils minimisent les retours en arrière en fournissant les données dont dépendent les décisions de L3 à L5.

## 9. Interdiction maintenue
Ce document ne démarre aucun lot. **L0, L1, L2 et tous les autres lots exigent votre autorisation écrite distincte.**

## 10. Mise à jour du 30/11 : ce qui est réellement prêt, et ce qui ne l'est pas
Source : `PAYMENTS_0_3_OWNER_DECISIONS_REGISTER_2026-11-30.md` (registre du propriétaire). **La documentation n'est pas déclarée prête pour le développement.** Raisons :
1. **DOC-4** (revue croisée finale) : méthode validée, **revue non effectuée** ; le dossier consolidé n'a pas été présenté au propriétaire.
2. **3 identifiants en conflit** (LB-6, RC-1, RC-2) et 2 collisions de nomenclature (E-1..E-3, MIG-1..5) attendent arbitrage ; rien n'a été fusionné ni renommé.
3. Presque toutes les décisions sont des **principes validés, non clos** : seuils, durées, montants, responsables, outils restent **ouverts**.
4. **M-5** : Session Pooler 5432 est une information communiquée, **non vérifiée**. **D-11** : ni contrat ni sandbox. **D-12** : aucun test en fonds réels, plan écrit manquant. **O1/L0** : l'autorisation écrite et l'accès DEP-8 ne sont pas prouvés ; L0 n'est pas commencé.
5. **Aucune autorisation d'implémenter n'existe** pour aucun lot (L0 à L7).

Avant toute proposition de passage au développement : rapport précis (documents modifiés, incohérences résolues, points ouverts, dépendances externes) ; la base est `PAYMENTS_0_3_OWNER_ARBITRATION_RECONCILIATION.md`.
