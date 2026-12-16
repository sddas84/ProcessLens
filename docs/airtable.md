# ProcessLens · live Airtable delivery

Use a dedicated demo base and one writer. Keep credentials private.

## Setup

1. From the project root run python -m unittest discover -v and python -m src.integration. The latter checks the frozen files and selects the first valid development row. To select a different development task use --task-id 2536 on each command.
2. In Airtable create a blank base called ProcessLens Demo. Import docs/airtable_fields.csv as a NEW table named Assessments. Use the first row as headers and turn off automatic field type selection. The single SETUP row is a placeholder. Delete only that row after import. Keep source_key as primary field. Use ordinary text for all fields except task_id, which must be Number with zero decimals. Set task, supporting_evidence, rationale, automation_opportunity, human_responsibility and discovery_question to long text with rich text off. Keep source_version, occupation_code and processed_at as plain text to preserve exact values.
3. In https://airtable.com/create/tokens create a personal access token limited to this base with data.records:read and data.records:write. In the table URL identify the app... base ID and tbl... table ID. In your existing private .env file set AIRTABLE_TOKEN, AIRTABLE_BASE_ID and AIRTABLE_TABLE_ID. Preserve the OpenAI variables. Never commit or display credentials. No new dependencies beyond the project's python-dotenv.
4. python -m src.integration --check reads the 17 fields and checks the chosen key without sending a model request or writing. It cannot confirm field types or write permission.
5. For a live demonstration, python -m src.integration --send performs one paid model assessment on a new key and creates one real Airtable record. Verify the record in the UI and compare its ID to runs/airtable. Repeat the same command for a duplicate demonstration. Pick a fresh development key for the tutor if the default is already present. No automatic decision or approval is made.
6. python -m src.integration --offline remains available independently. Never present offline examples as live records.

## Delivery contract

Use HTTPS Bearer authentication. GET /v0/{base}/{table} filters source_key before the LLM call. If present, verify identity and skip without changing existing work. POST to the same endpoint with a fields object only after output validation. GET /v0/{base}/{table}/{record_id} must match the returned ID and all 17 submitted values. Extra fields are excluded from evidence. A confirmation records the model, prompt hash, request, response and verified record. Review this evidence before sharing. The model may still infer unsupported authority in rationale. A human must review it.

GET retries twice for network failures, 429 and server errors. A failed or uncertain POST is never blindly repeated. The client looks up the key and checks for an exact match. An unresolved attempt leaves a local pending file that blocks another send. Reconcile manually in the test table before archiving that file. A process crash may also leave a pending file. The lookup is not atomic across independent machines. Do not run simultaneous writers.

Create .env privately from .env.example. For live sends set OPENAI_API_KEY and OPENAI_MODEL=gpt-4.1-mini-2025-04-14. Operational events append to logs/delivery.log. Exported variables take precedence.
