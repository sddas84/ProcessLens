"""Local destination for the credential-free example."""
import hashlib
import json
from datetime import datetime, timezone
from .output_validation import validate

def process(row, folder, model, prompt, transform):
    key = row['source_key']
    context = {'occupation': row['Title'], 'task': row['Task']}
    path = folder / (key.replace(':','_')+'.json')
    if path.exists():
        saved = json.loads(path.read_text())
        if (saved['input'] != context or saved['model'] != model or
                saved['prompt_sha256'] != hashlib.sha256(prompt.encode()).hexdigest()):
            raise ValueError('CONFLICT source or configuration changed')
        if saved['response']['fields'] != saved['request']['fields'] or saved['response']['fields']['source_key'] != key:
            raise ValueError('CONFLICT source changed')
        return 'DUPLICATE'
    raw = transform(context, prompt)
    a = validate(raw, context['task'])
    status = 'clarification' if a['automation_approach']=='insufficient_information' else 'pending'
    fields = dict(source_key=key,source_version='31.0',occupation_code=row['O*NET-SOC Code'],
                  task_id=row['Task ID'],**context,**a,review_status=status,
                  processed_at=datetime.now(timezone.utc).isoformat())
    request = {'fields':fields}
    response = {'id':'mock_'+path.stem, 'fields':fields.copy()}
    evidence = dict(destination='local mock',model=model,input=context,assessment=a,
                    prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                    request=request,response=response)
    with path.open('x') as out:
        json.dump(evidence,out,indent=2)
    if json.loads(path.read_text())['response'] != response:
        raise ValueError('MOCK_WRITE verification failed')
    return 'SAVED '+a['automation_approach']
