# Mission 0.3 --- Registre des décisions du propriétaire

## Référence de réconciliation documentaire --- 30 novembre 2026

**Fichier :** `PAYMENTS_0_3_OWNER_DECISIONS_REGISTER_2026-11-30.md`\
**Objet :** transmettre à Claude le relevé consolidé des arbitrages
explicitement validés par le propriétaire dans les échanges des 29 et 30
novembre 2026, afin de réconcilier la matrice de clôture, le registre
central, la carte des dépendances et le document de préparation au
développement.

> **Règle fondamentale :** ce registre retranscrit les décisions prises
> dans les échanges. Il ne constitue ni une autorisation de
> développement, ni une autorisation de lot, ni une preuve de
> réalisation technique ou d'obtention d'une preuve externe.

## 1. Périmètre et règles d'interprétation

-   Les validations ci-dessous sont des **décisions de principe ou des
    arbitrages métier** tels qu'exprimés par le propriétaire.
-   Une décision de principe validée n'est pas nécessairement
    techniquement clôturée.
-   Les paramètres chiffrés, dates, seuils, durées, noms de
    responsables, contrats, accès sandbox, avis juridiques/comptables et
    autres preuves externes restent ouverts lorsqu'ils n'ont pas été
    explicitement fournis.
-   Ne pas inventer de valeurs, de responsables, de contrats, de
    preuves, de statuts techniques ou de dates.
-   Ne pas transformer une validation de principe en autorisation
    d'implémentation.
-   Conserver les identifiants officiels du blueprint. Lorsqu'une
    collision ou une divergence d'identifiant est signalée ci-dessous,
    ne pas réattribuer l'identifiant sans vérification dans le blueprint
    et ses annexes.
-   Le registre doit distinguer : **principe validé**, **décision
    clôturée**, **paramètre ouvert**, **preuve externe en attente**,
    **dépendance factuelle à vérifier**, et **implémentation non
    autorisée**.
-   Les mentions de lot (L0, L1, etc.) indiquent uniquement le contexte
    ou la dépendance documentaire : elles ne valent jamais autorisation
    de commencer le lot.

## 2. Décisions validées

### 2.1 Architecture, migrations et paramètres de simulation

#### M-1 --- Environnement Alembic Payments séparé

**Décision : principe validé.** - Utiliser un environnement Alembic
distinct pour Payments (option 0), afin de préserver les historiques
existants de Hcompany et H-Food. - La ligne ajoutée à `entrypoint.sh`
doit être identifiée comme un élément distinct du diff de L1. - Ne pas
fusionner les historiques Alembic dans le cadre de cette décision. -
Aucun fichier, script, migration ou configuration n'est autorisé par
cette validation.

#### M-2 --- Noms de l'environnement Alembic Payments

**Décision : noms validés.** - Répertoire : `alembic_payments/`. - Table
de version : `alembic_version_payments`. - Cette validation fixe les
noms documentaires ; elle n'autorise pas leur création ni leur
déploiement.

#### M-4 --- Comportement lorsque le schéma Payments est absent

**Décision : principe validé.** - Si le schéma Payments est absent ou
non prêt, les fonctions Payments restent indisponibles. - Le reste de
l'API Hcompany doit continuer à fonctionner lorsque cela est sûr. -
Prévoir le contrôle de santé `payments_schema_ready`. - **Correction
impérative :** M-4 ne désigne pas une séparation des accès à la base de
données. Son sujet est le comportement de l'application lorsque le
schéma Payments est absent en production. - Les tests d'acceptation et
la vérification technique restent à réaliser dans une phase ultérieure
autorisée.

#### M-5 --- Connexion PostgreSQL utilisée pour les migrations

**Décision factuelle communiquée par le propriétaire :** - La connexion
concernée est le **Supabase Session Pooler sur le port 5432**. - Il ne
s'agit pas du Transaction Pooler sur le port 6543. - La documentation
doit conserver cette distinction. - La configuration réelle de
l'hébergement et la compatibilité effective du mécanisme de verrouillage
doivent encore être vérifiées avant conception/implémentation du lanceur
de migration. - Ne pas présenter cette information comme une
vérification indépendante de la configuration Render ou de
l'environnement de production si cette vérification n'a pas été faite.

#### D-15-NOM --- Nom du paramètre de simulation

**Décision : nom validé.** - Nom : `payments_simulation_enabled`. - Type
: booléen. - Valeur par défaut : `false`. - Ce paramètre ne doit
**jamais** activer des paiements réels. - Vérifier la cohérence
documentaire avec la configuration existante, sans modifier le code ni
la configuration.

### 2.2 Partenaires, Partner Hub et abonnements

#### P-1 --- Date et durée de la revue transitoire

**Décision : principe de report validé.** - Ne fixer la date et la durée
de revue qu'après l'inventaire L0 et les décisions P-3/P-2. - Ne pas
inventer de durée ou de date à ce stade. - La décision opérationnelle
finale reste ouverte.

#### P-2 --- Traitement des cas incomplets ou incertains à l'échéance

**Décision : principe validé.** - Utiliser une file humaine de revue
pour les cas incomplets ou incertains (libellé accepté dans les échanges
: « À examiner » ; la matrice source emploie aussi « à décider »). -
Aucun retrait ou désactivation automatique. - Une décision humaine
motivée et tracée est nécessaire avant tout changement de statut ou
d'accès. - La terminologie exacte doit être harmonisée avec le blueprint
sans changer le principe.

#### P-3 --- Validation des partenaires existants et des conversions

**Décision : méthode et autorité de principe validées.** - Inventorier
individuellement les partenaires. - Vérifier les preuves. - Déterminer
le statut réel de chaque partenaire. - Appliquer les nouvelles règles
d'accès et de paiement. - Tracer les vérifications et les décisions. -
La validation finale relève du propriétaire ou d'un délégué
explicitement désigné. - L'identité d'un éventuel délégué reste à
préciser.

#### P-4 --- Période d'essai

**Décision : principe validé.** - Période d'essai provisoire de **7
jours**. - Un seul essai par partenaire. - Confirmation finale à
effectuer après l'inventaire L0. - Ne pas transformer la durée
provisoire en paramètre définitivement clôturé avant cette confirmation.

#### P-5 --- `admin_authorization`

**Décision : principe validé.** - Réserver `admin_authorization` à un
rôle d'administration explicitement autorisé. - Motif obligatoire. -
Autorisation limitée dans le temps. - Traçabilité complète. - Les rôles
exacts, les valeurs d'expiration et les personnes habilitées restent à
définir.

#### P-6 --- Renouvellement des abonnements

**Décision : principe validé.** - Renouvellement manuel avec rappels au
départ. - Aucun prélèvement automatique à ce stade. - Une automatisation
ne pourra être réévaluée que plus tard, avec un prestataire réel
compatible et les autorisations nécessaires. - Aucun débit automatique
n'est autorisé par cette décision.

#### P-7 --- Partner Hub et accès transitoires

**Décision : inclusion dans le périmètre et régime transitoire
validés.** - Inclure Partner Hub dans la Mission 0.3. - Aucun nouvel
accès payant sans paiement confirmé. - Pour les partenaires déjà activés
manuellement : conserver temporairement les accès existants, les
identifier par un statut transitoire explicite et organiser leur
régularisation selon les nouvelles règles avant une échéance qui reste à
fixer. - L'ancien accès manuel ne constitue pas une preuve de
paiement. - Pas de désactivation brutale ni de retrait automatique à une
date supposée. - La date et la durée de revue seront fixées après
l'inventaire L0 et les décisions P-1/P-3/P-2. - Les preuves de paiement
et la capacité du prestataire réel conditionnent toute activation
payante effective en production ; la validation du principe de périmètre
n'est pas une preuve de disponibilité du prestataire.

### 2.3 Colis, preuves, contestations et notifications

#### C-1 --- Fenêtre de contestation

**Décision : principe validé.** - Prévoir des fenêtres de contestation
différenciées selon des paliers de valeur des colis. - Prévoir la
possibilité d'une libération anticipée sous conditions. - Les seuils de
valeur et durées exactes restent à fixer après L0 et en cohérence avec
C-2b/C-3/C-8.

#### C-2a --- Collecte et stockage des preuves

**Décision : principe validé.** - Distinguer la collecte et le stockage
des preuves de la libération financière. - La collecte des preuves ne
libère aucun fonds. - Les preuves et modalités détaillées doivent rester
cohérentes avec les décisions de notification et de conservation.

#### C-2b --- Preuves et seuils conditionnant la libération financière

**Décision : principe validé.** - Des preuves et seuils de valeur
doivent être définis avant toute libération financière. - La collecte
d'une preuve ne vaut pas, à elle seule, autorisation de libération. -
Les seuils exacts et la grille détaillée restent ouverts après L0.

#### C-3 --- SLA agence et décision administrative

**Décision : principe validé.** - Définir un SLA pour le premier retour
de l'agence et un délai de décision administrative. - Prévoir une
escalade en cas de retard et la traçabilité. - Les durées exactes
restent à fixer après L0 et en cohérence avec C-1.

#### C-4 --- Frais en cas de retour à l'expéditeur

**Décision : règle de responsabilité validée.** - Si le retour résulte
d'une erreur de l'agence, l'agence supporte les frais. - S'il résulte
d'une demande ou d'une erreur de l'expéditeur, l'expéditeur supporte les
frais. - Si la responsabilité est partagée, les frais sont répartis
selon une décision documentée. - Si la responsabilité est incertaine,
l'administration examine le cas avant toute facturation. - Les montants
exacts restent à déterminer.

#### C-5 --- Canaux de notification

**Décision : principe validé.** - Email comme canal principal. - SMS et
WhatsApp facultatifs pour le moment. - Ils ne doivent pas être des
dépendances obligatoires qui bloquent une opération financière. - Ne pas
confondre un message envoyé avec une preuve de paiement ou de livraison.

#### C-6 --- Géolocalisation

**Décision : principe validé.** - Géolocalisation facultative, avec
consentement. - Elle n'est pas un prérequis à la libération des fonds.

#### C-7 --- Conservation des photos de remise

**Décision : principe validé.** - Prévoir une durée de conservation
bornée. - Le nombre exact de jours reste à déterminer. - Ne pas inventer
de durée.

#### C-8 --- Confirmation de libération anticipée

**Décision : principe validé sous réserve d'harmonisation de la
formulation source.** - Les échanges ont validé le principe selon lequel
les deux parties (expéditeur et destinataire) peuvent confirmer la
libération anticipée. - Vérifier la formulation exacte dans l'historique
et le blueprint avant d'en faire une règle détaillée. - Ne pas déduire
des modalités supplémentaires non décidées.

#### C-9 --- Absence de preuve de livraison

**Décision : principe validé.** - Prévoir un délai maximal `T_max`
déclenchant un traitement de l'absence de preuve. - La valeur exacte
reste à fixer après L0 et en cohérence avec C-3.

### 2.4 Devises et marchés

#### CU-1 --- Architecture multi-marchés et ouverture RDC en deux étapes

**Décision : principe validé.** - Étape A : préparer l'architecture
multi-marchés et le champ marché des offres sans ouvrir effectivement le
marché RDC. - Étape B : ouvrir effectivement la RDC uniquement après
validation des prérequis réglementaires, opérationnels et partenaires. -
Aucun lancement effectif du marché RDC n'est autorisé par cette
décision. - Les identifiants CU-1a/CU-1b n'ont pas été formellement
adoptés dans le registre fourni ; conserver CU-1 jusqu'à validation
documentaire de leur création.

#### CU-2 --- Devises acceptées en RDC

**Décision : préférence validée.** - USD comme devise
principale/privilégiée en RDC. - Possibilité d'accepter le CDF comme
alternative si nécessaire et si le prestataire ainsi que les règles
applicables le permettent. - Préserver le montant et la devise
d'origine, ainsi que le taux appliqué et sa traçabilité. - L'acceptation
réelle du CDF et les modalités prestataire/réglementaires restent à
vérifier. - Cette décision n'autorise pas l'ouverture de la RDC.

#### CU-3 --- Devise de référence de gestion/consolidation

**Décision : principe validé sous réserve de confirmation comptable
qualifiée.** - USD comme devise de référence de gestion/consolidation
proposée. - Conserver les montants et devises d'origine (notamment ZMW
et USD). - Documenter le taux de conversion utilisé à la date de
référence de l'opération. - Les soldes réels restent dans leur devise
réelle ; ne pas convertir artificiellement les réserves ou soldes réels
pour les rapports. - Cette référence de gestion ne remplace pas les
obligations comptables et fiscales locales. - Confirmation par un
professionnel comptable connaissant les règles de la Zambie et de la RDC
requise.

#### CU-4 --- Source et traçabilité des taux de change

**Décision : principe validé.** - Utiliser une source de taux
identifiable et documentée. - Conserver le taux appliqué, la date/heure,
la source et le validateur manuel. - Ne jamais modifier rétroactivement
le taux appliqué à une opération. - Les sources exactes et responsables
restent à définir.

#### CU-5 --- Canal de règlement des bénéficiaires en RDC

**Décision : principe validé, canal non choisi.** - Ne pas sélectionner
de canal définitif de règlement des bénéficiaires à ce stade. -
L'architecture pourra intégrer un prestataire autorisé. - Vérifier la
disponibilité, les conditions et la conformité réglementaire en RDC. -
Aucun paiement réel à des bénéficiaires en RDC avant les validations
requises. - Cohérence obligatoire avec D-9 : les versements automatisés
sont exclus de la Mission 0.3 ; les versements manuels avec preuve sont
conservés.

#### CU-6 --- Devise historique inconnue

**Décision : principe validé.** - Ne jamais supposer la devise
historique d'une offre. - Utiliser `unknown` lorsque la devise n'est pas
vérifiée. - Bloquer le paiement tant qu'un administrateur n'a pas
confirmé la devise. - Tracer la vérification et la régularisation dans
le cadre L0/P-3/P-7.

#### CU-7 --- Démarche réglementaire et fiscale

**Décision : méthode validée.** - Le prestataire de paiement est le
premier interlocuteur et la source principale d'informations
opérationnelles/réglementaires. - Hcompany doit identifier ses propres
obligations. - Solliciter un professionnel indépendant si une
incertitude importante subsiste ou si la loi l'exige. - Garder la
démarche proportionnée et éviter les exigences administratives
inutiles. - Aucune ouverture effective de la RDC avant les validations
nécessaires.

### 2.5 Soldes historiques, inventaire et reprise

#### O1 --- Inventaire des fonds

**Décision : audit d'inventaire autorisé sous conditions, mais non
déclaré commencé.** - L'inventaire est autorisé uniquement en lecture
seule. - Il nécessite une autorisation écrite et un accès DEP-8 en
lecture seule. - Produire un rapport factuel uniquement. - Aucun
mouvement de fonds ni aucune modification de données. - L'accord du
propriétaire sur le principe O1 ne prouve pas que l'autorisation écrite
et l'accès ont été fournis. - Ne pas déclarer L0 commencé sans preuve de
ces prérequis.

#### LB-1 --- Comptes de test/démonstration

**Décision : principe validé.** - Le propriétaire désigne les comptes de
test/démonstration. - L0 produit une liste candidate ; le propriétaire
la confirme/signe. - Les comptes non identifiés restent `unknown` et
isolés. - Aucun solde inconnu ne peut être considéré comme réel ou
retirable sans preuve.

#### LB-2 --- Source de vérification des soldes

**Décision : principe validé.** - Les relevés officiels du prestataire
sont la source de vérification. - La source et le format doivent être
confirmés par écrit. - Si aucun prestataire réel n'a été utilisé, L0
doit le consigner. - Les montants sans relevé vérifiable restent isolés
et ne sont pas reclassés comme fonds réels.

#### LB-3 --- Communication aux bénéficiaires

**Décision : principe validé.** - Communication factuelle et non
accusatoire. - Distinguer clairement les montants isolés, annulés et
vérifiés. - Le texte doit être soumis au propriétaire pour validation
avant toute communication. - Conserver la trace de la communication. -
Aucune communication n'est autorisée par la seule validation du
principe.

#### LB-4 --- Retraits historiques potentiellement injustifiés

**Décision : principe validé.** - L0 doit quantifier les retraits déjà
payés potentiellement liés à des fonds non justifiés. - Aucun
recouvrement automatique. - Chaque cas doit faire l'objet d'une revue
individuelle. - Toute action exige une décision humaine motivée et
documentée. - Aucun recouvrement n'est autorisé à ce stade.

#### LB-5 --- Double approbation pour reclassement des fonds

**Décision : principe validé conjointement avec RC-3.** - Un mécanisme
commun de double approbation pour les opérations financières
sensibles. - Le demandeur doit être différent de l'approbateur. -
L'auto-approbation est interdite. - Les deux actions doivent être
traçables. - Le seuil commun et les approbateurs nommés restent à
déterminer avec les personnes responsables. - La production du rapport
d'inventaire L0 ne doit pas être bloquée par le seuil, mais
l'application des reclassements concernés l'est.

#### LB-6 --- Identifiant à vérifier impérativement

**Attention : collision/divergence d'identifiant.** - Dans l'historique
des validations, LB-6 a été associé à une fenêtre de
réclamation/contestation des bénéficiaires : durée à fixer après L0,
enregistrement des réclamations et preuves, revue humaine, aucune
réactivation automatique des fonds. - Dans la matrice source fournie,
LB-6 désigne l'annulation des soldes simulés. - **Ne pas fusionner ces
deux sujets et ne pas choisir arbitrairement lequel conserve LB-6.**
Comparer le blueprint v2.5, les annexes et l'historique original des
échanges. Signaler le conflit au propriétaire et conserver les deux
contenus séparément jusqu'à résolution.

#### LB-7 --- Plan de transition/cutover

**Décision : principe validé.** - Préparer un plan de transition
documenté fondé sur les résultats L0. - Distinguer les comptes et soldes
vérifiés, isolés et inconnus. - Appliquer les règles LB-1 à LB-6 après
clarification de l'identifiant LB-6. - Définir date, responsabilités,
contrôles et retour arrière. - Le propriétaire valide le plan avant
exécution. - Aucune transition n'est autorisée à ce stade.

### 2.6 Réconciliation, remboursements, incidents et contrôles

#### RC-1 --- Remboursements

**Décision : principe validé, identifiant à vérifier.** - Rembourser si
possible via le moyen de paiement d'origine. - Sinon, procéder
manuellement avec justification et validation. - Préserver montant,
devise, motif, preuve et statut. - Aucun remboursement automatique sans
confirmation fiable du prestataire. - **Attention :** la matrice source
fournie attribue RC-1 au barème des interrogations de statut. Ne pas
écraser ce sujet. Vérifier la correspondance dans le blueprint et
l'historique ; conserver la collision ouverte.

#### RC-2 --- Paiements en doublon

**Décision : principe validé, identifiant à vérifier.** - Détecter les
doublons potentiels. - Vérifier les références prestataire, montants et
opérations. - Empêcher la double attribution ou la double exécution. -
Soumettre les cas ambigus à une revue humaine. - Tracer la résolution. -
**Attention :** la matrice source fournie attribue RC-2 aux seuils
d'alerte et au `T_max` d'un paiement incertain. Ne pas écraser ce sujet
; vérifier la correspondance dans le blueprint et l'historique.

#### RC-3 --- Double approbation des écarts

**Décision : principe validé conjointement avec LB-5.** - Utiliser un
mécanisme commun avec LB-5. - Demandeur différent de l'approbateur ;
auto-approbation interdite. - Tracer les deux actions. - Seuil commun et
approbateurs nommés encore ouverts. - Vérifier les identifiants
officiels sans supprimer la distinction entre le sujet de réconciliation
et celui du reclassement historique.

#### RC-4 --- `T_hold_max`

**Décision : principe validé.** - Définir une durée maximale de
conservation adaptée au type de ressource : stock, créneau de
réservation, colis. - Valeurs exactes à déterminer selon L0 et les
contraintes de chaque service. - Toute libération à l'expiration doit
être contrôlée et traçable. - Aucun déblocage injustifié de fonds.

#### RC-5 --- Alertes et supervision

**Décision : principe validé.** - Journaux structurés obligatoires comme
socle. - Alertes administrateur pour les incidents financiers
critiques. - Sentry si la configuration/DSN est disponible et
vérifiée. - Email comme canal complémentaire. - Pager externe différé. -
Les autres contrôles de supervision ne doivent pas dépendre de Sentry. -
Les destinataires et seuils restent à préciser.

#### RC-6 --- Réponse « introuvable » du prestataire

**Décision : principe validé.** - Si le prestataire confirme que le
paiement est introuvable, le considérer comme non payé. - En l'absence
de réponse ou en cas d'incertitude, conserver le statut en
vérification. - Ne jamais déclencher automatiquement un second
paiement. - Préserver les références, échanges et décisions. -
Résolution humaine des cas ambigus. - Délais et détails d'intégration
prestataire restent à préciser.

### 2.7 Prestataires, ordonnanceur et recette

#### D-3 --- Ordonnanceur

**Décision : méthode validée, fournisseur non choisi.** - Choisir un
ordonnanceur adapté à l'infrastructure Hcompany. - Tester hors
production. - Empêcher les exécutions en double. - Journaliser chaque
exécution et son résultat. - Respecter toutes les conditions de
libération financière. - L'ordonnanceur est destiné aux traitements
périodiques L5 et L6. - Aucun traitement financier réel en production
sans autorisation distincte. - Le fournisseur exact reste ouvert.

#### D-9 --- Exclusion de l'automatisation des versements

**Décision : exclusion validée.** - Exclure les versements automatisés
de bénéficiaires de la Mission 0.3. - Conserver les versements manuels
avec preuve. - L'automatisation relève d'une mission future distincte. -
Cette décision ne supprime pas les contrôles applicables aux versements
manuels.

#### D-11 --- Prestataires de paiement

**Décision : orientation stratégique validée ; clôture technique non
acquise.** - Zambie : pawaPay est le candidat prioritaire. - RDC :
utiliser pawaPay si sa couverture réelle est confirmée ; sinon
rechercher un second prestataire adapté. - Hcompany doit disposer d'une
interface commune permettant plusieurs prestataires. - Vérifier contrat
réel, accès sandbox, licences/autorisations, remboursements, relevés,
devises, API et couverture. - D-11 n'est pas techniquement clôturée tant
que contrat et sandbox ne sont pas obtenus et vérifiés. - Aucun paiement
réel ni activation L6 n'est autorisé par cette décision.

#### D-12 --- Recette du prestataire

**Décision : méthode validée ; aucune recette réelle autorisée.** -
Hcompany pilote la recette. - Elle intervient après les tests sandbox. -
Un plan écrit couvre les paiements réussis, échoués et incertains, les
remboursements et la réconciliation. - Le plan doit être documenté avant
toute activation réelle. - Cette décision n'autorise aucun test avec des
fonds réels. - La clôture technique dépend notamment de D-11/DEP-1 et
DEP-5.

### 2.8 Sécurité, opérations, données, API, tests et migrations

Les principes suivants ont été explicitement approuvés. Les valeurs,
outils, seuils, responsabilités, durées et critères détaillés non
décidés restent ouverts.

#### SEC-1 --- Accès et rôles

-   Rôles d'accès et moindre privilège.
-   Authentification renforcée pour les actions financières sensibles.
-   Tracer connexions, changements de rôles et actions administratives.
-   Révoquer rapidement les accès non autorisés.
-   Rôles et mécanismes exacts encore ouverts.

#### SEC-2 --- Secrets

-   Aucun secret dans le code source.
-   Variables d'environnement ou gestionnaire de secrets.
-   Secrets de test et de production séparés.
-   Accès limité ; rotation/révocation en cas d'exposition.
-   Outils et méthodes exacts encore ouverts.

#### SEC-3 --- Protection des données

-   Minimisation des données.
-   Accès selon les rôles.
-   Protection en transit et au repos.
-   Conservation conforme aux obligations légales.
-   Correction/suppression lorsque légalement permises.
-   Traçabilité des accès sensibles.
-   Durées et détails réglementaires encore ouverts.

#### SEC-4 --- Sauvegardes

-   Sauvegardes régulières et protégées.
-   Séparation des accès applicatifs ordinaires.
-   Chiffrement des sauvegardes sensibles.
-   Tests périodiques de restauration.
-   Responsabilités et procédures de reprise documentées.
-   Une sauvegarde ne prouve pas la validité des données financières.
-   Fréquence, rétention et objectifs de reprise encore ouverts.

#### SEC-5 --- Journaux d'audit

-   Journaliser les actions financières et administratives sensibles.
-   Enregistrer acteur, date, action, résultat et motif.
-   Empêcher les modifications silencieuses.
-   Restreindre l'accès aux journaux.
-   Contrôles périodiques.
-   Ne jamais journaliser de secrets.
-   Rétention et accès détaillés encore ouverts.

#### SEC-6 --- Incidents de sécurité

-   Catégories et niveaux de gravité.
-   Signalement et escalade.
-   Isoler les composants affectés si nécessaire sans interruption
    excessive.
-   Préserver les preuves et journaux.
-   Documenter décisions, corrections et reprise.
-   Communiquer lorsque requis.
-   Niveaux, délais et responsables encore ouverts.

#### OPS-1 --- Environnements

-   Environnements séparés : développement, test/staging avec données
    fictives ou anonymisées, production isolée/protégée/autoriséе.
-   Bases, secrets et configurations séparés.
-   Aucun test avec fonds réels sans autorisation explicite et plan
    dédié.

#### OPS-2 --- Déploiement

-   Revue et validation avant déploiement.
-   Tests staging.
-   Préserver la version précédente.
-   Procédure de retour arrière.
-   Vérifications de santé après déploiement.
-   Suspendre si risque de migration ou risque financier non maîtrisé.
-   Responsabilités et processus détaillés encore ouverts.

#### OPS-3 --- Supervision opérationnelle

-   Surveiller API et services critiques.
-   Détecter erreurs et latence.
-   Alertes pour incidents critiques.
-   Journaliser les résultats de supervision.
-   Distinguer incidents techniques et financiers.
-   Une alerte ne déclenche jamais un mouvement de fonds.
-   Outils, seuils et délais encore ouverts.

#### OPS-4 --- Continuité de service

-   Prioriser les services en cas de panne.
-   Documenter les dépendances critiques : base de données, prestataire,
    notifications, stockage.
-   Prévoir un mode dégradé sûr.
-   Suspendre les opérations financières non vérifiables.
-   Définir objectifs de reprise et responsabilités.
-   Priorités et objectifs chiffrés encore ouverts.

#### OPS-5 --- Traitements planifiés

-   Ordonnanceur central adapté à l'infrastructure Hcompany.
-   Prévenir les exécutions en double.
-   Journaliser chaque exécution, résultat et erreur.
-   Reprises contrôlées.
-   Aucune libération automatisée de fonds sans satisfaction des
    contrôles financiers.
-   Cohérence avec D-3 ; ordonnanceur exact encore ouvert.

#### OPS-6 --- Gestion des erreurs

-   Distinguer erreurs métier et erreurs techniques.
-   Messages sûrs pour l'utilisateur.
-   Journaux techniques protégés.
-   Réessais contrôlés et bornés lorsqu'ils sont sûrs.
-   Éviter les répétitions d'opérations financières.
-   Revue humaine des cas ambigus.
-   Limites et délais de réessai encore ouverts.

#### DATA-1 --- Intégrité

-   Règles d'intégrité pour paiements, services, comptes et grand livre.
-   Prévenir doublons et références incohérentes.
-   Transactions DB pour opérations atomiques.
-   Tracer les corrections.
-   Ne jamais corriger silencieusement l'historique financier.
-   Contraintes exactes encore ouvertes.

#### DATA-2 --- Historique financier

-   Préserver montant, devise, date et références des opérations.
-   Conserver valeurs d'origine et corrections.
-   Utiliser des écritures correctives plutôt que modifier/supprimer une
    écriture financière validée.
-   Lier chaque correction à son motif et son auteur.
-   Respecter la conservation légale.
-   Détails comptables et durées à valider avec un professionnel
    compétent en Zambie/RDC.

#### DATA-3 --- Données multidevises

-   Conserver montant et devise d'origine.
-   Conserver taux appliqué, source et date de référence.
-   USD comme référence de gestion/consolidation selon CU-3, sous
    validation comptable.
-   Distinguer soldes réels dans leur devise et valeurs de
    consolidation.
-   CDF accepté en RDC sous réserve de validation
    prestataire/réglementaire.
-   Sources et modalités détaillées encore ouvertes ; aucune ouverture
    RDC.

#### DATA-4 --- Identifiants

-   Identifiant unique pour chaque paiement, remboursement, commande et
    opération financière.
-   Distinguer ID interne Hcompany et références externes prestataire.
-   Prévenir collisions et réutilisations.
-   Recherche possible via les références.
-   Relier opérations initiales, remboursements et corrections.
-   Format exact encore ouvert.

#### DATA-5 --- Réconciliation

-   Comparer régulièrement opérations Hcompany et relevés prestataire.
-   Identifier correspondances, absences, doublons et écarts.
-   Ne pas attribuer automatiquement une faute.
-   Laisser les écarts en analyse jusqu'à décision.
-   Conserver résultats et décisions.
-   Fréquence et formats selon DEP-1.

#### DATA-6 --- Archivage et suppression

-   Ne pas supprimer physiquement une opération financière validée pour
    masquer l'historique.
-   Archiver les anciennes données.
-   Respecter les durées légales.
-   Restreindre l'accès aux archives.
-   Supprimer les données personnelles lorsque légalement requis sans
    détruire les registres financiers à conserver.
-   Tracer archivage et suppression.
-   Durées exactes encore ouvertes.

#### API-1 --- Contrats API

-   Contrats documentés et cohérents.
-   Interfaces versionnées pour préserver les services existants.
-   Entrées validées.
-   Autorisation sur chaque opération sensible.
-   Réponses et erreurs cohérentes.
-   Ne pas exposer inutilement données internes ou secrets.
-   Conventions détaillées encore ouvertes.

#### API-2 --- Idempotence

-   Clés d'idempotence pour les opérations financières.
-   Une répétition avec la même clé ne crée pas un second
    paiement/remboursement.
-   Rejeter une même clé utilisée avec des paramètres différents.
-   Préserver le premier résultat.
-   Réponse contrôlée en cas de doublon/conflit.
-   Durée de conservation et règles exactes encore ouvertes.

#### API-3 --- Webhooks et sécurité API

-   HTTPS pour les échanges externes.
-   Vérifier signatures/authentification des webhooks prestataire.
-   Rejeter les sources ou intégrités non vérifiées.
-   Empêcher le traitement en double.
-   Tracer notifications reçues et traitées.
-   Un webhook non vérifié ne constitue pas une preuve suffisante de
    paiement.
-   Mécanisme exact dépend de DEP-1.

#### API-4 --- Limitation de débit

-   Limites selon nature et sensibilité.
-   Protection renforcée des connexions, demandes de paiement et
    opérations administratives.
-   Détecter les anomalies.
-   Réponses adaptées en cas de dépassement.
-   Tracer les abus significatifs sans collecter de données personnelles
    inutiles.
-   Éviter de bloquer inutilement les opérations légitimes.
-   Seuils et durées encore ouverts.

#### API-5 --- Documentation et tests de contrat

-   Documenter endpoints, paramètres, réponses et erreurs.
-   Tests de contrat entre services.
-   Tester cas normaux, erreurs, doublons et accès non autorisés.
-   Synchroniser documentation et versions déployées.
-   Pas de fonds réels ni données sensibles dans les tests ordinaires.
-   Outils et scénarios détaillés encore ouverts.

#### TEST-1 --- Stratégie de tests

-   Tests unitaires, intégration, bout en bout, sécurité et
    non-régression.
-   Tests financiers ordinaires avec données fictives et prestataire
    simulé/sandbox.
-   Outils, couverture et seuils d'acceptation encore ouverts.

#### TEST-2 --- Scénarios financiers

-   Succès, refus, échec, attente.
-   Doublons.
-   Introuvable/incertain.
-   Remboursements complets et partiels.
-   Contestation/hold.
-   Réconciliation prestataire.
-   Erreurs réseau et interruptions.
-   Vérifier grand livre, statuts, journaux et absence de double
    traitement.
-   Critères détaillés encore ouverts.

#### TEST-3 --- Tests de sécurité

-   Permissions par rôle.
-   Séparation des environnements.
-   Protection secrets/données personnelles.
-   Tentatives de doublon et manipulation.
-   Entrées invalides et abus.
-   Journaux d'audit.
-   Tests uniquement dans un environnement autorisé, sans perturbation
    de production.
-   Outils et critères encore ouverts.

#### TEST-4 --- Charge et performance

-   Temps de réponse API.
-   Utilisateurs/opérations simultanés.
-   Limites DB et services externes.
-   Comportement en surcharge.
-   Seuils d'acceptation.
-   Tests hors production avec données fictives.
-   Volumes et objectifs chiffrés encore ouverts.

#### TEST-5 --- Porte de préproduction

-   Tests critiques réussis.
-   Aucun défaut critique/bloquant non résolu.
-   Migration et retour arrière validés.
-   Vérifications de sécurité.
-   Journalisation et supervision en place.
-   Approbateur explicitement autorisé.
-   Cette porte ne vaut pas autorisation de déploiement.
-   Seuils et personnes approbatrices encore ouverts.

#### MIG-1 --- Préparation des migrations

-   Inspecter et documenter le schéma existant avant toute migration.
-   Préserver données et historiques Hcompany.
-   Utiliser l'historique Alembic Payments séparé selon M-1/M-2.
-   Tester sur copie/base de test.
-   Sauvegarde et retour arrière.
-   Aucune migration destructive sans accord explicite.
-   Aucune migration autorisée actuellement.

#### MIG-2 --- Compatibilité progressive

-   Migration rétrocompatible et progressive : ajouter, transitionner,
    puis retirer uniquement après validation.
-   Tester compatibilité anciennes/nouvelles versions.
-   Aucun retrait de champ ou d'historique sans preuve et approbation.
-   Documenter dépendances et ordre.
-   Aucune migration autorisée actuellement.

#### MIG-3 --- Contrôle de l'état des migrations

-   Vérifier l'état des migrations avant déploiement.
-   Détecter migrations manquantes, divergentes ou hors ordre.
-   Bloquer Payments si le schéma n'est pas prêt.
-   Garder les autres services Hcompany disponibles lorsque cela est
    sûr.
-   Enregistrer contrôles et décisions.
-   Cohérence avec `payments_schema_ready` et M-4.
-   Aucune configuration, migration ou activation autorisée
    actuellement.

#### MIG-4 --- Concurrence des migrations

-   Empêcher les migrations Payments concurrentes.
-   Utiliser un verrou compatible avec PostgreSQL et la connexion de
    session.
-   Libérer le verrou après succès ou échec.
-   Journaliser tentatives, résultats et erreurs.
-   Tester les interruptions.
-   Tenir compte de M-5 : Supabase Session Pooler port 5432, pas
    Transaction Pooler 6543.
-   La compatibilité réelle du verrou reste à vérifier.
-   Aucune migration autorisée actuellement.

#### MIG-5 --- Vérification du schéma

-   Vérifier tables, colonnes, contraintes, index attendus et version de
    migration.
-   Tests de cohérence non destructifs.
-   Vérifier la santé des services existants.
-   Bloquer Payments en cas d'écart.
-   Conserver un rapport de validation.
-   Aucune modification de base ou activation autorisée actuellement.

### 2.9 Documentation et gouvernance documentaire

#### DOC-1 --- Documentation technique

**Décision : principe validé.** - Documenter architecture,
responsabilités et dépendances des modules. - Documenter flux paiement,
remboursement, réconciliation et contestation. - Documenter statuts,
règles métier et contrôles financiers. - Maintenir les documents
synchronisés avec les décisions approuvées et l'implémentation
réellement autorisée. - Distinguer explicitement ce qui est décidé,
ouvert et non autorisé.

#### DOC-2 --- Registre central des décisions

**Décision : méthode validée.** - Un registre central unique. - Pour
chaque décision : identifiant, sujet, décision et date, statut,
dépendances, détails restants et effets sur les phases de
développement. - Statuts distinguant notamment principe validé, clôturé,
ouvert et en attente de preuve externe. - Une décision ne constitue pas
une autorisation de développement sauf si elle l'accorde explicitement.

#### DOC-3 --- Historique des modifications documentaires

**Décision : méthode validée.** - Conserver l'historique des versions. -
Identifier auteur, date et nature de chaque modification. - Relier les
modifications aux décisions correspondantes. - Ne pas effacer
silencieusement une décision antérieure. - Signaler et résoudre les
contradictions entre documents avant validation finale. - Conventions
précises de versionnement à formaliser.

#### DOC-4 --- Validation finale de la documentation

**Décision : méthode validée ; revue finale non encore effectuée.** -
Revue croisée de tous les documents. - Vérifier que chaque décision du
propriétaire est correctement retranscrite. - Vérifier dépendances et
points ouverts. - Éliminer contradictions et doublons. - Produire une
matrice finale de préparation au développement. - Présenter le dossier
consolidé au propriétaire pour validation avant toute autorisation de
développement. - DOC-4 n'est pas une déclaration que la documentation
est déjà prête.

## 3. Décisions antérieures déjà prises dans le blueprint

Les décisions suivantes étaient déjà indiquées comme prises dans la
matrice source et ne doivent pas être rouvertes sans demande explicite
du propriétaire : - D-13 - D-14 - D-14b - D-15, sous réserve du seul
point `D-15-NOM` désormais décidé ci-dessus - R1 à R14 du blueprint

Ne pas inventer leur contenu à partir de ce registre si le blueprint
n'est pas consulté ; reprendre leur formulation exacte depuis la source
documentaire.

## 4. Points ambigus et contrôles obligatoires avant réconciliation

### 4.1 Identifiants LB-6, RC-1 et RC-2

La matrice source fournie attribue : - LB-6 à l'annulation des soldes
simulés ; - RC-1 au barème des interrogations de statut ; - RC-2 aux
seuils d'alerte et au `T_max` d'un paiement incertain.

Les échanges de validation résumés dans le présent registre ont
également associé : - LB-6 à une fenêtre de réclamation des
bénéficiaires ; - RC-1 à la procédure de remboursement ; - RC-2 au
contrôle des doublons.

Il existe donc des divergences d'identifiants. **Ne pas écraser un sujet
par l'autre, ne pas fusionner les sujets et ne pas réattribuer
arbitrairement les IDs.** Vérifier les sources primaires (blueprint,
annexes et historique des messages) et soumettre toute ambiguïté
persistante au propriétaire.

### 4.2 C-2 et E-1 à E-3

-   C-2 est un intitulé parent composé de C-2a et C-2b, pas une
    troisième décision indépendante.
-   E-1 à E-3 ont été approuvées comme canaux de notification : email
    principal, SMS facultatif, WhatsApp facultatif.
-   Si les annexes utilisent également E-1/E-2/E-3 pour des preuves de
    livraison, ne pas confondre les deux nomenclatures. Identifier la
    collision et préserver les deux contenus jusqu'à arbitrage
    documentaire.

### 4.3 MIG-1 à MIG-5

Les validations MIG-1 à MIG-5 ci-dessus sont des principes de
gouvernance et de sécurité des migrations. Vérifier leur relation avec
les identifiants MIG déjà utilisés dans les annexes/critères
d'acceptation. Ne pas écraser ou renommer un ensemble existant sans
preuve de correspondance.

### 4.4 LB-5 / RC-3

Le propriétaire a validé un seul mécanisme commun de double approbation.
Conserver les deux contextes fonctionnels (reclassement des soldes et
écarts de réconciliation) tout en documentant la règle de contrôle
commune. Le seuil commun et les approbateurs restent ouverts.

### 4.5 M-5 et preuve de configuration

La réponse du propriétaire indique Session Pooler 5432. La vérification
de la configuration réellement utilisée par chaque environnement reste à
établir. Ne pas confondre réponse du propriétaire, configuration
observée et test de compatibilité du verrou.

## 5. Conditions externes et éléments encore ouverts

Ne pas considérer comme obtenus ou clôturés sans preuve : - Autorisation
écrite et accès DEP-8 en lecture seule nécessaires à O1/L0. - Inventaire
L0 et liste des comptes/partenaires. - Contrat réel et accès sandbox du
prestataire (D-11/DEP-1). - Couverture réelle du prestataire en Zambie
et en RDC. - Licences, autorisations, remboursements, relevés, devises
et API du prestataire. - Avis juridique/fiscal applicable à la Zambie et
à la RDC. - Confirmation comptable qualifiée de la référence USD et des
traitements locaux. - Identité des responsables/délégués, seuils de
double approbation. - Valeurs de contestation, SLA, `T_max`,
`T_hold_max`, rétention des photos et seuils financiers. - Fournisseur
d'ordonnancement et preuve d'essai hors production. - Configuration de
supervision, destinataires d'alertes et DSN Sentry. - Objectifs RPO/RTO,
sauvegardes, rétention et procédures de reprise. - Paramètres détaillés
de sécurité, API, tests et migrations.

## 6. Interdictions et limites d'autorisation

Cette réconciliation reste **strictement documentaire**.

Interdictions : - aucun code ; - aucune migration ; - aucune
configuration ; - aucun test modifiant des données ; - aucun déploiement
; - aucune fusion ; - aucun démarrage de lot ; - aucune activation de
paiement ; - aucune opération sur des fonds réels ; - aucune
communication à des partenaires ou bénéficiaires ; - aucun
remboursement, recouvrement ou changement d'accès réel.

H-Food et H-Money restent hors périmètre.

Les décisions validées dans ce registre n'autorisent pas l'exécution de
L0, L1, L2, L3, L4, L5, L6 ou L7. Pour O1, le propriétaire a approuvé le
principe d'un inventaire en lecture seule sous autorisation écrite et
accès DEP-8 ; cela ne prouve pas que les conditions préalables sont
réunies ni que l'inventaire a commencé.

## 7. Instructions à Claude pour l'utilisation de ce registre

1.  Lire ce registre avec le blueprint v2.5, ses annexes, la matrice
    actuelle, la carte des dépendances et le document de préparation au
    développement.
2.  Utiliser ce registre comme source des arbitrages explicitement
    validés par le propriétaire, tout en vérifiant les identifiants dans
    les sources primaires.
3.  Mettre à jour les statuts sans assimiler principe validé à clôture
    technique.
4.  Conserver ouverts les paramètres, preuves et dépendances non
    obtenus.
5.  Résoudre les collisions uniquement si les sources primaires
    permettent une correspondance certaine ; sinon les signaler sans
    renommer.
6.  Ajouter les décisions DOC-1 à DOC-4 au registre central.
7.  Recalculer les totaux et classes après la réconciliation, en
    expliquant la méthode de comptage et les décisions
    parentes/sous-décisions.
8.  Fournir un rapport listant chaque modification documentaire, les
    décisions intégrées, les ambiguïtés, les dépendances externes, les
    paramètres ouverts et les éléments non vérifiés.
9.  Ne pas déclarer la documentation prête au développement avant la
    revue croisée DOC-4 et la validation du propriétaire.
10. Ne réaliser aucune action technique ou opérationnelle interdite à la
    section 6.

**Fin du registre --- version de référence pour réconciliation
documentaire au 30 novembre 2026.**
