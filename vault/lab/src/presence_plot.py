from plates import *
from matplotlib.patches import Patch
def main():
    d=csv('wifi/presence-decisions')
    f=csv('wifi/presence-bins')
    tab=[]
    for (a,b,m),data in d[d.session!=3].groupby(['train','session','method']):
        v=data.sort_values('second')
        truth=v.label.to_numpy()
        p=v.pred.to_numpy()
        for k in range(len(v)):
            tab.append(dict(train=a,target=b,method=m,rotated_slots=k,n=len(v),accuracy=np.mean(np.roll(p,k)==truth)))
    r=pd.DataFrame(tab)
    r.to_csv(folder('wifi')/'presence-shift.csv',index=False,float_format='%.12g')
    print(r.groupby('method').accuracy.agg(['min','mean','median','max']).round(3))
    fig,(left,right)=two(w=(1.5,1),h=4.08)
    head(left,'A.  Can a clock solve the task?')
    labels=dict(empty=IR,present=LH,moving=IMU)
    def paint(ax,s,y):
        for label,c in labels.items():
            v=s[s==label].index.to_numpy()
            if len(v):
                starts=np.r_[0,1+np.flatnonzero(np.diff(v)!=1)]
                for q in np.split(v,starts[1:]):
                    ax.add_patch(Rectangle((q[0],y-.28),q[-1]+1-q[0],.56,color=c,lw=0))
    for j in [1,2]:
        a=f[f.session==j].set_index('second')
        paint(left,a.label,j-1)
    for j,m in enumerate(['schedule','dynamics','shape','rssi']):
        a=d[(d.session==2)&(d.method==m)].set_index('second')
        paint(left,a.pred,j+2)
    left.grid(False);left.axhline(1.5,color=RULE,lw=1)
    left.set(xlim=(0,492),ylim=(5.6,-1.45),xticks=[0,100,200,300,400],yticks=range(6),
        yticklabels=['Label 1','Label 2','Time only','Variation','Shape','RSSI'],xlabel='Session time (s)')
    left.legend(handles=[Patch(color=c,label=q) for q,c in zip(['Empty','Still','Moving'],labels.values())],
        ncol=3,loc='upper center',handlelength=1.15,fontsize=11)
    head(right,'B.  Empty or occupied?')
    q=csv('wifi/presence-scores').query("method=='dynamics' & target!=3")
    points=['fpr','still_as_occupied','move_as_occupied']
    for i,row in enumerate(q.itertuples()):
        right.bar(np.arange(3)+.18*(2*i-1),100*np.array([getattr(row,k) for k in points]),width=.34,
                color=[IR,UWB][i],label=f'Test {row.target}')
    right.set(xticks=range(3),xticklabels=['Empty','Still','Moving'],xlabel='Recorded condition',
          ylabel='Predicted occupied (%)',ylim=(0,125),yticks=[0,25,50,75,100])
    right.legend(loc='upper center',ncol=2,fontsize=11)
    save(fig,'presence-time')
if __name__=='__main__':main()
