"""Chord length is scoring truth, excluded from the change indicator."""
from passive import *
def check():
    quiet=pd.read_csv(OUT/'quiet-slots.csv')
    rows=[]
    for key in ['sw','nw','walk','circle','still','robot']:
        f=table_for(key)
        times=np.arange(int(f.t.max())+1)
        loc=np.stack([np.interp(times,f.t,f[k]) for k in ['x','y']],axis=-1)
        d=norm(np.diff(loc,axis=0))
        a=quiet[quiet.key==key].sort_values('sec').copy()
        assert np.array_equal(a.sec.to_numpy(),times[:-1])
        a['chord']=d
        a['band']=pd.cut(a.chord,[-np.inf,.02,.05,.10,.20,.35,.50,np.inf],labels=['0-20','20-50','50-100','100-200','200-350','350-500','500+'])
        rows.append(a)
        print(key,'seconds',len(a),'median chord mm',np.median(d)*1000,'over 20 mm',(d>.02).sum())
    a=pd.concat(rows,ignore_index=True)
    g=a.groupby(['key','band'],observed=True).agg(slots=('sec','size'),available=('eligible','sum'),
        marked=('decorrelation_alarm','sum'),median_chord_m=('chord','median'),median_score=('decorrelation','median'))
    g.to_csv(OUT/'speed.csv',float_format='%.12g')
    print(g.loc[['walk','robot']])
    for k,p in pd.read_csv(OUT/'robot-circle.csv').groupby('assumed_z'):
        print('Robot control',k,'coverage',p.error.count(),len(p),'median P95',p.error.quantile([.5,.95]).values)
if __name__=='__main__':check()
