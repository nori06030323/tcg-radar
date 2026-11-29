"""Offline validation and history archive. No external requests or HTML writes."""
import json, re, argparse
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

def key(s): return re.sub(r'\s+', '', s).casefold()
def valid_url(s):
    u=urlsplit(s); return u.scheme=='https' and bool(u.hostname) and not u.username and not u.password

def merge(batch, history):
    day=date.fromisoformat(batch['date']); assert day<=date.today(), 'future date'
    cards=batch['cards']; assert 1<=len(cards)<=30
    seen=set(); result=dict(history)
    for c in cards:
        k=key(c['number']); assert k and c['name'].strip() and k not in seen
        seen.add(k); assert c.get('grade','PSA10')=='PSA10'
        for field in ('raw','snkr','mercari','psa10Sold'):
            q=c.get(field)
            if q is None: continue
            assert type(q['price']) is int and q['price']>0
            assert valid_url(q['url']) and q['source'].strip()
            assert q['kind'] in ({'asking','sold_reference','sold_median'} if field=='raw' else {'asking'} if field in ('snkr','mercari') else {'sold_reference','sold_median'})
            checked=date.fromisoformat(q['checkedAt'][:10]); assert checked<=day
            record={**q,'number':c['number'],'name':c['name'],'field':field}
            ident='|'.join((k,field,q['kind'],q['source'],str(checked)))
            result[ident]=record
    return result

def main():
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); p.add_argument('history',type=Path); p.add_argument('--write',action='store_true'); a=p.parse_args()
    old=json.loads(a.history.read_text()) if a.history.exists() else {}
    new=merge(json.loads(a.input.read_text()),old)
    print(f'Validated: {len(new)} observations; previous: {len(old)}')
    if a.write:
        a.history.parent.mkdir(parents=True,exist_ok=True); tmp=a.history.with_suffix('.tmp'); tmp.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n'); tmp.replace(a.history)
if __name__=='__main__': main()
