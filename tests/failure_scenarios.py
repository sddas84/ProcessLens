"""Run from the ProcessLens root. No credentials, real requests or persistent writes."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from src.integration import prepare, deliver
from src.airtable import Failure, Table
from src.input_validation import load


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def expect(call, kind, fragment):
    try:
        call()
    except kind as exc:
        require(fragment in str(exc), f'Expected {fragment}, got {exc}')
        return str(exc)
    raise AssertionError('Expected rejection '+fragment)


def main():
    print('ProcessLens reliability | OFFLINE | simulated model and Airtable | no external calls')
    rows, errors = load('examples/input_invalid.csv')
    require(not rows and len(errors)==2, 'Expected exactly two invalid records')
    for code in ('INPUT_MISSING','INPUT_TYPE'):
        matched = [msg for msg in errors if code in msg]
        require(len(matched)==1, code+' missing')
        print('PASS | CSV |',matched[0],'| no usable rows')

    row,prompt=prepare(2536)
    fixture=json.loads(Path('examples/offline_fixture.json').read_text())
    require(row['Task']==fixture['task'] and row['source_key']==fixture['key'],'Fixture mismatch')
    key=row['source_key']
    valid=fixture['assessment']
    missing=dict(valid)
    del missing['rationale']
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for raw,code,case in [('{"broken":','MODEL_JSON','malformed JSON'),
                              (json.dumps(missing),'MODEL_FIELD','missing rationale')]:
            api=Mock()
            api.lookup.return_value=None
            transform=Mock(return_value=raw)
            msg=expect(lambda:deliver(api,row,prompt,folder,transform),ValueError,code)
            transform.assert_called_once()
            api.request.assert_not_called()
            require(not list(folder.iterdir()),'Unexpected evidence')
            print('PASS |',key,'|',case,'|',msg,'| zero POSTs')

        table=Table('appDemo','tblDemo','fake')
        table.lookup=Mock(return_value=None)
        table.open=Mock(side_effect=HTTPError('mock',503,'Unavailable',{},None))
        model=Mock(return_value=json.dumps(valid))
        send=lambda:deliver(table,row,prompt,folder,model)
        msg=expect(send,Failure,'HTTP 503')
        require(table.lookup.call_count==2,'Missing reconciliation lookup')
        require(len(list(folder.glob('*.pending.json')))==1,'Missing hold')
        expect(send,Failure,'HOLD')
        table.open.assert_called_once()
        require(table.open.call_args.args[0].get_method()=='POST','Expected one POST')
        model.assert_called_once()
        print('PASS |',key,'| simulated POST failure |',msg,'| no blind retry')

    with TemporaryDirectory() as tmp:
        api=Mock()
        model=Mock(return_value=json.dumps(valid))
        def reply(suffix='',payload=None):
            if payload:
                api.lookup.return_value={'id':'recDemo','fields':payload['fields'].copy()}
            return api.lookup.return_value
        api.lookup.return_value=None
        api.request.side_effect=reply
        send=lambda:deliver(api,row,prompt,Path(tmp),model)
        require(send()=='CREATED VERIFIED recDemo','Initial write failed')
        require(send()=='DUPLICATE recDemo','Duplicate accepted')
        model.assert_called_once()
        require(api.request.call_count==2,'Unexpected API calls')
        print('PASS |',key,'| DUPLICATE recDemo | two runs, one model call, one POST, one read-back')
    print('6/6 required failure scenarios passed offline')


if __name__=='__main__':
    with patch('urllib.request.OpenerDirector.open',side_effect=AssertionError('Network blocked')):
        main()
