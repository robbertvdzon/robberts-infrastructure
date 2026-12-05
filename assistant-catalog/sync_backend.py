#!/usr/bin/env python3
"""Synchroniseer de centrale catalogus zonder credentials of netwerktoegang."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--check', action='store_true')
root = Path(__file__).resolve().parents[2]
parser.add_argument('--backend', type=Path, default=root / 'robberts-assistent/robberts-assistent-backend/src/main/resources/assistant-catalog.json')
parser.add_argument('--factory', type=Path, default=root / 'softwarefactory/softwarefactory/src/main/resources/assistant-github-projects.json')
args = parser.parse_args()
source = Path(__file__).with_name('projects.json').read_bytes()
catalog = json.loads(source)
assert isinstance(catalog['projects'], dict)
factory = (json.dumps({'version': catalog['version'], 'projects': {k: v['repository'] for k, v in catalog['projects'].items()}}, indent=2) + '\n').encode()
for path, content in [(args.backend, source), (args.factory, factory)]:
    if args.check:
        if path.read_bytes() != content: raise SystemExit('Cataloguskopie wijkt af: ' + str(path))
        print(str(path) + ': gelijk aan centrale bron')
    else:
        path.write_bytes(content)
        print(str(path) + ': bijgewerkt; commit bron en kopieën samen')
