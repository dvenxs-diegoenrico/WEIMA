# camara.py modelo.blend : que giro, altura y escala de camara explica mejor cada silueta de la lamina (cuerpo solo: sin cabeza; y completo)
import bpy,sys,numpy as np,cv2,itertools; sys.path.insert(0,'.'); import espalda
from concurrent.futures import ProcessPoolExecutor
def carga(b):
    bpy.ops.wm.open_mainfile(filepath=b); R={}
    for e in (0,1):
        P=[]
        for o in bpy.data.objects:
            if o.type!='MESH': continue
            kb=o.data.shape_keys.key_blocks if o.data.shape_keys else None; n=len(o.data.vertices); c=np.empty(n*3,np.float32)
            (kb['Espalda'].data if kb and e else o.data.vertices).foreach_get('co',c); c=c.reshape(-1,3); q=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',q); mw=np.array(o.matrix_world); c=c@mw[:3,:3].T+mw[:3,3]
            if len(q)%4==0: Q=c[q.reshape(-1,4)]; P+= [c]+[ (Q*np.array(w)[None,:,None]).sum(1) for w in ((.25,)*4,(.5,.5,0,0),(0,.5,.5,0),(0,0,.5,.5),(.5,0,0,.5),(.56,.19,.06,.19),(.19,.56,.19,.06),(.06,.19,.56,.19),(.19,.06,.19,.56))]
            else: P.append(c)
        R[e]=np.concatenate(P)
    return R
def sil(P,a,el,esc=1.):
    t,e=np.radians(a),np.radians(el); d=np.array([-np.sin(t)*np.cos(e),-np.cos(t)*np.cos(e),np.sin(e)]); r=np.array([np.cos(t),-np.sin(t),0]); u=np.cross(d,r); u=u if u[2]>0 else -u
    x=P@r*1302/2.77*esc+192; y=490-(P@u)*1302/2.77*esc; m=np.zeros((512,384),np.uint8); i=((x>=0)&(x<384)&(y>=0)&(y<512)); m[y[i].astype(int),x[i].astype(int)]=1; return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
def mejor(m,f,z0,z1):
    b=(0,)
    A,B=np.nonzero(f[z0:z1]),np.nonzero(m); 
    for dy in range(-14,15,2):
        for dx in range(-70,71,2):
            q=np.roll(m,(dy,dx),(0,1))[z0:z1]; g=f[z0:z1]; s=float((q&g).sum()/(q|g).sum()); b=max(b,(s,dx,dy))
    return b
def job(j):
    k,a,el,es=j; f=(cv2.imread(f'../v3/ref/masc_{k}.png',0)>0).astype(np.uint8); m=sil(PP[1 if a>97 else 0],a,el,es); x=mejor(m,f,0,410); y=mejor(m,f,235,410); return k,a,el,es,round(100*x[0],1),x[1:],round(100*y[0],1),y[1:]
if __name__=='__main__':
    PP=carga(sys.argv[1]); J=[(k,a0+da,3,es) for k,a0 in (('000',0),('045',45),('090',90),('135',135),('180',180)) for da in ((-24,-18,-12,-6,0,6,12,18) if a0%90 else (-8,0,8)) for es in (.97,1.)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,J))
    for k in ('000','045','090','135','180'):
        r=[x for x in R if x[0]==k]; print(k,'completo',sorted(r,key=lambda x:-x[4])[:3]); print('    cuerpo ',sorted(r,key=lambda x:-x[6])[:3])
        print('    por giro',{a:max(x[4] for x in r if x[1]==a) for a in sorted({x[1] for x in r})},{a:max(x[6] for x in r if x[1]==a) for a in sorted({x[1] for x in r})})
