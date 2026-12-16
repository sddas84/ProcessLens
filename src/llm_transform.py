import json
import os
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from .output_validation import SCHEMA


def assess(context, prompt):
    key, model = os.getenv('OPENAI_API_KEY'), os.getenv('OPENAI_MODEL')
    if not key or not model:
        raise ValueError('CONFIG set OPENAI_API_KEY and OPENAI_MODEL in the terminal')
    body = dict(model=model,store=False,instructions=prompt,input=json.dumps(context),
                text={'format':dict(type='json_schema',name='assessment',strict=True,schema=SCHEMA)})
    request = Request('https://api.openai.com/v1/responses',json.dumps(body).encode(),
                      {'Content-Type':'application/json','Authorization':'Bearer '+key})
    try:
        with urlopen(request,timeout=60) as response:
            result = json.load(response)
    except HTTPError as exc:
        raise ValueError(f'MODEL_HTTP {exc.code}: check access, model and quota') from None
    except OSError:
        raise ValueError('MODEL_NETWORK request failed') from None
    texts = [c['text'] for item in result.get('output',[]) if item.get('type')=='message'
             for c in item.get('content',[]) if c.get('type')=='output_text']
    if result.get('status')!='completed' or len(texts)!=1:
        raise ValueError('MODEL_RESPONSE incomplete or refused')
    return texts[0]
