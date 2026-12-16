import json
import re
import time
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler


class StopRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Failure(Exception):
    pass


class Table:
    def __init__(self, base, table, token):
        if not (re.fullmatch('app[A-Za-z0-9]+', base) and
                re.fullmatch('tbl[A-Za-z0-9]+', table) and token and
                token.isascii() and token.isprintable() and not any(c.isspace() for c in token)):
            raise Failure('CONFIG check private Airtable settings')
        self.url = f'https://api.airtable.com/v0/{base}/{table}'
        self.token = token
        self.open = build_opener(StopRedirect()).open

    def request(self, suffix='', payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        req = Request(self.url+suffix, data, {'Authorization':'Bearer '+self.token,
                                             'Content-Type':'application/json'})
        for attempt in range(3):
            delay = 2**attempt
            try:
                with self.open(req, timeout=20) as res:
                    obj = json.load(res)
                if not isinstance(obj, dict):
                    raise Failure('AIRTABLE invalid response')
                return obj
            except HTTPError as exc:
                message = f'AIRTABLE HTTP {exc.code}'
                if exc.code != 429 and not 500 <= exc.code < 600:
                    raise Failure(message) from None
                retry = exc.headers.get('Retry-After','') if exc.headers else ''
                delay = max(30 if exc.code == 429 else delay,
                            int(retry) if retry.isdigit() else 0)
            except (OSError, HTTPException, ValueError):
                message = 'AIRTABLE network or response error'
            if data is not None or attempt == 2 or delay > 90:
                raise Failure(message) from None
            time.sleep(delay)

    def lookup(self, key, fields):
        if not re.fullmatch(r'[0-9]{2}-[0-9]{4}\.[0-9]{2}:[0-9]{1,8}', key):
            raise Failure('Invalid key')
        q = urlencode({'filterByFormula':"{source_key}='"+key+"'",
                       'maxRecords':2, 'fields[]':list(fields)}, doseq=True)
        result = self.request('?'+q)
        rows = result.get('records')
        if not isinstance(rows,list) or len(rows)>1 or 'offset' in result:
            raise Failure('LOOKUP invalid or multiple matches')
        if rows:
            checked(rows[0], {'source_key':key})
            return rows[0]
        return None


def checked(record, expected):
    if (not isinstance(record,dict) or not isinstance(record.get('id'),str)
            or not re.fullmatch('rec[A-Za-z0-9]+',record['id'])
            or not isinstance(record.get('fields'),dict)
            or any(record['fields'].get(k)!=v for k,v in expected.items())):
        raise Failure('CONFLICT record or field mismatch')
    return {'id':record['id'], 'fields':{k:record['fields'][k] for k in expected}}
