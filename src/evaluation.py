"""Offline preparation, optional paid assessment and offline agreement scoring."""
import argparse, csv, hashlib, json, os
from pathlib import Path
from src.integration import prepare, MODEL
from src.llm_transform import assess
from src.output_validation import ENUMS, validate
from src.input_validation import load

def check(ok,why):
    if not ok:
        raise ValueError(why)

def cohort(name):
    rows,errors=load('data/'+name+'_tasks.csv')
    check(not errors and len(rows)==30,'Expected 30 clean rows in '+name)
    return rows

def select(name):
    a,b=cohort('evaluation'),cohort('unseen')
    dev,errors=load('data/development_tasks.csv')
    check(not errors and len(dev)==60,'Development set changed')
    for field in ('Task ID','Task'):
        sets=[{r[field] for r in group} for group in (dev,a,b)]
        check(not any(x&y for i,x in enumerate(sets) for y in sets[i+1:]),'Cohort overlap in '+field)
    check(not {r['O*NET-SOC Code'] for r in b}&{r['O*NET-SOC Code'] for r in dev+a},'Role overlap')
    check(hashlib.sha256(Path('data/unseen_tasks.csv').read_bytes()).hexdigest()=='1f32756c85ed3368331f92dff2549acbea3b521db4c35f76bb4859ca878fb5d7','Unseen file changed')
    return a if name=='evaluation' else b

def run(name,mode,limit=30):
    _,prompt=prepare(21506)
    rows=select(name)
    root=Path('evaluation')/name
    root.mkdir(exist_ok=True,parents=True)
    path=root/'labels.csv'
    if mode=='prepare':
        with path.open('x',newline='',encoding='utf8') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['source_key','occupation','task','reference'])
            for r in rows:
                w.writerow([r['source_key'],r['Title'],r['Task'],''])
        print(path,'| 30 blank reference labels | offline')
        return
    with path.open(encoding='utf-8-sig',newline='') as f:
        labels=list(csv.DictReader(f))
    check(len(labels)==30,'Expected 30 labels')
    for r,l in zip(rows,labels):
        check((r['source_key'],r['Title'],r['Task'])==(l['source_key'],l['occupation'],l['task']),'Label row mismatch')
        check(l['reference'] in ENUMS['automation_approach'],'Missing or invalid label '+r['source_key'])
    lock=root/'freeze.json'
    meta=dict(labels=hashlib.sha256(path.read_bytes()).hexdigest(),prompt=hashlib.sha256(prompt.encode()).hexdigest(),model=MODEL)
    if mode=='live' and not lock.exists():
        with lock.open('x') as out:
            json.dump(meta,out,indent=2)
    check(lock.exists() and json.loads(lock.read_text())==meta,'Missing or changed evaluation freeze')
    scores=[]
    calls=0
    for r,l in zip(rows,labels):
        result=root/(str(r['Task ID'])+'.json')
        if mode=='live' and not result.exists() and calls<limit:
            calls+=1
            raw=assess(dict(occupation=r['Title'],task=r['Task']),prompt)
            try:
                entry=dict(status='valid',assessment=validate(raw,r['Task']))
            except ValueError:
                entry=dict(status='rejected')
            with result.open('x') as out:
                json.dump(dict(source_key=r['source_key'],**entry),out,indent=2)
        pred='missing'
        if result.exists():
            entry=json.loads(result.read_text())
            check(entry['source_key']==r['source_key'],'Result mismatch')
            pred='rejected'
            if entry['status']=='valid':
                pred=validate(json.dumps(entry['assessment']),r['Task'])['automation_approach']
        scores.append([r['source_key'],l['reference'],pred,int(pred==l['reference'])])
    with (root/'scores.csv').open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['source_key','reference','prediction','match'])
        w.writerows(scores)
    print(name,'| matches',sum(s[-1] for s in scores),'/ 30 | missing',sum(s[2]=='missing' for s in scores),'| rejected',sum(s[2]=='rejected' for s in scores))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['prepare','live','score'])
    parser.add_argument('name',choices=['evaluation','unseen'])
    parser.add_argument('--limit',type=int,choices=range(1,31),default=30)
    args=parser.parse_args()
    if args.mode=='live':
        from dotenv import load_dotenv
        load_dotenv('.env')
        check(os.getenv('OPENAI_MODEL')==MODEL and os.getenv('OPENAI_API_KEY'),'Check OpenAI configuration')
    run(args.name,args.mode,args.limit)
