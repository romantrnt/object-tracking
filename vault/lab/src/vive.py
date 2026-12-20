"""Paired return records in Niehorster, Li & Lappe, 2017, Zenodo v1.0.0.
Uses a pinned public data archive. No code is executed from the archive.
"""
from common import *
from scipy.io import loadmat
from scipy.spatial.distance import pdist,squareform
import h5py,io,zipfile,pandas as pd
LIB=ROOT/'library'
ZIP=LIB/'datasets'/'ViveTestCodeData-v1.0.0.zip'
URA='https://doi.org/10.5281/zenodo.569884'
PAPER='https://doi.org/10.1177/2041669517708205'
def mat(blob):
    if b'MATLAB 7.3' in blob[:100]:
        with h5py.File(io.BytesIO(blob),'r') as f:
            return np.asarray(f['data'],float).T
    return loadmat(io.BytesIO(blob),simplify_cells=True)['data']

def ppt(x):
    # Same chart conventions as the primary study. Position distances are invariant under this change.
    q=np.asarray(x,float).copy()
    q[...,[0,2]]=q[...,[2,0]]*[1,-1]
    q[...,3]=np.where(abs(q[...,3])>90,q[...,3]-180*np.sign(q[...,3]),q[...,3])
    return q

def groups(f):
    def pair(part):
        files=sorted(k for k in f.namelist() if '/data/figure '+part+'/' in k and k.endswith('.mat'))
        assert len(files)==2
        return (mat(f.read(k)) for k in files)
    for key,kind,spacing in [('8','covered',7.45),('9','relocated',7.45),('10','moving',7.45),('11c','moving',5.)]:
        quiet,records=pair(key)
        if key=='9':records=records[1::2] # Only the 10 returns to (3,1) in Fig. 9
        yield key,kind,spacing,'Vive 1',records,quiet
    one,many=pair('12c+13c')
    times=np.array([[v.timeStamp for v in row] for row in many])
    print('Same-trial timestamp span s min/max',np.ptp(times,axis=1).min(),np.ptp(times,axis=1).max())
    for label,p,device in [('12c','vive','Vive 2'),('13c','optical_heading','PPT')]:
        q=np.array([v[p] for v in one],float)
        r=np.array([[getattr(v,p) for v in row] for row in many],float)
        if device=='PPT':r,q=ppt(r),ppt(q)
        yield label,'moving',5.66,device,r,q

def max_group(D,L):
    """Size of largest subset with all distances <= L. Necessary for a ball of radius L/2."""
    def search(ix,k,b):
        while k+len(ix)>b:
            i,*ix=ix
            b=max(b,k+1)
            b=max(b,search([j for j in ix if D[i,j]<=L],k+1,b))
        return b
    return search(list(range(len(D))),0,0)

def evaluate():
    meta=get(LIB/'catalog'/'vive-data.json')
    src=meta['files'][0]
    assert meta['metadata']['license']['id']=='cc-by-4.0' and meta['doi_url']==URA
    assert ZIP.stat().st_size==src['size'] and 'md5:'+hashlib.md5(ZIP.read_bytes()).hexdigest()==src['checksum']
    assert sha(ZIP)=='32fd29e8e53821da64fd5f4c00d15802d3edd3e1d5a5bddcbc7d432d85cc5949'
    out=folder('vive')
    rows=[];summary=[];pairs=[];raw={}
    with zipfile.ZipFile(ZIP) as z:
        for key,kind,spacing,s,r,q in groups(z):
            assert r.shape==(10 if key=='9' else 20,450 if key in ('12c','13c') else 180,6)
            assert q.shape==(5400,6) and np.isfinite(r).all() and np.isfinite(q).all()
            if s!='PPT':assert (r[:,0]!=r[:,33]).any(-1).all()
            raw['f'+key]=r
            raw['base'+key]=q
            v=r.mean(axis=1)
            delta=(v-v.mean(0))*[1000,1000,1000,1,1,1]
            dist=norm(delta[:,:3])
            baseline=1000*norm(q[:,:3]-q[:,:3].mean(0))
            internal=1000*norm(r[:,:,:3]-v[:,None,:3])
            D=squareform(pdist(v[:,:3]))*1000
            lo,hi=np.unravel_index(np.argmax(D),D.shape)
            drop=[np.delete(np.delete(D,l,axis=0),l,axis=1).max()/2 for l in range(len(D))]
            for i,j in zip(*np.triu_indices(len(D),1)):
                pairs.append(dict(fig=key,first=i+1,second=j+1,distance_mm=D[i,j]))
            for i,(dx,dy,dz,yaw,pitch,roll) in enumerate(delta):
                rows.append(dict(fig=key,trial=i+1,mat_index=2*(i+1) if key=='9' else i+1,
                    x_mm=dx,y_mm=dy,z_mm=dz,yaw_deg=yaw,pitch_deg=pitch,roll_deg=roll,offset_mm=dist[i],
                    own_p95_mm=np.percentile(internal[i],95),own_max_mm=internal[i].max()))
            threshold=max_group(D,40)
            summary.append(dict(fig=key,sensor=s,station_m=spacing if s!='PPT' else np.nan,return_mode=kind,
                trials=len(v),frames=r.shape[1],quiet_max_mm=baseline.max(),quiet_p95_mm=np.percentile(baseline,95),
                within_p95_mm=np.percentile(internal,95),median_from_mean_mm=np.median(dist),max_from_mean_mm=max(dist),
                diameter_mm=D.max(),half_mm=D.max()/2,first=lo+1,second=hi+1,
                best_delete_half_mm=min(drop),pair_limit20=threshold,pair_min_misses=len(D)-threshold,
                pitch_span_deg=np.ptp(v[:,4]),roll_span_deg=np.ptp(v[:,5])))
    np.testing.assert_equal(raw['base8'],raw['base9']);np.testing.assert_equal(raw['base8'],raw['base10'])
    S=pd.DataFrame(summary);T=pd.DataFrame(rows);P=pd.DataFrame(pairs)
    pair=P[P.fig=='12c'].merge(P[P.fig=='13c'],on=['first','second'],suffixes=('_vive','_ppt'))
    pair['mismatch_mm']=abs(pair.distance_mm_vive-pair.distance_mm_ppt)
    print(S.round(4).to_string(index=False))
    print(T.query('(fig=="10" and trial==8) or (fig=="11c" and trial in [16,18]) or (fig in ["12c","13c"] and trial in [1,5])').round(4).to_string(index=False))
    print('largest disagreement in a pair',pair.loc[pair.mismatch_mm.idxmax()].to_dict())
    # Check published observations against the original rounded units. Keep discrepancies visible.
    lines=[]
    for fig,i,y,pitch in [('10',8,163,15.8),('11c',16,146,19.3),('11c',18,153,18.6),('12c',1,32,5.2),('12c',5,59,6.3)]:
        a=T[(T.fig==fig)&(T.trial==i)].iloc[0]
        lines.append(dict(fig=fig,trial=i,y_caption_cm=y,y_data_cm=a.y_mm/10,pitch_caption_deg=pitch,pitch_data_deg=a.pitch_deg,
            agree_to_printed_precision=abs(a.y_mm/10-y)<=.5 and abs(a.pitch_deg-pitch)<=.05))
    for name,tab in [('return-trials',T),('summary',S),('pairs',P),('paired',pair),('captions',pd.DataFrame(lines))]:
        tab.to_csv(out/(name+'.csv'),index=False)
    np.savez_compressed(out/'matrices.npz',**raw)
    dump(out/'provenance.json',dict(authors='Niehorster, Li and Lappe',year=2017,archive=URA,paper=PAPER,
        version='v1.0.0',licence='https://creativecommons.org/licenses/by/4.0/',sha256=sha(ZIP),
        raw='Position m, Y vertical, yaw pitch roll in degrees. PPT axes and yaw adjusted for the published chart.',
        changes='Read the original MAT trials. Centre per-acquisition means, compare relative separations, compute compatibility bound and simultaneous distance differences.',
        figure9='Even 1-based trial numbers only. Same stand placement as Figure 8.',
        caveat='No extrinsic correction between instruments. Stand returns are not a calibrated absolute reference.'))
if __name__=='__main__':evaluate()
