#!/usr/bin/env python3
"""Read-only candidate limit inventory; findings require manual review."""
import pathlib, re, json
root=pathlib.Path(__file__).resolve().parents[1]
pattern=re.compile(r'\b(?:1024|0x400|CONTACT_COUNT|CODEPLUG_CONTACTS_MAX|CODEPLUG_CHANNELS_MAX|CH_MAX|CH_BANKS|CONTACT_BASE|LIST_COUNTS|native_addr|native_size)\b',re.I)
for source in json.loads((root/'upstream/sources.json').read_text())['sources']:
    folder=root/'upstream'/source['name']
    if not folder.exists() or not any(folder.iterdir()):
        raise SystemExit(f'Missing {folder}; run git submodule update --init')
    for p in sorted(folder.rglob('*')):
        if p.suffix not in {'.c','.h','.js','.ts','.py','.md'} or not p.is_file(): continue
        if any(x in p.parts for x in ('node_modules','.git','vendor','third_party')): continue
        for n,line in enumerate(p.read_text(errors='replace').splitlines(),1):
            if pattern.search(line) and len(line)<500:
                print(f'{p.relative_to(root)}:{n}: {line.strip()}')
