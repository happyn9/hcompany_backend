# Mission 0.3 — Analyse technique de l'environnement Alembic indépendant

**Statut : analyse documentaire (28/11/2026). Aucune migration créée, aucune migration H-Food modifiée, aucune fusion des têtes, aucune configuration modifiée.**
Complète `docs/PAYMENTS_0_3_MIGRATION_TOPOLOGY.md` (constat du graphe, pins des tests H-Food, options A à D). Cette annexe détaille l'option 0 (environnement Alembic séparé) et la compare à la fusion classique des deux têtes.

**Seule vérification exécutée** : une sonde en mémoire (aucun fichier, aucune base du projet) avec les versions installées (SQLModel 0.0.22, SQLAlchemy 2.0.58, Alembic 1.13.2). Résultats :
- ✅ Des modèles SQLModel peuvent avoir **leur propre `MetaData`** (registre séparé) : leurs tables n'apparaissent pas dans `SQLModel.metadata` du projet.
- ❌ Une **clé étrangère vers une table d'une autre `MetaData`** (ex. `user.id`) échoue (`NoReferencedTableError`). **Correction de l'annexe topologie** : les tables de paiement ne peuvent pas porter de clé étrangère vers `user` ; elles utilisent des **références logiques** (`user_id` entier indexé, vérifié par le service), ou une table « souche » déclarée uniquement pour la résolution. Recommandation : références logiques.

## 1. Fonctionnement

### 1.1 Structure
| Élément | Environnement principal (existant) | Environnement paiements (proposé) |
|---|---|---|
| Configuration | `alembic.ini` (`script_location = alembic`) | `alembic_payments.ini` (`script_location = alembic_payments`) |
| Révisions | 48, deux têtes | Historique propre, **une seule tête**, base propre |
| Table de version | `alembic_version` (une ligne par tête, donc deux lignes aujourd'hui si la base est à jour) | `alembic_version_payments` (une ligne) |
| Métadonnées cibles | `SQLModel.metadata` (modèles importés dans `alembic/env.py`) | `MetaData` dédiée des modèles `app/payments/` |
| Commande d'application | `alembic upgrade heads` (`entrypoint.sh`) | `alembic -c alembic_payments.ini upgrade head` |
| Verrou PostgreSQL | `pg_advisory_lock(727274001)` | clé distincte (même schéma, enveloppe `try/finally`) |
| Aides de ré-exécution | `alembic/_safe.py` | équivalent local (ou import de l'aide existante, sans la modifier) |

Les deux environnements ne se **voient pas** : `alembic heads`, `current`, `history` de l'un n'affichent jamais les révisions de l'autre. Aucune dépendance entre eux n'est suivie par Alembic : l'ordre est **imposé par la séquence de déploiement** (§3).

### 1.2 Comportement avec PostgreSQL
| Sujet | Comportement | Conséquence pour nous |
|---|---|---|
| DDL transactionnel | PostgreSQL annule un `CREATE TABLE` raté avec la transaction de migration | Une migration de paiements qui échoue ne laisse **aucun résidu** ; l'état reste la version précédente |
| Tables de version | Chacune est mise à jour dans la transaction de sa migration | Les deux versions ne sont jamais incohérentes **à l'intérieur** d'un environnement ; entre environnements, le contrôle est applicatif |
| Verrou consultatif | Verrou de session ; deux instances qui démarrent ensemble : la seconde attend puis constate « déjà à jour » | Même mécanisme que l'existant ; clé distincte pour ne pas bloquer l'autre environnement |
| Connexions et poolers | Un verrou de session est fiable en connexion directe ; avec un pooler en mode « transaction » il ne l'est pas | **Information factuelle communiquée par le propriétaire (30/11, M-5)** : Supabase **Session Pooler, port 5432** (et non le Transaction Pooler, port 6543). **Non vérifiée de façon indépendante** : la configuration réellement utilisée par chaque environnement (Render/production) et la compatibilité effective du verrou restent à établir (`.env` non lu) ; réponse du propriétaire, configuration observée et test du verrou sont trois choses distinctes |
| Rôles et droits | Les tables sont créées par le rôle qui migre | Si l'application utilise un rôle distinct, des droits (`GRANT`) sont à prévoir ; **non déterminé** (je ne lis pas les variables de production) |
| Types et contraintes | `Numeric(14,2)`, `JSON` générique, `CHECK`, index uniques partiels (`postgresql_where` / `sqlite_where`) | Portables SQLite + PostgreSQL ; `SELECT … FOR UPDATE` seulement sur PostgreSQL, comparaison-et-échange ailleurs |
| `render_as_batch` | Nécessaire pour SQLite (reconstruction de table) | Activé aussi dans l'environnement paiements |
| Autogénération | Chaque environnement ne compare que **sa** `MetaData` | Aucune proposition parasite (création/suppression de tables de l'autre) ; vérifié en mémoire (§ en-tête) |
| Tests/création directe | `SQLModel.metadata.create_all` ne crée **pas** les tables de paiement (autre `MetaData`) | Les fixtures de test créent aussi `payments_metadata.create_all(engine)` |

## 2. Tables de version
- `alembic_version` : inchangée (aucun accès en écriture par l'environnement paiements).
- `alembic_version_payments` : une ligne `version_num`.
- **Garde-fou** : au démarrage et dans `/health`, `payments_schema_ready()` compare `alembic_version_payments` à la tête attendue par le code (lecture seule). Écart ⇒ **refus propre** de toute initiation de paiement (503), le reste de l'API continue (décision M-4).
- **Risque d'erreur humaine** : lancer `alembic revision` sans `-c alembic_payments.ini` crée une révision dans le graphe **principal** (et casserait les tests H-Food). Atténuation : test de garde (MIG-1 : têtes principales inchangées) exécuté en intégration, et documentation du lanceur unique.

## 3. Déploiements
| Étape | Séquence proposée |
|---|---|
| Démarrage d'un conteneur | 1) `alembic upgrade heads` (inchangé) 2) `alembic -c alembic_payments.ini upgrade head` 3) démarrage de l'API |
| Nombre d'instances | Verrou consultatif par environnement ; les instances simultanées se sérialisent |
| Mise à jour avec nouveau code | Schéma **additif** d'abord (le conteneur migre avant de servir) ; l'ancien code ignore les nouvelles tables (compatible) |
| Nouveau code, ancien schéma (échec de migration, retard) | **Fail-closed** : paiements 503, pas de confirmation, pas d'écriture comptable |
| Retour arrière du code | Possible : les tables de paiement restent, sans effet sur l'ancien code |
| Retour arrière du schéma en production | **Interdit** (§6) |
| Échec de la 2ᵉ migration | Avec `set -e`, le conteneur s'arrête (boucle de redémarrage) : à arbitrer (M-4) entre « arrêt » et « API sans paiements » |
| Évolution recommandée | Exécuter les migrations dans une tâche de déploiement dédiée (hors démarrage de l'API) : décision future, non requise pour le lot 1 |
| Fichier à modifier | `entrypoint.sh` : **non touché par cette mission** ; décision M-1 |

## 4. Sauvegardes
| Sujet | Proposition |
|---|---|
| Périmètre | Une sauvegarde de la base contient les **deux** historiques ; elle reste la sauvegarde de référence |
| Criticité du grand livre | Les tables de paiement sont des **registres financiers append-only** : leur perte est plus grave que celle d'une table de contenu |
| Sauvegardes complémentaires | Export logique quotidien des tables de paiement (incrémental, chiffré, conservé selon une politique à décider) ; contrôle de somme et de nombre de lignes |
| Fréquence (RPO) et durée de reprise (RTO) | **À décider** (RC-7) ; je ne propose pas de chiffres sans connaître l'hébergement et le fournisseur de base |
| Tests de restauration | Restauration périodique sur base jetable avec vérification d'invariants (§7) |

## 5. Restaurations (scénarios et conduite à tenir)
| # | Scénario | Effet | Conduite |
|---|---|---|---|
| R-1 | Restauration complète d'une sauvegarde récente | Les deux historiques et toutes les données reviennent au même instant | Vérifier `alembic_version` et `alembic_version_payments` ; lancer la réconciliation prestataire (§ annexe Réconciliation) |
| R-2 | Restauration d'une sauvegarde **antérieure** à la création de l'environnement paiements | Tables de paiement absentes ; la 2ᵉ migration les recrée **vides** | **Perte du grand livre** pour la période : réconciliation avec le relevé du prestataire pour reconstruire ; d'où l'export complémentaire du §4 |
| R-3 | Restauration partielle (tables de paiement seules) | Version et tables doivent venir du même instant | Restaurer **ensemble** `alembic_version_payments` et les tables ; contrôle de schéma au démarrage |
| R-4 | Restauration à un instant donné (PITR) | Transactions confirmées chez le prestataire **après** l'instant absentes localement | La réconciliation les fait apparaître (`paid_at_provider_not_confirmed`) ; aucun service n'est activé automatiquement |
| R-5 | Copie de la production vers le staging | **Fuite de données réelles** vers un environnement qui autorise les simulations (D-13) | **Interdit sans anonymisation** ; staging = données fictives (risque RK-15) |

## 6. Politique de retour arrière (downgrade)
Les `downgrade` existent pour les tests sur bases jetables. En **production**, `downgrade` d'une révision de paiements **détruirait des registres financiers** : la révision refuse de s'exécuter si `is_production`, ou le processus d'exploitation l'interdit. Les corrections se font par **nouvelle révision additive** (« expand-only »).

## 7. Tests
| Test | Objet | Environnement |
|---|---|---|
| MIG-1 | Têtes du graphe principal toujours exactement `{a1d5c8e2f4b7, c6e3d4f5a7b8}` | SQLite |
| MIG-2 | Tests H-Food existants passent **sans modification** | SQLite (+ PG) |
| MIG-3 | Environnement paiements : `upgrade` → `downgrade` → `upgrade`, idempotent, sans résidu | SQLite + PostgreSQL jetable |
| MIG-4 | Graphe principal fonctionne sans l'environnement paiements ; l'application refuse les paiements | SQLite |
| MIG-5 | Aucune table existante modifiée (inspecteur avant/après) | SQLite + PG |
| MIG-6 | Comptes de lignes inchangés après rétro-classification | PG jetable |
| MIG-7 | Deux démarrages simultanés : verrou, pas de corruption | **PostgreSQL** |
| MIG-8 | Sauvegarde/restauration : `pg_dump` + restauration sur base jetable, mêmes versions et invariants du grand livre | PG jetable |
| MIG-9 | `alembic check` par environnement (pas de dérive entre modèles et révisions) | SQLite + PG |
| MIG-10 | Refus de `downgrade` en production simulée | SQLite |
| MIG-11 | `create_all` des tests inclut les deux `MetaData` | SQLite |

Ces tests ne sont **pas exécutés** dans cette mission.

## 8. Comparaison : environnement indépendant ou fusion classique

« Fusion classique » = une révision à deux parents (`down_revision = (a1d5c8e2f4b7, c6e3d4f5a7b8)`) qui ramène le graphe à une seule tête.

| Critère | Environnement indépendant (option 0) | Fusion classique (option C) |
|---|---|---|
| Autorisation nécessaire | Aucune sur H-Food ; ligne dans `entrypoint.sh` | **Adaptation de tests H-Food** (c2 ligne 168, d1 ligne 154 ; a1 reste valide) — refusée pour l'instant |
| Impact sur les tests H-Food | Aucun (têtes inchangées) | Échecs prédits sur `c6e3…` « tête » ; adaptation obligatoire |
| Lisibilité de l'historique | Deux historiques à lire | **Un seul** historique |
| `alembic upgrade head` (singulier) | Reste impossible sur le principal | Redevient possible |
| `alembic_version` en production | Inchangée (deux lignes) | Les deux lignes remplacées par une (la fusion) |
| Clés étrangères vers les tables existantes | **Impossibles** (vérifié) → références logiques | Possibles |
| Colonnes / `NOT NULL` / `CHECK` sur tables existantes | **Impossibles** → tables annexes + contrôles applicatifs | Possibles |
| Autogénération | Isolée par environnement | Un seul `target_metadata` |
| Retrait en cas de problème | Suppression des seules tables de paiement (interdite en production, §6) | Retour sur deux têtes possible mais touche tout le graphe |
| Sauvegardes/restaurations | Même base ; risque R-2 (historique propre) | Même base, un seul historique |
| Risque d'erreur d'exploitation | Plus élevé (deux commandes, deux configurations) | Plus faible |
| Intégrité des données de paiement | Appliquée par le service et la réconciliation | Appliquée aussi par des contraintes de base sur les tables existantes |
| Coût de convergence ultérieure | À payer plus tard (plan §5 de l'annexe topologie) | Payé tout de suite |
| Délai avant le lot 1 | Immédiat une fois M-1 décidée | Bloqué tant que l'adaptation des tests H-Food n'est pas autorisée |
| Portée de la décision | Réversible (avant mise en production) | Structurante pour tout le dépôt |

**Lecture** : l'option 0 est la seule compatible avec **vos deux restrictions** (pas de fusion, pas de modification des tests H-Food). Elle coûte en rigueur de schéma (pas de clés étrangères ni de contraintes sur l'existant). La fusion est la **cible propre** à moyen terme, pas un prérequis du lot 1. Recommandation : option 0 maintenant, convergence planifiée plus tard (décision M-3). Cette recommandation **n'est pas une décision prise**.

## 9. Risques propres à l'option 0 et réponses
| Risque | Gravité | Réponse |
|---|---|---|
| Oubli de la 2ᵉ commande au déploiement | Haute | Fail-closed + vérification de santé (`payments_schema_ready`) |
| Révision créée dans le mauvais environnement | Moyenne | MIG-1 en intégration continue ; documentation |
| Perte du grand livre après restauration d'une vieille sauvegarde (R-2) | Haute | Export complémentaire + réconciliation prestataire |
| Tables de paiement non couvertes par les sauvegardes spécifiques | Moyenne | Politique de sauvegarde explicite (RC-7) |
| Staging alimenté par la production (R-5) | Haute | Interdiction sans anonymisation ; contrôle d'environnement |
| Pooler de connexions invalidant le verrou consultatif | Moyenne | M-5 : Session Pooler 5432 communiqué ; **vérifier** la configuration réelle et le verrou (le Transaction Pooler 6543 n'est pas concerné par cette information) |
| Dérive entre les deux historiques à long terme | Moyenne | Plan de convergence (M-3) |

## 10. Décisions attendues
M-1 **principe validé, non clos** ; M-2 **close le 30/11** ; M-4 **principe validé** (AC-34 plus tard) ; **M-5** : Session Pooler 5432 communiqué, **vérification factuelle à établir** (voir registre du blueprint §9) ; **RC-7** : objectifs de sauvegarde (RPO/RTO) et politique de conservation des exports du grand livre.
