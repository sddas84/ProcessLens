import logging
from .events import event, start
import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from src.input_validation import load
from src.llm_transform import assess
from src.output_validation import validate, SCHEMA
from .airtable import Failure, Table, checked

MODEL='gpt-4.1-mini-2025-04-14'
NAMES=['source_key','source_version','occupation_code','task_id','occupation','task',
       *SCHEMA['required'],'review_status','processed_at']


def prepare(task_id):
    root=Path('src')
    for name,digest in json.loads((root/'freeze.json').read_text()).items():
        file=Path('src')/name if name=='input_validation.py' else root/name
        if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:
            raise Failure('Frozen file changed '+name)
    rows,errors=load('data/development_tasks.csv')
    if errors:
        raise Failure('INPUT '+errors[0])
    selected=[r for r in rows if task_id is None or r['Task ID']==task_id]
    if not selected or (task_id is not None and len(selected)!=1):
        raise Failure('Select one valid development ID')
    return selected[0],(root/'prompt.txt').read_text()


def deliver(table,row,prompt,folder,transform=assess,read_only=False):
    key=row['source_key']
    stem=key.replace(':','_')
    ctx=dict(occupation=row['Title'],task=row['Task'])
    source=dict(source_key=key,source_version='31.0',occupation_code=row['O*NET-SOC Code'],
                task_id=row['Task ID'],**ctx)
    event("LOOKUP","START",key)
    old=table.lookup(key,NAMES)
    event("LOOKUP","FOUND" if old else "NEW",key)
    pending=folder/(stem+'.pending.json')
    if read_only:
        if old:
            checked(old,source)
        return 'READ OK | '+('existing key' if old else 'new key')
    if pending.exists():
        raise Failure('HOLD pending write. Reconcile in Airtable before continuing.')
    if old:
        rid=checked(old,source)['id']
        event("DELIVERY","DUPLICATE",key)
        return 'DUPLICATE '+rid
    folder.mkdir(parents=True,exist_ok=True)
    if list(folder.glob(stem+'_rec*.json')):
        raise Failure('HOLD local evidence exists but remote key is missing')
    event("LLM","REQUEST",key)
    raw=transform(ctx,prompt)
    event("LLM","RECEIVED",key)
    try:
        output=validate(raw,ctx['task'])
    except ValueError:
        event("VALIDATION","BLOCKED",key,logging.ERROR)
        raise
    event("VALIDATION","PASSED",key)
    status='clarification' if output['automation_approach']=='insufficient_information' else 'pending'
    fields=dict(**source,**output,review_status=status,processed_at=datetime.now(timezone.utc).isoformat())
    request={'fields':fields}
    evidence=dict(destination='Airtable',model=MODEL,input=ctx,assessment=output,request=request,
                  prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest())
    with pending.open('x') as out:
        json.dump(evidence,out,indent=2)
    try:
        event("POST","START",key)
        record=table.request(payload=request)
        action='CREATED'
    except Failure as err:
        event("POST","RECONCILING",key,logging.WARNING)
        record=table.lookup(key,NAMES)
        if not record:
            raise Failure(str(err)+' | HOLD unconfirmed write. Check pending file.') from None
        action='RECONCILED'
    response=checked(record,fields)
    rid=response['id']
    verified=checked(table.request('/'+rid),fields)
    if verified!=response:
        raise Failure('HOLD read-back mismatch')
    with (folder/(stem+'_'+rid+'.json')).open('x') as out:
        json.dump(dict(**evidence,response=response,verified=verified,action=action),out,indent=2)
    pending.unlink()
    event("READBACK",action+"_VERIFIED",key)
    return action+' VERIFIED '+rid


def main():
    parser=argparse.ArgumentParser()
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--offline',action='store_true')
    modes.add_argument('--check',action='store_true')
    modes.add_argument('--send',action='store_true')
    parser.add_argument('--task-id',type=int)
    args=parser.parse_args()
    start()
    event("INPUT","START")
    if args.offline:
        from .offline import process
        fixture=json.loads(Path('examples/offline_fixture.json').read_text())
        if args.task_id not in (None,2536):
            parser.error('Offline fixture requires task 2536')
        row,prompt=prepare(2536)
        if row['source_key']!=fixture['key'] or row['Task']!=fixture['task']:
            raise Failure('Offline fixture mismatch')
        folder=Path('runs/offline')
        folder.mkdir(parents=True,exist_ok=True)
        result=process(row,folder,'fixture',prompt,lambda *_:json.dumps(fixture['assessment']))
        event('OFFLINE',result,row['source_key'])
        print(row['source_key'],result)
        return
    row,prompt=prepare(args.task_id)
    event("INPUT","VALIDATED",row["source_key"])
    print(row['source_key'])
    if not (args.check or args.send):
        event("OFFLINE","OK",row["source_key"])
        print('OFFLINE OK | frozen files and input verified | zero API calls')
        return
    from dotenv import load_dotenv
    load_dotenv('.env')
    base,table,token=[os.getenv('AIRTABLE_'+x,'') for x in ('BASE_ID','TABLE_ID','TOKEN')]
    api=Table(base,table,token)
    if args.send and (os.getenv('OPENAI_MODEL')!=MODEL or not os.getenv('OPENAI_API_KEY')):
        raise Failure('CONFIG check private OpenAI settings')
    target=hashlib.sha256((base+'/'+table).encode()).hexdigest()[:12]
    try:
        print(deliver(api,row,prompt,Path('runs/airtable')/target,read_only=args.check))
    except (Failure,ValueError,OSError) as exc:
        reason='DESTINATION' if isinstance(exc,Failure) else 'MODEL_OR_IO'
        event("RUN",reason+"_FAILED",row["source_key"],logging.ERROR)
        raise


if __name__=='__main__':
    try:
        main()
    except Failure as exc:
        event("RUN","STOPPED",level=logging.ERROR)
        raise SystemExit(str(exc))
    except ValueError as exc:
        event("RUN","INVALID",level=logging.ERROR)
        code=str(exc).split(' ')[0]
        raise SystemExit(code if code.startswith(('MODEL_','INPUT_')) and code.isidentifier() else 'Invalid data or configuration')
    except (OSError, KeyError, TypeError):
        event("RUN","IO_ERROR",level=logging.ERROR)
        raise SystemExit('Check local files and pending evidence before retrying')
