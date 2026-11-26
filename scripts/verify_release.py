"""Minimal release checks; no dependencies or network calls."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
files=['README.md','README.es.md','LICENSE','.gitignore','.github/workflows/test.yml',
       'backend/server.py','backend/metrics.py','backend/generate_demo.py',
       'public/index.html','public/landing.html','public/assets/styles.css','public/assets/app.js','public/assets/landing.js',
       'public/data/locales.json','data/locales.json','data/synthetic_campaigns.csv',
       'docs/ARCHITECTURE.md','docs/EXPERIMENTATION.md','docs/CASE_STUDY.md','docs/SECURITY.md']
missing=[x for x in files if not (ROOT/x).is_file()]
assert not missing,f'Missing files: {missing}'
for market in ['ALL','ES-MX','ES-CO','PT-BR']:
    f=ROOT/'public/data'/f'dashboard-{market}.json'
    assert f.exists(),f'Missing {f}'
    d=json.loads(f.read_text())
    assert d['meta']['market']==market
    assert 'SYNTHETIC' in d['meta']['data_label']
    assert len(d['experiments'])==3
for f in ROOT.rglob('*'):
    if f.is_file() and not f.suffix.lower() in ('.png','.jpg','.webp','.zip') and 'runtime' not in f.parts:
        try:s=f.read_text(encoding='utf-8')
        except UnicodeDecodeError:continue
        if ('sk'+'-proj-') in s or ('hooks.slack.com/services/'+'T') in s:raise AssertionError(f'Likely secret placeholder/content found: {f}')
print(f'Release verified: {len(files)} required files + 4 static datasets. Synthetic provenance intact.')
