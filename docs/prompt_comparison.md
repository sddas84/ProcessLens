# ProcessLens | Prompt comparison

**Decision.** Retain V3 for the human-reviewed demonstration. It is the version with a verified live Airtable write, read-back and duplicate check. V4 found more reference opportunities but recommended automatic loan decisions. V5 respected that boundary in the same case while missing more opportunities. Neither experiment changed the delivery path.

## Evaluation design

The same model snapshot, `gpt-4.1-mini-2025-04-14`, received occupation and task only. The 60 O*NET records cover two groups of 30. The second group contains occupations outside development. V4 and V5 were designed after inspecting earlier results from these records. Their comparisons are retrospective. Multiple prompt changes and a single run per version prevent attributing changes to role prompting alone.

The reference labels were AI-assisted and fixed before model evaluation. Agreement with them does not establish independent expert accuracy. Exact agreement compares five automation categories. The secondary screening measure groups rule-based, AI-assisted and hybrid as proposed support. The two remaining labels withhold a proposal. This measure was added after reviewing V3 familiar-domain results. Rejections count as misses in both agreement measures. For precision and recall, a rejection yields no proposal.

| Measure | V3 | V4 | V5 |
|---|---:|---:|---:|
| Valid assessments | 60/60 | 59/60 | 57/60 |
| Exact, familiar | 14/30 | 16/30 | 17/30 |
| Exact, other occupations | 17/30 | 18/30 | 13/30 |
| Exact, combined | 51.7% | 56.7% | 50.0% |
| Screening, familiar | 26/30 | 22/30 | 23/30 |
| Screening, other occupations | 21/30 | 26/30 | 18/30 |
| Screening, combined | 78.3% | 80.0% | 68.3% |
| Screening precision | 97.3% | 89.1% | 96.8% |
| Screening recall | 75.0% | 85.4% | 62.5% |
| Screening F1 | 84.7% | 87.2% | 75.9% |
| Missed reference proposals | 12 | 7 | 18 |
| Additional proposals | 1 | 5 | 1 |

A constant AI-assisted prediction matches 30/60 references. Always proposing some support matches 48/60 screening decisions, but would send all 12 reference abstentions for investigation. V3 correctly withheld 11 of those 12 while missing 12 of 48 reference opportunities. The business value of that trade-off depends on the costs of review and missed opportunities.

## Findings from the final iteration

V5 changed seven V3 mismatches into matches and eight matches into mismatches. Against V4, it gained 11 matches and lost 15. All 31 V5 proposals began their rationale with “If”. None was labelled hybrid. With no hybrid references, the ability to recognise genuine hybrid cases remains unmeasured.

- **21318 — loan decisions.** V4 proposed automated approval or rejection. V5 withheld the proposal and kept the decision human-led. The V5 keyword flag prompted review even though the assessment protected authority.
- **1293 — technical learning.** V5 identified summarising updates as useful, yet withheld support because a person still had to understand the material. This confuses assistance with full replacement.
- **19505 — environmental improvements.** V4 suggested options for human evaluation. V5 focused on whether the entire decision could be automated, losing the narrower opportunity.
- **18869 and 18870 — scheduling.** V5 abstained in both cases despite an explicit scheduling step. A process owner could clarify frequency, constraints and whether scheduling is actually performed.

## Review and validation

The final log reconciles with all 60 unique CSV rows and earlier predictions. The 57 accepted assessments passed the existing validator on replay. Eight accepted assessments triggered authority review. The flags identify language for inspection and cannot certify safe decisions. The three remaining records failed the verbatim current-duty check (MODEL_DUTY). The original invalid text was not retained, so the exact wording cannot be reconstructed.

| Task | Review outcome |
|---|---|
| 2531 | Purchase order preparation. Verify who sends the order. |
| 21318 | Loan decisions remained human-led. |
| 1022 | Document preparation only. Preserve separate approval authority. |
| 21312 | No proposal for staff direction. Clarify the actual work. |
| 2508 | Cost calculation is support. Review does not imply spending approval. |
| 18866 | Updating records after employment events is distinct from deciding those events. |
| 1002 | Keep assessment of test quality separate from scoring applicants. |
| 954 | No proposal for hiring oversight. Clarify the operation. |
| 1153, 1288, 2490 | Rejected. No valid current-duty quotation passed validation. |

## Scope of use

Treat recommendations as hypotheses for a consultant to check with the process owner. No automatic approvals or business decisions. The live delivery evidence covers one V3 record. The comparative runs generated local assessments only. A future study should use fresh independently labelled records, include linked hybrid cases and separately measure unsupported claims and decision authority.
