"""Verify the printed statistics from independent raw coordinate differences, without fitting a correction."""
from fixture import *
from paper import paper
def run(prefix,folder_name):
    assert re.fullmatch('TP-[A-Za-z0-9-]+',prefix)
    p=base/'runs'/prefix
    s=json.loads((p/'manifest.json').read_bytes())
    for f in ('paper.csv','triples.csv'):assert s[f]==sha((p/f).read_bytes())
    folder=begin(folder_name,input_run=prefix,digest=sha((p/'manifest.json').read_bytes()),precision_mm=.01)
    z=list(csv.DictReader((p/'triples.csv').open()))
    assert len(z)==4320
    records=[]
    for sys,(m,sd,res,U,SS) in paper.items():
        v=np.array([[float(b['d'+c]) for c in 'xyz'] for b in z if b['system']==sys])
        # Release sign for coordinates. Round *each output* independently, including distance.
        obs=np.c_[-v,norm(v,axis=1)].round(2)
        for j,label in enumerate('xyzd'):
            e=obs[:,j]
            a=float(e.mean());s=float(e.std(ddof=1));ss=float(((e-a)**2).sum())
            uc=float(2*np.sqrt(a*a/3+s*s+.002**2+res**2))
            digits=len(str(SS[j]).split('.')[-1])
            assert round(a,4)==m[j] and round(s,4)==sd[j]
            assert round(ss,digits)==SS[j],(ss,SS[j])
            ok=round(uc,3)==U[j]
            # Columns for resolution and u calibration are themselves rounded in the paper.
            delta=5e-4
            low=2*np.sqrt(a*a/3+s*s+(.002-delta)**2+(res-delta)**2)
            high=2*np.sqrt(a*a/3+s*s+(.002+delta)**2+(res+delta)**2)
            print(sys,label,'Table 4 and ANOVA agree',round(uc,6),U[j],ok)
            records.append(dict(system=sys,component=label,mean=a,sd=s,ss=ss,mean_paper=m[j],sd_paper=sd[j],ss_paper=SS[j],
                 u_k2=uc,u_paper=U[j],within_last_digit=ok,low_from_rounded=low,high_from_rounded=high,
                 intervals_overlap=low<=U[j]+delta and high>=U[j]-delta))
    table(folder/'compare.csv',records)
    finish(folder)
if __name__=='__main__':run(*sys.argv[1:])
