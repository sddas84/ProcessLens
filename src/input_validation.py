"""Read one CSV row at a time and report errors without losing good rows."""
import csv
import re

REQUIRED = ('O*NET-SOC Code', 'Title', 'Task ID', 'Task')


def validate(row):
    if None in row:
        raise ValueError('INPUT_WIDTH: unexpected extra column')
    fields = {k: (v or '').strip() for k, v in row.items()}
    for name in REQUIRED:
        if not fields.get(name):
            raise ValueError(f'INPUT_MISSING: {name} is required')
    code = fields['O*NET-SOC Code']
    number = fields['Task ID']
    if not re.fullmatch(r'[0-9]{2}-[0-9]{4}\.[0-9]{2}', code):
        raise ValueError('INPUT_FORMAT: invalid occupation code')
    if not re.fullmatch('[0-9]{1,8}', number) or int(number) == 0:
        raise ValueError('INPUT_TYPE: Task ID must be a positive integer of up to 8 digits')
    if len(fields['Task']) > 1000:
        raise ValueError('INPUT_LENGTH: Task exceeds 1000 characters')
    if fields.get('Task Type') not in (None, '', 'Core', 'Supplemental'):
        raise ValueError('INPUT_VALUE: invalid Task Type')
    if fields.get('Date') and not re.fullmatch('(0[1-9]|1[0-2])/[0-9]{4}', fields['Date']):
        raise ValueError('INPUT_FORMAT: expected MM/YYYY')
    count = fields.get('Incumbents Responding')
    if count and not re.fullmatch('[0-9]+', count):
        raise ValueError('INPUT_TYPE: invalid respondent count')
    fields['Task ID'] = int(number)
    fields['Incumbents Responding'] = int(count) if count else None
    fields['source_key'] = f'{code}:{int(number)}'
    return {k: v if v != '' else None for k, v in fields.items()}


def load(path):
    accepted, problems = {}, []
    with open(path, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, strict=True)
        headers = reader.fieldnames or []
        if not set(REQUIRED).issubset(headers) or len(headers) != len(set(headers)):
            raise ValueError('INPUT_HEADERS: missing or duplicate CSV headers')
        for row in reader:
            try:
                item = validate(row)
                key = item['source_key']
                if key in accepted:
                    reason = 'DUPLICATE' if item == accepted[key] else 'CONFLICT'
                    raise ValueError(f'{reason}: {key} skipped')
                accepted[key] = item
            except ValueError as exc:
                problems.append(f'Line {reader.line_num} — {exc}')
    return list(accepted.values()), problems
