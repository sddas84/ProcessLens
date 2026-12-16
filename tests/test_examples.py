import json
import unittest
from pathlib import Path
from src.integration import NAMES, prepare
from src.output_validation import validate


def example(name):
    return json.loads(Path('examples', name+'.json').read_text())


class SubmissionExamples(unittest.TestCase):
    def test_response(self):
        record = example('output_record')
        self.assertEqual(record['fields'], example('live_request')['fields'])
        self.assertTrue(record['id'].startswith('rec'))

    def test_invalid_write(self):
        with self.assertRaisesRegex(ValueError, 'MODEL_FIELD'):
            validate(json.dumps(example('rejected_output')), prepare(21506)[0]['Task'])

    def test_traceability(self):
        row, _ = prepare(21506)
        fields = example('output_record')['fields']
        self.assertEqual(set(fields), set(NAMES))
        self.assertEqual(fields['source_key'], row['source_key'])
        self.assertEqual(fields['task'], row['Task'])
        self.assertEqual(fields['occupation'], row['Title'])
        for key, value in validate(json.dumps(example('llm_response')), row['Task']).items():
            self.assertEqual(fields[key], value)

    def test_reject_invented_quote(self):
        data = dict(example('llm_response'), supporting_evidence='Unsupported text')
        with self.assertRaisesRegex(ValueError, 'MODEL_EVIDENCE'):
            validate(json.dumps(data), prepare(21506)[0]['Task'])
