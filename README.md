# ProcessLens

**Which part of a task could technology support, and what should a consultant ask before recommending it?**

A procurement clerk checks requisitions for accuracy, terminology and specifications. If the team uses a controlled catalogue, a simple lookup could flag invalid terms. If suppliers describe the same item in different ways, the team might need language interpretation before applying a matching rule. The job description alone cannot tell a consultant which approach fits.

ProcessLens turns a public O*NET task description into a starting point for that conversation. It records a possible support step, the evidence behind it, the person's current duty and a question for the process owner. A consultant reviews the result in Airtable before making a recommendation. The project makes no approval decisions, savings estimates or predictions about job replacement.

[Quick start](#quick-start) · [Workflow](#workflow) · [Development](#development) · [Results](#results) · [Live setup](#live-setup) · [Repository map](#repository-map)


## Project Presentation

Explore the business case, assessment methodology, solution architecture,
reliability controls and responsible AI principles behind ProcessLens.

[View Presentation (PDF)](docs/ProcessLens_Presentation.pdf) · [Download PowerPoint with Demo Video](https://github.com/sddas84/ProcessLens/raw/refs/heads/main/docs/ProcessLens_Presentation.pptx)


## Quick start

From the repository root in a fresh checkout, use Python 3.11. The offline demo and tests use the standard library and require no credentials. These commands use macOS or Linux shell syntax.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m src.integration --offline
python -m src.integration --offline
python -m unittest discover -v
python -m tests.failure_scenarios
```

On Windows PowerShell, create the environment with `py -3.11 -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1` before running the four Python commands.

The first run uses a [fixed assessment](examples/offline_fixture.json) and saves a local record in `runs/offline/`. The second finds the same key. If you have run the demo before, both runs may report a duplicate.

```text
43-3061.00:2536 SAVED hybrid
43-3061.00:2536 DUPLICATE
```

The submission run passed [32 automated tests](evidence/unit_tests.txt) and [six simulated scenarios](evidence/failure_scenarios.txt). Neither command contacts OpenAI or Airtable. To check the frozen files and validate the development input separately, run `python -m src.integration --task-id 2536`.

## Workflow

![O*NET CSV through Python validation, model assessment and verified Airtable delivery](docs/system_flow.png)

1. **Validate the source.** Python parses the CSV, checks required fields and constructs a stable key from occupation code and task ID. The live command selects one development task and stops before network access if the file contains row errors.
2. **Look up the key.** Python checks Airtable before paying for an assessment. A matching source returns `DUPLICATE`. Changed source data or multiple matches require investigation.
3. **Assess one task.** OpenAI receives only the occupation title and task as source context. The model interprets the activity and proposes a question. The [prompt](src/prompt.txt) treats both strings as untrusted data.
4. **Validate the answer.** Python checks the JSON structure, allowed labels, lengths, quotations and relationships between fields. Invalid answers stop here.
5. **Deliver and verify.** Python adds source metadata, a UTC timestamp and a review status. It writes one record, retrieves it by ID and compares all 17 submitted values. An uncertain write triggers a lookup before any further action.
6. **Review with the process owner.** A consultant checks assumptions, authority and feasibility. A valid quotation can still support a weak inference.

### Three contracts

| Boundary | Required information | Example check |
|---|---|---|
| [CSV input](examples/input_valid.csv) | O*NET-SOC Code, Title, Task ID and Task | Reject a blank task or a nonpositive ID. Preserve the occupation code as text. |
| [Model assessment](examples/llm_response.json) | Exactly nine nonblank string fields | Reject extra keys, invented quotations and contradictory labels. |
| [Airtable request](examples/live_request.json) | Six source fields, nine assessment fields, review status and timestamp | Compare the returned ID and values with the [saved record](examples/output_record.json). |

The nine fields describe the work (`activity_type`, `judgement_requirement`), proposed support (`automation_approach`, `automation_opportunity`, `human_involvement`), current duty (`human_responsibility`), reasoning (`supporting_evidence`, `rationale`) and next question (`discovery_question`). The [contracts](contracts.md) specify types, limits and rejection rules.

| Automation approach | When it applies |
|---|---|
| `rule_based` | A repeatable operation could use a calculation or matching rule. |
| `ai_assisted` | A specific step involves interpretation, drafting or pattern analysis. |
| `hybrid` | AI interpretation feeds a distinct rule-based step, or the reverse. Human review alone does not qualify. |
| `no_clear_opportunity` | The work is clear but the description supports no specific proposal. |
| `insufficient_information` | The action or object needs clarification. |

The last two labels set the opportunity to `unknown`. Python routes `insufficient_information` to `clarification` and all other valid results to `pending`. Neither status authorises action.

## Development

### 1. Select and split the data

Public O*NET descriptions let us test the same method across occupations without collecting client records. Release 31.0 contained 18,838 task statements across 923 occupations. All required fields were populated. We left missing optional values unchanged, including 418 missing task types and 587 missing respondent counts.

We selected three occupations each in procurement, finance and logistics. The 223 eligible rows contained no missing values or repeated descriptions. Using seed 42, we sampled ten tasks per occupation.

| Sample | Tasks | Purpose |
|---|---:|---|
| [Development](data/development_tasks.csv) | 60 | Develop prompts and test the integration |
| [Pilot evaluation](data/evaluation_tasks.csv) | 30 | Assess different tasks from the same nine occupations |
| [Additional occupations](data/unseen_tasks.csv) | 30 | Assess six occupations in HR, IT and marketing outside development |

The first two groups form the 90-task pilot and share no task IDs or identical descriptions. The third group is separate. Equal sampling supports comparisons across functions but does not represent workforce proportions. See [design and sampling](docs/design.md).

### 2. Separate current duties from proposed support

Early experiments reused 15 development tasks. The original eight-field format made it difficult to distinguish the technology from the person's future role. Adding a separate involvement field exposed a conflict on task 1150. We knew the current duty but could not establish who would do it in a future workflow.

Allowing an unknown future role resolved that conflict, yet some answers introduced new duties. V3 therefore requires an excerpt from the source for a known current duty. It asks separately who would produce the primary outcome. A person can lead the work while AI supports one step.

### 3. Keep operational decisions in Python

The [working instructions](agents.md) reserve identifiers, routing, timestamps, permissions and API calls for Python. For example, the model cannot choose to overwrite a record. The lookup happens before assessment, which also avoids paying twice for an unchanged task. A [manifest](src/freeze.json) protects the prompt, model client and both validators against unintended changes.

## Results

### What did the prompt experiments show?

We used `gpt-4.1-mini-2025-04-14` for all three versions. Exact agreement requires the same automation label as the AI-assisted reference. Screening agreement asks only whether to propose support. Rejections count as misses. The screening measure was added after reviewing the first V3 pilot results.

| Measure | V3 | V4 | V5 |
|---|---:|---:|---:|
| Valid assessments | 60/60 | 59/60 | 57/60 |
| Exact agreement, pilot | 14/30 | 16/30 | 17/30 |
| Exact agreement, additional occupations | 17/30 | 18/30 | 13/30 |
| Exact agreement, combined | 31/60 (51.7%) | 34/60 (56.7%) | 30/60 (50.0%) |
| Screening agreement | 47/60 (78.3%) | 48/60 (80.0%) | 41/60 (68.3%) |
| Missed reference proposals | 12 | 7 | 18 |
| Additional proposals | 1 | 5 | 1 |

**Why retain V3?** V4 found more opportunities but proposed automatic loan approval or rejection in task 21318. V5 preserved human authority in that case but missed 18 proposals. V3 passed every structural check, produced one additional proposal and had verified live delivery. We retained it for the human-reviewed demonstration. V4 and V5 ran locally for comparison.

**How strong is the result?** Always proposing support would match 48 of 60 screening decisions, one more than V3. V3's practical trade-off was filtering out 11 of 12 reference abstentions while missing 12 of 48 reference opportunities. A consultant needs to weigh the time saved on review against the cost of missing useful ideas.

The target was 24 exact matches per 30 tasks against human judgement. V3 fell below that threshold on both AI-assisted comparisons. Independent human evaluation remains open. V4 and V5 were designed after viewing prior results on these records, so their scores are retrospective. Each version ran once per task. No reference case was labelled hybrid.

Inspect [V3 assessments](evidence/assessments.csv) and [paired predictions](evidence/model_comparison.csv) by `source_key`. The review flags apply to V5. See the [experiment report](docs/prompt_comparison.md) and [independent review procedure](docs/evaluation.md). Evaluation records were kept out of Airtable.

### What happened in the live procurement example?

> Review requisition orders to verify accuracy, terminology, and specifications.

For task `43-3061.00:2536`, V3 proposed **rule-based checks with human review** and medium judgement. It asked which criteria and standards the team uses. The offline fixture illustrates a hybrid alternative. The live rationale assumes standards are available without explicitly making that condition clear. The consultant should ask whether staff select catalogue entries or interpret free text before agreeing on either approach.

The consolidated application returned `CREATED VERIFIED`. All 17 fields matched on read-back and the review status was `pending`. Repeating the command returned `DUPLICATE` with the same record ID. The [reviewed export](evidence/live_execution_2536.json) summarises the first execution. The [duplicate execution evidence](evidence/live_duplicate_2536.txt) confirms that repeating the request returned the existing record ID.

The [earlier example](examples/output_record.json) and [duplicate log](evidence/live_duplicate.txt) cover task 21506 before consolidation. These examples establish individual outcomes. Measuring the 95% verified-delivery target requires a larger series of eligible unique inputs under normal conditions.

### What happens when something fails?

| Offline scenario | Observed behaviour |
|---|---|
| Missing task or invalid ID (two cases) | Reject the affected [CSV rows](examples/input_invalid.csv) before assessment. |
| Malformed JSON or missing rationale (two cases) | Reject the response before POST. See the [invalid assessment](examples/rejected_output.json). |
| Simulated HTTP 503 during POST | Return `HOLD` when the write cannot be confirmed. |
| Repeat delivery | Two runs produce one model call, one POST and one read-back. |

Transient reads may retry twice. An unresolved POST leaves a pending file that blocks another send. Reconcile the key and values in Airtable before proceeding. Use one writer because simultaneous clients could both find a new key.

## Live setup

The offline demo is sufficient to explore the workflow. Live mode requires a dedicated Airtable base and credentials.

1. With the virtual environment active, run `python -m pip install -r requirements.txt`.
2. Follow the [Airtable setup guide](docs/airtable.md) to import [the field template](docs/airtable_fields.csv) into the Assessments table, remove the SETUP row and configure field types. Limit token access to the demo base.
3. Create a private `.env` from [.env.example](.env.example) if one does not already exist. Set `AIRTABLE_TOKEN`, `AIRTABLE_BASE_ID` and `AIRTABLE_TABLE_ID`. For live sends, also set `OPENAI_API_KEY` and `OPENAI_MODEL=gpt-4.1-mini-2025-04-14`. Exported variables take precedence. Keep credentials, logs and raw runs out of Git.
4. Check the key without writing or calling OpenAI.

```bash
python -m src.integration --check --task-id 2536
```

An existing key is expected in the original demo base. To demonstrate creation, select an unused ID from the development CSV and check it first. Use that same ID in both sends. With authorisation, the following command makes a paid model request for a new key and writes a real record if validation succeeds.

```bash
python -m src.integration --send --task-id 2536
```

After `CREATED VERIFIED`, repeat the command to demonstrate `DUPLICATE`. Stop on `HOLD` and reconcile before retrying. Inspect private evidence under `runs/airtable/` and operational events in `logs/delivery.log`.

## Repository map

| Location | Contents |
|---|---|
| [src/](src/) | Workflow, model and Airtable clients, validation, sampling, offline demo and evaluation |
| [tests/](tests/) | Automated checks and failure demonstrations |
| [data/](data/) | Three task samples |
| [examples/](examples/) | Input, assessment, request, response and fixture examples |
| [docs/](docs/) | Architecture, design, configuration and experiments |
| [evidence/](evidence/) | Reviewed results and test logs |
| [agents.md](agents.md) and [contracts.md](contracts.md) | Implementation rules and interface specifications |
| [requirements.txt](requirements.txt) and [.env.example](.env.example) | Live dependency and environment variable names |

## Data attribution

We filtered and sampled the [O*NET Database](https://www.onetcenter.org/database.html), release 31.0, from the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Early CSV testing adapted [28.1 dictionary examples](https://www.onetcenter.org/dictionary/28.1/excel/task_statements.html). See [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [licence exceptions](https://www.onetcenter.org/license_db.html). USDOL/ETA has not approved, endorsed or tested these modifications.

Soma D Das · Ironhack · Project 1 · System Contracts and AI Integration
