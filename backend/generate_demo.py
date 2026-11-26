"""Deterministic synthetic campaign dataset. No real ad account, buyer or spend."""
from __future__ import annotations
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETS = {"ES-MX": 1.0, "ES-CO": .90, "PT-BR": 1.16}
EXPERIMENTS = {
 "EXP-101": {"name": "Benefit-first creative", "channel": "Meta", "angle_a": "Product features", "angle_b": "Time saved", "ctr": .0205, "cr": .215, "b_ctr": 1.28, "b_cr": 1.09, "daily_impressions": 15500, "cpc": 0.84, "hypothesis":"A benefit-led headline will earn more qualified leads than a features-led headline without increasing CPA."},
 "EXP-102": {"name": "Social proof message", "channel": "LinkedIn", "angle_a": "Clean product shot", "angle_b": "Proof-led layout", "ctr": .0160, "cr": .280, "b_ctr": 1.055, "b_cr": 1.22, "daily_impressions": 9000, "cpc": 2.64, "hypothesis":"Proof-led layouts improve downstream conversion for finance decision-makers more than they improve clicks."},
 "EXP-103": {"name": "Low-friction landing CTA", "channel": "Google", "angle_a": "Book a demo", "angle_b": "Explore the platform", "ctr": .0350, "cr": .175, "b_ctr": 1.23, "b_cr": .68, "daily_impressions": 10200, "cpc": 1.36, "hypothesis":"A lower-friction CTA increases traffic response but may reduce purchase intent; use CPA and lead quality to decide."},
}
HEADERS=["date","market","channel","experiment_id","variant","impressions","clicks","leads","mqls","customers","spend_usd"]

def create_rows():
    rng=random.Random(260226)
    rows=[]
    start=date(2026,11,1)
    for market,factor in MARKETS.items():
        for eid,cfg in EXPERIMENTS.items():
            for offset in range(14):
                day=(start+timedelta(days=offset)).isoformat()
                for variant in ('A','B'):
                    # Illustrative balanced, randomized experiment design. Synthetic, not observed delivery.
                    impres=int(cfg['daily_impressions'] * factor * (.92+rng.random()*.16))
                    ctr=cfg['ctr']*(cfg['b_ctr'] if variant=='B' else 1) *(.90+rng.random()*.20)
                    clicks=min(impres,round(impres*ctr))
                    leads=min(clicks,round(clicks*cfg['cr']*(cfg['b_cr'] if variant=='B' else 1)*(.88+rng.random()*.24)))
                    qual=min(leads,round(leads*(.57 if variant=='A' else .64)*(.93+rng.random()*.14)))
                    customers=min(qual,round(qual*(.25 if variant=='A' else .27)*(.90+rng.random()*.2)))
                    spend=round(clicks*cfg['cpc']*(.96+rng.random()*.08),2)
                    rows.append({'date':day,'market':market,'channel':cfg['channel'],'experiment_id':eid,'variant':variant,
                                 'impressions':impres,'clicks':clicks,'leads':leads,'mqls':qual,'customers':customers,'spend_usd':spend})
    return rows

def write_data():
    path=ROOT/'data'/'synthetic_campaigns.csv'
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=HEADERS);w.writeheader();w.writerows(create_rows())
    specs=[]
    for key,cfg in EXPERIMENTS.items():
        specs.append({'id':key,'name':cfg['name'],'channel':cfg['channel'],'hypothesis':cfg['hypothesis'],'control':cfg['angle_a'],'challenger':cfg['angle_b'],
                      'allocation':'50/50 simulated allocation, equal 14-day window',
                      'primary_metric':'CPA (ad spend / acquired customers)', 'guardrails':['MQL rate','Lead CVR','Country-specific copy review'],
                      'status':'simulated', 'markets':list(MARKETS)})
    (ROOT/'data'/'experiments.json').write_text(json.dumps(specs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Wrote {len(create_rows())} synthetic campaign rows and {len(specs)} experiments to {ROOT}')

if __name__=='__main__': write_data()
