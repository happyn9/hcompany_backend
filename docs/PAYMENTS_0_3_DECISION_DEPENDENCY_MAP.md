# Mission 0.3 — Carte des dépendances entre décisions et lots

**Statut : DOCUMENT D'AUDIT du 29/11/2026 (référence : commit `1302550`). Documentation uniquement. Ne décide rien, n'autorise aucun lot.**
Les liens sont **extraits de la colonne « Dépendances » de la matrice** (`PAYMENTS_0_3_DECISION_CLOSURE_MATRIX.md`), pas ajoutés après coup.

## 1. Décisions à fermer avant chaque lot (classe Bloquante ou Préalable)
| Lot | Décisions à fermer avant son autorisation | Remarques |
|---|---|---|
| **L0** audit (lecture seule) | aucune décision bloquante ; **prérequis** : autorisation écrite, accès en lecture (DEP-8) | L0 produit les données dont dépendent P-1, P-3, P-4, CU-6, C-1, C-2, C-3, C-9, RC-4, LB-1, LB-4, LB-7, O2-IMPL |
| **L2** blocage du simulé | **D-15-NOM** (Bloquante) ; **RC-5** (canal d'alerte minimal ; Sentry sans DSN est inactif : à confirmer) | Lot autonome : aucune migration ; **aucune variable de production à modifier** (défaut faux) |
| **L1** socle dormant | **M-1**, **M-2** (Bloquantes) ; **M-4** (Préalable) ; **M-5** (Dépendance externe : information) | D-11 **n'est pas** nécessaire pour L1 si l'interface est indépendante du prestataire (à confirmer) |
| **L3** services sur l'intent | RC-4 ; D-6 ; C-2 (preuves collectées) ; C-5 (si E-2 est collectée) ; C-7 (si photos) | Dépend aussi de L1 ; paramètres colis issus de L0 |
| **L4** partenaires | **P-7** (Bloquante) ; P-1, P-3, P-4, P-5 ; CU-1 (champ marché) ; CU-6 | Dépend de L1 ; liste des partenaires issue de L0 |
| **L5** grand livre actif | **C-1**, **LB-5** (Bloquantes) ; C-2 (seuils), C-3, C-4, C-8, C-9 ; CU-3 ; CU-7 (Zambie) ; LB-1, LB-2, LB-3, LB-4, LB-6, LB-7 ; RC-3 ; RC-7 ; D-3 | Dépend de L1 et L3 ; O2-IMPL à décider avant (sa valeur disparaît à la livraison de L5) |
| **L6** remboursements réels, réconciliation, RDC | D-11, D-12 ; CU-2, CU-5 ; CU-7 (RDC) ; RC-1, RC-2, RC-6 ; CU-1 (RDC) | Dépend de L5 et d'un prestataire réel (DEP-1) |
| **L7** clôture | aucune bloquante ; différables à clore : M-3, C-6, D-9 | Dépend de L3 à L6 |

**Différables (7)** : M-3, P-2, P-6, C-6, CU-4, D-9, O2-IMPL (justification dans la matrice).

## 2. Grappes de décisions mutuellement dépendantes (à décider ensemble)

- M-1, M-2, M-4
- P-3, P-5
- P-1, P-2
- CU-6, P-7
- C-1, C-2, C-3, C-7, C-8
- CU-3, CU-4
- CU-5, D-9
- LB-5, RC-3
- LB-3, LB-6, LB-7

Lecture : une décision d'une grappe ne peut pas être fermée seule de façon cohérente ; elles se présentent donc ensemble à votre arbitrage.
**Doublon probable** : LB-5 et RC-3 décrivent la même mécanique (double approbation) : un seul seuil serait plus simple (arbitrage demandé).

## 3. Décisions « racines » (débloquent le plus de choses)
| Racine | Débloque (liens extraits de la matrice) |
|---|---|

| **L0** | C-1, C-2, C-3, C-9, CU-6, LB-1, LB-4, LB-7, O2-IMPL, P-1, P-3, RC-4 |
| **D-11** | CU-1, CU-2, CU-5, D-12, D-9, LB-2, P-6, P-7, RC-1, RC-6 |
| **CU-7** | CU-1, CU-2, CU-3, CU-4, CU-5, D-9, LB-4 |
| **DEP-1** | CU-2, D-11, LB-2, P-6, RC-1, RC-6 |
| **P-3** | CU-6, P-1, P-2, P-5, P-7 |
| **C-2** | C-1, C-6, C-7 |
| **C-3** | C-1, C-4, C-9 |
| **C-1** | C-3, C-7, C-8 |
| **LB-5** | LB-7, O2-IMPL, RC-3 |
| **P-1** | P-2, P-4, P-7 |
| **C-5** | C-2, C-8 |
| **LB-6** | LB-3, LB-7 |

## 4. Table complète « dépend de » (extraite)
| Décision | Dépend de |
|---|---|
| M-1 | D-10, M-2, M-4, M-5 |
| M-2 | M-1 |
| M-3 | D-10 |
| M-4 | D-13, M-1 |
| M-5 | — |
| P-1 | L0, P-2, P-3 |
| P-2 | P-1, P-3 |
| P-3 | L0, P-5 |
| P-4 | P-1 |
| P-5 | P-3 |
| P-6 | D-11, DEP-1 |
| P-7 | CU-6, D-11, P-1, P-3 |
| C-1 | C-2, C-3, C-8, L0 |
| C-2 | C-5, C-7, L0 |
| C-3 | C-1, L0 |
| C-4 | C-3 |
| C-5 | DEP-7 |
| C-6 | C-2 |
| C-7 | C-1, C-2 |
| C-8 | C-1, C-5 |
| C-9 | C-3, L0 |
| CU-1 | CU-2, CU-7, D-11 |
| CU-2 | CU-7, D-11, DEP-1 |
| CU-3 | CU-4, CU-7 |
| CU-4 | CU-3, CU-7 |
| CU-5 | CU-7, D-11, D-9 |
| CU-6 | L0, P-3, P-7 |
| CU-7 | DEP-6 |
| LB-1 | L0 |
| LB-2 | D-11, DEP-1 |
| LB-3 | LB-6, LB-7 |
| LB-4 | CU-7, L0 |
| LB-5 | DEP-9, RC-3 |
| LB-6 | LB-1, LB-3 |
| LB-7 | L0, L3, L4, LB-1, LB-2, LB-3, LB-4, LB-5, LB-6 |
| RC-1 | D-11, DEP-1 |
| RC-2 | C-9, RC-1 |
| RC-3 | LB-5 |
| RC-4 | L0, RC-2 |
| RC-5 | — |
| RC-6 | D-11, DEP-1 |
| RC-7 | — |
| D-3 | DEP-3 |
| D-6 | — |
| D-9 | CU-5, CU-7, D-11 |
| D-11 | DEP-1 |
| D-12 | D-11, DEP-5 |
| D-15-NOM | D-13, D-15 |
| O2-IMPL | D-14b, L0, LB-5 |

## 5. Dépendances externes, regroupées par fournisseur
| Qui | Décisions concernées | Ce qu'il faut obtenir |
|---|---|---|
| **Prestataire de paiement** (D-11, DEP-1) | D-11, CU-2, CU-5, LB-2, RC-1, RC-6, D-12, P-6 | Statut, rappel, relevé, remboursement, USD/RDC, sandbox, barème d'interrogation, sémantique « introuvable » |
| **Accès et données** (DEP-8) | O2-IMPL, P-1, CU-6, LB-1, LB-4, C-1, C-9 | Lecture seule sur copie ou accès fourni par vous ; aucune base de production touchée par moi |
| **Validation juridique/fiscale** (DEP-6) | CU-7, CU-5, LB-4 (si recouvrement), D-9 | Avis écrit pour la Zambie et pour la RDC : détention de fonds, séquestre, change, versement |
| **Fournisseur SMS** (DEP-7) | C-5 | Prestataire, coût, couverture |
| **Ordonnanceur / hébergement** (DEP-3) | D-3, M-5, RC-7 | Ordonnanceur, pooler de connexions, capacités de sauvegarde (à confirmer) |
| **Supervision** | RC-5 | Existence d'un DSN Sentry en production (à confirmer) |
| **Décisions internes de H-Company** | toutes les autres | Votre arbitrage ; comptable pour CU-3 (à confirmer) |

## 6. Lots et dépendances entre lots (rappel du blueprint §6.1, inchangé)
L2 autonome ; L1 après M-1 ; L3 et L4 après L1 ; L5 après L1 et L3 ; L6 après L5 et DEP-1 ; L7 après L3 à L6. Aucune dépendance de lot n'a été modifiée par cet audit.

