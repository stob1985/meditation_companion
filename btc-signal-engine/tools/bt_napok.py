# WF4 backteszt (dec. 17.): Chento „szerda = hét közepi fordulat, K–Sze–Cs a legtisztább, H/P kerülendő” – OKX napi 2018–2026. Eredmény: NINCS él.
import requests, pandas as pd, numpy as np, time
rows=[]; after=None
while True:
    p=dict(instId="BTC-USDT",bar="1Dutc",limit=100)
    if after: p["after"]=after
    d=requests.get("https://www.okx.com/api/v5/market/history-candles",params=p,timeout=20).json()["data"]
    if not d: break
    rows+=d; after=d[-1][0]; time.sleep(0.12)
df=pd.DataFrame([[pd.to_datetime(int(r[0]),unit="ms")]+[float(x) for x in r[1:5]] for r in rows],columns=list("tohlc")).sort_values("t").drop_duplicates("t").set_index("t")
df=df[df.index<"2026-12-17"]
print("napok",len(df),df.index[0].date(),"→",df.index[-1].date())
df["r"]=df.c/df.o-1; df["eff"]=(df.c-df.o).abs()/(df.h-df.l); df["rng"]=(df.h-df.l)/df.o; df["dow"]=df.index.dayofweek
# medve: ár a 200 napos SMA alatt
df["bear"]=df.c.shift(1)<df.c.shift(1).rolling(200).mean()
names="H K Sze Cs P Szo V".split()
def tab(x,lab):
    g=x.groupby("dow").agg(n=("r","size"),eff=("eff","mean"),rng=("rng","mean"),absr=("r",lambda s:s.abs().mean()))
    print(lab); print("  "+" | ".join(f"{names[i]}: hatékonyság {g.eff[i]:.2f}, sáv {g.rng[i]*100:.1f}%" for i in g.index))
tab(df,"MIND"); tab(df[df.bear],"MEDVE (200 SMA alatt)"); tab(df[df.index>="2025-10-01"],"2025-10 óta")
# hét közepi fordulat: sign(Sze) vs sign(H+K); és sign(Sze+Cs) vs sign(H+K); alapráta: bármely nap vs előző 2 nap
df["prev2"]=df.c.shift(1)/df.o.shift(2)-1
def rev(x,lab):
    out=[]
    for i in range(7):
        s=x[x.dow==i].dropna(subset=["prev2"])
        out.append(f"{names[i]} {(np.sign(s.r)!=np.sign(s.prev2)).mean()*100:.0f}% (n={len(s)})")
    print(lab,"– a nap iránya ELLENTÉTES az előző 2 napéval:"," · ".join(out))
rev(df,"MIND"); rev(df[df.bear],"MEDVE"); rev(df[df.index>="2025-10-01"],"2025-10 óta")
# Sze+Cs együtt vs H+K
w=df.copy(); w["wk"]=w.index.to_period("W")
res=[]
for wk,g in w.groupby("wk"):
    g=g.set_index("dow")
    if all(k in g.index for k in (0,1,2,3)):
        mt=g.c[1]/g.o[0]-1; wt=g.c[3]/g.o[2]-1; res.append((g.bear.iloc[0], np.sign(mt)!=np.sign(wt), mt, wt))
R=pd.DataFrame(res,columns=["bear","rev","mt","wt"])
print(f"Sze+Cs ellentétes a H+K-val: összes {R.rev.mean()*100:.0f}% (n={len(R)}) · medve {R[R.bear].rev.mean()*100:.0f}% (n={R.bear.sum()}) · első fele {R.rev.iloc[:len(R)//2].mean()*100:.0f}% · második fele {R.rev.iloc[len(R)//2:].mean()*100:.0f}%")
# kereskedhető: Sze nyitáskor fade a H+K irányra, Cs zárásig
R["fade"]=-np.sign(R.mt)*R.wt
print(f"fade (Sze nyitás → Cs zárás, a H+K ellen): átlag {R.fade.mean()*100:+.2f}%, nyerő {(R.fade>0).mean()*100:.0f}%, t={R.fade.mean()/R.fade.std()*np.sqrt(len(R)):.2f} · medve {R[R.bear].fade.mean()*100:+.2f}% (t={R[R.bear].fade.mean()/R[R.bear].fade.std()*np.sqrt(R.bear.sum()):.2f})")
