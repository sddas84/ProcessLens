import unittest
from io import StringIO
from unittest.mock import patch
from src.input_validation import load, validate


class InputValidation(unittest.TestCase):
    def test_source(self):
        rows, errors = load('examples/input_valid.csv')
        self.assertEqual((len(rows), errors), (1, []))
        self.assertEqual(rows[0]['source_key'], '13-2011.00:21506')
        self.assertIn(',', rows[0]['Task'])



    def test_invalid(self):
        rows, errors = load('examples/input_invalid.csv')
        self.assertFalse(rows)
        self.assertIn('INPUT_MISSING', errors[0])
        self.assertIn('INPUT_TYPE', errors[1])

    def test_header(self):
        with patch('builtins.open', return_value=StringIO('Task\n')):
            with self.assertRaisesRegex(ValueError, 'INPUT_HEADERS'):
                load('fake')

    def test_duplicate(self):
        text = 'O*NET-SOC Code,Title,Task ID,Task\n' + '43-3061.00,Clerk,1,Compare invoices\n' * 2
        with patch('builtins.open', return_value=StringIO(text)):
            rows, errors = load('fake')
        self.assertEqual(len(rows), 1)
        self.assertIn('DUPLICATE', errors[0])

    def test_optional(self):
        row = dict(zip(('O*NET-SOC Code','Title','Task ID','Task'), ('43-3061.00','Clerk','1','Compare invoices')))
        self.assertEqual(validate(row)['Task ID'], 1)
        for k, v in [('Date','13/2025'), ('Task Type','Other'), ('Incumbents Responding','-1')]:
            with self.assertRaises(ValueError):
                validate({**row, k:v})
