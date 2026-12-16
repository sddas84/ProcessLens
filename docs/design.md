# Design and data

## Development evidence

| Run | Design | Valid records | Support proposals |
|---|---|---:|---:|
| 02 | Original eight fields | 15/15 | 5 |
| 03 | Revised instructions | 15/15 | 5 |
| 04 | Separate technology and human role | 14/15 | 5 |
| 05 | Conditional proposals and independent duties | 15/15 | 8 |

These are repeated runs on the same 15 development tasks. Proposal counts measure coverage only. Run 04 rejected task 1150 because a known duty conflicted with an unknown future role. Run 05 allowed that combination but still introduced duties. V3 requires a source excerpt for the current duty and asks who would produce the primary outcome. The single V3 live example does not establish accuracy on unseen work.

## Pilot and reproducibility

The O*NET 31.0 Task Statements CSV contains 18,838 rows across 923 occupations. All four required fields were populated. Task Type was missing in 418 rows and Incumbents Responding in 587. Both are optional. No values were imputed.

| Function | Occupations | Available tasks | Pilot | Development | Evaluation |
|---|---:|---:|---:|---:|---:|
| Procurement | 3 | 56 | 30 | 20 | 10 |
| Finance | 3 | 75 | 30 | 20 | 10 |
| Logistics | 3 | 92 | 30 | 20 | 10 |
| Total | 9 | 223 | 90 | 60 | 30 |

The selected 223 rows contained no missing values or repeated task descriptions. Sampling used seed 42 and ten tasks per occupation. The two splits share no task IDs or identical descriptions. Keep the 30 evaluation tasks out of prompt development. Equal sample sizes support comparisons across functions but do not reflect workforce proportions.

The submission includes the 60 development rows, 30 pilot evaluation rows and 30 additional rows from six occupations in HR, IT and marketing. The exploration notebook and raw experiment files remain in the development workspace. The additional sample is separate from the 90-task pilot.

## Version and targets

The submission layout preserves the hashes of the original prompt, model client and both validators in src/freeze.json. The command orchestrator and documentation changed during packaging. The original implementation and its six-file manifest remain in the development workspace. The new tests exercise the current contract and example files.

The project targets at least 24 exact automation labels out of 30 against human judgement, at least 95% verified delivery on eligible unique inputs under normal conditions, no duplicate writes on repeat and no invalid deliveries. Count failed assessments as misses. Independent human validation remains pending. With AI-assisted references V3 matched 14/30 familiar tasks and 17/30 other tasks, below the 24/30 target. One verified live record cannot establish a 95% delivery rate. See [the comparison](prompt_comparison.md).

## Data attribution

Source material comes from the [O*NET Database](https://www.onetcenter.org/database.html), U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). The pilot filters and samples release 31.0. The original development fixture adapted [28.1 dictionary examples](https://www.onetcenter.org/dictionary/28.1/excel/task_statements.html) for CSV testing. See [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [licence exceptions](https://www.onetcenter.org/license_db.html). USDOL/ETA has not approved, endorsed or tested these modifications.
