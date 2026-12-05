#!/usr/bin/env python3
"""Synchroniseer de centrale catalogus zonder credentials of netwerktoegang."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--check', action='store_true')
parser.add_argument('--backend', type=Path, default=Path(__file__).resolve().parents[2] / 'robberts-assistent/robberts-assistent-backend/src/main/resources/assistant-catalog.json')
args = parser.parse_args()
source = Path(__file__).with_name('projects.json').read_bytes()
assert isinstance(json.loads(source)['projects'], dict)
if args.check:
    if args.backend.read_bytes() != source: raise SystemExit('Backendcatalogus wijkt af; draai assistant-catalog/sync_backend.py')
    print('Backendcatalogus gelijk aan centrale bron')
else:
    args.backend.write_bytes(source)
    print('Backendcatalogus bijgewerkt; commit bron en backendkopie samen')
