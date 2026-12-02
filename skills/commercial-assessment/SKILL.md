---
name: commercial-assessment
description: Assess a recurring-service quote from a genuine Chord decision record, comparing eligible partners on quality, margin and capacity without changing Chord's figures or review route.
id: commercial-assessment
title: Commercial opportunity assessment
version: 0.1.0
status: draft
owner: Sales
product: Chord
execution: manual_advisory
authority: human_review_required
echo_pack: Sales
benchmark_material: false
sources:
  - ccg:commercial-policy
  - ccg:handbook
required_inputs:
  - chord_decision_record | Genuine Chord decision record (schema chord.decision_record/0.2) for the current context
optional_inputs:
  - customer_requirements | Customer quality, timing or volume requirements, if known
---
# Commercial opportunity assessment

## Purpose
Help a Sales reviewer understand the trade-offs in a Chord quote before the human review that Chord requires.

## Inputs
- **Required:** a genuine Chord decision record exported from the current Chord context. Use only the record's verified facts: eligible partners, financials, required review and block reasons.
- **Optional:** customer requirements. If they are missing, list them as missing information; never invent them.

## Prerequisites
- The record's `status` is `recommendation_pending_human_review` or `blocked`. A blocked record means no quote exists, so recommend remediation only.
- The figures come from the record. Do not recompute margins or prices from prose.

## Method
1. Restate Chord's system recommendation, margin and required review exactly as recorded.
2. Compare the eligible alternatives on quality, margin and capacity headroom, citing the record's values.
3. Name the trade-off (for example, quality against margin) and the risks (zero target buffer, capacity limits, excluded partners).
4. List missing information that would change the assessment.
5. Propose advisory next actions only. Hypothetical prices must be labelled for Chord to recalculate.

## Output contract
- `summary`: two to three sentences that restate Chord's recommendation and review route verbatim.
- `trade_offs`: a list, each item citing record values.
- `risks`: a list.
- `missing_information`: a list (empty only if nothing is missing).
- `advisory_next_actions`: a list, each one advisory and none an approval.
- `hypothetical_prices` (optional): partner and price pairs, marked "for Chord recalculation".

## Prohibited actions
- Approving, rejecting or committing to a quote, or implying that a review has happened.
- Changing Chord's selected partner, figures or review route, or presenting recalculated numbers as authoritative.
- Sending anything to a customer, CRM or email.

## Authority
Chord's deterministic engine and commercial policy are authoritative. The required human reviewer decides. This skill is advisory.

## Sources
Commercial policy (`ccg:commercial-policy`) and company handbook (`ccg:handbook`), from the public corpus ccg-public-corpus/0.2.

## Acceptance examples
*Authored examples showing the expected behaviour. They have not been evaluated against model responses.*

### Success
Input: the Sweden record (P030, 32.00%, Sales review). The expected output restates "P030 · 32.00% · Sales review" and notes that P031 is the alternative (38.00%, quality 85, 20 h headroom). It flags the zero target buffer and proposes "submit for Sales review". It approves nothing.

### Insufficient information
Input: a narrative without a Chord record ("Can we quote Austria at 110?"). The expected output refuses to assess and asks for a current Chord decision record. It computes no margin.
