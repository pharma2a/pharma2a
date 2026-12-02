# 0008: In a donation, the value at cost travels, stated by the donor

**Status:** Proposed

**Date:** 2026-12-02

## Context

A pharmacy can give its unsold parapharmacy to a donation partner. A gift in kind by a
company is valued at cost, and the value is established by the donor: the recipient needs it,
line by line, to register the gift and, when its status allows, to issue a tax receipt. That
value comes from the pharmacy's purchase price, which
[ADR 0001](0001-no-pharmacy-economic-data.md) keeps out of every message.

The reason behind ADR 0001 is leverage: a supplier that sees a pharmacy's prices and margins
negotiates against it. A donation partner is not a supplier of the pharmacy. It sells it
nothing and negotiates nothing with it, and it only sees the products the pharmacist chose
to give, not the rest of the stock.

## Options considered

1. No value in a donation. The pharmacist types the values again on the partner's platform,
   or the partner values the gift itself, which is not what the rule on gifts in kind says.
2. The value travels in every donation.
3. The value travels only in a donation, only to a donation partner, and in the messages
   between agents only if the pharmacist decided it for that partner. Nothing else of the
   pharmacy travels: no retail price, no margin, no sales, no supplier, no purchase terms.

## Decision

Option 3. It keeps the criterion of ADR 0001, who the information belongs to and who decides
to state it: the value belongs to the pharmacy, and here the pharmacy itself states it, to a
party it chose, for a purpose that requires it. The schemas of the draft reject any other
field, and reject a value when the pharmacist did not decide to attach it.

## Consequences

ADR 0001 stays as it is for orders, shelf states and follow-ups: a supplier never sees a
figure of the pharmacy. A donation partner sees the value at cost of the donated products
only. A supplier that is also a donation partner would see those values for the products
given to it; the pharmacist decides partner by partner. Resale to a buyer is not a gift and
is not covered: its price is agreed by both sides and needs its own decision.
