import json

ENUMS = {
    'activity_type': 'calculation verification communication documentation analysis physical decision other'.split(),
    'automation_approach': 'rule_based ai_assisted hybrid no_clear_opportunity insufficient_information'.split(),
    'human_involvement': 'exception_based human_review human_led unknown'.split(),
    'judgement_requirement': 'low medium high unknown'.split()
}
LIMITS = dict(supporting_evidence=1000, rationale=300, automation_opportunity=250,
              human_responsibility=250, discovery_question=200)
SCHEMA = {'type':'object','additionalProperties':False,'required':list(ENUMS)+list(LIMITS),
          'properties':{**{k:{'type':'string','enum':v} for k,v in ENUMS.items()},
                        **{k:{'type':'string'} for k in LIMITS}}}


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('MODEL_FIELD duplicate key')
    return dict(pairs)


def validate(text, task):
    try:
        a = json.loads(text, object_pairs_hook=unique)
    except (TypeError,json.JSONDecodeError):
        raise ValueError('MODEL_JSON invalid JSON') from None
    if not isinstance(a,dict) or set(a)!=set(SCHEMA['required']):
        raise ValueError('MODEL_FIELD expected exactly nine fields')
    for key,value in a.items():
        if not isinstance(value,str) or not value.strip():
            raise ValueError('MODEL_FIELD invalid '+key)
        if key in ENUMS and value not in ENUMS[key]:
            raise ValueError('MODEL_ENUM '+key)
        if key in LIMITS and len(value)>LIMITS[key]:
            raise ValueError('MODEL_LENGTH '+key)
    if a['supporting_evidence'].casefold() not in task.casefold():
        raise ValueError('MODEL_EVIDENCE unmatched quote')
    question = a['discovery_question'].strip()
    if question.count('?')!=1 or not question.endswith('?') or len(question)<2:
        raise ValueError('MODEL_QUESTION expected one question')
    label = a['automation_approach']
    abstain = label in ('no_clear_opportunity', 'insufficient_information')
    opportunity = a['automation_opportunity']
    duty = a['human_responsibility']
    if (opportunity.strip().lower() == 'unknown') != abstain or (abstain and opportunity != 'unknown'):
        raise ValueError('MODEL_CONFLICT automation_opportunity')
    if duty.strip().lower() == 'unknown' and (duty != 'unknown' or a['human_involvement'] != 'unknown'):
        raise ValueError('MODEL_CONFLICT human_responsibility')
    if duty != 'unknown' and duty.casefold() not in task.casefold():
        raise ValueError('MODEL_DUTY unmatched source phrase')
    return a
