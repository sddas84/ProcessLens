"""Controlled events only. Never pass exception messages or record text."""
import logging
import time
from pathlib import Path

log = logging.getLogger('processlens.delivery')
log.propagate = False
log.addHandler(logging.NullHandler())


def start():
    folder = Path('logs')
    folder.mkdir(exist_ok=True)
    fmt = logging.Formatter('%(asctime)sZ %(levelname)s %(message)s','%Y-%m-%dT%H:%M:%S')
    fmt.converter = time.gmtime
    handler = logging.FileHandler(folder/'delivery.log',encoding='utf-8')
    handler.setFormatter(fmt)
    log.addHandler(handler)
    log.setLevel(logging.INFO)


def event(stage, outcome, key='-', level=logging.INFO):
    log.log(level,'%s %s %s',key,stage,outcome)
