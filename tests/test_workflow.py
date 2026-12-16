import unittest, json, tempfile
from pathlib import Path
from unittest.mock import Mock
from src.offline import process
from src.output_validation import validate
from src.sampling import select,GROUPS

F = json.loads((Path('examples/offline_fixture.json')).read_text())
A = F['assessment']


class Checks(unittest.TestCase):
    def test_blind_split(self):
        rows = [dict(zip(['O*NET-SOC Code','Task ID','Task','source_key'],[c,i,str(i),c+':'+str(i)]))
                for n,c in enumerate(sum(GROUPS.values(),[])) for i in range(10*n,10*n+8)]
        selected = select(rows,[])
        self.assertEqual(len(selected),30)
        self.assertEqual(selected,select(rows[::-1],[]))
        blocked = dict(selected[0], **{'O*NET-SOC Code':'other'})
        self.assertNotIn(selected[0],select(rows,[blocked]))

    def test_bad_output(self):
        for value in ['broken','{}',json.dumps(dict(A,extra='x')),
                      json.dumps(dict(A,supporting_evidence='invented')),
                      json.dumps(dict(A,automation_approach='insufficient_information')),
                      json.dumps(dict(A,automation_approach='invalid'))]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate(value,F['task'])

    def test_new_role(self):
        row = dict(zip(['O*NET-SOC Code','Title','Task ID','Task','source_key'],
                       ['99-9999.00','Unfamiliar role',1,'Perform duties.','99-9999.00:1']))
        a = dict(A,human_involvement='unknown',activity_type='other',automation_approach='insufficient_information',
                 judgement_requirement='unknown',automation_opportunity='unknown',
                 human_responsibility='unknown',supporting_evidence='duties',
                 rationale='Unspecified activity.',discovery_question='What duties?')
        fn = Mock(return_value=json.dumps(a))
        with tempfile.TemporaryDirectory() as d:
            args = (row,Path(d),'test','instructions',fn)
            process(*args)
            self.assertEqual(process(*args),'DUPLICATE')
            fn.assert_called_once_with({'occupation':row['Title'],'task':row['Task']},'instructions')
            fields = json.loads(next(Path(d).glob('*.json')).read_text())['response']['fields']
            self.assertEqual(fields['review_status'],'clarification')
            self.assertEqual(len(fields),17)
