"""dobla.py malla.npz pieza sufijo... : caras dobladas de cada remallado (normal contra la superficie original)"""
import sys,numpy as np
from scipy.spatial import cKDTree
M=np.load(sys.argv[1]); k=sys.argv[2]; T=M[k+'_v'][M[k+'_t']]; t=cKDTree(T.mean(1)); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
for s in sys.argv[3:]:
    s='' if s=='-' else s; q=np.load(f'q_{k}{s}.npz'); V,F=q['v'],q['f']; F=F[F[:,3]>=0]; A=V[F[:,2]]-V[F[:,0]]; B=V[F[:,3]]-V[F[:,1]]; n=np.cross(A,B); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-9)[:,None]; c=V[F].mean(1); d=(n*N[t.query(c)[1]]).sum(1); d*=np.sign(np.median(d)); b=d<.3
    e=np.linalg.norm(V[F]-np.roll(V[F],1,1),axis=2); print(k,s or 'actual','caras',len(F),'dobladas',int(b.sum()),'volteadas',int((d<-.2).sum()),'aspecto>8:',int((e.max(1)/np.maximum(e.min(1),1e-6)>8).sum()),'visibles:',[tuple(int(x) for x in p) for p in c[d<-.2][:8]])
