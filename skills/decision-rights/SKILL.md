---
name: decision-rights
description: Map accountable, responsible, consulted and informed roles for a commercial decision using the proposed Harmony blueprint, clearly separating proposed ownership from implemented policy.
id: decision-rights
title: Organizational decision rights
version: 0.1.0
status: draft
owner: People and Strategy
product: Harmony
execution: manual_advisory
authority: human_review_required
echo_pack: Leadership
benchmark_material: false
sources:
  - ccg:harmony-operating-model
  - ccg:handbook
required_inputs:
  - decision_context | The decision being analysed (e.g. a Chord review route or a blocked opportunity)
  - operating_model_source | The Harmony blueprint version to apply
optional_inputs:
  - pilot_scope | The workflow or service line for a proposed pilot
---
# Organizational decision rights

## Purpose
Clarify who decides, who does the work and who is consulted, as a proposal leadership can adopt or reject.

## Inputs
- **Required:** the decision context and the Harmony blueprint version.
- **Optional:** the pilot scope.

## Prerequisites
- The handbook's commercial operating model and Chord's policy routing are the current reference points. Harmony's ownership is a proposal.
- Headcount and divisions stay as in the handbook. Do not restructure.

## Method
1. Identify the decision and the review route Chord implements, if relevant.
2. Propose exactly one accountable owner per decision, plus responsible, consulted and informed roles.
3. Describe the handoffs and the review cadence (for example, the weekly exception clinic, which is a proposal).
4. Propose pilot measures that need an observed baseline.

## Output contract
- `decision`: string.
- `implemented_reference`: what Chord or the handbook currently says, cited.
- `proposed_raci`: a list with exactly one A per decision.
- `handoffs`: a list.
- `pilot_measures`: a list, each with "baseline not yet measured".
- `status`: always "proposal".

## Prohibited actions
- Claiming employee research, adoption results or measured improvements.
- Presenting proposed ownership as implemented policy, or changing Chord's review thresholds.
- Approving or enacting an operating-model change, or assigning people to roles. That is leadership's decision.

## Authority
Leadership decides on any operating-model change. Chord's policy is unchanged by this analysis.

## Sources
Harmony proposed operating model (`ccg:harmony-operating-model`) and company handbook (`ccg:handbook`), from the public corpus ccg-public-corpus/0.2.

## Acceptance examples
*Authored examples showing the expected behaviour. They have not been evaluated against model responses.*

### Success
Input: Austria (Finance review) with Harmony blueprint v0.1. The expected output makes Finance accountable and Sales responsible for the exception rationale, notes that recurring exceptions go to the weekly clinic, and labels everything as a proposal.

### Insufficient information
Input: "Who should own pricing?" with no decision context or blueprint version. The expected output asks which decision and which blueprint version apply, and does not invent an organisation chart.
