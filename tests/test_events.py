import json
import tempfile
import unittest
from unittest.mock import Mock, patch
from pathlib import Path
from urllib.error import HTTPError
from src.integration import deliver, prepare
from src.airtable import Table, Failure


class EventChecks(unittest.TestCase):
    def test_log_minimisation(self):
        row,prompt=prepare(2536)
        api=Mock()
        api.lookup.return_value=None
        with tempfile.TemporaryDirectory() as tmp, self.assertLogs('processlens.delivery') as logs:
            with self.assertRaises(ValueError):
                deliver(api,row,prompt,Path(tmp),Mock(return_value='secret-example'))
        entries=' '.join(logs.output)
        self.assertIn('BLOCKED',entries)
        self.assertNotIn('secret-example',entries)
        self.assertNotIn(row['Task'],entries)
        api.request.assert_not_called()

    @patch('src.airtable.time.sleep')
    def test_rate_limit(self,sleep):
        api=Table('appDemo','tblDemo','fake')
        api.open=Mock(side_effect=HTTPError('mock',429,'limited',{'Retry-After':'35'},None))
        with self.assertRaises(Failure):
            api.request()
        self.assertEqual(api.open.call_count,3)
        sleep.assert_called_with(35)

    def test_auth_failure(self):
        api=Table('appDemo','tblDemo','fake')
        api.open=Mock(side_effect=HTTPError('mock',401,'private-detail',{},None))
        with self.assertRaisesRegex(Failure,'HTTP 401') as err:
            api.request()
        self.assertNotIn('private-detail',str(err.exception))
        api.open.assert_called_once()
