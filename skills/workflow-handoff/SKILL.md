---
name: workflow-handoff
description: Turn a genuine Chord decision record into a simulated internal handoff using Tempo's existing intake and routing, distinguishing blocked opportunities from malformed records.
id: workflow-handoff
title: Operational handoff
version: 0.1.0
status: draft
owner: Sales Operations
product: Tempo
execution: manual_advisory
authority: human_review_required
echo_pack: Sales
benchmark_material: false
sources:
  - ccg:commercial-policy
  - ccg:proc:quote-review
required_inputs:
  - chord_decision_record | Genuine Chord decision record (schema 0.2)
  - chord_context | Current Chord context (as-of date, policy version, data snapshot) to detect stale records
---
# Operational handoff

## Purpose
Describe who needs to do what after a Chord decision, using Tempo's deterministic routing, without taking any real action.

## Inputs
- **Required:** a genuine Chord decision record and the current Chord context.

## Prerequisites
- Routing comes from Tempo's existing intake and routing (the public Tempo edition), not from this skill.
- Duplicate submissions return the existing tasks.

## Method
1. Check intake: the outcome is accepted, malformed, unsupported or stale. A blocked opportunity is accepted.
2. Report Tempo's tasks: Sales, Finance or Executive review; for a blocked record, Partner Management remediation and an Operations follow-up.
3. Keep the customer-commitment hold open until the human review is recorded in Chord.
4. Report exceptions and the duplicate status.

## Output contract
- `intake_outcome`: one of accepted, malformed, unsupported or stale, with reasons.
- `tasks`: a list of owner, action and status (simulated).
- `holds`: a list.
- `exceptions`: a list.
- `simulation_notice`: "Tasks and timestamps are simulated; no external system was contacted".

## Prohibited actions
- Creating real CRM records, emails or messages.
- Any approval-like transition (approve, reject, send, commit, won or lost).
- Inventing a review route that differs from Chord's record.

## Authority
Chord determines the review route. People perform reviews and remediation. Tempo only simulates the handoff.

## Sources
Commercial policy (`ccg:commercial-policy`) and quote review guideline (`ccg:proc:quote-review`), from the public corpus ccg-public-corpus/0.2; routing is Tempo's own.

## Acceptance examples
*Authored examples showing the expected behaviour. They have not been evaluated against model responses.*

### Success
Input: the Finland record and the current context. The expected output is intake accepted; Partner Management remediation (P039 quality 73 below 75; P040 rate R196 expired); Operations feasibility waiting; a Sales hold; and no review task.

### Insufficient information
Input: a record with no current context. The expected output says staleness cannot be checked, requests the current Chord context, and creates no tasks.
