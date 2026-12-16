"""Deterministic transfer cohort selection for reproducibility."""
from pathlib import Path
import csv
import hashlib
import json
from src.input_validation import load

GROUPS = {
    'HR': ['13-1071.00', '11-3121.00'],
    'Marketing': ['13-1161.00', '11-2021.00'],
    'IT': ['15-1211.00', '15-1232.00']
}
FIELDS = ['O*NET-SOC Code','Title','Task ID','Task','Task Type',
          'Incumbents Responding','Date','Domain Source']


def read(path):
    rows, errors = load(path)
    if errors:
        raise ValueError(f'{path}: {len(errors)} validation errors. Review locally.')
    return rows


def norm(row):
    return ' '.join(row['Task'].casefold().split())


def select(full, pilot):
    used = {norm(r) for r in pilot}
    ids = {r['Task ID'] for r in pilot}
    blocked = {r['O*NET-SOC Code'] for r in pilot}
    result = []
    for group, codes in GROUPS.items():
        for code in codes:
            if code in blocked:
                raise ValueError('Occupation overlap: ' + code)
            candidates = [r for r in full if r['O*NET-SOC Code']==code]
            candidates.sort(key=lambda r: hashlib.sha256(
                ('ProcessLens-42/'+r['source_key']).encode()).digest())
            count = 0
            for r in candidates:
                if norm(r) in used or r['Task ID'] in ids:
                    continue
                used.add(norm(r))
                ids.add(r['Task ID'])
                result.append(r)
                count += 1
                if count == 5:
                    break
            if count != 5:
                raise ValueError(f'{group} {code}: fewer than five eligible rows')
    return result
