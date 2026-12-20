"""Add an independent labelled observation to the camera association decision.
No true trajectories, object table or future capture times enter the association rule.
"""
from dataclasses import replace
from collections import defaultdict,Counter
from scipy.optimize import linear_sum_assignment
import numpy as np
from room import IDS,DT,identify,SYMBOL
class Check:
    def __init__(self,policy,missing=None,sweep_bias=None,exchange=False):
        self.policy=policy;self.missing=missing;self.sweep_bias=sweep_bias;self.exchange=exchange
        self.pending=defaultdict(list);self.recent={}
        self.log=[];self.gate_speed_mps=2.;self.gate_offset_m=.060;self.max_age=6
    def __call__(self,k,exposures,active):
        frames=[];out=[]
        for e in exposures:
            if e.sensor=='camera':
                frames.append(e);continue
            if e.sensor=='sweep':
                if self.missing and self.missing[0]<=k<self.missing[1]:continue
                if self.sweep_bias:
                    e=replace(e,value=(e.value[0]+np.asarray(self.sweep_bias),e.value[1]))
                if self.exchange and 208<=k<341:e=replace(e,endpoint=IDS[1-IDS.index(e.endpoint)])
                self.pending[k+2].append((e,active[e.endpoint]))
            out.append(e)
        for e,v in self.pending.pop(k,[]):
            if active.get(e.endpoint)==v:self.recent[e.endpoint]=(e.tick,e.value[0],v)
        if not frames:return out
        # The physical order of object generation is immaterial to this solver.
        if (k//4)%2:frames.reverse()
        codes=[identify(e.pattern) for e in frames]
        if self.policy=='coded':
            for c,e in zip(codes,frames):
                self.log.append((k,e.key,c,c,'coded',np.nan))
            return out+frames
        refs=[d for d in sorted(active) if d in self.recent and self.recent[d][2]==active[d] and k-self.recent[d][0]<=self.max_age]
        if not refs:
            for c,e in zip(codes,frames):self.log.append((k,e.key,c,None,'no_reference',np.nan))
            return out
        pts=np.stack([e.value[0] for e in frames])
        pred=np.stack([self.recent[d][1] for d in refs])
        D=np.linalg.norm(pts[:,None]-pred[None],axis=-1)
        bound=np.array([self.gate_offset_m+self.gate_speed_mps*DT*(k-self.recent[d][0]) for d in refs])
        good=D<=bound[None,:,None]
        # Each draw is solved separately. Only the estimator is batched, after verifying agreement.
        routes=[];reasons=[]
        for j in range(pts.shape[1]):
            ok=good[:,:,j]
            take=[None]*len(frames);labels=['no_unique_match']*len(frames)
            row,col=linear_sum_assignment(np.where(ok,D[:,:,j],1e3))
            for i,h in zip(row,col):
                if not ok[i,h] or sum(ok[i])!=1 or sum(ok[:,h])!=1:continue
                dest=refs[h];c=codes[i]
                if self.policy=='confirm' and (c!=dest or codes.count(c)!=1):
                    labels[i]='conflict';continue
                if self.policy=='repair' and c and c!=dest:
                    labels[i]='conflict';continue
                if self.policy=='repair' and c and codes.count(c)!=1:
                    labels[i]='duplicate';continue
                take[i]=dest;labels[i]='corroborated' if dest==c else 'matched'
            routes.append(tuple(take));reasons.append(tuple(labels))
        if len(set(routes))>1 or len(set(reasons))>1:raise RuntimeError('Rerun per draw for heterogeneous assignments')
        for i,(e,d) in enumerate(zip(frames,routes[0])):
            self.log.append((k,e.key,codes[i],d,reasons[0][i],float(D[i].min(axis=0).max())))
            if d is not None:out.append(replace(e,pattern=SYMBOL[d]))
        return out
