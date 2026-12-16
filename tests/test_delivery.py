import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from src.integration import deliver, Table, Failure


class Delivery(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name)
        f=json.loads(Path('examples/offline_fixture.json').read_text())
        self.row={'source_key':f['key'],'Title':'Procurement Clerks','Task':f['task'],
                  'Task ID':2536,'O*NET-SOC Code':'43-3061.00'}
        self.llm=Mock(return_value=json.dumps(f['assessment']))
        self.api=Mock()
        self.api.lookup.return_value=None
        self.api.request.side_effect=self.reply

    def reply(self,suffix='',payload=None):
        if payload:
            self.saved=dict(id='recTest',**payload)
        return self.saved

    def send(self):
        return deliver(self.api,self.row,'test',self.folder,self.llm)

    def test_delivery_duplicate(self):
        self.assertIn('VERIFIED',self.send())
        self.api.lookup.return_value=self.saved
        self.assertIn('DUPLICATE',self.send())
        self.llm.assert_called_once()
        self.assertEqual(self.api.request.call_count,2)

    def test_reject(self):
        for raw in ['oops','{}']:
            self.llm.return_value=raw
            with self.assertRaises(ValueError):
                self.send()
        self.api.request.assert_not_called()

    def test_uncertain(self):
        self.api.request.side_effect=Failure('503')
        for _ in range(2):
            with self.assertRaises(Failure):
                self.send()
        self.api.request.assert_called_once()

    def test_timeout_after_write(self):
        def timeout(suffix='',payload=None):
            if payload:
                self.api.lookup.return_value=self.reply(payload=payload)
                raise Failure('timeout')
            return self.saved
        self.api.request.side_effect=timeout
        self.assertIn('RECONCILED',self.send())

    def test_bad_readback(self):
        self.api.request.side_effect=lambda suffix='',payload=None: self.reply(payload=payload) if payload else {}
        with self.assertRaises(Failure):
            self.send()

    @patch('src.airtable.time.sleep')
    def test_retry(self,sleep):
        t=Table('appTest','tblTest','fake')
        t.open=Mock(side_effect=TimeoutError())
        with self.assertRaises(Failure):
            t.lookup(self.row['source_key'],['source_key'])
        self.assertEqual(t.open.call_count,3)
        with self.assertRaises(Failure):
            t.request(payload={})
        self.assertEqual(t.open.call_count,4)
