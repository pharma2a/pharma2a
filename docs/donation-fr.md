<!-- Cette page a une version anglaise, docs/donation.md : toute modification se reporte dans les deux. tests/test_don.py vérifie qu'elles restent jumelles. -->
# Le don des invendus de parapharmacie

[English version](donation.md)

**Statut :** brouillon, hors de PharmA2A 0.1 · **Décision :** [ADR 0008](adr/0008-donation-value-stated-by-the-donor.md) (en anglais)

Une officine garde de la parapharmacie qui ne se vend plus. Elle peut la donner à un
partenaire de dons (une association, une plateforme de redistribution) au lieu de la
détruire. Cette page fixe ce que l'officine remet, sous deux formes : un fichier que le
pharmacien dépose lui-même, qui marche aujourd'hui avec n'importe quel partenaire, et trois
messages entre agents, pour un partenaire qui ne veut pas de fichier.

Les mots DOIT, DEVRAIT et PEUT ont le sens des MUST, SHOULD et MAY de la
[spécification](../SPECIFICATION.md#1-conventions). Les schémas et les exemples de ce
brouillon sont dans [`docs/donation/`](donation/). Ils ne font pas partie de la version 1 du
dictionnaire et peuvent changer tant qu'un premier partenaire ne les parle pas.

## 1. Principes

1.1. Le pharmacien décide. Il choisit chaque produit et chaque quantité, et rien ne part sans
son geste. Le partenaire ne contacte pas l'officine et ne lui impose rien.

1.2. Aucun médicament. Un don NE DOIT contenir que de la parapharmacie, neuve et non ouverte.
L'agent de l'officine DOIT écarter les médicaments, les produits remboursés, les produits
vétérinaires et les dispositifs médicaux avant que le pharmacien choisisse, et le pharmacien
confirme l'état des produits.

1.3. Les dates de péremption se lisent sur les boîtes. Le logiciel de l'officine les connaît
rarement pour la parapharmacie. L'agent de l'officine NE DOIT PAS en déduire une : le
pharmacien saisit le mois imprimé sur la boîte, ou la date reste absente.

1.4. Aucune donnée patient, aucune vente, aucun prix de vente, aucune marge, aucun achat
auprès d'un fournisseur.

1.5. Un seul chiffre de l'officine voyage, par exception à la
[section 5.1 de la spécification](../SPECIFICATION.md#5-data-rules) : la valeur unitaire de
chaque produit donné, hors taxes, au coût de revient, établie par le donateur. Un reçu fiscal
pour un don en nature s'établit sur cette valeur. Elle NE DOIT voyager que dans un don, vers
un partenaire de dons que le pharmacien a choisi, et jamais vers un fournisseur
([ADR 0008](adr/0008-donation-value-stated-by-the-donor.md)).

## 2. Aujourd'hui : le fichier

2.1. Aucun développement n'est demandé au partenaire. Le pharmacien télécharge un fichier
depuis son agent et le dépose lui-même sur la plateforme du partenaire.

2.2. Le fichier est un CSV : UTF-8, séparateur point-virgule, virgule décimale, une ligne
d'en-tête, une ligne par produit, sans ligne de total (un import la lirait comme un produit).

| Colonne | Contenu |
|---|---|
| `ean` | le code EAN 13 du produit |
| `produit` | la désignation du produit |
| `quantite` | le nombre d'unités données |
| `prix_ht` | la valeur unitaire hors taxes, au coût de revient, établie par le donateur |
| `total_ht` | quantité × valeur unitaire |
| `peremption` | mois et année lus sur la boîte (`09/2027`) ; le partenaire PEUT l'ignorer |

Exemple : [`donation/exemples/don.csv`](donation/exemples/don.csv).

2.3. L'agent de l'officine DEVRAIT aussi imprimer un bon de don, en deux exemplaires, l'un
pour le bénéficiaire et l'autre pour l'officine : le même tableau et son total, la raison
sociale, le SIREN et l'adresse de l'officine, le destinataire, la date, deux zones de
signature datées (« Remis par », « Reçu par »), et les mentions que les produits sont neufs,
non ouverts, de la parapharmacie uniquement, sans aucun médicament, et que la valeur est au
coût de revient, établie par le donateur.

2.4. Un don a une référence unique par officine, qui ne change jamais, y compris quand le bon
est réimprimé. L'implémentation de référence les numérote par année : `DON-2026-0001`.

2.5. Qu'un reçu fiscal puisse être émis dépend du statut du bénéficiaire, pas de ce
protocole. Le bon et le fichier portent ce qu'un reçu demande ; ils n'en promettent pas.

## 3. Demain : l'agent du partenaire

3.1. Un partenaire qui veut recevoir les dons sans fichier fait tourner un agent A2A avec la
compétence `proposer_don`. Comme pour la commande, l'officine appelle et le partenaire répond.

| Message | Schéma | Émetteur | Type de média |
|---|---|---|---|
| `offre_de_don` | `docs/donation/offre_de_don.json` | officine | `application/pharma2a.offre_de_don+json` |
| `reponse_don` | `docs/donation/reponse_don.json` | partenaire | `application/pharma2a.reponse_don+json` |
| `recu_de_don` | `docs/donation/recu_de_don.json` | partenaire | `application/pharma2a.recu_de_don+json` |

3.2. Chaque `offre_de_don` ouvre une tâche A2A. L'agent du partenaire répond en
`TASK_STATE_WORKING` avec un artefact `reponse_don` : accepté ou refusé ligne par ligne, avec
le motif, et la date d'enlèvement prévue. Il termine la tâche en `TASK_STATE_COMPLETED` avec
un artefact `recu_de_don` : les quantités réellement enlevées et, si le bénéficiaire en émet
un, le reçu fiscal. Une offre qui ne respecte pas le schéma finit en `TASK_STATE_REJECTED`.

3.3. La référence de l'offre est l'identité du don : renvoyer la même référence NE DOIT PAS
ouvrir une deuxième tâche ([ADR 0004](adr/0004-order-reference-is-idempotent.md)).

3.4. Les valeurs unitaires DOIVENT valoir `null` sauf si `valeurs_jointes` vaut `true`, ce que
l'agent de l'officine ne pose que si le pharmacien l'a décidé pour ce partenaire. Le schéma
l'impose.

3.5. Un agent d'officine NE DOIT envoyer une offre qu'à un partenaire auquel le pharmacien a
donné son accord, et DOIT s'arrêter dès que l'accord est retiré. Vérifier qu'un partenaire est
bien celui qu'il dit être revient à l'éditeur de l'agent de l'officine.

3.6. Les conditions du partenaire (frais, réduction d'impôt estimée) PEUVENT voyager dans
`reponse_don`, telles que le partenaire les énonce. L'officine NE DOIT PAS les énoncer.

## 4. Ce qui n'est pas encore décidé

- Si les trois messages entrent dans le dictionnaire comme ajouts de la version 1 ou
  attendent la version 2, et leur adresse d'extension.
- Un agent de partenaire de référence, comme l'agent du fournisseur de ce dépôt. Il sera écrit
  avec le premier partenaire qui demandera un branchement direct.
- La revente des invendus à un acheteur, qui n'est pas un don : elle a d'autres règles (un
  prix convenu entre les deux parties, une facture) et reste hors de ce brouillon.
