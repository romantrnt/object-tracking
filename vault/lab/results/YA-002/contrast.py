"""Find full-sensor contrast components without a state, a target location or a registered ID."""
from scan import cv,np,April
import time
def windows(img,limit=120):
    h,w=img.shape
    assert h%4==0 and w%4==0
    coarse=cv.resize(img,(w//2,h//2),interpolation=cv.INTER_AREA)
    m=cv.morphologyEx(coarse,cv.MORPH_GRADIENT,np.ones((5,5),np.uint8))
    _,m=cv.threshold(m,48,255,cv.THRESH_BINARY)
    c,_=cv.findContours(cv.dilate(m,np.ones((5,5),np.uint8)),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
    # Too many proposals or dense texture: keep the original full read.
    if len(c)>limit:return [(0,0,w,h)]
    boxes=[]
    for x,y,b,d in map(cv.boundingRect,c):
        u,v=max(0,x//2*4-12),max(0,y//2*4-12)
        r,s=min(w,((x+b+1)//2)*4+12),min(h,((y+d+1)//2)*4+12)
        j=0
        while j<len(boxes):
            a,e,i,o=boxes[j]
            if max(u,a)<min(i,r) and max(v,e)<min(o,s):
                boxes.pop(j)
                u,v,r,s=min(u,a),min(v,e),max(i,r),max(o,s)
                j=0
            else:j+=1
        boxes.append((u,v,r,s))
    if sum((r-x)*(s-y) for x,y,r,s in boxes)>img.size*.55:return [(0,0,w,h)]
    return sorted(boxes)
def selective(img,det):
    boxes=windows(img)
    rows=[];pixels=0
    for u,v,x,y in boxes:
        block=np.ascontiguousarray(img[v:y,u:x])
        pixels+=block.size
        for code,q,ham,margin in det(block):
            rows.append((code,q+[u,v],ham,margin))
    return rows,pixels,len(boxes)
if __name__=='__main__':
    from independent import render,cases,truth,IDS,phase,refine_one
    from collections import Counter
    g={d:truth(d,shift=phase) for d in IDS}
    a=April(1)
    for case in ['room','drag','soft','jpeg']:
        times=[];areas=[];match=0;count=0
        for k in [2,38,278,330,650]:
            for c in [4,6]:
                img=render(g,c,k,cases[case])
                start=time.perf_counter_ns()
                h,p,n=selective(img,a)
                times.append((time.perf_counter_ns()-start)*1e-6)
                areas.append(p/img.size)
                count+=len(h)
                match+=Counter(x[0] for x in h)==Counter(x[0] for x in a(img))
        print(case,count,match,round(np.mean(areas),5),np.round(np.percentile(times,[50,95]),3),flush=True)
    a.close()
