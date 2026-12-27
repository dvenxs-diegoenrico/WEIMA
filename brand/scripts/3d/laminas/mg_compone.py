"""mg_compone.py carpeta_salida [f0 f1] : arma la pieza de motion graphics (1080x1350, 24 c/s) con los cuadros de mg_render.py y la marca.
Colores de marca planos, cortes secos, sin degradados ni sombras suaves. Solo dice WEIMA."""
import sys,os,math,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage
W,H=1080,1350; COB=(0,71,187); TIN=(16,24,32); ROJ=(200,16,46); AMB=(241,180,52); CRE=(242,235,221); PLA=(215,210,203)
D=sys.argv[1] if __name__=='__main__' else 'mg/_x'; os.makedirs(D,exist_ok=True); R='/home/user/WEIMA/brand/img/'
def tinta(im,c): a=im.getchannel('A'); o=Image.new('RGBA',im.size,c+(255,)); o.putalpha(a); return o
LOGO=Image.open('mg/as/logo-crema.png').convert('RGBA'); LA=np.array(LOGO); cre=(np.abs(LA[...,:3].astype(int)-np.array(CRE)).sum(-1)<90)&(LA[...,3]>128); PAL=Image.fromarray(np.dstack([LA[...,:3],np.where(cre,255,0).astype(np.uint8)]),'RGBA').crop((0,0,1195,278))      # solo las letras, sin estrella
hm=np.array(Image.open(R+'manchas/hoja-manchas-cobalto.png').convert('RGB')).astype(int); mk=(np.abs(hm-np.array(CRE)).sum(-1)<120); lab,n=ndimage.label(mk); sl=ndimage.find_objects(lab); tam=ndimage.sum(mk,lab,range(1,n+1)); MAN=[]
for i in np.argsort(-tam)[:12]:
    s=sl[i]; m=(lab[s]==i+1); MAN.append((s[0].start//200,s[1].start,Image.fromarray((m*255).astype(np.uint8),'L')))
MAN=[m for _,_,m in sorted(MAN,key=lambda q:(q[0],q[1]))]
from PIL import ImageFilter
MAN=[m.resize((m.width*6,m.height*6),Image.BICUBIC).filter(ImageFilter.GaussianBlur(7)).point(lambda v:max(0,min(255,(v-112)*8))) for m in MAN]      # orilla limpia al agrandar
def mancha(i,alto,c,ancho=940):
    m=MAN[i%12]; alto=max(4,min(alto,int(ancho*m.height/m.width))); w=max(4,int(m.width*alto/m.height)); a=m.resize((w,alto),Image.LANCZOS); o=Image.new('RGBA',(w,alto),c+(255,)); o.putalpha(a); return o
_c={}
def cuadro(car,an,f,T=None):
    f=int(f)%T if T else int(f); k=(car,an,f)
    if k not in _c:
        if len(_c)>80: _c.clear()
        _c[k]=Image.open(os.environ.get('MG','mg')+f'/{car}/{an}_{f:03d}.png').convert('RGBA')
    return _c[k]
def pon(b,im,cx,cy,esc=1.,ancla='c'):
    if esc!=1.: im=im.resize((max(1,int(im.width*esc)),max(1,int(im.height*esc))),Image.LANCZOS)
    x=int(cx-im.width/2); y=int(cy-im.height/2) if ancla=='c' else int(cy-im.height); b.alpha_composite(im,(x,y)) if 0<=x and 0<=y and x+im.width<=W and y+im.height<=H else b.paste(im,(x,y),im)
ease=lambda t:1-(1-min(1,max(0,t)))**3
def rebote(t):      # entra con un poco de pasada
    t=min(1,max(0,t)); c=1.9; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def paso2(f): return (f//2)*2      # animar "a doses": la grafica se mueve cada dos cuadros
def personaje(b,car,an,f,T,esc,cx,pies,z_piso=841,sombra=TIN,sx=1.):
    im=cuadro(car,an,f,T); d=ImageDraw.Draw(b); yp=pies; rw=int(250*esc*sx); d.ellipse((cx-rw,yp-int(34*esc),cx+rw,yp+int(30*esc)),fill=sombra) if sombra else None
    w,h=int(im.width*esc),int(im.height*esc); im2=im.resize((w,h),Image.LANCZOS); b.paste(im2,(int(cx-w/2),int(yp-z_piso*esc)),im2)
def marquesina(b,y,alto,dx,c,hueco=70):
    L=tinta(PAL,c); w=int(L.width*alto/L.height); L=L.resize((w,alto),Image.LANCZOS); x=int(-(dx%(w+hueco)))-w-hueco
    while x<W: b.paste(L,(x,y),L); x+=w+hueco
def barrido(b,f,c,n=4):      # transicion: una banda de color descubre la escena de izquierda a derecha
    if f<n: x=int(W*ease((f+1)/(n+1))); ImageDraw.Draw(b).rectangle((x,0,W,H),fill=c); ImageDraw.Draw(b).rectangle((max(0,x-70),0,x,H),fill=TIN)
def rayas(d,f,y0,y1,c,n=7,v=95,sem=0):      # rayas de velocidad que cruzan de derecha a izquierda
    rs=np.random.default_rng(sem)
    for k in range(n):
        y=int(rs.uniform(y0,y1)); l=int(rs.uniform(120,360)); x=int((rs.uniform(0,W+600)-f*v*rs.uniform(.7,1.3))%(W+700))-350; d.rectangle((x,y,x+l,y+int(rs.uniform(8,20))),fill=c)
def calle(d,f,y,v=30):
    d.rectangle((0,y,W,H),fill=TIN)
    for i in range(-1,8): x=int(i*230-(f*v)%230); d.rectangle((x,y+78,x+130,y+96),fill=PLA)
def e1(b,f):      # patineta sobre cobalto: entra rodando, la marca corre atras
    d=ImageDraw.Draw(b); b.paste(COB,(0,0,W,H)); marquesina(b,120,340,f*26,CRE); marquesina(b,500,340,f*26+820,(0,58,160)); rayas(d,f,520,1100,(0,58,160),6,70,3); calle(d,f,1168,34)
    en=ease(f/11); cx=int(-360+(W/2+360)*en+10*math.sin(f/48*2*math.pi)); k=rebote((f-3)/9) if f>3 else 0; m=mancha(0,int(800*k),CRE)
    if k>0: pon(b,m,W/2,1118,ancla='p')
    personaje(b,'c','Patina',f,48,1.30,cx,1206,sombra=None); rayas(d,f,300,1000,CRE,3,120,9)
def e2(b,f):      # corte a tinta: saludo de barbilla
    d=ImageDraw.Draw(b); b.paste(TIN,(0,0,W,H))
    for i in range(-2,14): x=i*150+(f*9)%150; d.polygon(((x,0),(x+60,0),(x-240,430),(x-300,430)),fill=(24,34,44))      # franjas diagonales que avanzan
    k=ease(f/7); y0=int(H-(H-420)*k); d.rectangle((0,y0,W,H),fill=ROJ); pon(b,tinta(PAL,CRE),250,120,.34); r=int(36+5*math.sin(f/36*2*math.pi*3)); d.ellipse((985-r,120-r,985+r,120+r),fill=AMB)
    im=cuadro('a','Barbilla',f+4); pon(b,im,W/2-30,H+4,1.24,'p'); g=f+4
    if 13<=g<23:
        q=ease((g-13)/9)
        for a_ in(18,42,66):
            ca,sa=math.cos(math.radians(a_)),math.sin(math.radians(a_)); r0,r1=70+150*q,150+190*q; x0,y1=835,395; d.line((x0+r0*ca,y1-r0*sa,x0+r1*ca,y1-r1*sa),fill=CRE,width=18)
    barrido(b,f,CRE)
def e3(b,f):      # rojo: paso de baile, la marca late con el
    d=ImageDraw.Draw(b); b.paste(ROJ,(0,0,W,H)); g=(f%12)/12; pul=1+.08*(1-ease(g*2.2)); n=f//12
    for i,y in enumerate(range(-40,H,225)): marquesina(b,y,190,(n*150+ease(g*3)*150)*(1 if i%2 else -1)+i*130,TIN if i%2 else (176,10,36))
    m=mancha(2+n%3*4,int(880*pul),CRE); pon(b,m,W/2,1185,ancla='p'); personaje(b,'d','Ritmo',f,48,1.32,W/2,1215); barrido(b,f,TIN)
def e4(b,f):      # cobalto: se sacude; rayas a los lados mientras dura
    d=ImageDraw.Draw(b); b.paste(COB,(0,0,W,H)); d.rectangle((0,1040,W,H),fill=TIN); g=f+10; im=cuadro('b','Sacude',min(g+6,59)); m=mancha(6,int(900*(1+.03*math.sin(f*1.3))),CRE); pon(b,m,W/2,1250,ancla='p'); pon(b,im,W/2,H+4,1.27,'p')
    if 9<=g<36:
        rs=np.random.default_rng(g//2)
        for s in(-1,1):
            for j in range(4): y=int(rs.uniform(170,640)); l=int(rs.uniform(90,230)); x=W/2+s*rs.uniform(400,460); d.rectangle((min(x,x+s*l),y,max(x,x+s*l),y+18),fill=CRE)
    barrido(b,f,ROJ)
def e5(b,f):      # cierre: logotipo y Weima que sigue rodando
    b.paste(COB,(0,0,W,H)); d=ImageDraw.Draw(b); calle(d,f,1180,34); rayas(d,f,560,1080,(0,58,160),6,70,5); k=rebote((f-4)/9) if f>4 else 0
    if k>0: pon(b,LOGO,W/2,270,.80*k)
    m=mancha(9,640,CRE); pon(b,m,W/2,1130,ancla='p'); personaje(b,'c','Patina',f+12,48,1.02,W/2,1212,sombra=None); barrido(b,f,CRE)
ESC=[(e1,48),(e2,36),(e3,48),(e4,36),(e5,48)]; TOT=sum(n for _,n in ESC)
if __name__=='__main__':
    f0=int(sys.argv[2]) if len(sys.argv)>2 else 0; f1=int(sys.argv[3]) if len(sys.argv)>3 else TOT; pa=int(sys.argv[4]) if len(sys.argv)>4 else 1
    for F in range(f0,f1,pa):
        q=F
        for fn,n in ESC:
            if q<n: break
            q-=n
        b=Image.new('RGBA',(W,H),COB+(255,)); fn(b,q); b.convert('RGB').save(f'{D}/c_{F:04d}.png')
    print('cuadros',TOT,'=',round(TOT/24,1),'s')
