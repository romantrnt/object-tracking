from plates import *
def surface():
    from matplotlib.colors import LinearSegmentedColormap
    d=np.load(RUN/'surface/hits.npz')
    control=csv('surface/survey-points')
    y=1000*(control.y_m.to_numpy().reshape(7,21)-10.)
    fig,(a,b)=two(w=(1.16,1),h=3.85)
    head(a,'A.  Survey relative to Y = 10 m')
    palette=LinearSegmentedColormap.from_list('depth',['#2b597f','#86afca','#f6f4e9','#dcad73','#9f3c22'])
    image=a.imshow(y,origin='lower',extent=[0,10,0,3],vmin=-110,vmax=110,cmap=palette,interpolation='bilinear',aspect='auto')
    a.grid(False)
    a.scatter(control.x_m,control.z_m,color='#282324',s=3,alpha=.53)
    H=d['reference']
    a.plot(H[:,0],H[:,2],color='#26272b',lw=1.4)
    a.set(xlabel='X (m)',ylabel='Z (m)',xticks=range(0,11,2),yticks=[0,1,2,3])
    cb=fig.colorbar(image,ax=a,location='bottom',fraction=.08,pad=.07,aspect=30,ticks=[-100,-50,0,50,100])
    cb.outline.set_visible(False);cb.set_label('Depth offset (mm)')
    head(b,'B.  Hit error in wall coordinates')
    for k,c,name in [('flat',BAD,'Flat plane'),('survey',IR,'Survey mesh'),('fine',LH,'Dense mesh')]:
        x=np.sort(d[k+'_xz_mm'])
        b.step(x,100*np.arange(1,len(x)+1)/len(x),color=c,label=name)
    b.set_xscale('log')
    b.set(ylim=(0,104),xlim=(1e-4,200),xlabel='XZ error (mm)',ylabel='Hits at or below (%)')
    b.set_xticks([.0001,.001,.01,.1,1,10,100],['0.0001','0.001','0.01','0.1','1','10','100'])
    b.legend(loc='lower center',fontsize=10.8)
    save(fig,'panel')
if __name__=='__main__':surface()
