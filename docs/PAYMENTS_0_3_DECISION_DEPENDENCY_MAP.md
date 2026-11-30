# Mission 0.3 — Carte des dépendances entre décisions et lots

**Statut : DOCUMENT D'AUDIT du 29/11/2026, corrigé le 29/11, mis à jour le 30/11 (référence : blueprint v2.7 ; M-2, D-9, D-15-NOM closes ; les nœuds closes restent dans le graphe). Documentation uniquement. Ne décide rien, n'autorise aucun lot.**
Les liens sont **extraits de la colonne « Dépendances » de la matrice** (`PAYMENTS_0_3_DECISION_CLOSURE_MATRIX.md`), pas ajoutés après coup.

## 1. Décisions à fermer avant chaque lot (classe Bloquante ou Préalable)
| Lot | Décisions à fermer avant son autorisation | Remarques |
|---|---|---|
| **L0** audit (lecture seule) | aucune décision bloquante ; **prérequis** : autorisation écrite, accès en lecture (DEP-8) | **L0 est le seul lot qui produit le rapport O1** (inventaire des fonds : vérifié / non démontré / inconnu) et le rapport d'évaluation O2 ; il alimente P-1, P-3, CU-6, C-1, C-2b, C-3, C-9, RC-4, LB-1, LB-4, LB-7, O2-IMPL. **LB-5 et DEP-9 ne bloquent pas la production du rapport** : ils conditionnent son **application** (procédure O1) |
| **L2** blocage du simulé | **D-15-NOM** (Bloquante ; **close le 30/11** : `payments_simulation_enabled`) ; **RC-5** (canal d'alerte minimal ; Sentry sans DSN est inactif : à confirmer) | Lot autonome : aucune migration ; **aucune variable de production à modifier** (défaut faux) ; **ne produit aucun inventaire de fonds** (responsabilité de L0) ; ne dépend d'aucune décision de L0 ni de L1 |
| **L1** socle dormant | **M-1** (Bloquante ; principe validé, non clos : l'élément distinct du diff de L1 n'existe qu'en L1) ; **M-2** (Bloquante ; **close le 30/11**) ; **M-4** (Préalable ; principe validé, test AC-34 à passer) ; **M-5** (Dépendance externe : Session Pooler 5432 communiqué par le propriétaire, **configuration réelle à vérifier**) | D-11 **n'est pas** nécessaire pour L1 si l'interface est indépendante du prestataire (à confirmer) |
| **L3** services sur l'intent | RC-4 ; D-6 ; **C-2a** (preuves **collectées**, qui ne libèrent rien) ; C-5 (si E-2 est collectée) ; C-7 (si photos) | Dépend aussi de L1 ; paramètres colis issus de L0 |
| **L4** partenaires | **P-7** (Bloquante : la **règle** doit être décidée **avant** L4 ; la décision ne dépend pas de L4) ; P-1, P-3, P-4, P-5 ; **CU-1 étape A** (structure et champ marché des offres : **aucun prestataire réel requis**) ; CU-6 | Dépend de L1 ; liste issue de L0. **L4 ne nécessite pas de prestataire réel** : une interface indépendante (L1) et le fournisseur simulé hors production suffisent. D-11 et DEP-1 ne conditionnent que l'**activation effective** d'un accès payant en production (dépendance conditionnelle) |
| **L5** grand livre actif | **C-1**, **LB-5** (Bloquantes) ; **C-2b** (seuils de **validation financière**), C-3, C-4, C-8, C-9 ; CU-3 ; CU-7 (Zambie) ; LB-1, LB-2, LB-3, LB-4, LB-6, LB-7 ; RC-3 ; RC-7 ; D-3 | Dépend de L1 et L3 ; O2-IMPL à décider avant (sa valeur disparaît à la livraison de L5) |
| **L6** remboursements réels, réconciliation, RDC | D-11, D-12 ; CU-2, CU-5 ; CU-7 (RDC) ; RC-1, RC-2, RC-6 ; **CU-1 étape B** (ouverture effective de la RDC) ; **P-6 (différable : à clore avant l'autorisation de L6 ; rappels manuels sans prérequis, prélèvement conditionné par D-11 et DEP-1)** ; CU-4 (différable, avant L6) | Dépend de L5 et d'un prestataire réel (DEP-1) |
| **L7** clôture | aucune bloquante ; différables à clore : M-3, C-6 | Dépend de L3 à L6. **D-9 n'est pas une condition de L7** : sa seule décision (confirmer l'exclusion de l'automatisation) est à prendre avant L5, sans dépendre de D-11, CU-5 ni CU-7 |

**Différables (7 au total ; 6 non closes, D-9 étant close depuis le 30/11)** et échéance unique, identique dans les trois livrables : M-3 (avant L7, planification) ; P-2 (avant la première échéance de revue) ; **P-6 (à clore avant l'autorisation de L6)** ; C-6 (avant L7) ; CU-4 (avant L6) ; **D-9 (close le 30/11)** ; O2-IMPL (avant L5, après le rapport d'évaluation).

**D-3 n'est pas différable** : c'est une **Dépendance externe** (ordonnanceur), échéance **avant L5** (premier besoin réel : libération automatique des colis ; L1 n'en a pas besoin, L3 peut évaluer à la demande — à confirmer ; réutilisé par L6).

**Trois choses distinctes à ne pas confondre (O1)** : (1) l'**inventaire des fonds** = rapport en lecture seule, produit par **L0 uniquement** ; (2) la **procédure opérationnelle** O1 = documentaire, **non encore applicable** : elle exige le rapport de L0, les responsables (DEP-9) et le seuil LB-5. **Dans l'attente du rapport, aucun inventaire n'est supposé réalisé** : la protection conservatoire D-14 reste applicable (un retrait n'est validé que pour la part dont l'origine est démontrée par pièce individuelle consignée ; à défaut, il est mis en attente avec motif — modalités à confirmer par vous) ; (3) les **contrôles techniques éventuels** = O2 : évaluation dans L0, **aucune implémentation autorisée**, caduque à la livraison de L5.

## 2. Grappes de décisions mutuellement dépendantes (à valider conjointement)

- M-1, M-2, M-4
- P-3, P-5
- P-1, P-2
- CU-6, P-7
- C-1, C-2b, C-3, C-8
- C-2a, C-7
- CU-3, CU-4
- LB-5, RC-3
- LB-3, LB-6, LB-7



**Contrôle automatique** : les grappes ci-dessus sont les composantes fortement connexes du graphe extrait de la matrice ; **aucune dépendance réelle n'a été supprimée pour les faire disparaître**. Elles sont à valider **conjointement** : fermer une décision seule risquerait de la contredire ensuite. Quatre grappes sont détaillées (celles que vous avez désignées) ; les autres sont résumées au §2.2.

### 2.1 Grappes détaillées

#### Grappe G1 — M-1 / M-2 (avec M-4 ; entrée : M-5)
| | |
|---|---|
| **Nature du cycle** | M-1 (autoriser l'option 0 et la ligne dans `entrypoint.sh`) suppose les noms (M-2) et le comportement si le schéma est absent (M-4) ; M-2 et M-4 n'ont de sens que si M-1 est accordée. **M-5** (pooler) est une **entrée** (information) de M-1 : elle n'est pas dans le cycle |
| **Proposition cohérente** | M-1 : oui, option 0 ; M-2 : `alembic_payments/` et `alembic_version_payments` ; M-4 : paiements « indisponibles » si le schéma est absent, le reste de l'API continue |
| **Alternatives** | (a) fusion classique : adapter des tests H-Food, **refusée à ce jour** ; (b) autre nom/emplacement : acceptable, mais à figer avant la première révision ; (c) refus du démarrage si le schéma est absent : coupe toute l'API |
| **Conséquences** | Deux historiques à exploiter (RK-9) ; aucune clé étrangère vers les tables existantes ; reprise par réconciliation après restauration ancienne (annexe Alembic §5) ; M-3 (convergence) reste libre |
| **Ordre d'implémentation après validation (dans L1)** | 1. environnement `alembic_payments/` et table de version ; 2. verrou de migration selon la réponse M-5 ; 3. ligne dans `entrypoint.sh` (élément distinct du diff) ; 4. contrôle de santé `payments_schema_ready` et mode « indisponible » ; 5. tests MIG-1 à 7 et AC-34 ; 6. première révision vide puis tables |

#### Grappe G2 — C-1 / C-3 (avec C-2b, C-8 ; liées sans être dans le cycle : C-7, C-9, RC-2)
| | |
|---|---|
| **Nature du cycle** | La durée de la fenêtre (C-1) dépend du SLA d'agence et du délai de décision (C-3) pour que les litiges soient traitables ; C-3 dépend de la durée de la fenêtre. C-8 (libération anticipée) et C-2b (seuils par palier) modifient la fenêtre effective ; C-7 (conservation des photos, aval du cycle : elle dépend de C-1 mais aucune de ces décisions ne dépend d'elle) doit couvrir fenêtre + SLA + décision |
| **Proposition cohérente** | **Contraintes** plutôt que valeurs (aucun nombre n'est imposé ici) : (i) palier de valeur → fenêtre (C-1) et preuves exigées (C-2b) ; (ii) C-3 = SLA d'agence + délai admin, **fixés d'après les durées de résolution des litiges Billets (L0)** ; (iii) C-7 ≥ fenêtre + SLA + délai de décision du palier le plus long ; (iv) C-9 > durée de trajet attendue ; (v) C-8 : libération anticipée seulement avec confirmation conforme des **deux** parties et preuve du palier ; (vi) RC-2 (`T_max` d'un paiement) cohérent avec C-9 |
| **Alternatives** | Fenêtre uniforme ou par catégorie (annexe Colis §4) ; C-8 par le destinataire seul (plus rapide, collusion possible) ; SLA court (pression sur les agences) ou long (fonds immobilisés) |
| **Conséquences** | Tant que C-1 n'est pas fixée, **rien n'est libéré** (échec sûr, CG-P3) : trésorerie des agences bloquée (RK-10) ; des fenêtres longues augmentent la charge d'arbitrage |
| **Ordre d'implémentation après validation** | **L3** : `deliver` ne libère plus ; collecte et stockage des preuves (C-2a, C-7) ; litige d'office. **L5** : paramètres administrables (C-1, C-3, C-9 par palier) ; libération anticipée (C-8) ; exécution des décisions de litige (C-4) ; libération unique par colis |

#### Grappe G3 — CU-3 / CU-4
| | |
|---|---|
| **Nature du cycle** | La devise comptable de référence (CU-3) détermine quelles paires de taux sont nécessaires ; la disponibilité d'une source de taux fiable (CU-4) peut conditionner le choix de CU-3. **Le lien CU-4 → CU-3 est fort ; le lien CU-3 → CU-4 est de simple information** (conservé, non supprimé) |
| **Proposition cohérente** | Décider **CU-3 d'abord**, avec la comptabilité (justification écrite, aucune devise imposée ici) ; CU-4 ensuite : table propre `payment_fx_rate`, saisie manuelle par un rôle restreint, taux conservé à chaque écriture |
| **Alternatives** | Référence ZMW (cohérent avec l'existant, convertit l'USD de la RDC) ; référence USD (cohérent avec la RDC et les prix partenaires en USD, convertit le ZMW) ; taux automatiques d'un fournisseur (dépendance externe) |
| **Conséquences** | Aucun mouvement d'argent ne dépend des taux (annexe devises règle 6) ; sans CU-4, `fx_rate_id` reste vide et les rapports consolidés sont incomplets ; implications fiscales : CU-7 |
| **Ordre d'implémentation après validation** | **L1** : table et colonnes nullables ; **L5** : montant de référence si CU-3 décidée ; **L6** : saisie et validation des taux (CU-4), rapports consolidés |

#### Grappe G4 — LB-3 / LB-6 (avec LB-7 ; entrée : LB-1)
| | |
|---|---|
| **Nature du cycle** | La communication aux bénéficiaires (LB-3) doit précéder toute annulation (LB-6) ; la politique d'annulation (LB-6) détermine le contenu de la communication ; la date de bascule (LB-7) cadre les deux |
| **Proposition cohérente** | Séquence : LB-1 (liste des comptes de démonstration) → LB-6 (annulation **par constat**, jamais par effacement ni conversion en argent réel) → LB-3 (texte factuel, validé) → délai de réclamation (durée **à confirmer**) → LB-7 (date) |
| **Alternatives** | Annulation sans communication (déconseillée : bénéficiaires trompés) ; conservation sans annulation (affichage trompeur durable) ; communication individualisée par bénéficiaire |
| **Conséquences** | Les montants non démontrés restent « en vérification », jamais retirables ; aucun solde fictif n'est converti en argent réel ; réclamations à traiter par preuve |
| **Ordre d'implémentation après validation** | **L0** : inventaire et liste candidate ; **L5** : envoi des communications, puis délai, puis écritures d'ouverture et constats d'annulation à la date de bascule |

### 2.2 Autres grappes détectées (résumé)
| Grappe | Proposition | Alternatives |
|---|---|---|
| P-3 / P-5 (qui valide / qui peut accorder) | Le propriétaire valide les conversions ; l'octroi administratif est réservé à un rôle restreint avec motif | Délégation à tout administrateur ; propriétaire seul |
| P-1 / P-2 (date de revue / comportement à l'échéance) | Date après L0 ; file « à décider », aucun retrait automatique | Coupure après préavis |
| P-7 / CU-6 (Partner Hub / devise historique des offres) | Décider P-7 (périmètre et règle) puis confirmer les devises des offres une à une | Exclure le Partner Hub (à décider explicitement) |
| C-2a / C-7 (preuves collectées / conservation des photos) | Décider ensemble : si des photos sont collectées, leur durée de conservation est fixée avant le premier stockage | Ne pas collecter de photos (E-3 abandonnée) |
| LB-5 / RC-3 (double approbation) | **Un seul** mécanisme et un seul seuil | Deux seuils distincts |

**Cycle retiré parce qu'il était artificiel (et non supprimé pour simplifier)** : CU-5 / D-9. La confirmation de l'exclusion (D-9) ne dépend plus de CU-5, D-11 ni CU-7 (ces trois ne conditionnent qu'une automatisation future, hors mission) ; CU-5 conserve sa dépendance à D-9 (il faut savoir si un canal automatique est dans le périmètre). **P-7 → L4 → P-7** est supprimé de la même façon : la règle P-7 se décide avant L4 sans en dépendre.

### 2.3 Statut des grappes au 30/11 (registre du propriétaire ; aucun lien supprimé)
| Grappe | Statuts des membres | Lecture |
|---|---|---|
| G1 M-1 / M-2 / M-4 | M-1 principe validé, non clos ; **M-2 close** ; M-4 principe validé, non clos | Cycle documentaire levé pour M-2 ; M-1 reste non clos (élément distinct du diff de L1) ; M-5 = information non vérifiée |
| G2 C-1 / C-2b / C-3 / C-8 | principes validés (paliers, preuves, SLA, confirmation des deux parties) | Valeurs ouvertes, à fixer après L0 conjointement |
| {C-2a, C-7} | principes validés | Durée de conservation (jours) ouverte |
| G3 CU-3 / CU-4 | principes validés | Confirmation comptable qualifiée et sources de taux ouvertes |
| G4 LB-3 / LB-6 / LB-7 | LB-3 et LB-7 principes validés ; **LB-6 identifiant en conflit** | **Grappe non validable tant que LB-6 n'est pas arbitré** ; LB-7 en dépend (registre) |
| {LB-5, RC-3} | principes validés, mécanisme commun | Seuil et approbateurs ouverts |
| {P-1, P-2}, {P-3, P-5}, {CU-6, P-7} | principes validés | Dates, délégué, rôles, échéance ouverts |


## 3. Décisions « racines » (débloquent le plus de choses)
| Racine | Débloque (liens extraits de la matrice) |
|---|---|

| **L0** | C-1, C-2b, C-3, C-9, CU-6, LB-1, LB-4, LB-7, O2-IMPL, P-1, P-3, RC-4 |
| **D-11** | CU-2, CU-5, D-12, LB-2, RC-1, RC-6 |
| **CU-7** | CU-2, CU-3, CU-4, CU-5, LB-4 |
| **DEP-1** | CU-2, D-11, LB-2, RC-1, RC-6 |
| **P-3** | CU-6, P-1, P-2, P-5, P-7 |
| **C-3** | C-1, C-2b, C-4, C-9 |
| **C-1** | C-2b, C-3, C-7, C-8 |
| **LB-5** | LB-7, O2-IMPL, RC-3 |
| **P-1** | P-2, P-4, P-7 |
| **C-8** | C-1, C-2b |
| **C-5** | C-2a, C-8 |
| **C-2a** | C-6, C-7 |

## 4. Table complète « dépend de » (extraite)
| Nœud | Dépend de (bloquant) | Dépendance conditionnelle (ne bloque ni la décision ni le lot) |
|---|---|---|
| M-1 | D-10, M-2, M-4, M-5 | — |
| M-2 | M-1 | — |
| M-3 | D-10 | — |
| M-4 | D-13, M-1 | — |
| M-5 | — | — |
| P-1 | L0, P-2, P-3 | — |
| P-2 | P-1, P-3 | — |
| P-3 | L0, P-5 | — |
| P-4 | P-1 | — |
| P-5 | P-3 | — |
| P-6 | — | D-11, DEP-1 (conditionnelle) |
| P-7 | CU-6, P-1, P-3 | D-11, DEP-1 (conditionnelle) |
| C-1 | C-2b, C-3, C-8, L0 | — |
| C-3 | C-1, L0 | — |
| C-4 | C-3 | — |
| C-5 | DEP-7 | — |
| C-6 | C-2a | — |
| C-7 | C-1, C-2a | — |
| C-8 | C-1, C-5 | — |
| C-9 | C-3, L0 | — |
| CU-1 | — | CU-2, CU-7, D-11 (conditionnelle) |
| CU-2 | CU-7, D-11, DEP-1 | — |
| CU-3 | CU-4, CU-7 | — |
| CU-4 | CU-3, CU-7 | — |
| CU-5 | CU-7, D-11, D-9 | — |
| CU-6 | L0, P-3, P-7 | — |
| CU-7 | DEP-6 | — |
| LB-1 | L0 | — |
| LB-2 | D-11, DEP-1 | — |
| LB-3 | LB-6, LB-7 | — |
| LB-4 | CU-7, L0 | — |
| LB-5 | DEP-9, RC-3 | — |
| LB-6 | LB-1, LB-3 | — |
| LB-7 | L0, L3, L4, LB-1, LB-2, LB-3, LB-4, LB-5, LB-6 | — |
| RC-1 | D-11, DEP-1 | — |
| RC-2 | C-9, RC-1 | — |
| RC-3 | LB-5 | — |
| RC-4 | L0, RC-2 | — |
| RC-5 | — | — |
| RC-6 | D-11, DEP-1 | — |
| RC-7 | — | — |
| D-3 | DEP-3 | — |
| D-6 | — | — |
| D-9 | — | CU-5, CU-7, D-11 (conditionnelle) |
| D-11 | DEP-1 | — |
| D-12 | D-11, DEP-5 | — |
| D-15-NOM | D-13, D-15 | — |
| O2-IMPL | D-14b, L0, LB-5 | — |
| C-2a | C-5, C-7 | — |
| C-2b | C-1, C-3, C-8, L0 | — |

**C-2** est un intitulé général, pas une décision distincte : le graphe porte les deux sous-décisions **C-2a** et **C-2b** (49 décisions, 50 nœuds).

## 5. Dépendances conditionnelles (extraites)
| Décision | Conditionnée par | Ce que cela conditionne |
|---|---|---|
| P-6 | D-11, DEP-1 | Le **prélèvement automatique** seulement ; les rappels manuels n'exigent aucun prestataire réel |
| P-7 | D-11, DEP-1 | L'**activation effective** d'un accès payant en production seulement ; ni la décision de la règle, ni la livraison de L4 (interface indépendante + fournisseur simulé hors production) |
| CU-1 | D-11, CU-2, CU-7 | **Réelles pour l'étape B** (ouverture effective de la RDC, avant L6) ; **ne bloquent pas l'étape A** (champ marché, avant L4) |
| D-9 | D-11, CU-5, CU-7 | Une **automatisation future** des versements (hors Mission 0.3) ; ni la confirmation de l'exclusion, ni le régime manuel conservé |

## 6. Dépendances externes, regroupées par fournisseur
| Qui | Décisions qui en dépendent (toutes classes ; les 11 de classe « Dépendance externe » sont listées dans la matrice) | Ce qu'il faut obtenir |
|---|---|---|
| **Prestataire de paiement** (D-11, DEP-1) | D-11, CU-2, CU-5, LB-2, RC-1, RC-6, D-12, P-6 (prélèvement), P-7 (activation payante en production seulement) | Statut, rappel, relevé, remboursement, USD/RDC, sandbox, barème d'interrogation, sémantique « introuvable » |
| **Accès et données** (DEP-8) | O2-IMPL, P-1, CU-6, LB-1, LB-4, C-1, C-9 | Lecture seule sur copie ou accès fourni par vous ; aucune base de production touchée par moi |
| **Validation juridique/fiscale** (DEP-6) | CU-7, CU-5, LB-4 (si recouvrement), D-9 (automatisation future seulement) | Avis écrit pour la Zambie et pour la RDC : détention de fonds, séquestre, change, versement |
| **Fournisseur SMS** (DEP-7) | C-5 | Prestataire, coût, couverture |
| **Ordonnanceur / hébergement** (DEP-3) | D-3 (avant L5), M-5, RC-7 | Ordonnanceur, pooler de connexions, capacités de sauvegarde (à confirmer) |
| **Supervision** | RC-5 | Existence d'un DSN Sentry en production (à confirmer) |
| **Décisions internes de H-Company** | toutes les autres | Votre arbitrage ; comptable pour CU-3 (à confirmer) |

## 7. Lots et dépendances entre lots (rappel du blueprint §6.1, inchangé)
L2 autonome ; L1 après M-1 ; L3 et L4 après L1 ; L5 après L1 et L3 ; L6 après L5 et DEP-1 ; L7 après L3 à L6. Aucune dépendance de lot n'a été modifiée par cet audit.

