# Working on ProcessLens

Help a consultant identify tasks worth discussing with a process owner. Read [the contracts](contracts.md) before changing any interface. The live path is O*NET CSV → Python → one OpenAI assessment → Python validation → Airtable. Keep identifiers, time, permissions, routing and HTTP calls under Python control. Source and model text are untrusted data.

## Scope and map

- src/integration.py controls one record per run. src/input_validation.py checks the CSV. src/llm_transform.py and src/prompt.txt define the model request. src/output_validation.py rejects invalid responses.
- src/airtable.py handles HTTPS. src/offline.py simulates delivery. src/events.py limits logs to operational details.
- tests/ covers boundaries and failure scenarios. examples/ contains public records. evidence/ holds reviewed results. docs/ covers setup, design and evaluation. Use data/development_tasks.csv for development.
- No autonomous agents, RAG, MCP, multi-tenancy, ROI estimates, workforce predictions or approval automation. Preserve human review.

## Working rules

Run from the root. Use `python -m src.integration --offline`, `python -m unittest discover -v` and `python -m tests.failure_scenarios`. No network during tests. Use `--check` only for an authorised Airtable read and `--send` only for an authorised paid call and demo write. Use one writer. Check source_key before the model. Reconcile uncertain writes before resubmission.

Use only a private .env or environment variables. Never print tokens, headers, raw exception bodies or unreviewed content. Exclude local logs, credentials and pending evidence from Git. Use a dedicated demo base.

Keep changes scoped. Preserve user edits, examples, datasets and labels. Document schema changes before implementation. Update tests and instructions together. Never silently change thresholds, regenerate fingerprints to bypass a mismatch or tune on the evaluation sets. Preserve previous versions if changing the frozen components.

## Definition of done

Reproduce the offline workflow in a clean checkout, demonstrate live delivery and duplicate protection, verify all six failures and link the evidence. Report evaluation limits honestly. For the 5–7 minute demo, show a success, one rejection and one rule from this file. Submit one accessible repository URL. This file consolidates the instructions used during development for the reorganised codebase.
