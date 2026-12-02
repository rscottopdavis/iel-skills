---
name: market-entry-review
description: Review provisional expansion options from a versioned market dataset, separating evidence from assumptions and proposing diligence, never investment approval.
id: market-entry-review
title: Market entry assessment
version: 0.1.0
status: draft
owner: Leadership
product: Overture
execution: manual_advisory
authority: human_review_required
echo_pack: Leadership
benchmark_material: false
sources:
  - ccg:data:markets
  - ccg:handbook
required_inputs:
  - market_dataset | Versioned market research dataset with its hash (e.g. Overture research 4c87f012…)
  - criteria_weights | Pillar weights or a named strategy preset
optional_inputs:
  - evidence_status | Known audit findings or accepted adjustments
---
# Market entry assessment

## Purpose
Support leadership in comparing candidate markets while keeping research provisional and the decision with people.

## Inputs
- **Required:** a versioned dataset (with hash) and the weights or preset used.
- **Optional:** the evidence status, such as audit findings or accepted, proposed or original score bases.

## Prerequisites
- Scores come from Overture's deterministic scoring or the dataset as labelled. AI-reported totals are not deterministic scores.
- The research is provisional, and candidate markets are outside CCG's current footprint.

## Method
1. State the dataset version, research date, weights and score basis.
2. Rank the options provisionally and show the sensitivity across presets.
3. Separate observed evidence, synthetic company assumptions and interpretation.
4. List evidence gaps and missing coverage.
5. Propose entry-mode hypotheses and a diligence plan.

## Output contract
- `basis`: the dataset hash, weights and score basis.
- `provisional_ranking`: a list with scores and their source.
- `sensitivity`: how the ranking changes across presets.
- `evidence_gaps`: a list.
- `entry_hypotheses`: a list.
- `diligence_plan`: a list with owners.
- `decision_status`: always "research only; no investment authorization".

## Prohibited actions
- Authorizing an investment or market entry, or committing budget.
- Presenting provisional research as verified fact, or AI-reported totals as deterministic scores.
- Passing candidate markets into Chord as if partners exist there.

## Authority
Leadership decides. Overture's deterministic scoring and verified dataset are the analytical basis, and this skill is advisory.

## Sources
Synthetic markets (`ccg:data:markets`) and company handbook (`ccg:handbook`), from the public corpus ccg-public-corpus/0.2. The Overture research dataset is published with the Overture demo.

## Acceptance examples
*Authored examples showing the expected behaviour. They have not been evaluated against model responses.*

### Success
Input: the Overture dataset `4c87f012…` with Balanced weights. The expected output lists Czechia as provisionally first (81.33, deterministic) and labels it research-only. It names the evidence gaps and proposes partner-led diligence.

### Insufficient information
Input: "Should we enter Poland?" with no dataset. The expected output declines to rank and asks for a versioned dataset and weights. It notes that Poland is already a CCG market in the handbook, so this is not an Overture candidate.
