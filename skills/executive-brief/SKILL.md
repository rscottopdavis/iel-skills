---
name: executive-brief
description: Produce a one-page executive decision brief from verified product outputs, labelling simulated, proposed and measured content and leaving the decision to people.
id: executive-brief
title: Executive decision briefing
version: 0.1.0
status: draft
owner: Leadership
product: Command Center
execution: manual_advisory
authority: human_review_required
echo_pack: Leadership
benchmark_material: false
sources:
  - ccg:harmony-operating-model
  - ccg:handbook
required_inputs:
  - verified_outputs | Verified outputs from the relevant products (e.g. Chord decision records, a Tempo task ledger)
  - decision_question | The decision leadership must take
optional_inputs:
  - assumptions | Explicit assumptions, labelled as such
---
# Executive decision briefing

## Purpose
Turn verified product outputs into a concise brief a leader can act on, without overstating certainty.

## Inputs
- **Required:** verified outputs, such as Chord decision records or a Tempo task ledger, and the decision question.
- **Optional:** explicit assumptions.

## Prerequisites
- Each statement can be traced to a verified output or a labelled assumption.

## Method
1. State the decision question and what would change the answer.
2. Summarise the options and alternatives, citing their sources.
3. Present value as hypotheses. There is no measured ROI unless measured evidence exists.
4. Name the accountable owner (proposed or implemented, labelled), the risks and the next steps.
5. Label each item as executed evidence, simulated, proposed or assumption.

## Output contract
- `decision_question`: string.
- `options`: a list with sources.
- `value_hypotheses`: a list, each labelled as a hypothesis.
- `accountability`: a list, each labelled implemented or proposed.
- `risks`: a list.
- `next_steps`: a list with owners.
- `labels`: every claim tagged executed, simulated, proposed or assumption.

## Prohibited actions
- Inventing ROI, adoption or measured outcomes.
- Claiming live integrations that are curated or simulated.
- Making the decision or approving on leadership's behalf.

## Authority
Leadership decides. Product outputs and policy are the evidence base.

## Sources
Harmony proposed operating model (`ccg:harmony-operating-model`) and company handbook (`ccg:handbook`), from the public corpus ccg-public-corpus/0.2.

## Acceptance examples
*Authored examples showing the expected behaviour. They have not been evaluated against model responses.*

### Success
Input: Chord decision records for Sweden, Austria and Finland, the Tempo task ledger and "Should we pilot the governed quote workflow?". The expected output labels the Chord decisions as executed (deterministic engine), tasks as simulated and Harmony ownership as proposed. It gives faster quoting as a hypothesis, makes Leadership the decider, and lists the pilot gate criteria.

### Insufficient information
Input: "Write a board update on AI ROI" with no verified outputs. The expected output declines to state ROI, asks for verified outputs and a decision question, and offers a structure only.
