"""S3 -> C3 external dataset probe. Report firing on action clips, never occupancy accuracy.
Only the signal, receiver ticks, RSSI and quality flags are retained. CC BY 4.0, see esp.py.
"""
from esp import *
def chunks():
    # The pinned archive orders CSV and MAT by the same code sequence.
    paths=sp.check_output(['unrar','lb','-p-',str(ESP)],text=True).splitlines()
    c=[Path(k).stem for k in paths if k.endswith('.csv')]
    m=[Path(k).stem for k in paths if k.endswith('.mat')]
    assert c==m and len(c)==2240
    with sp.Popen(['unrar','p','-p-','-inul',str(ESP),'*.csv'],stdout=sp.PIPE) as p:
        try:
            block=[]
            for line in p.stdout:
                if line.startswith(b'type,seq,') and block:
                    yield b''.join(block);block=[]
                block.append(line)
            if block:yield b''.join(block)
            assert p.wait()==0
        finally:
            if p.poll() is None:p.terminate()
def decode_radio(b):
    x=pd.read_csv(io.BytesIO(b),usecols=['data','rssi','local_timestamp','len','first_word_invalid','rx_state'])
    gaps=int(x.isna().all(axis=1).sum())
    if gaps:
        assert b.splitlines().count(b','*29)==gaps
        x=x.dropna(how='all')
    n=x.data.str.count(',').to_numpy()
    assert np.all(n==103) and x['len'].eq(104).all()
    h=np.fromstring(','.join(s[1:-1] for s in x.data),sep=',',dtype=np.int16)
    assert len(h)==104*len(x) and h.min()>=-128 and h.max()<=127
    m=norm(h.reshape(-1,52,2).astype(float))
    ok=((m**2).sum(axis=1)>0)&x.first_word_invalid.eq(0).to_numpy()&x.rx_state.eq(0).to_numpy()
    return x,m,ok,gaps
def dedup(x):
    # A receiver tick and the exact CSI string and RSSI must all match.
    keep=~x.duplicated(['local_timestamp','data','rssi'],keep='first').to_numpy()
    tick=x.local_timestamp.to_numpy(dtype=np.int64)
    starts=np.flatnonzero(~keep)
    cut=int(starts[0]) if len(starts) else len(tick)
    suffix=not np.any(keep[cut:])
    repeat10=(cut>=10 and len(starts)>0 and suffix and np.array_equal(tick[cut:],tick[cut-10:-10]))
    return keep,cut,suffix,repeat10
def main():
    out=folder('wifi')
    skip=set(pd.read_csv(out/'excluded.csv').case)
    rows=[];slots=[];verified=[]
    for rec,b in zip(records(),chunks(),strict=True):
        s,p,a,k,key,m0,bid=rec
        x,mag,ok,gaps=decode_radio(b)
        delta=np.max(np.abs(mag[:950]-m0))
        assert delta<1.e-9 and ok.all(),(key,delta)
        keep,cut,suffix,rep=dedup(x)
        ndup=sum(~keep)
        i=np.flatnonzero(keep)
        try:t=elapsed(x.local_timestamp.to_numpy()[i])
        except ValueError:
            print('Unresolved',key,flush=True)
            t=np.full(len(i),np.nan)
        m=mag[i]
        prefix=min(950,cut)
        info=dict(case=key,site=s,person=p,code=a,trial=k)
        meta=dict(group='C3',source=key,category=a,zone=s)
        row=dict(**info,matrix_max_abs=delta,n=len(x),unique=len(t),duration_s=t[-1],median_dt_ms=1000*np.median(np.diff(t)),
                gap_ms=1000*np.max(np.diff(t)),blank_rows=gaps,excluded=key in skip,clock_reversals=sum(np.diff(x.local_timestamp)<0),
                duplicate_packets=ndup,first_repeat=cut,suffix=suffix,ten=rep,mat_repeat=sum(~keep[:950]),
                first100=hashlib.sha256(np.rint(m[:100]**2).astype('<i4').tobytes()).hexdigest())
        rows.append(row)
        if key in skip or not np.isfinite(t[-1]):continue
        verified.append({**info,**features(m0[:prefix])})
        for item in windows(t,m,x.rssi.to_numpy()[i],meta,1.):
            slots.append({**info,**{k:v for k,v in item.items() if k not in meta}})
        if len(rows)%200==0:print(len(rows),key,len(slots),flush=True)
    d=pd.DataFrame(rows);f=pd.DataFrame(slots)
    assert len(d)==2240
    d.to_csv(out/'c3-audit.csv',index=False,float_format='%.12g')
    f.to_csv(out/'c3-unique.csv',index=False,float_format='%.12g')
    pd.DataFrame(verified).to_csv(out/'c3-prefix.csv',index=False,float_format='%.12g')
    print(d[['n','unique','duration_s','median_dt_ms','gap_ms','mat_repeat','matrix_max_abs']].agg(['min','median','max','sum']).to_string())
    print(f.groupby('site').available.agg(['sum','size']))
    print('clock reversals',d.clock_reversals.gt(0).sum(),'duplicates',d.duplicate_packets.sum(),'blank lines',d.blank_rows.sum(),'in matrix',d.mat_repeat.gt(0).sum(),'cases',f.case.nunique())
    print(d.groupby(['suffix','ten']).size())
    print('duplicate prefixes',d.first100.duplicated(keep=False).sum())
if __name__=='__main__':main()
