"""pelicula.py carpeta [f0 f1 paso] : pelicula de marca, 1920x1080, 10 s. Mezcla las tomas 3D del metro con los graficos de WEIMA:
1 patineta sobre cobalto con el logotipo en marquesina; 2 el anden: pasa el tren y Weima no se inmuta; 3 baila en el anden con la mancha latiendo detras; 4 cierre con logotipo.
Las tomas del metro van entre dos bandas con la marca corriendo. Solo dice WEIMA."""
import sys,os,math,numpy as np,cv2; from PIL import Image,ImageDraw
import mg_compone as G, metro_compone as M
D=sys.argv[1]; os.makedirs(D,exist_ok=True); W,H=1920,1080; G.W,G.H=W,H; COB,TIN,ROJ,AMB,CRE,PLA=G.COB,G.TIN,G.ROJ,G.AMB,G.CRE,G.PLA; BH=(H-M.H)//2
ease=G.ease; lin=lambda c:np.power(np.asarray(c,np.float32)/255,2.2)
def barrido(b,f,c,n=5):
    if f<n: x=int(W*ease((f+1)/(n+1))); d=ImageDraw.Draw(b); d.rectangle((x,0,W,H),fill=c); d.rectangle((max(0,x-110),0,x,H),fill=TIN)
def bandas(b,f,fondo,letra,v=14):      # las tomas del metro van entre dos bandas con la marca corriendo
    d=ImageDraw.Draw(b); d.rectangle((0,0,W,BH),fill=fondo); d.rectangle((0,H-BH,W,H),fill=fondo); G.marquesina(b,22,BH-44,f*v,letra,90); G.marquesina(b,H-BH+22,BH-44,-f*v+500,letra,90)
def e1(f):      # patineta sobre cobalto
    b=Image.new('RGBA',(W,H),COB+(255,)); d=ImageDraw.Draw(b); G.marquesina(b,70,360,f*30,CRE); G.marquesina(b,470,360,f*30+900,(0,58,160)); G.rayas(d,f,430,880,(0,58,160),8,80,3); G.calle(d,f,908,38)
    en=ease(f/11); cx=int(-420+(W/2+420)*en+12*math.sin(f/48*2*math.pi)); k=G.rebote((f-3)/9) if f>3 else 0
    if k>0: G.pon(b,G.mancha(0,int(700*k),CRE,1300),W/2,878,ancla='p')
    G.personaje(b,'c','Patina',f,48,1.08,cx,940,sombra=None); G.rayas(d,f,220,800,CRE,4,140,9); return b
def metro(f,F,**k):
    im=M.cuadro(F,limpio=True,**k); b=Image.new('RGBA',(W,H),TIN+(255,)); b.paste(Image.fromarray(im),(0,BH)); return b
def e2(f):      # el anden: pasa el tren, vuelan hojas, Weima no se inmuta
    b=metro(f,f,e=ease(f/71)*.7); bandas(b,f,TIN,CRE); d=ImageDraw.Draw(b); r=30+4*math.sin(f/4); d.ellipse((W-150-r,BH+70-r,W-150+r,BH+70+r),fill=AMB); barrido(b,f,CRE); return b
def e3(f):      # baila en el anden; la mancha late detras con cada golpe
    g=(f%12)/12; pul=1+.07*(1-ease(g*2.2)); n=f//12
    def entre(bl,sw,cx,cy):
        m=G.mancha(2+n%3*4,int(M.H*.50*pul),CRE,640); a=np.asarray(m).astype(np.float32)/255; x0=int(M.W*.5-m.width/2); y0=int(M.H*.875-m.height); x0=max(0,x0); y0=max(0,y0); h_,w_=min(m.height,M.H-y0),min(m.width,M.W-x0); al=a[:h_,:w_,3:4]*.96; bl[y0:y0+h_,x0:x0+w_]=bl[y0:y0+h_,x0:x0+w_]*(1-al)+np.power(a[:h_,:w_,:3],2.2)*al*.9; return M.escala(bl,1,cx,cy)
    b=metro(f,f,e=.7+.3*ease(f/71),wc='b_',ciclo=48,entre=entre,gan=.74); bandas(b,f,ROJ,TIN,-16); barrido(b,f,ROJ); return b
def e4(f):      # cierre
    b=Image.new('RGBA',(W,H),COB+(255,)); d=ImageDraw.Draw(b); G.calle(d,f,930,38); G.rayas(d,f,460,860,(0,58,160),8,80,5); k=G.rebote((f-4)/9) if f>4 else 0
    if k>0: G.pon(b,G.LOGO,W/2,230,1.05*k)
    G.pon(b,G.mancha(9,520,CRE,1100),W/2,892,ancla='p'); G.personaje(b,'c','Patina',f+12,48,.80,W/2,958,sombra=None); barrido(b,f,CRE); return b
ESC=[(e1,48),(e2,72),(e3,72),(e4,48)]; TOT=sum(n for _,n in ESC)
if __name__=='__main__':
    f0=int(sys.argv[2]) if len(sys.argv)>2 else 0; f1=int(sys.argv[3]) if len(sys.argv)>3 else TOT; pa=int(sys.argv[4]) if len(sys.argv)>4 else 1
    for F in range(f0,f1,pa):
        q=F
        for fn,n in ESC:
            if q<n: break
            q-=n
        fn(q).convert('RGB').save(f'{D}/p_{F:04d}.png')
    print('cuadros',TOT,'=',TOT/24,'s')
