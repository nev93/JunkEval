import sys
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix
import ft06_replay as f

def check(H):
    cols=[(i,t) for i in range(f.N) for t in range(H-f.D[i]+1)]
    idx={x:j for j,x in enumerate(cols)}
    size=f.N+30+6*H
    A=lil_matrix((size,len(cols)),dtype=float)
    lo=np.full(size,-np.inf);hi=np.full(size,np.inf)
    row=0
    for i in range(f.N):
        for t in range(H-f.D[i]+1):A[row,idx[i,t]]=1
        lo[row]=hi[row]=1;row+=1
    for i in range(f.N):
        if i%6==5:continue
        for t in range(H-f.D[i]+1):A[row,idx[i,t]]=t+f.D[i]
        for t in range(H-f.D[i+1]+1):A[row,idx[i+1,t]]=-t
        hi[row]=0;row+=1
    for m in range(6):
        for clock in range(H):
            for i in f.MACHINES[m]:
                for t in range(max(0,clock-f.D[i]+1),min(clock,H-f.D[i])+1):
                    A[row,idx[i,t]]=1
            hi[row]=1;row+=1
    res=milp(c=np.zeros(len(cols)), integrality=np.ones(len(cols)),bounds=Bounds(0,1),constraints=LinearConstraint(A.tocsc(),lo,hi),options={'time_limit':60})
    print(H,res.status,res.message,flush=True)
    if res.status==0:
        start=[None]*f.N
        for (i,t),x in zip(cols,res.x):
            if x>.5: assert start[i] is None;start[i]=t
        assert f.validate_schedule(start,H)
    return res.status
assert check(54)==2
assert check(55)==0
