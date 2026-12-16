# Reproducing the evaluation

The [results](prompt_comparison.md) cover the completed comparison. The following commands are for a **new** study. The local evaluation directory is disposable only after exporting evidence. A new live run costs money. To inspect the historical results offline use the [assessments](../evidence/assessments.csv) and [paired predictions](../evidence/model_comparison.csv). Join them by source_key. The review flags and error codes in the comparison apply to V5.

## Optional independent review

This extends the course work. The core demonstration does not require these paid calls. Record when labels were assigned and any previous exposure. Never claim pre-tuning labels without evidence.

Run python -m src.evaluation prepare evaluation and python -m src.evaluation prepare unseen once. Both commands stay offline, check the split and create one labels.csv per cohort under evaluation/. If a split check fails, investigate before interpreting independence. Preserve original samples.

A person should complete the reference column without model predictions. Use the same frozen rubric in src/prompt.txt for both sets. Preserve order and all other columns. Use rule_based for repeatable operations, ai_assisted for language or pattern interpretation, hybrid for two linked technical steps, insufficient_information for unclear underlying work, and no_clear_opportunity for clear work without grounded support. Human oversight alone cannot justify hybrid. Record disagreements and assumptions separately. Complete both sets before viewing results.

After approval of API costs, python -m src.evaluation live evaluation --limit 1 makes at most one new model call. python -m src.evaluation live evaluation completes remaining tasks. Repeat with unseen. Never send these rows to Airtable. A run freezes the label file and prompt hash. Completed responses and rejections are skipped. A transport error stops execution. Check usage before resuming.

Run python -m src.evaluation score evaluation and python -m src.evaluation score unseen offline. Report each cohort separately with missing and rejected results as misses. Inspect semantic issues manually. These scores assess model agreement only. Delivery reliability requires separate endpoint evidence.
