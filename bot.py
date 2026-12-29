"""Calm Tide Week: conservative spot crypto trend bot for predicted.gg.

Hourly: Kraken 60m candles, EMA12 vs EMA26. Long 8% equity per coin
(BTC/ETH/SOL) only in uptrend, otherwise flat. Rebalance only when the
gap exceeds 1% of equity. Every race order is tagged mf1.<commit8>.<n>.
Env: CT_API_KEY, RACE_COMMIT8. Optional STATE_FILE for the order counter.
"""
import json,os,subprocess,sys,time
API='https://api.predicted.gg'
SYMBOLS=['BTC-USD','ETH-USD','SOL-USD']
TARGET=0.08; BAND=0.01
def http(method,url,body=None,key=None):
    cmd=['curl','-sS','-m','60','-X',method,url,'-H','User-Agent: calm-tide-week','-H','Content-Type: application/json']
    if key: cmd+=['-H',f'Authorization: Bearer {key}']
    if body is not None: cmd+=['--data-binary',json.dumps(body)]
    out=subprocess.run(cmd,capture_output=True,text=True)
    if out.returncode: raise RuntimeError(out.stderr[:300])
    return json.loads(out.stdout)
def ema(vals,n):
    k=2/(n+1); e=vals[0]
    for v in vals[1:]: e=v*k+e*(1-k)
    return e
def main():
    key=os.environ['CT_API_KEY']; commit8=os.environ['RACE_COMMIT8']
    state_file=os.environ.get('STATE_FILE','state.json')
    try: seq=json.load(open(state_file)).get('seq',0)
    except Exception: seq=0
    acct=http('GET',API+'/v1/account',key=key)
    equity=float(acct.get('equity') or 0)
    pos={p['symbol']:float(p.get('qty') or 0) for p in http('GET',API+'/v1/positions',key=key).get('items',[])}
    print('equity',equity,'positions',pos)
    for sym in SYMBOLS:
        pair=sym.replace('-','/')
        doc=http('GET',f'https://api.kraken.com/0/public/OHLC?assetVersion=1&pair={pair}&interval=60')
        candles=list(doc['result'].values())[0]
        closes=[float(c[4]) for c in candles[-60:]]
        price=closes[-1]; up=ema(closes,12)>ema(closes,26)
        target=equity*TARGET if up else 0.0
        current=pos.get(sym,0)*price; delta=target-current
        print(sym,'price',price,'uptrend',up,'current',round(current,2),'target',round(target,2))
        if abs(delta)<equity*BAND: continue
        seq+=1
        order={'client_order_id':f'mf1.{commit8}.{seq}','symbol':sym,'asset_class':'crypto',
               'side':'buy' if delta>0 else 'sell','type':'market','time_in_force':'gtc'}
        if delta>0: order['notional']=f'{delta:.2f}'
        else: order['qty']=str(pos.get(sym,0))
        res=http('POST',API+'/v1/orders',order,key=key)
        print('order',order['client_order_id'],order['side'],json.dumps(res)[:300])
        json.dump({'seq':seq},open(state_file,'w'))
if __name__=='__main__': main()
