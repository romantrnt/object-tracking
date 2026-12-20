"""Control parser and geometry conditioning for the public static data."""
import csv,subprocess as sp,math
import pandas as pd,numpy as np
from common import RUN,folder,norm,unit
from cttc import DATA,setup,SITES
def audit():
    checks,P,sites=setup()
    out=folder('radio-data')
    # A second path groups by timestamps using Python csv and an independent RAR reader.
    direct={}
    for p in sorted(DATA.glob('*.rar')):
        buf=sp.check_output(['unrar','p','-inul',str(p)],timeout=12)
        for row in csv.reader(buf.decode().splitlines()):
            if not row:continue
            key=(row[0],row[1])
            if int(row[4])==1:
                assert key not in direct
                a,b,z=map(float,row[7:10])
                direct[key]=[p.name,int(row[3]),1000*math.hypot(a-P[0],b-P[1]) if int(row[3]) else None,
                    1000*math.dist((a,b,z),P) if int(row[3]) else None,1]
            else:direct[key][-1]+=1
    e=pd.read_csv(out/'epochs.csv')
    assert len(direct)==len(e)
    dp=np.array([direct[(date,t)][1:] for date,t in zip(e.date,e.time)],float)
    np.testing.assert_allclose(dp,e[['valid','xy_mm','xyz_mm','n']].values,atol=.0001,rtol=1e-7,equal_nan=True)
    print('Second reader verified distinct events and errors',len(direct))
    records=[]
    for key,labels in SITES.items():
        a=np.stack([sites[k] for k in labels.split()])
        V=unit(P-a)
        s=np.linalg.svd(V,compute_uv=False)
        # Unit-variance independent one-way distance observations. Fixed known height control.
        plane=np.linalg.svd(V[:,:2],compute_uv=False)
        records.append(dict(scenario=key,sites=labels,n=len(a),smallest=s[-1],
            rank=int(np.linalg.matrix_rank(V)),xy_dop=norm(1/plane),xyz_dop=norm(1/s) if s[-1]>1e-10 else np.nan,
            z_fraction=(np.linalg.norm(V[:,2])/np.sqrt(len(V)))))
    g=pd.DataFrame(records)
    g.to_csv(out/'geometry.csv',index=False)
    print(g.round(4).to_string(index=False))
    groups=[]
    for (k,date),sub in e.groupby(['scenario','date']):
        groups.append(dict(scenario=k,date=date,files=sub.file.nunique(),n=len(sub),valid=int(sub.valid.sum()),
            xyz_median_mm=sub.xyz_mm.median(),xy_median_mm=sub.xy_mm.median(),range_excess_mm=sub.mean_excess_mm.median(),
            fraction_within20_xyz=(sub.xyz_mm<=20).mean(),fraction_within20_xy=(sub.xy_mm<=20).mean()))
    pd.DataFrame(groups).to_csv(out/'by-date.csv',index=False)
    # Quality is ordinal. Use all valid outputs with a present score, including failures.
    q=e[(e.valid==1)&e.q.notna()].copy()
    x=q.groupby(['scenario','q']).agg(n=('q','size'),xy_mm=('xy_mm','median'),xyz_mm=('xyz_mm','median'))
    x.to_csv(out/'by-quality.csv')
    good=q.query('q>=90')
    print('q>=90 epochs',len(good),'XYZ20',(good.xyz_mm<=20).sum(),'XY20',(good.xy_mm<=20).sum(),
        'min_xy_mm',good.xy_mm.min(),'A3 min xy',good.query('scenario=="A3"').xy_mm.min())
    assert len(e)==95915 and len(good)==19465 and not (good.xy_mm<=20).any()
if __name__=='__main__':audit()
