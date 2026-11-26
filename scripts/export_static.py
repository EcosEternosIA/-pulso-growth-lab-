"""Export self-contained, deployable GitHub Pages static fixtures from deterministic demo."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.server import derive_dashboard
out=ROOT/'public'/'data';out.mkdir(parents=True,exist_ok=True)
for market in ['ALL','ES-MX','ES-CO','PT-BR']:
    (out/f'dashboard-{market}.json').write_text(json.dumps(derive_dashboard(market),ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
(out/'locales.json').write_bytes((ROOT/'data'/'locales.json').read_bytes())
print('Static files ready:',[p.name for p in out.iterdir()])
