import json
import unittest
from src import output_validation as nine


class Comparison(unittest.TestCase):
    def setUp(self):
        self.a = dict(activity_type='analysis', automation_approach='ai_assisted',
                      human_involvement='human_led', judgement_requirement='high',
                      supporting_evidence='Review', rationale='Review requires interpretation.',
                      automation_opportunity='Summarise notes if available.',
                      human_responsibility='Review notes.', discovery_question='Are notes available?')

    def test_independent(self):
        self.assertEqual(self.a,nine.validate(json.dumps(self.a),'Review notes.'))

    def test_wrong_axis(self):
        self.a['automation_approach']='human_led'
        with self.assertRaises(ValueError):
            nine.validate(json.dumps(self.a),'Review notes.')

    def test_abstention(self):
        self.a['automation_approach']='no_clear_opportunity'
        with self.assertRaises(ValueError):
            nine.validate(json.dumps(self.a),'Review notes.')
        self.a['automation_opportunity']='unknown'
        nine.validate(json.dumps(self.a),'Review notes.')
