"""Read sealed local or portable result tables. Do not import the measurement pipeline to plot them."""
from common import ROOT, RUN
from ink import *
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

def source(ref):
    f=ROOT/'runs'/ref
    return f if f.exists() else ROOT/'results'/ref
def df(batch,name):return pd.read_csv(source(batch)/(name+'.csv'))
def head(label,title,sub,stamp='F. Salerno   /   Mendeley Data v2   ·   10.17632/jxww2xj2dr.2   ·   CC BY 4.0    /    Independent analysis'):
    f=plt.figure(figsize=(11.5,6.55))
    f.text(.042,.958,label,fontsize=11,color=MUTED,va='top')
    f.text(.042,.896,title,fontsize=23.4,va='top')
    f.text(.042,.818,sub,fontsize=13.2,va='top',color=MUTED)
    f.text(.042,.025,stamp,fontsize=10.6,color=MUTED)
    return f
def frame():
    f=head('01    /    EXTERNAL DATA     ·     TP-001   +   TF-001','A different frame from the same three touches',
        'Each dot is a complete run of 36 other positions. Below the diagonal, rigid least squares reduced the test error.')
    r=df('TF-001','runs').query('panel=="full36"')
    s=df('TF-001','summary').query('panel=="full36"')
    lim=1+int(r.rms.max())
    for i,(system,c,title) in enumerate([('HoloLens',IR,'A    HoloLens 2  /  planar marker'),('RealSense',UWB,'B    SR305 pair  /  spherical markers')]):
        a=f.add_axes([.103+.484*i,.22,.274,.444])
        tab=r[r.system==system].pivot(index=['operator','run'],columns='method',values='rms')
        g=s[s.system==system].set_index('method')
        a.plot([0,lim],[0,lim],ls=(0,(4,3)),color=MUTED,lw=.85)
        a.grid(axis='both')
        for op,mk in zip([1,2,3],['o','^','s']):
            v=tab.loc[op]
            a.scatter(v.directed3,v.rigid3,color=c,alpha=.74,marker=mk,edgecolors='#ffffff',lw=.6,s=32,label='Block '+str(op),zorder=3)
        a.set_xlim(0,lim);a.set_ylim(0,lim)
        a.set_xlabel('Directed frame, RMS (mm)',labelpad=4);a.set_ylabel('Rigid fit, RMS (mm)',labelpad=4)
        a.set_title(title,loc='left',size=15,pad=13)
        a.set_xticks(range(0,lim+1,2));a.set_yticks(range(0,lim+1,2))
        a.text(.035,.90,'Pooled RMS',transform=a.transAxes,color=MUTED,size=11.4)
        a.text(.035,.78,'%.2f  →  %.2f mm'%(g.loc['directed3','rms'],g.loc['rigid3','rms']),transform=a.transAxes,color=c,size=14.5)
        a.text(.98,.045,'%d / 60 improved'%int((tab.rigid3<tab.directed3).sum()),transform=a.transAxes,color=c,ha='right',size=11.3)
        a.legend(loc='upper left',bbox_to_anchor=(-.016,-.199),ncol=3,fontsize=10.5,handlelength=.8,columnspacing=1.25)
    save(f,'fixture-frame')
def ranks():
    f=head('02    /    REGISTRATION    ·    TG-001','Where a small residual misleads',
        'Four control seats, sixteen different test seats. Every candidate uses the same sixty files per setup.')
    z=df('TG-001','sets')
    g=df('TG-001','summary')
    for i,(system,c,title) in enumerate([('HoloLens',IR,'HoloLens 2'),('RealSense',UWB,'Stereo')]):
        k=z[z.system==system]
        for j,(metric,label) in enumerate([('predicted','Geometry, unit noise'),('fit','Residual on controls (mm)')]):
            a=f.add_axes([.075+.478*j,.452-.30*i,.393,.235])
            bands=np.array_split(k.sort_values(metric).test.to_numpy(),30)
            bounds=np.array_split(k.sort_values(metric)[metric].to_numpy(),30)
            x=np.arange(1,31)
            low,mid,high=np.array([np.quantile(t,[.1,.5,.9]) for t in bands]).T
            a.fill_between(x,low,high,color=c,alpha=.16,lw=0)
            a.plot(x,mid,color=c,lw=1.6)
            a.scatter(x,mid,color=c,s=9,linewidths=0)
            a.set_ylim(1.8,9.25);a.set_xlim(.3,31);a.set_ylabel('RMS (mm)');a.set_yticks([2,4,6,8])
            ticks=[1,8,15,22,30];a.set_xticks(ticks,['%.2f'%np.median(bounds[b-1]) for b in ticks],fontsize=10.5)
            if i==0:a.set_title(('A    ' if not j else 'B    ')+label,loc='left',size=15)
            rho=g[(g.system==system)&(g.score==('predicted' if not j else 'fit residual'))].rho.item()
            a.text(.03,.83,title+'    /    Spearman ρ = %+.2f'%rho,transform=a.transAxes,color=c,size=12.2)
    f.text(.043,.066,'30 equal-count groups in rank order per panel. Ticks mark group medians. Bands span test RMS P10–P90. Ranks use all 4,845 sets.',size=10.6,color=MUTED)
    save(f,'fixture-ranking')
def fixture():
    f=head('03    /    NOMINAL CAD    ·    TC-001   +   TM-001   +   TK-003','A control point needs room for the shaft',
      'The four-point layout with the lowest predicted error includes seat 27. The modelled shaft touches the rim there even at 0°.',
      'CAD   /   F. Salerno   ·   10.17632/jxww2xj2dr.2   ·   CC BY 4.0    /    Open3D projection and clearance model added here.')
    im=np.load(source('TM-001')/'view.npz')
    a=f.add_axes([.025,.10,.455,.635])
    shade=im['shading']
    img=np.stack([shade*.949,shade*.976,shade*1.,255*(shade>0)],axis=-1).astype('u1')
    a.imshow(img);a.set_axis_off()
    for n,text,color in [(27,(1290,825),BAD),(21,(1200,370),LH),(10,(310,80),IR),(9,(928,1087),IR)]:
        x,y=im['centers_px'][n+2]
        assert im['visible'][n+2]
        a.plot(x,y,'o',mec='#ffffff',mew=.85,mfc=color,ms=8)
        a.annotate(str(n),xy=(x,y),xytext=text,fontsize=15.4,color=color,ha='center',va='center',
               arrowprops=dict(arrowstyle='-',color=color,lw=1),annotation_clip=False)
    a.set_xlim(-70,1330);a.set_ylim(1218,-8)
    f.text(.05,.071,'Seat 32 is hidden by the rim in this view.',color=MUTED,size=11.2)
    b=f.add_axes([.55,.316,.405,.344])
    g=df('TK-003','cones').set_index('point')
    for k,(i,c) in enumerate([(9,IR),(10,IR),(32,IR),(27,BAD),(21,LH)]):
        row=g.loc[i]
        b.plot([0,row.low],[4-k]*2,color=c,lw=2)
        b.scatter([row.low],[4-k],s=32,color=c,zorder=5)
        b.text(row.low+1.7,4-k,'%.1f°'%row.low,va='center',fontsize=12.2,color=c)
    b.axvline(10,color=MUTED,ls=(0,(3,3)),lw=.85);b.text(11.5,4.16,'10° test',va='bottom',size=11.3,color=MUTED)
    b.set_ylim(-.62,4.76);b.set_xlim(-.8,71);b.set_yticks(range(5),['21','27','32','10','9'])
    b.set_ylabel('Seat ID');b.set_xlabel('Lower bound on first contact tilt (°)',labelpad=6)
    b.set_title('A single substitution    /    27 → 21',fontsize=15.7,loc='left')
    f.text(.537,.151,'Nominal 1.25 mm shaft and 10 mm grip radii.',fontsize=12.3)
    f.text(.537,.106,'Tilt from the base normal. Any azimuth can limit travel.',fontsize=11.3,color=MUTED)
    f.text(.537,.067,'Nominal dimensions only. All brackets are under 0.242°.',fontsize=11.3,color=MUTED)
    save(f,'fixture-clearance')
def wifi():
    f=head('04    /    WI-FI CHANNELS   ·   SQ-001','Packet order matters in all 32 held-out groups',
        'Each cell holds out a person and a site. Positive values favour MiniRocket on the same trials with 741 packets.',
        'Wen et al.   /   ESP-Fi HAR   ·   CC BY 4.0    ·    2,236 distinct clips    /    Seven activity codes. A clip classifier has no tip or wall output.')
    x=df('SQ-001','cells').query("split=='joint' and packets==741").pivot(index=['site','person'],columns='model',values='accuracy')
    for j,(k,title,c) in enumerate([('tree','A    Change from the tree model',IR),('scrambled','B    Change from shuffled time',LH)]):
        a=f.add_axes([.072+.475*j,.268,.396,.364])
        m=(x.rocket-x[k]).unstack()*100
        for i,row in enumerate(m.values):
            for h,n in enumerate(row):
                col=c if n>0 else BAD if n<0 else MUTED
                a.add_patch(plt.Rectangle((h-.47,i-.47),.94,.94,fc=col,ec='none',alpha=.025+.32*abs(n)/60))
                a.text(h,i,('%+.0f'%n) if abs(n)>.001 else '0',fontsize=12.3,color=INK,ha='center',va='center')
        a.set(xlim=(-.55,7.55),ylim=(3.55,-.55),xticks=range(8),xticklabels=list(m.columns),yticks=range(4),yticklabels=list(m.index))
        a.set_ylabel('Held site');a.set_xlabel('Held participant')
        a.grid(False);a.set_title(title,loc='left',fontsize=15)
        row=df('SQ-001','pairs').query("split=='joint' and packets==741 and right==@k").iloc[0]
        f.text(.074+.475*j,.118,'%d / 32 higher     ·     %+.1f pp    [%+.1f, %+.1f]'%(row.ahead,100*row.equal_cell,100*row.low,100*row.high),color=c,fontsize=13.2)
    f.text(.042,.065,'Accuracy difference in percentage points. Intervals cross resampled sites and participants with predictions held fixed.',fontsize=10.8,color=MUTED)
    save(f,'sequence-order')
if __name__=='__main__':frame();ranks();fixture();wifi()
