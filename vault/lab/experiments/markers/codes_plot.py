"""Counterbalanced decoded coverage. Read only the exposed table, no pose labels enter detection."""
from pathlib import Path
import pandas as pd
import numpy as np
from ink import *
from common import ROOT
def result(key):
    p=ROOT/'runs'/key
    return p if p.exists() else ROOT/'results'/key
def comparison():
    data=pd.read_csv(result('MC-001')/'contrast.csv')
    fig=plt.figure(figsize=(11.5,6.55))
    fig.text(.044,.954,'06     /     MARKER IDENTITY    ·    MC-001',fontsize=11.7,color=MUTED,va='top')
    fig.text(.044,.89,'Two paths, two printed codes',size=23.5,va='top')
    fig.text(.044,.801,'Each code visits both paths. Filled dots show the shared image. Rings show the same instrument alone.',size=13.2,color=MUTED)
    for j,(fam,method,title) in enumerate([('4X4_50','cv-subpix','OpenCV   /   4 × 4, 50'),('APRILTAG_36h11','april-contrast','AprilTag 3   /   36h11')]):
        a=fig.add_axes([.129+j*.476,.252,.333,.396])
        a.set_title(title,loc='left',pad=18)
        a.set_ylim(-.6,3.6);a.set_xlim(-6,206)
        a.set_xticks([0,50,100,150,200]);a.set_xlabel('Decoded in 200 exposures',labelpad=7)
        names=[]
        for row,(d,k) in enumerate([('OT-17',17),('OT-17',42),('OT-42',17),('OT-42',42)]):
            point=data.query('family==@fam and method==@method and device_id==@d and code==@k').iloc[0]
            y=3-row;c=IR if d=='OT-17' else UWB
            a.plot([0,point.joint],[y,y],c=c,lw=2.4)
            a.scatter([point.solo],[y],s=98,edgecolor=c,facecolor='none',lw=1.25,zorder=4)
            a.scatter([point.joint],[y],s=32,c=c,edgecolor='none',zorder=5)
            a.text(max(point.solo,point.joint)+10,y,str(point.joint),color=c,va='center',fontsize=12.5)
            names.append(('Near' if d=='OT-17' else 'Far')+'  /  '+str(k))
        a.set_yticks([3,2,1,0],names);a.grid(True,axis='x',color=RULE,lw=.6);a.grid(False,axis='y')
    fig.text(.044,.075,'60 mm square    ·    900 px focal length    ·    1 ms exposure    ·    Camera at (5, 0, 1.5) m    ·    Synthetic pixels',fontsize=11.8,color=MUTED)
    fig.text(.044,.026,'Each success requires a unique registered ID within 3 px of its projected centre. Marker decoding alone does not give tip accuracy.',fontsize=11.5,color=MUTED)
    save(fig,'label-exchange')
if __name__=='__main__':comparison()
