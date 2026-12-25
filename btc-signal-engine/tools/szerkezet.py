"""Piaci szerkezet (BOS/CHoCH) 15m, 1H és 4H gyertyán, OKX perp, swing L=3. Info, NEM validált. python3 tools/szerkezet.py"""
import datetime as D
import requests
def g(b):
    r=requests.get("https://www.okx.com/api/v5/market/candles",params={"instId":"BTC-USDT-SWAP","bar":b,"limit":300},timeout=20).json()["data"]
    return [[int(x[0])]+[float(v) for v in x[1:5]] for x in r[::-1] if x[8]=="1"]
hu=lambda t:(D.datetime.fromtimestamp(t/1000,D.timezone.utc)+D.timedelta(hours=1)).strftime("%m-%d %H:%M")
L=3
for b,ms in (("15m",9e5),("1H",36e5),("4H",144e5)):
    d=g(b);tr=None;H=Lo=None;hb=lb=False;ev=[];
    for i in range(2*L,len(d)):
        p=i-L; w=d[p-L:p+L+1]
        if d[p][2]==max(x[2] for x in w): H=(d[p][2],d[p][0]);hb=False
        if d[p][3]==min(x[3] for x in w): Lo=(d[p][3],d[p][0]);lb=False
        c=d[i][4]
        if H and not hb and c>H[0]: ev.append((hu(d[i][0]+ms),"CHoCH↑" if tr=="dn" else "BOS↑",H[0]));tr="up";hb=True
        if Lo and not lb and c<Lo[0]: ev.append((hu(d[i][0]+ms),"CHoCH↓" if tr=="up" else "BOS↓",Lo[0]));tr="dn";lb=True
    print(b,"trend",tr,"| utolsó swing-csúcs",H[0],hu(H[1]),"| swing-mély",Lo[0],hu(Lo[1]))
    for e in ev[-6:]: print("   zárás",*e)
