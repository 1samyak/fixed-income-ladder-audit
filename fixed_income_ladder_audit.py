"""Audit dated bond maturity ladders against liability buckets and expose funding shortfalls."""
import argparse
import json
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date, timedelta


def day(value, name):
    try:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError()
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} must be YYYY-MM-DD") from None

def money(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(f"{name} must be numeric") from None
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result

def run(data):
    asof=day(data['as_of'],'as_of')
    opening=money(data.get('opening_cash',0),'opening_cash')
    if opening<0: raise ValueError('opening cash cannot be negative')
    raw=data['buckets']
    if not isinstance(raw,list) or not raw: raise ValueError('provide nonempty buckets')
    dates=[]
    required=[]
    for b in raw:
        end=day(b['end'],'end')
        need=money(b['required_cash'],'required_cash')
        if end<=asof or (dates and end<=dates[-1]) or need<0: raise ValueError('bucket dates must increase after as-of; required cash must be nonnegative')
        dates.append(end); required.append(need)
    maturity=[Decimal(0) for _ in dates]; coupon=maturity.copy(); maturity_ids=[[] for _ in dates]
    beyond_principal=Decimal(0); beyond_coupon=Decimal(0)
    seen=set()
    def index(d): return next((i for i,end in enumerate(dates) if d<=end),None)
    for b in data['holdings']:
        ident=b['id']
        if not isinstance(ident,str) or not ident or ident in seen: raise ValueError('holdings must have unique nonempty IDs')
        seen.add(ident)
        date_=day(b['maturity'],'maturity'); principal=money(b['principal'],'principal')
        if date_<=asof or principal<=0: raise ValueError('maturity must be after as-of and principal positive')
        i=index(date_)
        if i is None: beyond_principal+=principal
        else: maturity[i]+=principal; maturity_ids[i].append(ident)
        seen_dates=set()
        for c in b.get('coupons',[]):
            q=day(c['date'],'coupon date'); amount=money(c['amount'],'coupon amount')
            if q<=asof or q>date_ or q in seen_dates or amount<0: raise ValueError('invalid or duplicate coupon date/amount')
            seen_dates.add(q); j=index(q)
            if j is None: beyond_coupon+=amount
            else: coupon[j]+=amount
    balance=opening; out=[]
    for i,end in enumerate(dates):
        receipts=maturity[i]+coupon[i]
        start=balance
        balance+=receipts-required[i]
        out.append({'end':end.isoformat(),'principal':str(maturity[i]),'coupon':str(coupon[i]),'maturing_ids':maturity_ids[i], 'required_cash':str(required[i]),'net_bucket':str(receipts-required[i]), 'opening_cumulative_balance':str(start),'ending_cumulative_balance':str(balance),'cumulative_shortfall':str(max(-balance,Decimal(0)))})
    return {'buckets':out,'principal_after_horizon':str(beyond_principal),'coupon_after_horizon':str(beyond_coupon),'shortfall_buckets':sum(Decimal(b['cumulative_shortfall'])>0 for b in out)}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
