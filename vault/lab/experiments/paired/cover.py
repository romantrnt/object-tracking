"""Three views of the same DP-001 status stream. Timing is the producer's clock."""
from pathlib import Path
from itertools import groupby
import argparse, gzip, json, hashlib
import numpy as np
from common import ROOT, REPO, RUN, folder
from ink import plt, fm, mpl, INK, MUTED, RULE, TINT, IR, LH, IMU, UWB, DARK
from matplotlib.patches import Rectangle, Circle
from wire import decode
from plates_pair import table

IDS=('OT-17','OT-42')
C=(IR,IMU)
F=427
def sample():
    source=table('DP-001')/'visits-first/poses.jsonl.gz'
    with gzip.open(source,'rb') as f:records=[decode(line) for line in f]
    pair={}
    for d in IDS:
        rows=sorted((r for r in records if r['device_id']==d),key=lambda m:m['pose_us'])
        assert len(rows)==800 and all(10000*i==m['pose_us'] for i,m in enumerate(rows))
        assert rows[F]['status']=='current'
        for m in rows:
            if m['valid']['tip']:
                tip=np.array(m['tip_m'])
                b=np.array(m['axis'])
                w=tip+(10-tip[1])/b[1]*b
                np.testing.assert_allclose(w[[0,2]],m['wall_xz_m'],atol=1e-7)
            else:assert m['wall_xz_m'] is None
        pair[d]=rows
    print('DP-001 / visits-first',len(records),'packets',hashlib.sha256(source.read_bytes()).hexdigest())
    return pair
def draw(pair,lang,out,sc):
    def L(a,b,c):return (a,b,c)[('EN','RU','ZH').index(lang)]
    def fmt(x,n=1):
        a=f'{x:.{n}f}'
        return a.replace('.',',') if lang=='RU' else a
    W,H=1152,522
    fig=plt.figure(figsize=(W/96,H/96),dpi=160,facecolor='white')
    ax=fig.add_axes((0,0,1,1))
    ax.set(xlim=(0,W),ylim=(H,0))
    ax.axis('off')
    def word(x,y,v,n=19,col=INK,align='left',italic=False):
        cn=any('\u3400'<=s<='\u9fff' for s in v)
        font=sc if cn else REPO/'fonts'/('cmunti.ttf' if italic else 'cmunrm.ttf')
        prop=fm.FontProperties(fname=str(font))
        ax.text(x,y,v,ha=align,va='center',fontproperties=prop,size=n*.75*(.91 if cn else 1),color=col,zorder=8)
    def line(points,colour,width=1,alpha=1,z=1,dash=None):
        artist,=ax.plot(*np.array(points).T,color=colour,lw=width*.75,alpha=alpha,zorder=z,solid_capstyle='round',solid_joinstyle='round')
        if dash:artist.set_dashes(dash)
    def circle(p,c,r=5,empty=False):
        ax.add_patch(Circle(p,r,linewidth=1.4,edgecolor=c,facecolor='white' if empty else c,zorder=6))
    def bar(x,y,w,h,c):
        ax.add_patch(Rectangle((x,y),w,h,edgecolor='none',facecolor=c,zorder=2))
    u=L('m','м','米')
    second=L('s','с','秒')
    word(45,35,L('A.   Two rays in room coordinates','А.   Два луча в комнате','A.   室内坐标系中的两条射线'),25)
    word(1106,35,'DP-001    /    '+fmt(F/100,2)+' '+second,20,MUTED,'right')
    word(693,35,L('B.   On the wall','Б.   На стене','B.   墙面轨迹'),25)
    line([(45,59),(1107,59)],RULE)
    line([(655,77),(655,363)],RULE)
    def P(x,y,z):return [414+(x-5)*100+(y-10)*36,173+(x-5)*18-(y-10)*26-(z-1.5)*103]
    def Q(x,z):return [888+211*(x-5),215-211*(z-1.5)]
    for x in np.linspace(3,7,9):
        line([P(x,10,.8),P(x,10,2.2)],RULE,.91)
    for z in np.arange(.8,2.21,.35):
        line([P(3,10,z),P(7,10,z)],RULE,.9)
    line([P(3,10,.8),P(3,10,2.2),P(7,10,2.2),P(7,10,.8),P(3,10,.8)],MUTED,1.05)
    word(59,116,'Y = 10 '+u,20,MUTED)
    line([(164,117),P(3,10,1.5)],MUTED,.9)
    for x in [4.4,4.7,5.,5.3,5.6]:
        line([Q(x,.9),Q(x,2.1)],RULE,.91)
        word(Q(x,0)[0],363,fmt(x),17.3,MUTED,'center')
    for z in [.9,1.2,1.5,1.8,2.1]:
        line([Q(4.4,z),Q(5.6,z)],RULE,.91)
        word(745,Q(5,z)[1],fmt(z),17.3,MUTED,'right')
    word(714,208,'Z, '+u,17,MUTED,'right')
    word(1051,363,'X, '+u,17,MUTED)
    for i,d in enumerate(IDS):
        rows=pair[d]
        col=C[i]
        # Issued current observations only. Never join across an absence, prediction, visit or stroke.
        for key,t in groupby(rows,lambda m:(m['status'],m['visit'],m['stroke'],m['trigger'],m['valid']['wall'])):
            if key[0]!='current' or not all(key[3:]):continue
            vals=list(t)
            for m,n in zip(vals,vals[1:]):
                assert n['seq']==m['seq']+1
                a=m['wall_xz_m'];b=n['wall_xz_m']
                prior=n['pose_us']<=F*10000
                line([Q(*a),Q(*b)],col,2.1 if prior else 1.5,1. if prior else .28,3)
        m=rows[F]
        b,p,w=m['centre_m'],m['tip_m'],m['wall_xz_m']
        h=[w[0],10,w[1]]
        line([P(*p),P(*h)],'white',5,z=3)
        line([P(*p),P(*h)],col,2.4,z=4)
        line([P(*b),P(*p)],INK,9,z=4)
        circle(P(*b),col,6);circle(P(*p),col,3.4)
        for pnt in [P(*h), Q(*w)]:
            circle(pnt,col,7.2,True);circle(pnt,col,2.4)
        word(P(*b)[0],P(*b)[1]+26,d+'   /   '+str(m['visit']),21,col,'center')
        label=1041
        line([(Q(*w)[0]+8,Q(*w)[1]),(1030,Q(*w)[1])],col,1.1,z=4,dash=(2.5,3))
        word(label,Q(*w)[1],d,18,col)
    line([(45,389),(1107,389)],RULE)
    word(45,415,L('C.   Output by device','В.   Выдача по приборам','C.   设备输出'),23)
    for x,c,name in [(405,LH,L('Current','Текущая','当前')),(603,UWB,L('Predicted','Прогноз','预测')),(779,RULE,L('Withheld','Нет позы','暂停输出')),(973,INK,L('Absent','Вне комнаты','离场'))]:
        bar(x,409,22,11,c)
        word(x+30,415,name,18,MUTED)
    def state(m):
        return INK if m['reason']=='absent' else {'current':LH,'predicted':UWB,'unavailable':RULE}[m['status']]
    def T(k):return 145+1.2*k
    for i,d in enumerate(IDS):
        y=445+25*i
        word(45,y+1,d,19.8,C[i])
        at=0
        for col,t in groupby(pair[d],key=state):
            n=len(list(t))
            bar(T(at),y-6,T(at+n)-T(at),13,col)
            at+=n
        assert at==800
    for j in range(9):
        word(T(100*j),498,str(j)+(' '+second if j==8 else ''),17,MUTED,'center')
    line([(T(F),432),(T(F),482)],INK,1.6,1,z=5)
    dest=out/('room-pair-'+lang)
    fig.savefig(dest.with_suffix('.png'),dpi=156)
    # Text outlines and a neutral background keep the plate legible offline.
    svg=dest.with_suffix('.svg')
    fig.savefig(svg,metadata={'Date':None})
    s=svg.read_text()
    css='<style type="text/css">@media (prefers-color-scheme:dark){'
    for light,dark in DARK.items():
        for attr in ['fill','stroke']:
            css+=f'[style*="{attr}: {light}"]{{{attr}:{dark} !important}}'
    svg.write_text(s.replace('</svg>',css+'}</style>\n</svg>'))
    plt.close(fig)
    print(lang,'frame',F,svg.name,svg.stat().st_size)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--font-sc',type=Path)
    args=p.parse_args()
    pair=sample()
    for lang in (['EN','RU','ZH'] if args.font_sc else ['EN','RU']):
        draw(pair,lang,folder('figures'),args.font_sc)
