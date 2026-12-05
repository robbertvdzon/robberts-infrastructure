#!/usr/bin/env python3
"""Installeer vindbare rootinstructies zonder bestaande persoonlijke afspraken te overschrijven."""
import argparse
from pathlib import Path

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
root=args.root.resolve(strict=True)
source=Path(__file__).with_name('AGENTS.template.md').read_text()
files={root/'AGENTS.md':source,root/'CLAUDE.md':'# Werkomgeving\n\nLees @AGENTS.md en de centrale catalogus in robberts-infrastructure/assistant-catalog/projects.json.\n'}
for path,text in files.items():
 if path.is_symlink():raise SystemExit('Geen bestaande symlink aanpassen: '+str(path))
 if path.exists():
  if path.read_text()==text:print(str(path)+': reeds gelijk');continue
  raise SystemExit('Bestaande instructies behouden; voeg de verwijzing na beoordeling zelf samen: '+str(path))
 if args.apply:
  with path.open('x') as out:out.write(text)
  print(str(path)+': geïnstalleerd')
 else:print(str(path)+': wordt aangemaakt; gebruik --apply')
