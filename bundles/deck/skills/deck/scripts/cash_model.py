#!/usr/bin/env python3
"""Undiscounted monthly cash-cost comparator, not tax/accounting/IRR advice.
Requires explicit nonnegative outflows for current, retained and added for every month.
"""
from __future__ import annotations
import argparse
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import sys
from common import read_json, write_json


def amount(x,name):
    if x is None or isinstance(x,bool):raise ValueError(f'Missing/non-numeric amount: {name}')
    try:v=Decimal(str(x))
    except InvalidOperation:raise ValueError(f'Invalid amount: {name}')
    if not v.is_finite() or v<0:raise ValueError(f'Expected finite nonnegative outflow: {name}')
    if v.as_tuple().exponent < -2:raise ValueError(f'Amounts use at most two decimal places: {name}')
    return v


def fmt(x):return str(x.quantize(Decimal('.01'),rounding=ROUND_HALF_UP))


def compute(spec):
    if spec.get('mode') not in ('scenario','verified'):
        raise ValueError('Numeric cash model requires scenario or verified mode, not an illustrative curve.')
    if spec.get('basis')!='cash':raise ValueError('Only cash basis supported.')
    for key in ('scope','currency'):
        if not isinstance(spec.get(key),str) or not spec[key].strip():raise ValueError(f'Missing {key}')
    if spec['mode']=='scenario' and not spec.get('assumptions'):
        raise ValueError('Scenario requires explicit assumptions/provenance.')
    if spec['mode']=='verified' and not spec.get('source_refs'):
        raise ValueError('Verified input mode requires source_refs; this script does not establish their truth.')
    rows=spec.get('rows',[])
    if not rows or len(rows)>1201:raise ValueError('Requires month 0..horizon rows, up to 1200 months.')
    cumulative={k:Decimal(0) for k in ('current','retained','added')};out=[]
    for month,row in enumerate(rows):
        if type(row.get('month')) is not int or row.get('month')!=month:raise ValueError('Rows must cover consecutive integer months from zero.')
        values={k:amount(row.get(k),f'{k}@month{month}') for k in cumulative}
        for k,v in values.items():cumulative[k]+=v
        proposed=cumulative['retained']+cumulative['added']; savings=cumulative['current']-cumulative['retained'];net=savings-cumulative['added']
        if cumulative['current']-proposed != net:raise AssertionError('Cash identity failed.')
        out.append({'month':month,**{f'cumulative_{k}':fmt(v) for k,v in cumulative.items()},
                    'cumulative_proposed':fmt(proposed),'cumulative_savings':fmt(savings),'cumulative_net':fmt(net)})
    recovery_months=[r['month'] for r in out if Decimal(r['cumulative_added'])>0 and Decimal(r['cumulative_net'])>=0]
    first=recovery_months[0] if recovery_months else None
    sustained=next((m for m in recovery_months if all(Decimal(r['cumulative_net'])>=0 for r in out[m:])),None)
    crossings=[]
    for previous,current in zip(out,out[1:]):
        p,c=Decimal(previous['cumulative_net']),Decimal(current['cumulative_net'])
        if p<0<=c:crossings.append({'month':current['month'],'direction':'recovered'})
        elif p>=0>c:crossings.append({'month':current['month'],'direction':'fell_below_zero'})
    added=cumulative['added'];net=Decimal(out[-1]['cumulative_net'])
    roi=fmt(net/added*100) if added>0 else None
    return {'mode':spec['mode'],'basis':'cash','scope':spec['scope'],'currency':spec['currency'],'horizon_months':len(rows)-1,
            'rows':out,'summary':{'current':out[-1]['cumulative_current'],'proposed':out[-1]['cumulative_proposed'],
                                'added':fmt(added),'savings':out[-1]['cumulative_savings'],'net':fmt(net),
                                'cash_roi_percent':roi,'first_recovery_month':first,'sustained_recovery_month':sustained,'crossings':crossings},
            'invariants':{'current_minus_proposed_equals_net':True,'tco_and_cash_payback_same_condition':True},
            'limitations':['Undiscounted cash outflow comparison only; no tax, IRR, NPV, financing or revenue model.',
                           'Input provenance is recorded, not independently verified by this script.',
                           'Recovery is checked at month boundaries; do not invent intra-month precision.',
                           'Staff capacity and risk valuation are excluded unless represented by actual applicable outflow changes.']}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('--out',required=True)
    a=p.parse_args();r=compute(read_json(a.input));write_json(a.out,r);print('Cash identities passed; source truth and assumptions still require review.')


if __name__=='__main__':
    try:main()
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr);raise SystemExit(2)
