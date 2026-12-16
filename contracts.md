# ProcessLens | Integration contracts · V3

## 1 · Input

Read the O*NET 31.0 Task Statements file locally as UTF-8 CSV with a header. Use a CSV parser that respects quoted commas. Keep the occupation code as text.

| Header | Required | Validation |
|---|---|---|
| O*NET-SOC Code | Yes | String matching two digits, hyphen, four digits, dot and two digits |
| Title | Yes | Nonblank string |
| Task ID | Yes | One to eight decimal digits parsed as a positive integer |
| Task | Yes | Trimmed string of 1–1,000 characters |
| Task Type | No | Core, Supplemental or blank |
| Date | No | MM/YYYY if present, valid month |
| Incumbents Responding | No | Nonnegative integer if present |
| Domain Source | No | Text |

Ignore unrelated columns. Reject missing required headers before processing. Reject malformed rows individually. Blank optional values become null. Set source_key to occupation code, a colon and the parsed task ID. The CSV loader reports row errors and repeated keys. The live entry point stops before network access if any development row fails. The offline demo runs against the specific fixture task. Use a single writer.

## 2 · Assessment

Send only occupation (Title) and task (Task) as source context. Keep the system instructions and schema separate. Require one object with exactly nine nonblank strings, no extra or duplicate keys. See [the frozen prompt](src/prompt.txt) and [validator](src/output_validation.py).

| Field | Allowed values or constraints |
|---|---|
| activity_type | calculation, verification, communication, documentation, analysis, physical, decision, other |
| automation_approach | rule_based, ai_assisted, hybrid, no_clear_opportunity, insufficient_information |
| human_involvement | human_led, human_review, exception_based, unknown |
| judgement_requirement | low, medium, high, unknown |
| supporting_evidence | Contiguous task excerpt, up to 1,000 characters |
| rationale | Explain proposal and assumptions, up to 300 |
| automation_opportunity | Conditional support step or unknown, up to 250 |
| human_responsibility | Contiguous source duty or unknown, up to 250 |
| discovery_question | Up to 200 characters, exactly one question mark at the end |

Excerpt matching ignores case. Use the literal unknown for opportunity exactly when abstaining. A known duty can coexist with unknown involvement. An unknown duty requires unknown involvement.

A consultant checks whether rules support a repeatable operation, AI supports interpretation, or hybrid links both materially. Human review alone cannot establish hybrid. Choose insufficient_information for an unclear action or object and no_clear_opportunity for clear work without a grounded proposal. A human may lead an AI-assisted activity. Distinguish current duties from proposed oversight.

## 3 · Destination and evidence

The local mock receives source_key, source_version, occupation_code, task_id, occupation, task, the nine assessment fields, review_status and UTC processed_at. insufficient_information routes to clarification. Other validated rows remain pending. A rejected assessment never reaches the mock. A repeated key with identical context, model and prompt is skipped. Changed content is a conflict. See [the fixture](examples/offline_fixture.json) for a designed example.

The mock request wraps these fields under fields. The response echoes them and adds a mock ID. Evidence contains model, input, assessment, prompt_sha256, destination, request and response. Inspect the saved JSON in runs/offline/ after the demo. Read-back checks are local. The live adapter below handles these separately.

## Failure checks

| Trigger | Required behaviour |
|---|---|
| Missing task or invalid ID | Reject affected row before calling the model. |
| Invalid JSON, missing or extra keys, invalid enum, excessive length, contradictory fields | Stop delivery of the affected assessment. |
| Invented evidence or duty | Reject unmatched source text. Review meaning separately. |
| Network error, refusal or incomplete response | Stop the run. Check access and usage before retrying. |
| Duplicate, conflict or mismatched saved key | Skip unchanged records and investigate conflicts without overwriting. |

Capture safe error evidence separately. The mock has no network retries. Simulate authentication and rate limits offline. Reconcile ambiguous writes by key before resubmission.

## 4 · Live destination contract

The Assessments table in ProcessLens Demo uses HTTPS Bearer authentication with record read and write scopes limited to the demo base. GET /v0/{base}/{table} filters on source_key before assessment. Skip a matching source. Stop on changed source data or multiple matches. POST a single JSON object with a fields property. GET /v0/{base}/{table}/{id} must return the same record ID and all submitted field values.

| Required fields | Type and constraints |
|---|---|
| source_key | Text, occupation code joined to integer task ID with a colon |
| source_version | Text, 31.0 |
| occupation_code, occupation, task | Strings copied from the validated source |
| task_id | Positive integer, maximum eight digits |
| All nine assessment fields | Strings as specified above |
| review_status | Text, clarification for insufficient_information, otherwise pending |
| processed_at | UTC ISO 8601 timestamp string generated by Python |

Only title and task are sent as record context. Python assigns metadata and status. The model must never invent systems, savings or approval rights. Review narrative claims manually. Python controls routing. For sparse input use the abstention rules above. For example, an invented human duty fails before POST. An invalid assessment with a missing rationale fails MODEL_FIELD.

See [valid CSV](examples/input_valid.csv), [invalid CSV](examples/input_invalid.csv), [generated assessment](examples/llm_response.json), [submitted request](examples/live_request.json), [verified destination](examples/output_record.json) and [rejected assessment](examples/rejected_output.json). The generated example is the parsed assessment. The rejected example is a deliberate mutation.

GET may retry twice for transient failures. An uncertain POST triggers lookup and verification. An unresolved local pending file blocks further sends until manual reconciliation. Never assume a timeout means a failed write. No concurrent writers. Authentication errors need operator intervention.
