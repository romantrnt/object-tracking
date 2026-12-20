"""Control for the effect of the pose solver under the same distribution of grip positions."""
from plates import *
from camera import fixtures,triangulate,rigid
from pixels import lens_models,optimize
from common import norm,hit,TIP,folder
def run():
    out=folder('abi')
    g=csv('abi/grip-results')
    d=array('camera/centroids')
    t,p,r,ax,l,lights,los=fixtures()
    cams=lens_models()
    x,good=triangulate(d['uv_px'],d['visible'],cams)
    truth=p+r@TIP
    w=hit(truth,r[...,1])
    records=[];traces={}
    for mask in g['mask'].unique():
        free=(mask&(1<<np.arange(8)))>0
        c,U,_,ok=rigid(x,good&free,l)
        if not ok.any():
            records.append([mask,0,0,0,np.nan,np.nan,np.nan])
            continue
        fit,R,cost,cond=optimize(d['uv_px'][ok],d['visible'][ok]&free[None,:,None],l,cams,c[ok],U[ok])
        tip=fit+R@TIP
        e=norm(tip-truth[ok])*1000;f=norm(hit(tip,R[...,1])-w[ok])*1000
        assert np.isfinite(f).all()
        records.append([mask,ok.sum(),(e<=20).sum(),(f<=20).sum(),np.percentile(e,95),np.percentile(f,95),np.median(cond)])
        q=np.full((len(t),4),np.nan)
        q[ok]=np.c_[e,f,cost[:,-1],cond]
        traces[str(mask)]=q
    df=pd.DataFrame(records,columns='mask direct_pose direct_tip_20 direct_wall_20 direct_tip95 direct_wall95 condition'.split())
    joined=g.merge(df,how='left',on='mask',validate='many_to_one')
    np.testing.assert_array_equal(joined.pose,joined.direct_pose)
    joined.to_csv(out/'grip-direct.csv',index=False)
    np.savez_compressed(out/'grip-pixels.npz',time_s=t,**traces)
    for n,df in joined.groupby('installed'):
        print(n,'LEDs · valid',int(df.direct_pose.sum()),'tip pass',int(df.direct_tip_20.sum()),'wall pass',int(df.direct_wall_20.sum()),
            'wall count better',sum(df.direct_wall_20>df.wall_20),'worse',sum(df.direct_wall_20<df.wall_20))
        print(df.loc[df.center_pct.isin([50,69])].round(3).to_string(index=False))
    print('Largest wall P95',joined.direct_wall95.max())
if __name__=='__main__':run()
