# AI-assisted development

## Scope and evidence policy

The owner reports using OpenAI Codex, Claude Code and ChatGPT to plan, implement, investigate bugs, test and evolve projects. This document records the workflow without fabricating historical prompts, conversations or metrics.

The current audit is the first evidence entry created in this branch. Historical human review details remain **pending confirmation** unless present in repository commits or project documents.

## Workflow

1. Inspect the repository and its instructions.
2. Run the existing validation command and record environmental blockers.
3. Define a small acceptance criterion.
4. Ask an agent for a change with explicit constraints.
5. Review the diff and keep domain rules in application code.
6. Add or update automated tests.
7. Run the strongest available validation and document limitations.

## Human responsibility

The owner remains responsible for requirements, acceptance, domain decisions, final review and any publication. Agent-generated code is not treated as evidence of a passing test until the command result is recorded.
