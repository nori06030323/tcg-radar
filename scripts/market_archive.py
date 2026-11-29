"""Separate reference, asking and verified sale histories. Offline only."""
import argparse
import json
from pathlib import Path
from datetime import date
from market_history import merge, key, valid_url

BUCKETS = ('reference', 'asking', 'verified_sales')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def archive(batch, previous=None):
    previous = previous or {}
    require(set(previous).issubset(BUCKETS), 'Unknown history bucket')
    out = {b: dict(previous.get(b, {})) for b in BUCKETS}
    day = date.fromisoformat(batch['date'])
    require(day <= date.today(), 'Future batch')
    cards = batch['cards']
    require(1 <= len(cards) <= 30, 'Invalid card count')
    seen = set()
    for card in cards:
        number = key(card['number'])
        require(number and number not in seen and card['name'].strip(), 'Invalid or duplicate card')
        seen.add(number)
        require(card.get('grade') == 'PSA10', 'Invalid ranking grade')
        for field in ('raw', 'snkr', 'mercari', 'psa10Sold'):
            q = card.get(field)
            if q is None:
                continue
            require(type(q['price']) is int and q['price'] > 0, 'Invalid price')
            require(valid_url(q['url']), 'Invalid source URL')
            checked = date.fromisoformat(q['checkedAt'][:10])
            require(checked <= day, 'Future observation')
            kind = q.get('kind', 'reference')
            source = q.get('source') or q['url']
            require(isinstance(source, str) and source.strip(), 'Missing source')
            grade = 'raw' if field == 'raw' else 'PSA10'
            require(q.get('grade', grade) == grade, 'Grade mismatch')
            require(kind in ('reference','asking','sold_reference','sold_median','sold_verified'), 'Unknown price kind')
            if kind == 'sold_verified':
                require(field in ('raw','psa10Sold'), 'Sale in listing field')
                require(q.get('verified') is True and q.get('verificationMethod') == 'direct_sale_record', 'Missing direct verification')
                require(isinstance(q.get('saleId'), str) and q['saleId'].strip(), 'Missing sale ID')
                require(q.get('grade') == grade and key(q.get('cardNumber','')) == number, 'Sale identity mismatch')
                require(grade != 'raw' or q.get('condition') == 'A', 'Raw condition not A')
                sold = date.fromisoformat(q['soldAt'][:10])
                require(sold <= checked, 'Future sale')
                bucket = 'verified_sales'
                ident = json.dumps([number, grade, source, q['saleId']], ensure_ascii=False)
            else:
                require(kind != 'asking' or field != 'psa10Sold', 'Listing in sale field')
                bucket = 'asking' if kind == 'asking' and q.get('verified') is True and q.get('verificationMethod') == 'direct_listing' else 'reference'
                if bucket == 'asking':
                    require(q.get('grade') == grade and key(q.get('cardNumber','')) == number, 'Listing identity mismatch')
                ident = json.dumps([number,field,kind,source,str(checked)], ensure_ascii=False)
            record = {**q, 'source':source,'kind':kind,'number':card['number'],'name':card['name'],'field':field,'grade':grade}
            out[bucket][ident] = record
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    old=json.loads(a.output.read_text()) if a.output.exists() else {}
    new=archive(json.loads(a.input.read_text()),old)
    print(json.dumps({b:len(v) for b,v in new.items()}))
    if a.write:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        tmp=a.output.with_suffix('.tmp')
        tmp.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
        tmp.replace(a.output)

if __name__=='__main__':
    main()
