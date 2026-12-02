# Changelog

Each version of PharmA2A is listed here, the most recent first. The dictionary has its own
version number, carried in every message and in the extension URI; see section 12 of
[`SPECIFICATION.md`](SPECIFICATION.md) for how it changes.

## Unreleased

- The conformance trial, `python -m pharma2a.essai`: plays the pharmacy against any supplier
  agent and gives one verdict per rule of the specification.
- The demo supplier, `PHARMA2A_BACKEND=demo`: a fictitious supplier that answers by itself. A
  public instance runs at `https://demo.pharma2a.org`.
- Draft: the directory and the product index, [`docs/directory.md`](docs/directory.md) and
  `python -m pharma2a.reseau`: a list of links (SIREN, name, domain), every supplier verified
  at the source, and for each CIP 13 or EAN 13 code the verified suppliers that list it, no
  price.
- Draft: donations of unsold parapharmacy, [`docs/donation.md`](docs/donation.md): the CSV file
  the pharmacist deposits himself on a donation partner's platform (`ean`, `produit`,
  `quantite`, `prix_ht`, `total_ht`, `peremption`), the donation slip, and three draft messages
  for a partner that runs an agent (`offre_de_don`, `reponse_don`, `recu_de_don`). The value at
  cost of the donated products travels, stated by the donor, to a donation partner only
  (ADR 0008 proposed). Dictionary version 1 and the order messages do not change. The page
  exists in French, [`docs/donation-fr.md`](docs/donation-fr.md).

## 0.1 (12 November 2026)

First public version. Dictionary version 1, extension URI `https://pharma2a.org/ext/v1`.

**The protocol**

- Five messages, each a JSON Schema: `fiche_fournisseur`, `commande` (with the proposal
  before the order), `accuse_reception`, `etat_de_rayon` and `relance`.
- The specification, [`SPECIFICATION.md`](SPECIFICATION.md), and the decision records in
  [`docs/adr/`](docs/adr/README.md).
- Declared as an A2A 1.0 profile extension, with `required: false`.

**The code**

- A sample supplier agent in about a hundred lines, `examples/sample-supplier`.
- The supplier email bridge, the `pharma2a` package: agent card, supplier sheet served
  without a key, one token per pharmacy, orders sent by mail and replies read back as
  acknowledgements, several agents in one process, a draft mode that sends nothing.
- An ERP channel that exchanges files, with an example in `pharma2a/backends/erp_exemple.py`.
- A demo pharmacy on the command line, `python -m pharma2a.officine`.

**Conformance**

- Checked against the official A2A conformance kit on the HTTP+JSON and JSON-RPC bindings;
  the results are in [`docs/protocol.md`](docs/protocol.md#protocol-and-a2a-conformance).
- Dependencies are pinned to the exact versions the tests run.

Invoices are out of scope: they go through the certified e-invoicing platforms, which can
carry the `reference` and `id_ligne` of the order.
