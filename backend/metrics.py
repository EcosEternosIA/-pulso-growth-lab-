"""Pure, well-tested performance metrics for simulated or separately uploaded CSV data."""
from __future__ import annotations
import csv
import io
import math
from collections import defaultdict
from statistics import NormalDist

COLUMNS=("date","market","channel","experiment_id","variant","impressions","clicks","leads","mqls","customers","spend_usd")
COUNTS=("impressions","clicks","leads","mqls","customers")
NUMERIC=COUNTS+("spend_usd",)
METRICS=("ctr","lead_cvr","customer_cvr","mql_rate","cpl","cpa","cpc")
MAX_ROWS=50000
ALLOWED_MARKETS=frozenset(['ES-MX','ES-CO','PT-BR'])

class DataError(ValueError): pass

def ratio(n,d):return n/d if d else None

def parse_csv(raw: str):
    if not isinstance(raw,str):raise DataError('CSV must be UTF-8 text')
    if len(raw.encode('utf-8'))>2_000_000:raise DataError('CSV exceeds 2 MB limit')
    stream=io.StringIO(raw.lstrip('\ufeff'),newline='')
    try:
        reader=csv.DictReader(stream)
        if not reader.fieldnames:raise DataError('Missing header')
        reader.fieldnames=[c.strip().lower() for c in reader.fieldnames]
        missing=[c for c in COLUMNS if c not in reader.fieldnames]
        if missing:raise DataError('Missing columns: '+', '.join(missing))
        rows=[]
        for i,row in enumerate(reader,start=2):
            if i-1>MAX_ROWS:raise DataError('Maximum 50,000 rows')
            if None in row:raise DataError(f'Extra columns on row {i}')
            item={c:(row.get(c) or '').strip() for c in COLUMNS}
            for c in COUNTS:
                v=item[c]
                if not v.isdecimal():raise DataError(f'Invalid {c} at row {i}')
                item[c]=int(v)
            try:item['spend_usd']=float(item['spend_usd'])
            except (ValueError,TypeError):raise DataError(f'Invalid spend_usd at row {i}')
            if not math.isfinite(item['spend_usd']) or item['spend_usd']<0:raise DataError(f'Invalid spend at row {i}')
            if not (item['impressions']>=item['clicks']>=item['leads']>=item['mqls']>=item['customers']>=0):
                raise DataError(f'Funnel counts must be descending at row {i}')
            if item['market'] not in ALLOWED_MARKETS:raise DataError(f'Unknown market at row {i}')
            if item['variant'] not in ('A','B'):raise DataError(f'Variant must be A or B at row {i}')
            if not item['date'] or len(item['date'])!=10:raise DataError(f'Invalid date at row {i}')
            from datetime import date
            try: date.fromisoformat(item['date'])
            except ValueError:raise DataError(f'Invalid date at row {i}')
            if not item['experiment_id'] or len(item['experiment_id'])>40:raise DataError(f'Invalid experiment id at row {i}')
            if not item['channel'] or len(item['channel'])>50:raise DataError(f'Invalid channel at row {i}')
            rows.append(item)
        if not rows:raise DataError('CSV has no data rows')
        return rows
    except csv.Error as e:raise DataError(f'CSV parsing error: {e}')

def totals(rows):
    t={n:0 for n in NUMERIC}
    for row in rows:
        for n in NUMERIC:t[n]+=row[n]
    t['spend_usd']=round(t['spend_usd'],2)
    t.update(ctr=ratio(t['clicks'],t['impressions']),lead_cvr=ratio(t['leads'],t['clicks']),
             customer_cvr=ratio(t['customers'],t['clicks']),mql_rate=ratio(t['mqls'],t['leads']),
             cpl=ratio(t['spend_usd'],t['leads']),cpa=ratio(t['spend_usd'],t['customers']),cpc=ratio(t['spend_usd'],t['clicks']))
    return t

def groups(rows,key):
    buckets=defaultdict(list)
    for row in rows:buckets[row[key]].append(row)
    return [{'key':k,**totals(v)} for k,v in sorted(buckets.items())]

def two_prop_test(success_a,views_a,success_b,views_b):
    """Two-sided unadjusted pooled z-test; descriptive only, assumes independent assignments."""
    if min(views_a,views_b)<1:return {'p_value':None,'z':None,'eligible':False}
    pa,pb=success_a/views_a,success_b/views_b
    pooled=(success_a+success_b)/(views_a+views_b)
    se=math.sqrt(pooled*(1-pooled)*(1/views_a+1/views_b))
    if se==0:return {'p_value':None,'z':None,'eligible':False}
    z=(pb-pa)/se
    p=math.erfc(abs(z)/math.sqrt(2))
    expected=[views_a*pooled,views_b*pooled,views_a*(1-pooled),views_b*(1-pooled)]
    return {'p_value':round(p,6),'z':round(z,3),'eligible':min(expected)>=5}

def wilson_interval(k,n,confidence=.95):
    if n<1:return None
    z=NormalDist().inv_cdf(1-(1-confidence)/2)
    p=k/n; a=1+z*z/n
    center=(p+z*z/(2*n))/a
    margin=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/a
    return [max(0,center-margin),min(1,center+margin)]

def compare(rows, experiment_id, market=None):
    subset=[r for r in rows if r['experiment_id']==experiment_id and (market in (None,'ALL') or r['market']==market)]
    arm={v:totals([r for r in subset if r['variant']==v]) for v in ('A','B')}
    a,b=arm['A'],arm['B']
    def change(x,y):return (y/x-1) if x is not None and y is not None and x>0 else None
    return {'id':experiment_id,'market':market or 'ALL','a':a,'b':b,
            'ctr_lift':change(a['ctr'],b['ctr']), 'customer_cvr_lift':change(a['customer_cvr'],b['customer_cvr']),
            'cpa_change':change(a['cpa'],b['cpa']), 'mql_rate_change':change(a['mql_rate'],b['mql_rate']),
            'ctr_test':two_prop_test(a['clicks'],a['impressions'],b['clicks'],b['impressions']),
            'cvr_test':two_prop_test(a['customers'],a['clicks'],b['customers'],b['clicks']),
            'a_cvr_ci':wilson_interval(a['customers'],a['clicks']),
            'b_cvr_ci':wilson_interval(b['customers'],b['clicks']),
            'source':'synthetic_simulation' }

def dateseries(rows):
    buckets=defaultdict(list)
    for r in rows:buckets[r['date']].append(r)
    return [{'date':date,**totals(v)} for date,v in sorted(buckets.items())]

def recommendations(rows,market='ALL'):
    src=[r for r in rows if market=='ALL' or r['market']==market]
    output=[]
    for eid in sorted({r['experiment_id'] for r in src}):
        c=compare(src,eid)
        a,b=c['a'],c['b']; change=c['cpa_change']
        if change is None:continue
        if change<-.10 and b['mql_rate'] is not None and b['mql_rate']>=a['mql_rate']:
            title='Lower CPA with consistent lead quality'
            body=f"Variant B shows {abs(change)*100:.1f}% lower simulated CPA than A. Review creative B and the MQL guardrail before proposing a real test."
            severity='positive'
        elif change>.10:
            title='Attention: higher acquisition cost'
            body=f"Variant B shows {change*100:.1f}% higher simulated CPA. Diagnose targeting, lead quality and post-click friction; do not scale CTR alone."
            severity='warning'
        else:
            title='Difference requires further evidence'
            body='CPA variation is modest. Continue a controlled test, keeping audience and placements consistent.'
            severity='neutral'
        output.append({'experiment_id':eid,'title':title,'body':body,'severity':severity,
                       'cpa_change':change,'confidence_eligible':c['cvr_test']['eligible'],
                       'p_value':c['cvr_test']['p_value'],'mode':'rules_engine','is_measured_real_world':False})
    return output
