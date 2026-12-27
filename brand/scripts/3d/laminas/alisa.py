"""alisa.py malla.npz pieza [sufijo] : desdobla caras del remallado alisando solo esa zona (escribe q_pieza.npz)"""
import sys,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
M=np.load(sys.argv[1]); k=sys.argv[2]; s=sys.argv[3] if len(sys.argv)>3 else ''; T=M[k+'_v'][M[k+'_t']]; t=cKDTree(T.mean(1)); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
q=np.load(f'q_{k}{s}.npz'); V,F=q['v'].copy(),q['f']; assert (F[:,3]>=0).all(); n=len(V); a=np.r_[F.ravel(),np.roll(F,-1,1).ravel()]; b=np.r_[np.roll(F,-1,1).ravel(),F.ravel()]; A=coo_matrix((np.ones(len(a)),(a,b)),(n,n)).tocsr(); A.data[:]=1; g=np.asarray(A.sum(1)).ravel()
sg=None
def malas():
    global sg
    m=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); m/=np.maximum(np.linalg.norm(m,axis=1),1e-9)[:,None]; d=(m*N[t.query(V[F].mean(1))[1]]).sum(1); sg=sg or np.sign(np.median(d)); return d*sg<.3
O=V.copy(); h=[int(malas().sum())]
mejor=(h[0],V.copy())
for an in (0,1,2):
  for pasos in (2,4,8,15,30):
    V=mejor[1].copy(); b=malas()
    if not b.any(): break
    z=np.zeros(n); z[F[b].ravel()]=1
    for _ in range(an): z=np.maximum(z,(A@z>0)*1.)
    for _ in range(pasos): V=np.where(z[:,None]>0,V*.5+.5*(A@V)/g[:,None],V)
    c=int(malas().sum())
    if c<mejor[0] and np.linalg.norm(V-O,axis=1).max()<12: mejor=(c,V.copy()); h.append(c)
V=mejor[1]
np.savez(f'q_{k}.npz',v=V,f=F); print(k,s,'dobladas',h,'movido max',round(float(np.linalg.norm(V-O,axis=1).max()),1),'u')
