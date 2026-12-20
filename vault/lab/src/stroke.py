"""Source drawing surface controls, a causal endpoint metric and an offline stroke export."""
from plates import *
from common import TIP,norm,get,hit,dump,folder
def filter_points(P,t,strength):
    # The UI adapts the cutoff using speed in normalized display coordinates per second.
    if strength==0:return P.copy()
    sm=strength/100
    y=P.copy();velocity=np.zeros(2)
    for i in range(1,len(y)):
        h=max(.002,t[i]-t[i-1])
        velocity+=h/(h+1/(2*np.pi))*((P[i]-P[i-1])/h-velocity)
        f=.6+17*(1-sm)**3+3*(1-sm)*norm(velocity)
        y[i]=y[i-1]+h/(h+1/(2*np.pi*f))*(P[i]-y[i-1])
    return y
def controls(P):
    # Tangent at an endpoint uses the endpoint itself as the missing neighbour.
    a=np.vstack([P[0],P[:-1]]);b=np.vstack([P[1:],P[-1]])
    tangent=(b-a)/6.
    return np.stack([P[:-1],P[:-1]+tangent[:-1],P[1:]-tangent[1:],P[1:]],axis=1)
def reference(d):
    i=np.arange(148)
    example=np.c_[.045+.91*i/147,.5+.29*np.sin(.088*i)+.057*np.sin(3.74*i)+.027*np.cos(1.55*i)]
    worst={}
    for strength,v in d['controls'].items():
        out=filter_points(example,.013*i,float(strength))*[d['width'],d['height']]
        test=controls(out)[:,1:].reshape(-1,6)
        np.testing.assert_allclose(test,v,rtol=0,atol=1e-9)
        worst[strength]=np.max(abs(test-v))
    return worst
def render(out,f,gold,rows,hits,table):
    fig,(a,b)=two(w=(1.17,1),h=4.0)
    head(a,'A.  Output permitted by the receiver')
    a.plot(gold[1:421,0],gold[1:421,1],color=MUTED,lw=1,ls='--',label='Requested')
    for index,u in enumerate(hits):
        a.plot(*u.T,color=IR,lw=2.15,label='Drawn' if index==0 else None)
        a.scatter(*u[0],s=36,color=BAD,zorder=5,label='Start' if index==0 else None)
        a.text(u[0,0]+.04,u[0,1]+.036,str(index+1),color=BAD,fontsize=11)
    a.set(xlabel='Wall X (m)',ylabel='Wall Z (m)',ylim=(.64,2.94),xlim=(2.4,7.7))
    a.legend(loc='upper center',ncol=3,fontsize=10.3,columnspacing=1)
    head(b,'B.  Endpoint at display time')
    for key,c,name in [('hold',IMU,'Hold'),('forecast',IR,'Predict 30 ms')]:
        s=table[table.source==key]
        b.plot(s.strength,s.p95_mm,marker='o',ms=4,color=c,label=name)
    b.axvline(58,color=MUTED,lw=1,ls=':')
    b.axhline(20,color=BAD,lw=1,ls=':')
    b.set(xlim=(-4,104),yscale='log',xticks=[0,20,40,58,80,100],xlabel='Smoothing slider (%)',ylabel='P95 error (mm)')
    b.legend(loc='upper left')
    save(fig,'stroke')
def run():
    out=folder('output')
    pad=get(out/'pad.json')
    worst=reference(pad)
    data=array('raw/chain_truth')
    gt=hit(data['p']+data['r']@TIP,data['r'][...,1])
    f=csv('chain/visible')
    future=gt[4:424]
    eval_mask=f.time_ms.values>=500
    rows=[];traces={}
    for key,a in [('hold','wall_m_'),('forecast','forecast_m_')]:
        v=f[[a+'u',a+'v']].values
        check=norm(v-future)*1000
        np.testing.assert_allclose(check,f['hold30_mm' if key=='hold' else 'predict30_mm'],atol=1e-8,rtol=0)
        for strength in sorted({0,1,5,10,20,30,40,50,58,60,70,80,85,90,100}):
            z=filter_points(v/[10.,3.],f.time_ms.values/1000,strength)*[10.,3.]
            e=norm(z-future)*1000
            d2=1000*norm(np.diff(z[eval_mask],n=2,axis=0))
            rows.append([key,strength,eval_mask.sum(),np.percentile(e[eval_mask],95),max(e[eval_mask]),np.sqrt(np.mean(d2**2))])
            traces[key+'_'+str(strength)]=z
    table=pd.DataFrame(rows,columns='source strength frames p95_mm peak_mm rms_d2_mm'.split())
    table.to_csv(out/'display.csv',index=False)
    np.savez_compressed(out/'display.npz',**traces,truth30_m=future,ms=f.time_ms)
    rows=[];hits=[];receiver=csv('output/receiver')
    for key,df in receiver[receiver.segment>0].groupby('segment'):
        P=df[['wall_x_m','wall_z_m']].to_numpy()
        hits.append(P)
        assert (np.diff(df['index'])==1).all()
        # Completed curves can use the next point. No curve is scored as an online publication.
        curves=controls(P)
        for j,C in enumerate(curves):
            rows.append([key,df['index'].iloc[j],df['index'].iloc[j+1],*C.ravel()])
    pd.DataFrame(rows,columns='segment from_tick to_tick x0 z0 x1 z1 x2 z2 x3 z3'.split()).to_csv(out/'curves.csv',index=False)
    assert len(rows)==len(receiver[receiver.segment>0])-len(hits)
    render(out,f,gt,rows,hits,table)
    dump(out/'display-check.json',dict(pad_worst_px=worst,source_paths=5,controls=147*6*5,segments=len(hits),
        curves=len(rows),delay_ms=30,score='P95 of endpoint error in mm on visible draw 0 from 500 through 4200 ms vs truth 30 ms later',
        smoothness='RMS magnitude of second spatial differences of predicted endpoints on a 10 ms grid, in mm. Motion is included.',
        projection='Normalize XZ by the width and height of the wall to reproduce the speed input in the pad.'))
    print(worst)
    print(table[table.strength.isin([0,1,25,58,85,100])].round(4).to_string(index=False))
if __name__=='__main__':run()
