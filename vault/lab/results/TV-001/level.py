from grid import *
def prepare(im,mode):
    if mode=='p90':return scale(im,np.percentile(im,90))
    if mode=='raw':return scale(im)
    if mode.startswith('local'):
        window=int(mode.removeprefix('local'))
        # Remove slow illumination changes. No template, board, time or calibration input.
        field=cv.boxFilter(im,cv.CV_32F,(window,window),normalize=True)
        return np.clip(np.rint(im*116./np.maximum(field,256.)),0,255).astype('uint8')
    raise ValueError(mode)
def pilot():
    a=Grid()
    with tarfile.open(RAW/'dataset-calib-cam3_512_16.tar','r') as z:
        index,ticks=read_index(z)
        for mode in ['raw','p90','local23','local35','local51']:
            hits=[]
            for tick in ticks[::17]:
                counts=Counter(h[0] for h in a(prepare(raw(z,index[tick,0]),mode)))
                hits.append(sum(counts[x]==1 for x in range(36)))
            print(mode,len(hits),sum(hits),min(hits),np.median(hits),max(hits),flush=True)
    a.close()
if __name__=='__main__':pilot()
