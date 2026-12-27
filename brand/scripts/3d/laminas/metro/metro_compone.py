"""metro_compone.py carpeta_salida [f0 f1 paso] : compone la toma del metro con las capas de metro_anim.py (carpeta an/).
Empuje lento de camara con paralaje (fondo, Weima y columna crecen distinto), luz del tren que parpadea, resplandor de las lamparas, vineta, grano y cierre con el logotipo."""
import sys,os,math,numpy as np,cv2; from PIL import Image
D=sys.argv[1] if __name__=='__main__' else 'an/_x'; os.makedirs(D,exist_ok=True); A='an/'; BUCLE=os.environ.get('MODO')=='bucle'; TOT=72 if BUCLE else 144; WC=os.environ.get('WCAPA','w_');      # MODO=bucle: 72 cuadros sin empuje, sin entrada ni logotipo, para repetir en el sitio
GAN=float(os.environ.get('GAN','.68'))
def lee(n):
    im=cv2.imread(A+n+'.png',cv2.IMREAD_UNCHANGED).astype(np.float32); im/=65535. if im.dtype==np.float32 and im.max()>300 else 255.; im=im[...,[2,1,0,3]] if im.shape[2]==4 else np.dstack([im[...,::-1],np.ones(im.shape[:2],np.float32)]); return im
lin=lambda c:np.power(np.clip(c,0,1),2.2); srgb=lambda c:np.power(np.clip(c,0,1),1/2.2)
fA=lee('fondoA'); fB=lee('fondoB'); col=lee('columna'); H,W=fA.shape[:2]; LA=lin(fA[...,:3]); LB=lin(fB[...,:3])
hay=lambda n:os.path.exists(A+n+'.png'); _mem={}
def dif(n,base,umbral=.004):      # lo que una capa agrega sobre su base (reflejos), en lineal
    if n not in _mem: _mem[n]=lin(lee(n)[...,:3])-_mem.setdefault(base,lin(lee(base)[...,:3]))-umbral
    return _mem[n]
REFT=hay('reflejo_base'); REFW=hay('wr_base'); KT=float(os.environ.get('REFTREN','.9')); KW=float(os.environ.get('REFWEIMA','.8'))
def parpadeo(f): q=f%12; return max(0,1-.78*math.exp(-((q-6)/1.25)**2))*(.88+.12*math.sin(2*math.pi*f/2.4))
def escala(im,s,cx,cy):      # crece alrededor de un punto (empuje de camara)
    M=np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]); return cv2.warpAffine(im,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def sobre(b,c):      # c con alfa premultiplicada, en lineal
    a=c[...,3:4]; return b*(1-a)+c[...,:3]
def capa(n):
    c=lee(n); c[...,:3]=lin(c[...,:3])*1.; return c      # Blender guarda alfa recta en PNG: se premultiplica abajo
def pre(c): c=c.copy(); c[...,:3]*=c[...,3:4]; return c
logo=cv2.imread('mg/as/logo-crema.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255.; logo=logo[...,[2,1,0,3]]
ease=lambda t:(lambda k:k*k*(3-2*k))(min(1,max(0,t))); rs=np.random.default_rng(1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vin=1-.42*np.clip(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.78))**2,0,1)[...,None]
def cuadro(F,e=None,wc=None,ciclo=72,entre=None,limpio=False,gan=None):
    """e: avance del empuje 0..1; wc: prefijo de la capa del personaje; entre(b,sw,cx,cy): dibuja graficos dentro de la escena, detras de Weima; limpio: sin entrada ni logotipo"""
    e=(.5 if BUCLE else ease(F/(TOT-1))*.5+.5*F/(TOT-1)) if e is None else e; sf=1+.045*e; sw=1+.075*e; sc_=1+.16*e; cx,cy=W*.50,H*.60
    b=LA+LB*parpadeo(F)*float(os.environ.get('TRENLUZ','.42')); b=b+(np.clip(dif(f'reflejo_{F%12:02d}','reflejo_base'),0,None)*KT if REFT else 0); tr=pre(capa(f'tren_{F%12:02d}')); b=sobre(b,tr); b=escala(b,sf,cx,cy)
    b=entre(b,sw,cx,cy) if entre else b; pr={'w_':'wr','b_':'br'}.get(wc or WC); b=np.clip(b+escala(np.clip(dif(f'{pr}_{F%ciclo:03d}',pr+'_base',0),-.25,1)*KW,sw,cx,cy),0,None) if pr and hay(pr+'_base') and hay(f'{pr}_{F%ciclo:03d}') else b; w=capa(f'{wc or WC}{F%ciclo:03d}'); g=w[...,:3]; lu=g.mean(-1,keepdims=True); g=np.power(np.clip(lu+(g-lu)*1.25,0,None),1.22)*(gan or GAN); g=g*.955+np.array((.16,.17,.19),np.float32)*.045; w[...,:3]=g; al=w[...,3]; som=(lu[...,0]<.004)&(al<.97); cuerpo=np.where(som,0,al); pie=cuerpo.copy(); pie[:int(H*.80)]=0; con=cv2.GaussianBlur(np.roll(pie,int(H*.008),0),(0,0),W/140,sigmaY=H/190)*.9; con=np.maximum(con,cv2.GaussianBlur(np.roll(pie,int(H*.012),0),(0,0),W/45,sigmaY=H/110)*.55)      # contacto bajo los tenis
    sh=np.where(som,np.clip(np.maximum(al*float(os.environ.get('SOMBRA','3.4')),con),0,.8),0).astype(np.float32); sh=np.where(som,sh,cv2.dilate(sh,np.ones((3,3),np.uint8),iterations=3)); sm=np.zeros_like(w); sm[...,3]=sh; w[...,3]=np.where(som,0,al); w=pre(w); h=pre(capa(f'h_{F%72:03d}')); b=sobre(b,escala(sm,sw,cx,cy)); b=sobre(b,escala(w,sw,cx,cy)); b=sobre(b,escala(h,sw,cx,cy)); c=pre(np.dstack([lin(col[...,:3]),col[...,3]])); b=sobre(b,escala(c,sc_,0,H))
    # resplandor: lo muy claro se abre un poco
    br=np.clip(b-.82,0,None); br=cv2.GaussianBlur(br,(0,0),W/90)+.6*cv2.GaussianBlur(br,(0,0),W/28); b=b+.55*br
    b=b*vin; o=srgb(b); o=o*1.04-.012; o+=rs.normal(0,.012,(H,W,1)).astype(np.float32)      # grano parejo en los tres canales
    if BUCLE or limpio: return (np.clip(o,0,1)*255+.5).astype(np.uint8)
    if F>=TOT-44:      # cierre: el anden baja de luz y entra el logotipo
        k=ease((F-(TOT-44))/10); o=o*(1-.38*k); t=(F-(TOT-40))/9
        if t>0:
            t=min(1,t); s_=(1+1.9*(t-1)**3+.9*(t-1)**2)*W*.42/logo.shape[1]; lg=cv2.resize(logo,None,fx=max(s_,.01),fy=max(s_,.01),interpolation=cv2.INTER_AREA); x0=int(W*.5-lg.shape[1]/2); y0=int(H*.20-lg.shape[0]/2); x1=x0+lg.shape[1]; y1=y0+lg.shape[0]
            if x0>=0 and y0>=0 and x1<=W and y1<=H: a=lg[...,3:4]; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-a)+lg[...,:3]*a
    if F<5: k=ease((F+1)/6); x=int(W*k); o[:,x:]=np.array((16,24,32))/255; o[:,max(0,x-int(W*.05)):x]=np.array((242,235,221))/255      # entrada con banda
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    f0=int(sys.argv[2]) if len(sys.argv)>2 else 0; f1=int(sys.argv[3]) if len(sys.argv)>3 else TOT; pa=int(sys.argv[4]) if len(sys.argv)>4 else 1
    for F in range(f0,f1,pa): Image.fromarray(cuadro(F)).save(f'{D}/m_{F:04d}.png')
    print('cuadros',TOT)
