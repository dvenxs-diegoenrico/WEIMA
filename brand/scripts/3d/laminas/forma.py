"""Weima desde cero segun las laminas tecnicas. Unidades de hoja: X lado, D hacia el hocico, Z hacia abajo; 1302 = alto total."""
import numpy as np,sys,time
from scipy.interpolate import PchipInterpolator as Pc
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
from skimage.measure import marching_cubes
from concurrent.futures import ProcessPoolExecutor
# proporcion de la lamina de cuerpo: cabeza 5 % menos profunda (fija en la punta de la nariz), oreja mas angosta y adelantada
CAB=('cabeza','ojos','nariz','pestana','capucha'); KC=.95; KO=.87
BZ=[180,285,350,400,500,590]; BD=[0,7,15,14,8,0]      # la cara baja segun la lamina de cuerpo
_s=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def ajusta(n,V):
    """ultimo ajuste medido sobre el perfil de la lamina: frente y visera adelante, nariz abajo, barbilla atras, oreja arriba y mas ancha"""
    V=np.array(V,float); D,Z=V[:,1].copy(),V[:,2].copy(); X=np.abs(V[:,0])
    if n=='capucha': V[:,1]+=(26-10*_s(45,105,X)*_s(200,270,Z))*_s(420,540,D)*(1-_s(640,800,D))-(9+13*_s(420,500,Z))*_s(640,800,D)
    elif n in CAB:      # frente un poco adelante; el hocico no se deforma: se esculpe en hocico()
        V[:,1]+=(16*(1-_s(195,285,Z))-9*_s(230,290,Z)*(1-_s(330,430,Z))*_s(30,70,X)+2*(1-_s(10,95,X))*_s(195,260,Z)*(1-_s(285,350,Z)))*_s(420,540,D)*(1-_s(630,790,D))
        if n=='pestana': V[:,2]-=7*_s(70,180,X)      # ceja recta
        if n=='nariz': V[:,2]+=13; V[:,1]-=3
    if n=='capucha':
        V[:,2]+=1*_s(470,545,D)*_s(140,95,Z); V[:,1]+=-16*_s(190,270,Z)*(1-_s(565,612,Z))*_s(200,330,D)-18*np.exp(-((Z-566)/22)**2)*_s(300,170,D)
    if n=='capucha': V[:,2]-=11*_s(88,120,Z)*(1-_s(170,225,Z))*_s(450,515,D)*np.exp(-(X/115)**2)      # borde de enfrente mas delgado: se ve la frente
    if n=='oreja':
        t=np.clip((488-D)/120,0,1); V[:,1]-=t*np.interp(Z,[165,280,380,450],[18,26,13,8]); V[:,2]-=np.interp(Z,[160,600],[10,12])
    return V
def desajusta(n,V):
    x=np.array(V,float)
    for _ in range(40): x=x-.8*(ajusta(n,x)-V)
    return x
def calza(n,V):
    V=np.array(V,float)
    if n in CAB[:4]: V[:,2]=V[:,2]+np.interp(V[:,2],BZ,BD)
    if n in CAB: V[:,1]=803-(803-V[:,1])*KC
    if n=='oreja': V[:,1]=488-(444-V[:,1])*KO; V[:,2]=167+(V[:,2]-167)*.968
    return ajusta(n,V)
def descalza(n,V):
    V=desajusta(n,V)
    if n in CAB[:4]: V[:,2]=np.interp(V[:,2],np.array([0,*BZ,900])+np.array([0,*BD,0]),[0,*BZ,900])
    if n in CAB: V[:,1]=803-(803-V[:,1])/KC
    if n=='oreja': V[:,1]=444-(488-V[:,1])/KO; V[:,2]=167+(V[:,2]-167)/.968
    return V
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
I=lambda x,a,b:Pc(a,b)(np.clip(x,a[0],a[-1]))
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1)); smax=lambda a,b,k:-smin(-a,-b,k)
class G:
    def __init__(s,x,d,z,h): s.o=np.array([x[0],d[0],z[0]],float); s.h=h; s.X,s.D,s.Z=np.meshgrid(*[np.arange(a,b+h,h,dtype=np.float32) for a,b in (x,d,z)],indexing='ij')
    def sd(s,oc,q=1.3): oc=oc.astype(bool); return gf((edt(~oc)-edt(oc)).astype(np.float32),q)*s.h      # distancia con signo a partir de ocupacion
    def malla(s,f):
        f=np.pad(f,1,constant_values=50.); v,t,_,_=marching_cubes(f,0.); return (v-1)*s.h+s.o,t[:,::-1]
def tubo(g,P,R,ex=(1,1,1),cerr=False):
    """distancia a una curva suave con radio variable"""
    from scipy.spatial import cKDTree
    P=np.array(P,float); t=np.linspace(0,1,len(P)); q=np.linspace(0,1,240); C=np.stack([Pc(t,P[:,k])(q) for k in range(3)],1); r=np.interp(q,np.linspace(0,1,len(R)),R); e=np.array(ex,float)
    d,i=cKDTree(C*e).query(np.stack([g.X,g.D,g.Z],-1).reshape(-1,3)*e,workers=1); return (d-r[i]).reshape(g.X.shape).astype(np.float32)
H=3.5
# ---------------- cabeza
SZ=[74,82,95,120,160,210,260,300,350,400,450,500,550,590,612]
SF=[440,470,492,514,550,582,608,618,604,586,568,545,500,450,430]
SB=[400,350,315,280,240,215,205,200,200,205,215,235,265,300,340]
SW=[30,56,78,110,148,180,196,204,203,195,178,152,112,74,46]
def dcara(X,Z):  # frente del craneo sin ojos
    F,B,W=I(Z,SZ,SF),I(Z,SZ,SB),I(Z,SZ,SW); return F,B,W
def craneo(g):
    F,B,W=dcara(g.X,g.Z); m=(F+B)/2+20; r=np.where(g.D>m,(g.D-m)/(F-m),(m-g.D)/(m-B)); return g.sd((np.abs(g.X/W)**2.35+np.abs(r)**2.3<1)&(g.Z>74)&(g.Z<612),2.4)
PT=np.array([(470,322),(560,322),(610,322),(646,328),(684,342),(721,358),(754,374),(774,396),(787,432)],float)      # puente leido en el perfil de la lamina
PB=np.array([(470,560),(520,551),(590,547),(640,548),(684,543),(708,534),(730,521),(752,502),(772,478),(787,444)],float)      # quijada y labio
def _pre(P): Z=np.interp(P[:,1],np.array([0,*BZ,900])+np.array([0,*BD,0]),[0,*BZ,900]); return 803-(803-P[:,0])/KC,Z
def hocico(g):
    """puente recto y largo, belfos que caen redondos hacia atras, quijada corta"""
    d=g.D; (a,at),(b,bt)=_pre(PT),_pre(PB); fin=794.; mz=lambda u,v,k:u+(v-u)*k      # mezcla: k=0 modelo del 24 dic (59577c6), k=1 hocico nuevo
    top=mz(I(d,[480,560,600,650,700,750,772,790,802],[330,303,300,305,312,322,336,362,400]),I(d,a,at),.5); bot=mz(I(d,[480,560,600,650,690,720,750,775,792,802],[585,568,556,552,550,541,526,500,470,440]),I(d,b,bt),.7)
    W=I(d,[460,540,600,660,710,745,768,784,794],[162,139,129,125,121,109,90,60,20])
    t=(g.Z-top)/np.maximum(bot-top,1); c=.64; r=np.clip(np.where(t<c,(c-t)/c,(t-c)/(1-c)),0,1); g_=np.where(t<c,(1-r**1.95)**.56,(1-r**1.8)**.58)
    return gf(g.sd((np.abs(g.X)<W*g_)&(d>470)&(d<fin)&(t>0)&(t<1),2.6),1.2)
ANG=[0,7,13,20,33,47,56,66,76,88,98,106,114]; BOC=[474,484,498,511,522,525,524,521,515,508,502,500,505]
boca=lambda X,D:(lambda a:(I(a,ANG,BOC),a))(np.degrees(np.arctan2(np.abs(X),D-600)))
EX,EZ,LZ=114,298,296      # ojo: centro X, linea del parpado
def almendra(X,Z): return np.maximum(LZ-Z,(np.sqrt(((X-EX)/59)**2+((Z-LZ)/60)**2)-1)*51)
OJ=(102,519,316,73)
def cabeza(_):
    g=G((-230,230),(190,825),(60,630),H); X=np.abs(g.X); f=smin(craneo(g),hocico(g),24)
    par=(np.sqrt(((X-106)/74)**2+((g.D-522)/97)**2+((g.Z-286)/57)**2)-1)*57; f=smin(f,par,9)             # parpado abultado
    pom=(np.sqrt(((X-104)/62)**2+((g.D-548)/33)**2+((g.Z-360)/36)**2)-1)*36; f=smin(f,pom,50)              # parpado de abajo
    glo=np.sqrt(((X-OJ[0])*.95)**2+(g.D-OJ[1])**2+((g.Z-OJ[2])*1.15)**2)-OJ[3]-6; f=smin(f,glo,8)      # piel con 6 u de grueso sobre el globo: borde del ojo limpio
    corte=smax(almendra(X,g.Z),-(g.D-470),6); f=smax(f,-corte,5)
    bz,a=boca(g.X,g.D); s=(g.D>545)*ss(106,100,a); f=f+7*np.exp(-((g.Z-bz)/5)**2)*s+7*ss(bz+1,bz+14,g.Z)*s*ss(80,40,a)
    f=f+5*np.exp(-(X/3.6)**2)*(g.D>735)*(g.Z>400)*ss(bz+2,bz-3,g.Z)-3*np.exp(-((X-55)/40)**2)*np.exp(-((g.Z-470)/36)**2)*ss(690,740,g.D)
    lab=(np.sqrt((X/46)**2+((g.D-694)/36)**2+((g.Z-520)/16)**2)-1)*16; lab=smax(lab,bz+3-g.Z,5); f=smin(f,lab,14)      # labio de abajo
    return g.malla(gf(f,.7))
def ojos(_):
    g=G((-190,190),(430,615),(235,400),2.5); X=np.abs(g.X); return g.malla((np.sqrt(((X-OJ[0])*.95)**2+(g.D-OJ[1])**2+((g.Z-OJ[2])*1.15)**2)-OJ[3]).astype(np.float32))
def nariz(_):
    g=G((-75,75),(735,835),(320,445),1.8); X,D,Z=np.abs(g.X),g.D,g.Z; t=Z; W=I(t,[333,340,352,369,388,407,420,430],[25,45,57,60,55,38,23,8]); F=I(t,[333,342,355,374,393,412,430],[790,808,818,821,816,804,790]); f=g.sd((np.abs(X/W)**2.6+np.clip((D-752)/(F-752),0,9)**2.6<1)&(D>748)&(Z>333)&(Z<430),2.2)
    h=(np.sqrt(((X-31-.25*(Z-388))/14)**2+((D-820)/22)**2+((Z-388)/10)**2)-1)*10; return g.malla(smax(f,-h,4))
def pestana(_):
    g=G((-215,215),(430,650),(270,325),2.); X=np.abs(g.X); x=np.array([49,60,80,105,130,152,171,184]); d=np.array([613,614,615,616,612,597,574,541]); return g.malla(tubo_sim(g,X,np.c_[x,d,np.array([290.0, 290.6, 291.6, 293.3, 295.4, 297.6, 299.6, 301.0])],[5.2,6.2,6.6,6.8,6.8,6.6,6.2,5.2]))
def tubo_sim(g,X,P,R,ex=(1,1,1)): q=type('q',(),{})(); q.X,q.D,q.Z=X,g.D,g.Z; return tubo(q,P,R,ex)
# ---------------- orejas: gotas con volumen
OZ=[167,172,185,200,250,300,350,400,450,500,530,555,575,590,600,606]
OB=[364,346,331,330,309,287,253,212,187,186,194,209,231,258,285,314]
OF=[388,404,415,419,426,431,438,443,446,443,435,421,401,376,351,326]
OE=[194,202,210,217,238,266,296,324,337,341,338,328,313,297,281,264]      # cara de afuera
OA=[188,184,182,182,189,197,200,197,189,184,185,190,200,214,232,250]      # cara de adentro
OGR=1.25
def _hoja(X,D,Z):
    """hoja de la oreja: u a lo ancho (-1 canto de atras, 1 canto de adelante), grosor medio h y centro xc. La cara de afuera llega al ancho de la lamina en medio y los cantos se recogen hacia la cabeza, como oreja que cuelga ahuecada"""
    b,f,e,a=[I(Z,OZ,t) for t in (OB,OF,OE,OA)]; m,r=(b+f)/2,np.maximum((f-b)/2,1); u=np.clip((D-m)/r,-1.6,1.6); h=np.minimum(np.minimum(I(Z,[167,230,330,450,560,606],[30,31,27,24,22,19])*OGR,.5*r+5),(e-a)/2-2)
    k=1-np.clip(1-np.abs(np.clip(u,-1,1))**3,0,1)**(1/1.6); return u,m,r,h,e-(e-a-2*h)*k-h
def oreja_uv(V):
    """u y s (<0 cara de adentro, >0 cara de afuera) de un punto de la oreja"""
    X=np.abs(V[:,0]); u,m,r,h,xc=_hoja(X,V[:,1],V[:,2]); return u,(X-xc)/h
def oreja(_):
    g=G((95,350),(165,455),(155,620),3.); f_=gf(oreja_f(g,g.X).astype(np.float32),1.4)
    return g.malla(smin(f_,tubo(g,[(200,385,214),(172,376,212),(128,368,214)],[22,26,30]),14))      # raiz: pegada al craneo aunque no lleve gorro
def oreja_f(g,X):
    E=lambda k,v:float(__import__('os').environ.get(k,v)); Z=g.Z; u,m,r,h,xc=_hoja(X,g.D,Z); dx=X-xc; d=np.hypot(np.maximum(np.abs(g.D-m)-(r-h),0),dx)-h      # seccion de estadio: caras planas, canto redondo
    d=d+E('OHO','3.2')*np.exp(-((u-.05)/.42)**2)*ss(200,300,Z)*ss(590,470,Z)*(dx>0)      # la cara de afuera se hunde un poco entre los cantos
    d=d+E('OPL','4.5')*np.exp(-((u-.42-.0012*(Z-170))/.11)**2)*ss(330,215,Z)*(dx>-4)      # doblez corto donde cuelga de la raiz
    return np.maximum(d,np.maximum(167-Z,Z-609))
# ---------------- capucha
CZ=[32,36,50,72,110,165,230,300,356,406,456,490,523,564,590,612]; CB=[380,335,284,234,189,146,118,102,82,62,51,50,58,84,112,146]
AZ=[32,40,60,80,100,125,150,200,350,450,500,530,560,588,612]; AW=[14,50,97,133,165,194,206,212,214,206,212,212,200,188,172]
RZ=[96,108,124,146,186,222,268,320,378,436,494,530,562,588,612]; RD=[534,522,508,486,446,404,362,326,294,272,260,272,314,362,395]
RD=[r+float(__import__("os").environ.get('ATRAS','1'))*d for r,d in zip(RD,[0,0,-4,-16,-40,-46,-20,2,12,14,8,0,0,0,0])]      # orilla mas atras entre la frente y la oreja: deja ver la punta
FL=[0,0,1,4,18,36,59,86,115,137,135,99,66,30,8]      # de frente envuelve la oreja (anchos medidos en la lamina)
RX=[6,40,72,108,146,182,214,236,258]; RXZ=[91,93,98,110,134,165,201,230,266]
top=lambda D:I(D,[380,435,485,512,530],[32,38,58,84,106])
def orilla(P,t=0):
    """distancia a la curva del borde"""
    from scipy.spatial import cKDTree
    z=np.r_[np.linspace(90,140,220),np.linspace(140.5,600,400)]; x=np.where(z<262,I(z,RXZ,RX),I(z,AZ,AW)+I(z,RZ,FL)); C=np.stack([x,I(z,RZ,RD),z],1); q=np.array(P,float); q[:,0]=np.abs(q[:,0]); x0=np.linspace(0,6,5); r=cKDTree(np.r_[C,np.stack([x0,0*x0+534,0*x0+90],1)]).query(q)
    return (r[0],C[np.minimum(r[1],len(C)-1),2]*1.25) if t else r[0]
def capucha(_):
    g=G((-365,365),(30,580),(10,690),H); X,D,Z=np.abs(g.X),g.D,g.Z; Zt=np.where(D>380,32+(Z-top(D))*(168/(200-top(D)))*(Z<200)+(Z>=200)*(Z-32),Z); R=I(Z,RZ,RD); B=I(Zt,CZ,CB); W=I(Zt,AZ,AW)+I(Z,RZ,FL)*ss(R-170,R+2,D); W=np.where(Z<262,W+(np.minimum(I(Z,RXZ,RX)+12+9*np.exp(-((Z-185)/45)**2),W)-W)*ss(R-75,R,D),W); Dc=I(Z,[32,200,400,612],[385,330,250,330]); u=np.clip((Dc-D)/(Dc-B),0,9)
    f=g.sd(((X/W)**2.3+u**2.3<1)&(Zt>32)&(Z<612)&(D<548),2.6)
    pl=lambda z0,c,an,al:al*np.exp(-((Z-(z0+c*(X/200)**2))/an)**2)*ss(260,170,D)*ss(260,190,X)       # pliegues de la nuca
    li=lambda d0,z0,d1,z1,an,al:(lambda L,v:(lambda a,b:al*np.exp(-(b/an)**2)*ss(-30,40,a)*(1-ss(L-40,L+30,a)))((D-d0)*v[0]+(Z-z0)*v[1],-(D-d0)*v[1]+(Z-z0)*v[0]))(np.hypot(d1-d0,z1-z0),((d1-d0)/np.hypot(d1-d0,z1-z0),(z1-z0)/np.hypot(d1-d0,z1-z0)))*ss(90,170,X)
    Xs=np.minimum(X,200); zc=572-42*ss(60,200,Xs)+.10*np.maximum(D-200,0); do=ss(50,175,X)*ss(370,290,D)      # un solo doblez por lado, de la nuca hacia la oreja
    CA=float(__import__('os').environ.get('CAIDA','1.4')); f=f+CA*(ss(15,150,X)*ss(-14,-95,D-R)*((25-9*ss(150,205,X))*np.exp(-((Z-zc)/34)**2)-14*np.exp(-((Z-zc+72)/50)**2))+ss(150,0,X)*ss(230,150,D)*(-7*np.exp(-((Z-505)/46)**2)+5*np.exp(-((Z-400)/50)**2)))+ss(215,110,X)*ss(260,170,D)*4*np.exp(-((Z-466-48*(X/150)**2)/40)**2)+li(310,250,165,450,38,5+7*CA)
    cu=tubo_sim(g,X,CUE,CUR,(1,1,.82)); wc=ss(430,370,D)*ss(606,590,Z); f=f+(smin(f,cu-2,6)-f)*wc      # la tela cede bajo la oreja y cubre el rollo del cuello: nunca los atraviesa
    rim=D-R; ob=orilla(np.stack([g.X,D,Z],-1).reshape(-1,3)).reshape(f.shape); f=f-5*np.exp(-((ob-17)/15)**2); f=smax(f,rim,15)      # las costuras van en color.py (relieve), no en la malla
    f=smax(f,-(np.maximum(f,rim-40)+18-4*ss(-60,-32,rim)*ss(290,190,Z)+5*np.exp(-((Z-172)/32)**2)*ss(95,130,X)+12*ss(470,535,Z)*ss(235,280,D)+(4+9*np.exp(-(X/70)**2))*np.exp(-((rim+13)/15)**2)*ss(290,190,Z)),7)
    return g.malla(gf(smax(f,rim,19),1.))
CUE=[(0,212,612),(70,221,602),(134,254,574),(176,312,553),(182,384,555),(150,446,565),(104,486,580),(62,509,618),(14,526,662)]; CUR=[36,38,41,44,45,42,35,27,15]
def dtubo(V,P,R,ex=(1,1,1)):
    """distancia por puntos al mismo tubo"""
    q=type('q',(),{})(); q.X,q.D,q.Z=np.abs(V[:,0]),V[:,1],V[:,2]; return tubo(q,P,R,ex)
def cuello(_):
    g=G((-240,240),(110,575),(535,790),3.); X=np.abs(g.X)
    f=tubo_sim(g,X,CUE,CUR,(1,1,.82)); u=lambda z0,c,an,al,D0,D1:al*np.exp(-((g.Z-(z0+c*(X/180)**2))/an)**2)*ss(D1,D0,g.D)
    f=f+u(616,-34,5,5,280,360)+u(637,-46,4.5,3.5,250,330)+4*np.exp(-((g.Z-(676-.62*X))/5)**2)*ss(410,450,g.D)*ss(18,40,X)+2.5*np.exp(-((g.Z-(640-.5*X))/4)**2)*ss(430,470,g.D)*ss(40,70,X); return g.malla(gf(f,.6))
def forro(_):
    g=G((-150,150),(300,560),(540,740),3.5); X=np.abs(g.X); r=I(g.Z,[545,600,645,690],[88,86,58,28]); fd=I(g.Z,[545,600,645,690],[80,86,97,100]); return g.malla(gf(np.maximum((np.sqrt((X/r)**2+((g.D-418)/np.where(g.D>418,fd,76))**2)-1)*np.minimum(r,80),np.maximum(556-g.Z,g.Z-668)),1.2))
def vuelta(_):   # parte azul de la capucha, colgada atras
    g=G((-230,230),(150,560),(535,745),3.2); X=np.abs(g.X); return g.malla(tubo_sim(g,X,[(0,240,676),(70,250,650),(130,285,612),(168,336,584),(176,386,577),(174,412,582)],[43,43,40,33,22,12],(1,1,.8)))
# ---------------- cuerpo
TZ=[612,630,660,700,750,800,850,900,935,955,968]
TW=[118,155,170,170,168,172,182,194,200,198,188]; TB=[312,288,272,262,252,244,246,254,268,284,300]; TF=[455,476,498,522,547,573,597,604,596,578,556]
def dtorso(X,D,Z):
    W,B,F=I(Z,TZ,TW),I(Z,TZ,TB),I(Z,TZ,TF); return ((np.abs(X/W)**2.8+np.abs((D-(B+F)/2)/((F-B)/2))**2.4+1e-6)**.385-1)*150
BRA=[(166,372,678),(192,376,750),(220,384,814),(228,406,862),(212,450,890),(180,506,898)]; BRR=[66,76,81,76,63,48]
def torso_f(g):
    X,Z=np.abs(g.X),g.Z; W=I(Z,TZ,[118,155,170,170,168,172,182,194,200,198,188]); B=I(Z,TZ,[312,288,272,262,252,244,246,254,268,284,300]); F=I(Z,TZ,[455,476,498,522,547,573,597,604,596,578,556]); m=(B+F)/2; return g.sd((np.abs(X/W)**2.8+np.abs((g.D-m)/((F-B)/2))**2.4<1)&(Z>612)&(Z<968),1.8)
def sudadera(_):
    A_=POSE=='A'; g=G((-405,405) if A_ else (-325,325),(225,625),(600,1010),H); X,D,Z=np.abs(g.X),g.D,g.Z; t=torso_f(g)
    lado=I(Z,[800,900,962],[128,184,196]); m=ss(lado+2.5,lado-2.5,X)*ss(797,802,Z)*ss(440,470,D); t=t-13*m+3.*np.exp(-((X-lado+13)/2.6)**2)*(Z>800)*(D>470)*ss(990,960,Z)*0-0
    t=t+4*(np.exp(-((X-(lado-14))/2.2)**2)*m+np.exp(-((Z-812)/2.2)**2)*m)        # costuras de la bolsa
    cu=tubo_sim(g,X,CUE,CUR,(1,1,.82)); t=t+3.5*np.exp(-((cu-9)/2.6)**2)*(D>400)
    t=t+5*np.exp(-((X-lado-5)/3)**2)*(Z>800)*(Z<960)*(D>450)+5*np.exp(-((Z-795)/3)**2)*(X<132)*(D>450)
    if A_:      # brazos abiertos: manga recta con puno, prenda hueca
        a=tubo_sim(g,X,BRA_A,BRR_A,(1,.9,1)); L_=(X-160)*.665+(Z-690)*.747; dt=dtorso(g.X,D,Z)
        a=a+4.5*np.exp(-((dt-20)/3.)**2)*ss(840,790,Z)-1.5*np.exp(-((dt-27)/4)**2)*ss(840,790,Z)+2.2*np.exp(-((L_-150)/7)**2)+1.8*np.exp(-((L_-172)/7)**2)+3.5*ss(226,238,L_)      # costura, codo y puno
        a=smax(a,L_-266,5); f=smin(t,a,15+15*ss(800,740,Z)); h=g.sd((np.abs(X/206)**3.2+np.abs((D-429)/132)**2.8<1)&(Z>962)&(Z<999),1.5); return g.malla(gf(hueca(g,np.minimum(f,h)),.6))
    a=tubo_sim(g,X,BRA,BRR,(1,.84,1))
    y=lambda c,n,an,al:(lambda q:al*np.exp(-(q/an)**2))((X-c[0])*n[0]+(D-c[1])*n[1]+(Z-c[2])*n[2])
    ar=ss(205,235,X)*0+1; cod=1.9*np.exp(-(((D-468)/62)**2+((Z-836)/56)**2)); a=a+cod*(y((230,450,800),(0,.35,.94),12,7)+y((230,450,836),(0,.5,.87),12,8)+y((225,470,866),(0,.7,.71),8,6)-y((230,450,818),(0,.42,.9),10,4)-y((230,455,851),(0,.6,.8),9,4))
    a=a+2.4*np.exp(-((np.hypot((D-362)/1.,(Z-742)/1.)-86)/3)**2)*ss(745,700,Z)*0
    cos=np.abs(np.sqrt((D-366)**2+((Z-700)*.8)**2)-92); dt=dtorso(g.X,D,Z); a=a+4.5*np.exp(-((dt-20)/3.0)**2)*ss(800,770,Z)-1.5*np.exp(-((dt-27)/4)**2)*ss(800,770,Z)+5*np.exp(-(((X-203)*-.42+(D-470)*.88+(Z-888)*.22)/3.4)**2)+cod*y((215,455,784),(.3,.2,.93),7,6); f=smin(t,a,15+15*ss(800,740,Z)); h=g.sd((np.abs(X/206)**3.2+np.abs((D-429)/132)**2.8<1)&(Z>962)&(Z<999),1.5); h=h+.0; f=np.minimum(f,h); return g.malla(gf(f,.6))
def shorts(_):
    g=G((-225,225),(280,550),(980,1125),3.2); X,Z=np.abs(g.X),g.Z; W=I(Z,[980,1000,1060,1110],[184,187,198,204]); f=g.sd((np.abs(X/W)**3.4+np.abs((g.D-418)/I(Z,[980,1110],[108,118]))**2.8<1)&(Z<1112),1.6); f=smax(f,I(Z,[980,1046,1066,1112],[-90,-6,1,15])-X,8); f=f+3*np.exp(-((Z-1092)/2.6)**2)+3*np.exp(-(X/3)**2)+2.5*np.exp(-((g.D-418)/3)**2)*(X>150)+3*np.exp(-((Z-1040+.5*(X-60))/9)**2)*ss(110,30,X)*(g.D>440); return g.malla(smax(hueca(g,f),-(tubo_sim(g,g.X,COLA,COR)-4),3) if POSE=='A' else f)
def piernas(_):
    g=G((-190,190),(310,460),(1085,1230),3.5); X=np.abs(g.X); return g.malla(np.maximum((np.sqrt(((X-115)/62)**2+((g.D-385)/60)**2)-1)*60,np.maximum(1090-g.Z,g.Z-1222)).astype(np.float32))
import os as _os
POSE=_os.environ.get('POSE','')      # '' = manos en la bolsa (lamina); 'A' = brazos abiertos para el esqueleto
BRA_A=[(160,374,690),(206,376,740),(252,380,792),(296,386,842),(338,394,890)]; BRR_A=[64,68,65,60,55]
COLA=[(0,360,1006),(0,318,1018),(10,272,1028),(30,228,1018),(50,194,988),(64,176,946),(70,172,900)]; COR=[29,29,28,26,23,19,13]      # levantada y ladeada: de frente no se ve entre las piernas
def cuerpo_f(g,cola=True,pata_=True):
    """cuerpo completo debajo de la ropa: cuello, torso, brazos, piernas, pies y cola. Los tobillos son los mismos de la lamina"""
    X=np.abs(g.X); D,Z=g.D,g.Z
    W=I(Z,[600,640,700,800,900,1000,1060],[60,104,138,150,170,168,150]); B=I(Z,[600,640,700,800,900,960,1000,1060],[340,312,292,280,290,318,330,334]); F_=I(Z,[600,640,700,800,900,960,1000,1060],[450,462,492,538,552,520,502,490])
    t=g.sd((np.abs(X/W)**2.4+np.abs((D-(B+F_)/2)/((F_-B)/2))**2.3<1)&(Z>604)&(Z<1068),9); f=smin(t,tubo(g,[(0,400,572),(0,400,640)],[62,72]),24)
    if POSE=='A':
        f=smin(f,tubo_sim(g,X,[(118,376,694),(206,377,745),(252,381,794),(296,387,843),(346,396,898)],[38,42,40,36,30],(1,.95,1)),32)
        palma=tubo_sim(g,X,[(352,398,906),(384,405,944)],[35,41],(1,.74,1)); f=smin(f,palma,10)
        for P,R in (([(376,434,950),(394,450,982),(404,456,1010)],[18.5,18,16]),([(394,407,960),(418,408,994),(430,409,1024)],[19,18.5,16.5]),([(400,380,948),(430,366,976),(446,361,1000)],[18,17.5,15.5]),([(354,430,914),(348,462,940),(349,474,966)],[18.5,18,16])): f=smin(f,tubo_sim(g,X,P,R),5)      # tres dedos y pulgar
    else:
        f=smin(f,tubo_sim(g,X,[(118,372,692),(186,374,752),(210,382,816),(206,410,862),(176,452,890)],[38,43,42,36,30],(1,.9,1)),32)
        mano=(np.sqrt(((X-146)/42)**2+((D-486)/28)**2+((Z-898)/34)**2)-1)*28; f=smin(f,mano,16)
    pi=np.maximum(tubo_sim(g,X,[(96,398,985),(108,392,1060),(112,390,1120),(112,390,1290)],[52,56,56,56]),Z-1290); f=smin(f,pi,22)
    q=type('q',(),{})(); q.X,q.D=X,D; w,s=pie(q); pata=(np.sqrt((w/62)**2+((s-12)/138)**2+((Z-1270)/44)**2)-1)*44; f=smin(f,smax(pata,Z-1306,8),22) if pata_ else f
    return smin(f,tubo_sim(g,g.X,COLA,COR),16) if cola else f
def cuerpo(_):
    g=G((-485,485) if POSE=='A' else (-300,300),(130,640),(560,1335),3.5); return g.malla(gf(cuerpo_f(g).astype(np.float32),.8))
def hueca(g,f):
    """prenda hueca: se le quita el cuerpo con 6 u de holgura"""
    return smax(f,-(cuerpo_f(g,False)-6),3)
def playera(_):      # POSE=A : playera boxy de cuello redondo, manga corta ancha
    g=G((-400,400),(190,660),(585,1015),H); X,D,Z=np.abs(g.X),g.D,g.Z; tz=[612,630,650,680,720,760,800,850,900,940,970,1000]; W=I(Z,tz,[112,146,166,180,190,195,201,207,211,213,213,213]); B=I(Z,tz,[318,296,278,262,250,242,238,240,248,258,264,268]); F=I(Z,tz,[452,472,492,514,540,564,584,599,603,600,595,590]); m=(B+F)/2
    t=g.sd((np.abs(X/W)**2.8+np.abs((D-m)/((F-B)/2))**2.4<1)&(Z>612)&(Z<988),6)
    a=tubo_sim(g,X,BRA_A,[r+k for r,k in zip(BRR_A,(4,10,17,21,24))],(1,1,1)); L_=(X-160)*.665+(Z-690)*.747; dt=t
    a=a+3.*np.exp(-((dt-14)/3.)**2)*ss(840,790,Z); a=smax(a,L_-128,5); f=smin(t,a,18+18*ss(800,740,Z))
    f=f+2.6*np.exp(-((L_-113)/2.4)**2)*(dt>10)+2.6*np.exp(-((Z-972)/2.4)**2)*(dt<8)      # dobladillos
    f=f+4*np.exp(-((Z-(898+.4*X))/14)**2)*ss(140,205,X)*(dt<8)-2.5*np.exp(-((Z-(872+.4*X))/13)**2)*ss(140,205,X)*(dt<8)+3*np.exp(-((Z-(842+.4*X))/12)**2)*ss(155,205,X)*(dt<8)      # tela que se acomoda en el costado
    P=[(0,300,619),(50,312,616),(86,350,613),(97,396,617),(80,440,630),(44,470,643),(0,480,648)]; c=np.maximum((np.sqrt((X/92)**2+((D-392)/84)**2)-1)*86,Z-(662+.0*D)); f=smax(f,-c,4)
    r=tubo_sim(g,X,P,[14]*7); f=np.minimum(f,r-0) if 0 else smin(f,r,2.); f=f+1.8*np.exp(-((r-5)/2.)**2)      # cuello acanalado aparte
    return g.malla(gf(hueca(g,f),.6))
def pantalon(_):      # POSE=A : pantalon ancho, cae sobre el tenis
    g=G((-285,285),(205,580),(945,1235),3.); X,D,Z=np.abs(g.X),g.D,g.Z; W=I(Z,[950,1000,1060,1110],[178,190,204,214]); f=g.sd((np.abs(X/W)**3.+np.abs((D-418)/I(Z,[950,1060],[106,118]))**2.6<1)&(Z<1070)&(Z>952),1.6)
    cx=I(Z,[960,1060,1140,1230],[98,112,126,136]); w=I(Z,[960,1060,1140,1230],[92,98,107,117]); dc=I(Z,[960,1060,1140,1230],[416,410,390,384]); h=I(Z,[960,1060,1140,1230],[104,117,139,155]); p=((np.abs((X-cx)/w)**2.3+np.abs((D-dc)/h)**2.3+1e-6)**(1/2.3)-1)*100; p=smax(smax(p,970-Z,10),5-X,5)
    f=smin(smax(f,I(Z,[945,1046,1066,1240],[-90,-6,4,14])-X,8),p,30); an=np.arctan2(D-dc,X-cx)
    ondas=sum(al*np.exp(-((Z-(z0+c*np.cos(an+q)))/w_)**2) for al,z0,w_,c,q in((8,1180,9,11,.4),(-5,1161,10,11,.4),(7,1137,9,12,2.6),(-4,1118,10,12,2.6),(4.5,1088,10,13,1.2)))*ss(1066,1100,Z)
    f=f+ondas*(.7+.3*np.cos(an*2+1))+2.8*np.exp(-((D-dc)/2.8)**2)*(X>cx+40)+2.6*np.exp(-((Z-1203-.05*(D-400))/2.4)**2)+3.5*np.exp(-(X/3)**2)*(Z<1050)-3*np.exp(-((np.hypot(X-150,D-470)-0)/60)**2)*0; f=smax(f,Z-(1216+.05*(D-400)),6)
    return g.malla(gf(smax(hueca(g,f),-(tubo_sim(g,g.X,COLA,COR)-4),3),.6))
def desnudo(_):      # POSE=A : cuerpo para verse sin ropa. Mismo esqueleto; cuello grueso, hombros, pecho y patas con dedos
    E=lambda k,v:float(_os.environ.get(k,v)); g=G((-485,485),(130,660),(545,1335),3.); X,D,Z=np.abs(g.X),g.D,g.Z; f=cuerpo_f(g,True,False)
    el=lambda c,r:(np.sqrt(((X-c[0])/r[0])**2+((D-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
    f=smin(f,tubo(g,[(0,386,548),(0,392,600),(0,398,660)],[84,86,96]),30)      # cuello
    f=smin(f,el((146,376,704),(54,56,54)),24); f=smin(f,el((0,462,752),(118,66,86)),46)      # hombros y pecho
    f=smin(f,el((104,394,1030),(58,60,80)),44)      # muslo un poco mas lleno
    q=type('q',(),{})(); q.X,q.D=X,D; w,s_=pie(q); pe=lambda c,r:(np.sqrt(((w-c[0])/r[0])**2+((s_-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
    p=pe((0,-8,1266),(60,112,44)); p=smin(p,pe((0,62,1274),(72,62,36)),20)      # talon y almohadilla
    d=None
    for wi,si,r in((-51,112,25),(-18,134,27),(18,136,27),(51,116,25)):
        t=pe((wi,si,1280),(r,r*1.45,r*1.05)); d=t if d is None else smin(d,t,E('DEDO','3'))
    p=smin(p,d,E('DEDK','9')); f=smin(f,smax(p,Z-1306,5),20)
    return g.malla(gf(f.astype(np.float32),.7))
def cordon(_):
    g=G((-75,75),(480,570),(605,750),2.); X=np.abs(g.X); return g.malla(tubo_sim(g,X,[(49,517,637),(48,526,664),(47,535,691),(46,542,716)],[5.8,5.8,5.8,5.8]))
def punta(_):
    g=G((-75,75),(515,580),(690,765),1.8); X=np.abs(g.X); return g.malla(tubo_sim(g,X,[(46,542,716),(46,547,728),(46,552,740)],[7.2,7.6,6.8]))
# ---------------- tenis (coordenadas propias: s largo, w ancho; luego giran 9 grados)
def pie(g): X=np.abs(g.X) if 0 else g.X; c,s=np.cos(np.radians(16)),np.sin(np.radians(16)); x,d=X-146,g.D-432; return (x*c-d*s)/1.08,x*s+d*c        # w,s
def huella(w,s,k=0): return I(s,[-188,-150,-60,40,110,165,190],[60,96,104,112,118,98,56])+k
def planta(g,k): w,s=pie(g); W=I(s,[-186,-140,-50,40,110,160,192],[74,89,97,108,112,98,66])+k; c=4*ss(0,150,s); return (np.abs((w-c)/W)**2.6+np.abs((s-3)/(188+k))**5<1)
def spoly(P,x,y,rd=0):
    """distancia con signo a un poligono (negativa adentro)"""
    P=np.array(P,float); d=np.full(x.shape,1e9); c=np.zeros(x.shape,bool)
    for a,b in zip(P,np.roll(P,-1,0)):
        e=b-a; wx,wy=x-a[0],y-a[1]; t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d=np.minimum(d,np.hypot(wx-e[0]*t,wy-e[1]*t)); c^=((a[1]>y)!=(b[1]>y))&(x<e[0]*(y-a[1])/(e[1] if e[1] else 1e-9)+a[0])
    return np.where(c,-d,d)-rd
def paneles(w,s,Z):
    """paneles del corte leidos del SNEAKER DETAIL: distancias con signo sobre (largo, alto)"""
    lin_=lambda s0,z0,s1,z1:Z-(z0+(s-s0)*(z1-z0)/(s1-s0)); banda=np.maximum(lin_(-165,1203,-108,1219),s+100)
    return dict(punta=spoly([(64,1310),(70,1262),(88,1250),(100,1234),(106,1180),(230,1180),(230,1310)],s,Z,4),
        cuarto=spoly([(-90,1206),(-84,1160),(16,1160),(22,1226),(2,1246),(-28,1233)],s,Z,18),
        ojal=np.maximum(spoly([(22,1140),(42,1230),(88,1246),(108,1218),(110,1140)],s,Z,4),-1-np.abs(w)*0),
        banda=banda, talon=np.maximum(-banda,np.minimum(spoly([(-230,1190),(-108,1222),(-52,1246),(-36,1262),(-30,1310),(-230,1310)],s,Z,2),999)))
TAB=[(8,1216),(26,1196),(44,1200),(28,1222)]
def tira(w,s): return np.degrees(np.arctan2(w-2,-(s+90)))          # angulo desde el centro del talon
def tenis(_):
    out={}; g=G((-6,330),(225,640),(1130,1350),2.4); w,s=pie(g); Z=g.Z; aw=np.abs(w)
    rj=I(s,[-188,-100,0,100,150,190],[1311,1319,1324,1319,1311,1300]); arr=I(s,[-188,-150,100,150,190],[1336,1342,1342,1338,1322])
    f=g.sd(planta(g,0)&(Z>rj)&(Z<arr),1.6); den=g.sd(planta(g,-15),1.); hu=np.minimum(np.abs(((s+300)%27)-13.5)-2.2,1e3); surco=np.minimum(np.maximum(hu,den),np.abs(den+0)-2.2); f=smax(f,-np.maximum(surco,1335-Z-(1342-arr)),1.5); out['suela']=g.malla(f)
    mt=I(s,[-188,-60,60,130,190],[1266,1277,1284,1279,1270]); f=g.sd(planta(g,1)&(Z>mt)&(Z<rj+2),1.7); f=f+3*np.exp(-((Z-mt-12)/1.8)**2)*ss(-14,-4,g.sd(planta(g,1),1.)); out['media']=g.malla(f)
    alto=I(s,[-186,-168,-140,-95,-57,-20,10,40,70,100,137,165,186],[1204,1182,1176,1192,1202,1192,1178,1180,1197,1221,1231,1250,1284]); q=(Z-alto)/(1290-alto); an=I(s,[-184,-140,-60,30,100,150,186],[62,80,89,97,102,90,50]); an=an*I(np.clip(q,0,1),[0,.1,.25,.6,1],[.5,.68,.82,.96,1])
    fr=I(np.clip(q,0,1),[0,.4,1],[-168,-178,-184]); u=g.sd((np.abs((w-4*ss(0,150,s))/an)<1)&(q>0)&(Z<1294)&(s>fr)&(s<184),2.6); u0=u
    den=g.sd(planta(g,-9)&(s<176),1.); u=smax(u,den,8); u0=u
    p=paneles(w,s,Z)
    for k,al in (('punta',3.2),('cuarto',2.8),('ojal',2.6),('banda',2.6)): u=u-al*ss(1.5,-3,p[k])+2.*np.exp(-((p[k]-1.)/1.7)**2)
    u=u+2.2*np.exp(-(p['talon']/2.)**2)*(Z>1205)+1.8*np.exp(-((p['punta']+13)/1.8)**2)          # costura del talon y pespunte de la puntera
    boq=(np.sqrt(((w+4)/60)**2+((s+66)/74)**2)-1)*58; u=smax(u,-smax(boq,Z-1232,6),5); out['corte']=g.malla(u)
    q_=type('q',(),{})(); q_.X,q_.D,q_.Z=np.abs(w+3),s,Z; out['collar']=g.malla(tubo(q_,[(0,-150,1174),(40,-143,1174),(66,-120,1178),(72,-92,1191),(70,-78,1200)],[14,14,14,11,5]))
    len_=np.maximum(np.maximum(aw-I(Z,[1144,1156,1175,1220],[22,36,42,46]),np.abs(s-(3+.3*(Z-1150)))-18),np.maximum(1144-Z,Z-1232)); out['lengua']=g.malla(gf(len_,2.8))
    for i,(c0,an_,k_,lw) in enumerate(((35,9.5,16,62),(65,9.5,13,64),(94,9.,9,56))):
        b=np.abs(s-(c0-k_*ss(28,100,aw)))-an_; out[f'correa{i}']=g.malla(gf(smax(smax(smax(u0-7,-(u0+4),2),b,3),aw-np.where((w>0)&(i==0),62,lw),3),.5))
    tb=spoly(TAB,s,Z,16); out['ojal']=g.malla(gf(smax(smax(smax(u0-8,-(u0+4),3),tb,4),30-w,4),.6))
    return out
F=dict(cabeza=cabeza,ojos=ojos,nariz=nariz,pestana=pestana,oreja=oreja,capucha=capucha,cuello=cuello,forro=forro,vuelta=vuelta,sudadera=sudadera,shorts=shorts,piernas=piernas,cuerpo=cuerpo,cordon=cordon,punta=punta,tenis=tenis)
def uno(k): t=time.time(); r=F[k](0); return k,r,time.time()-t
if POSE=="A": F.update(playera=playera,pantalon=pantalon,desnudo=desnudo)
if __name__=='__main__':
    q=sys.argv[2:] or list(F); M={}
    try: M=dict(np.load(sys.argv[1],allow_pickle=True)) if sys.argv[2:] else {}
    except FileNotFoundError: pass
    with ProcessPoolExecutor(4) as ex:
        for k,r,t in ex.map(uno,q):
            for n,(v,c) in (r.items() if isinstance(r,dict) else {k:r}.items()): v=calza(n,v); M[n+'_v']=v.astype(np.float32); M[n+'_t']=c.astype(np.int32); print(n,len(c),v.min(0).round(),v.max(0).round(),round(t),'s',flush=True)
    np.savez(sys.argv[1],**M)
