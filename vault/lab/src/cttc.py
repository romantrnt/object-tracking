"""Secondary analysis, A. Moragrega 2022, Zenodo 5996710 v2.0, CC BY 4.0.
Read the publisher-verified XLSX and RAR members in memory and never execute supplied code.
"""
import zipfile,io,hashlib,subprocess as sp,re
import xml.etree.ElementTree as et
import pandas as pd
from common import *
LIB=ROOT/'library'
DATA=LIB/'datasets/UWB-5996710'
# Layouts transcribed from the original figures, independent of the measured ranges.
SITES={'A1':'1c 3 6','A2':'1d 1c 1b 7','A3':'1c 1b 7','A4':'1d 1c 1b 1a',
    'B':'1c 3 5 6','C1':'1d 1c 1b 7','C2':'1d 1c 1b 1a','D':'2 1c 1b 6'}
CONDITION={'A1':'hard','A2':'two hard','A3':'hard','A4':'three hard','B':'LOS','C1':'soft','C2':'soft','D':'LOS'}
def setup():
    doc=get(LIB/'catalog/5996710.json')
    assert doc['metadata']['license']['id']=='cc-by-4.0' and len(doc['files'])==64
    checked={}
    for f in doc['files']:
        key=f['key']
        p=DATA/key if key!='README.pdf' else LIB/'original/Moragrega-README.pdf'
        assert p.stat().st_size==f['size'] and 'md5:'+hashlib.md5(p.read_bytes()).hexdigest()==f['checksum'],p
        checked[key]=sha(p)
    with zipfile.ZipFile(DATA/'Anchor and tag nodes coordinates.xlsx') as z:
        strings=[''.join(x.itertext()) for x in et.fromstring(z.read('xl/sharedStrings.xml'))]
        vals={x.get('r'):strings[int(v.text)] if x.get('t')=='s' else float(v.text)
            for x in et.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//{*}c') for v in x.findall('{*}v') if v.text}
    assert vals['A13']=='FLOOR7' and 'tripod' in vals['A16']
    p=np.array([vals['B13'],vals['C13'],vals['D13']+vals['C15']])
    xyz={vals['A'+str(i)].replace('WALL',''):np.array([vals[k+str(i)] for k in 'BCD']) for i in range(3,13)}
    return checked,p,xyz

def read(p):
    # Each verified release archive has one CSV. Stream stdout, without extracting archive paths.
    info=sp.check_output(['7z','l','-slt',str(p)],text=True)
    sizes=re.findall(r'^Size = (\d+)$',info,re.M)
    if len(sizes)!=1 or int(sizes[0])>4_000_000:raise ValueError(p)
    buf=sp.check_output(['7z','x','-so',str(p)],timeout=10)
    assert len(buf)==int(sizes[0])
    cols='date time n valid neighbour node cm x y z q'.split()
    j=pd.read_csv(io.BytesIO(buf.replace(b'\r',b'')),header=None,names=cols,dtype={'node':str})
    assert not j.drop(columns='q').isna().any().any() and j.valid.isin([0,1]).all(),p
    cut=(j.neighbour==1)
    idx=cut.to_numpy().nonzero()[0]
    assert idx[0]==0 and np.array_equal(np.diff(np.r_[idx,len(j)]),j.n.values[idx]),p
    g=np.cumsum(cut)-1
    assert np.array_equal(j.neighbour,np.arange(1,len(j)+1)-idx[g]),p
    e=j.iloc[idx].reset_index(drop=True)
    for col in 'date time valid n x y z q'.split():
        if col=='q':assert np.array_equal(j.q.values,e.q.values[g],equal_nan=True),p
        else:assert np.array_equal(j[col].values,e[col].values[g]),(p,col)
    times=pd.to_datetime(e.date+' '+e.time,format='%Y/%m/%d %H:%M:%S.%f')
    assert times.is_monotonic_increasing,p
    assert (j.cm>0).all(),p
    e['event']=np.arange(len(e))+1;e['elapsed_s']=(times-times.iloc[0]).dt.total_seconds()
    e['time_to_next_s']=e.elapsed_s.diff().shift(-1)
    return j.assign(event=g+1,m=j.cm*.01),e

def summarize(a):
    ok=a.valid==1
    q=a[ok]
    # Only event rows are in the denominator. No nomination of missing wall-clock requests.
    return dict(files=a.file.nunique(),epochs=len(a),valid=int(ok.sum()),coverage=ok.mean(),
        xy_mm=np.nanmedian(q.xy_mm) if len(q) else np.nan,xyz_mm=q.xyz_mm.median(),
        xyz_p95_mm=q.xyz_mm.quantile(.95),xyz_max_mm=q.xyz_mm.max(),z_signed_mm=q.z_signed_mm.median(),
        within20_xyz=int((q.xyz_mm<=20).sum()),within20_xy=int((q.xy_mm<=20).sum()),within100_xy=int((q.xy_mm<=100).sum()),
        missing_q=int(q.q.isna().sum()),high_q=int((q.q>=90).sum()),high_q_within100_xy=int(((q.q>=90)&(q.xy_mm<=100)).sum()),
        median_q=q.q.median(),range_sum_offset_mm=a.mean_excess_mm.median(),
        range_lower_rms_mm=a.lower_rms_mm.median(),p95_range_lower_rms_mm=a.lower_rms_mm.quantile(.95))
def run():
    check,tag,loc=setup()
    dest=folder('radio-data')
    dump(dest/'provenance.json',dict(source='https://doi.org/10.5281/zenodo.5996710',creator='Ana Moragrega',
        title='Datasets of Indoor UWB Measurements for Ranging and Positioning in Good and Challenging Scenarios, v2.0',
        licence='https://creativecommons.org/licenses/by/4.0/',changes='Recomputed event-level error, availability, quality and assignment-free range diagnostics.',
        reference_tag_m=tag,anchors_m=loc,figures_2_to_5=SITES,table_1=CONDITION,files=check,
        caveat='No mapping is assumed from device IDs to walls. Logged events only. Absolute XYZ uses the tabulated tripod height.'))
    E=[];F=[];L=[]
    for p in sorted(DATA.glob('data_*.rar')):
        name,date,version=p.stem.split('_')[1:]
        scenario=name[8:]
        a=np.stack([loc[k] for k in SITES[scenario].split()])
        d=norm(tag-a)
        j,e=read(p)
        n=len(e);good=e.valid==1
        assert np.all((~good)|e.q.isna()|e.q.between(0,100))
        e['file']=p.name;e['scenario']=scenario
        e['assigned_date']=date;e['rep']=int(version[1:])
        e['condition']=CONDITION[scenario]
        e.loc[~good,['x','y','z','q']]=np.nan
        err=1000*(e[['x','y','z']].values-tag)
        e['xy_mm']=norm(err[:,:2]);e['z_signed_mm']=err[:,2];e['xyz_mm']=norm(err)
        # Missing links stay in the positioning table but do not enter full-set range comparisons.
        counts=j.groupby('event').node.nunique()
        full=(e.n.values==len(d))&(counts.values==len(d))
        v=j[j.event.isin(e.event[full])].m.values.reshape(-1,len(d))
        residual=1000*(np.sort(v,axis=1)-np.sort(d))
        e['full_set']=full
        e.loc[full,'lower_rms_mm']=norm(residual)/np.sqrt(len(d))
        e.loc[full,'mean_excess_mm']=residual.mean(1)
        F.append(dict(file=p.name,scenario=scenario,n_rows=len(j),full_sets=int(full.sum()),elapsed_s=e.elapsed_s.iloc[-1],
            max_interval_s=e.time_to_next_s.max(),same_timestamp=int((e.time_to_next_s==0).sum()),**summarize(e)))
        for key,df in j.groupby('node'):
            L.append(dict(file=p.name,scenario=scenario,node=key,n=len(df),mean_m=df.m.mean(),median_m=df.m.median(),sd_m=df.m.std()))
        E.append(e.drop(columns=['neighbour','node','cm']))
    q=pd.concat(E,ignore_index=True)
    q.to_csv(dest/'epochs.csv',index=False,float_format='%.8g')
    files=pd.DataFrame(F)
    files.to_csv(dest/'by-file.csv',index=False)
    pd.DataFrame(L).to_csv(dest/'links.csv',index=False)
    stats=pd.DataFrame([dict(scenario=s,**summarize(g)) for s,g in q.groupby('scenario')])
    stats.to_csv(dest/'by-setup.csv',index=False)
    bins=[]
    for group,rows in [('all',q),*list(q.groupby('scenario'))]:
        for k in [0,50,70,80,90,95,99,100]:
            selected=(rows.valid==1)&(rows.q>=k)
            z=rows[selected]
            bins.append(dict(scenario=group,threshold=k,logged=len(rows),emitted=len(z),fraction=selected.mean(),
                success20=int((z.xyz_mm<=20).sum()),success100_xy=int((z.xy_mm<=100).sum()),median_xy_mm=z.xy_mm.median(),p95_xyz_mm=z.xyz_mm.quantile(.95)))
    pd.DataFrame(bins).to_csv(dest/'quality.csv',index=False)
    print(stats.round(3).to_string(index=False))
    print('Reference',tag,'Ranges',files.n_rows.sum(),'Captures',len(q),'Valid',q.valid.sum(),'Full sets',q.full_set.sum(),'Repeated timestamps',files.same_timestamp.sum())
    assert len(files)==62 and len(stats)==8 and q.valid.sum()==q.xyz_mm.notna().sum()
if __name__=='__main__':run()
