import json
import unittest
from src.output_validation import validate

TASK = 'Evaluate and monitor contract performance to ensure compliance with contractual obligations and to determine need for changes.'
OLD = dict(activity_type='analysis', automation_approach='insufficient_information',
           human_involvement='unknown', judgement_requirement='high', supporting_evidence=TASK,
           rationale='The task involves assessing compliance and deciding on changes, requiring high judgment and discretion, with unclear explicit rules or automation cues.',
           automation_opportunity='unknown', human_responsibility=TASK,
           discovery_question='What specific criteria and data sources are used to evaluate contract compliance and decide on changes?')


class Contract(unittest.TestCase):
    def test_1150(self):
        raw = json.dumps(OLD)
        self.assertEqual(validate(raw,TASK),OLD)

    def test_missing_duty(self):
        for role in ['human_led','human_review','exception_based']:
            with self.assertRaisesRegex(ValueError,'MODEL_CONFLICT'):
                validate(json.dumps(dict(OLD,human_involvement=role,human_responsibility='unknown')),TASK)

    def test_both_unknown(self):
        validate(json.dumps(dict(OLD,human_responsibility='unknown')),TASK)

    def test_bad_evidence(self):
        with self.assertRaisesRegex(ValueError,'MODEL_EVIDENCE'):
            validate(json.dumps(OLD),'Other task')

    def test_missing_proposal(self):
        with self.assertRaisesRegex(ValueError,'MODEL_CONFLICT'):
            validate(json.dumps(dict(OLD,automation_approach='hybrid')),TASK)
