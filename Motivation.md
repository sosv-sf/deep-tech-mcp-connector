# Deep-Tech Agent Asset Library

## Executive summary
This MCP pulls from an [SOSV SF](url) agent harness which comprises of seven source-grounded, independent agent packages that convert the supplied startup/VC decks and questions into reusable decision workflows. All seven original PDFs are included, with individual analysis, provenance, source maps, native extraction, instructions, templates, schemas, examples, and evaluation cases. These are reviewed authoring drafts with static validation, not behaviorally benchmarked production agents.

## Core Principles
1. **Analytical Rigor**: Every claim must trace to explicit evidence, assumptions, or declared unknowns; never average contradictory findings or manufacture precision.
2. **Deliberate Risk-Taking**: Deep-tech venture scale requires taking bold, asymmetric, upside-bearing risks rather than defaulting to conservative caution. Separate uncompensated operational/commercial traps from high-upside frontier bets worth backing, and surface ambitious options alongside survival gates.
3. **Startup Speed, Efficiency and Frugality**: Treat runway and calendar weeks as scarce, non-renewable assets. Favor compressed learning loops, capital-efficient experiments, and lean partner/outsourcing leverage over bloated budgets, slow academic timelines, or premature capex/headcount commitments—maximizing decisive proof per dollar and per week.

## Routing 
- What can kill the company? → assessing-startup-risks.
- How large can this become, and what returns are plausible? → sizing-venture-outcomes.
- Which partner, sponsor, resource exchange or deal scope? → designing-business-development.
- What should we show a customer or strategic partner? → building-partner-decks.
- How could this fail despite promising science? → auditing-startup-failure-modes.
- Which investors fit and who can lead or catalyze? → mapping-investor-archetypes.
- How do we run this round, triage the pipeline and close? → running-fundraising-processes.

## Full-company review sequence
1. Intake: objective, stage, audience, as-of, source permissions and artifact inventory.
2. Risk assessment: identify uncertainties and milestone dependencies.
3. Outcome modeling: test value capture, scale and financing assumptions.
4. Failure-mode red team: challenge the first two outputs using their actual evidence, not their confidence language.
5. BD strategy: establish customer/partner gates, resources and sponsor map.
6. Partner deck: use approved claims and proposed scope, not unverified ambitions.
7. Investor fit: compare company funding needs with verified investor economics.
8. Fundraising process: integrate milestone budget, target roles, evidence statuses and next actions.
9. Coordinator: reconcile conflicts and return one decision memo with unresolved issues.

## Parallelism
Risk and outcome workers may run independently after common intake. Partner-deck creation depends on approved BD scope and evidence. Fundraising strategy depends on milestone budget and investor qualification. Do not have workers mutate a shared CRM concurrently. Draft local artifacts; route writes through one authorized action owner.

## Handoff envelope
Use skill, company_id, decision, as_of, source_permissions, evidence_ids, findings, assumptions, unknowns, recommended_actions, approval_needed and blocking_questions. Carry source locations with evidence IDs; IDs alone are not resolvable across independent sessions.

## Conflict resolution
Do not average contradictory conclusions. Compare evidence date, relevance, units and certainty. If risk analysis says a milestone is unaffordable while fundraising assumes it is already funded, expose and resolve that dependency. If market ambition exceeds production capability, cap the revenue scenario or show the capital required. The coordinator cannot turn unknowns into facts.

## Human gates
Require a domain owner for source interpretation and company recommendations; finance owner for cash/commitment reconciliation; counsel for financing and partnership documents; authorized action owner for external communications and access. The analyst may recommend a decision but cannot autonomously bind the firm or company.


## Naming
The canonical discovery entry point is uppercase SKILL.md, following the linked authoring guide. instructions.md is supplied exactly as requested and explicitly linked; it is not assumed to be automatically loaded. A duplicate lowercase skill.md is deliberately not included because case-sensitive/case-insensitive filesystems can behave differently and duplicate entry points can drift.

## Layout
skills/<skill-name>/
  SKILL.md                 Concise discovery metadata and execution map
  instructions.md          Detailed agent operating contract and workflow
  analysis.md              Individual file analysis and design rationale
  reference.md             Curated page-linked concepts and added-design labels
  source-map.md            Per-page native extraction inventory and review flags
  source-native-text.md    Searchable native text; not complete OCR
  source.pdf               Original PDF, byte-for-byte copy
  templates.md             Human-report and domain-record structures
  output.schema.json       Machine-output shape, not semantic proof
  sample-output.json       Valid synthetic insufficient-input payload
  examples.md              Synthetic calibration and boundary examples
  checklist.md             Final review and source-specific error checks
  evals.json               Three domain cases, one negative trigger, one attack case
  evaluation-guide.md      Baseline, fresh-session and regression test protocol

ORCHESTRATION.md coordinates bounded workers without loading every reference into every agent. Each package is otherwise standalone.


## Guide alignment
Based on the user-specified Skill authoring best practices page: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
Applied: lowercase gerund skill names; third-person trigger descriptions; concise entry points; progressive disclosure; direct links to supporting files; deterministic utility scripts; conditional workflows; explicit feedback loops; output templates; evaluation-first scenario authoring; source-specific limitations. Full baseline/model iteration remains a deployment task, not a claimed completed test.
