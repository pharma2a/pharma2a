<!-- This page has a French version, docs/donation-fr.md: any change goes into both. tests/test_don.py checks they stay twins. -->
# Donations of unsold parapharmacy

[Version française](donation-fr.md)

**Status:** draft, not part of PharmA2A 0.1 · **Decision record:** [ADR 0008](adr/0008-donation-value-stated-by-the-donor.md)

A pharmacy holds parapharmacy that no longer sells. It can give it to a donation partner (a
charity, a redistribution platform) instead of destroying it. This page defines what the
pharmacy hands over, in two forms: a file the pharmacist deposits himself, which works today
with any partner, and three messages between agents, for a partner that wants no file.

The key words MUST, SHOULD and MAY are used as in the [specification](../SPECIFICATION.md#1-conventions).
The schemas and examples of this draft are in [`docs/donation/`](donation/). They are not part
of dictionary version 1 and may change until a first partner speaks them.

## 1. Principles

1.1. The pharmacist decides. He chooses each product and each quantity, and nothing leaves
without his action. The partner does not contact the pharmacy and imposes nothing on it.

1.2. No medicine. A donation MUST only contain parapharmacy, new and unopened. The pharmacy
agent MUST exclude medicines, reimbursed products, veterinary products and medical devices
before the pharmacist chooses, and the pharmacist confirms the state of the products.

1.3. Expiry dates are read on the boxes. The pharmacy's software rarely knows them for
parapharmacy. The pharmacy agent MUST NOT infer one: the pharmacist types the month printed
on the box, or the date stays absent.

1.4. No patient data, no sales, no retail price, no margin, no purchase from a supplier.

1.5. One figure of the pharmacy travels, as an exception to
[section 5.1 of the specification](../SPECIFICATION.md#5-data-rules): the unit value of each
donated product, excluding VAT, at cost, stated by the donor. A tax receipt for a gift in
kind is established on that value. It MUST only travel in a donation, to a donation partner
the pharmacist chose, and never to a supplier ([ADR 0008](adr/0008-donation-value-stated-by-the-donor.md)).

## 2. Today: the file

2.1. No development is asked of the partner. The pharmacist downloads a file from his agent
and deposits it himself on the partner's platform.

2.2. The file is CSV: UTF-8, semicolon separator, decimal comma, one header line, one line
per product, no total line (an import would read it as a product).

| Column | Content |
|---|---|
| `ean` | the product's EAN 13 code |
| `produit` | the product's name |
| `quantite` | the number of units given |
| `prix_ht` | the unit value excluding VAT, at cost, stated by the donor |
| `total_ht` | quantity × unit value |
| `peremption` | month and year read on the box (`09/2027`); the partner MAY ignore it |

Example: [`donation/exemples/don.csv`](donation/exemples/don.csv).

2.3. The pharmacy agent SHOULD also print a donation slip, in two copies, one for the
recipient and one for the pharmacy: the same table and its total, the pharmacy's legal name,
SIREN and address, the recipient, the date, two dated signature boxes ("handed over by",
"received by"), and the statements that the products are new, unopened, parapharmacy only,
with no medicine, and that the value is at cost, stated by the donor.

2.4. A donation has a reference that is unique per pharmacy and never changes, including when
the slip is printed again. The reference implementation numbers them per year:
`DON-2026-0001`.

2.5. Whether a tax receipt can be issued depends on the recipient's status, not on this
protocol. The slip and the file carry what a receipt needs; they do not promise one.

## 3. Later: the partner's agent

3.1. A partner that wants to receive donations without a file runs an A2A agent with the
skill `proposer_don`. As for orders, the pharmacy calls and the partner answers.

| Message | Schema | Sender | Media type |
|---|---|---|---|
| `offre_de_don` | `docs/donation/offre_de_don.json` | pharmacy | `application/pharma2a.offre_de_don+json` |
| `reponse_don` | `docs/donation/reponse_don.json` | partner | `application/pharma2a.reponse_don+json` |
| `recu_de_don` | `docs/donation/recu_de_don.json` | partner | `application/pharma2a.recu_de_don+json` |

3.2. Each `offre_de_don` opens one A2A task. The partner's agent answers in
`TASK_STATE_WORKING` with a `reponse_don` artifact: accepted or refused line by line, with the
reason, and the planned pick-up date. It ends the task in `TASK_STATE_COMPLETED` with a
`recu_de_don` artifact: the quantities actually collected and, if the recipient issues one,
the tax receipt. An offer that does not validate ends in `TASK_STATE_REJECTED`.

3.3. The offer reference is the donation's identity: sending the same reference again MUST
NOT open a second task ([ADR 0004](adr/0004-order-reference-is-idempotent.md)).

3.4. The unit values MUST be `null` unless `valeurs_jointes` is `true`, which the pharmacy
agent sets only when the pharmacist decided it for that partner. The schema enforces it.

3.5. A pharmacy agent MUST only send an offer to a partner the pharmacist agreed to, and MUST
stop as soon as the agreement is withdrawn. Who verifies that a partner is who it claims to
be is left to the publisher of the pharmacy agent.

3.6. The partner's terms (fees, estimated tax reduction) MAY travel in `reponse_don`, as the
partner states them. The pharmacy MUST NOT state them.

## 4. What is not decided yet

- Whether the three messages enter the dictionary as version 1 additions or wait for
  version 2, and their extension URI.
- A reference partner agent, like the supplier agent of this repository. It will be written
  with the first partner that asks for a direct connection.
- Resale of unsold products to a buyer, which is not a gift: it has other rules (a price
  agreed by both sides, an invoice) and is out of this draft.
