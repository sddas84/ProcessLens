import json, tempfile, unittest
from unittest.mock import Mock
from src.offline import process
from pathlib import Path
from src.output_validation import validate

F=json.loads((Path('examples/offline_fixture.json')).read_text())
A=F['assessment']


class Offline(unittest.TestCase):
    def test_authority(self):
        with self.assertRaisesRegex(ValueError,'MODEL_DUTY'):
            validate(json.dumps(dict(A,human_responsibility='Approve orders')),F['task'])

    def test_known_duty(self):
        validate(json.dumps(dict(A,human_involvement='unknown')),F['task'])

    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            row={'source_key':F['key'],'Title':'Procurement Clerks','Task':F['task'],
                 'Task ID':2536,'O*NET-SOC Code':'43-3061.00'}
            mock=Mock(return_value='{}')
            with self.assertRaises(ValueError):
                process(row,path,'fixture','prompt',mock)
            self.assertFalse(list(path.iterdir()))
            mock=Mock(return_value=json.dumps(A))
            self.assertEqual(process(row,path,'fixture','prompt',mock),'SAVED hybrid')
            self.assertEqual(process(row,path,'fixture','prompt',mock),'DUPLICATE')
            mock.assert_called_once_with({'occupation':row['Title'],'task':row['Task']},'prompt')
            saved=json.loads(next(path.iterdir()).read_text())
            self.assertEqual(saved['response']['fields']['human_involvement'],'human_led')
