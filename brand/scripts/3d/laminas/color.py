import numpy as np
from forma import descalza,ss,I,boca,EX,LZ,pie,OJ,orilla,paneles,tira,spoly,dtubo,dtorso,CUE,CUR,BRA,BRR,TAB
lin=lambda h:(lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))(np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.)
PIEL,OJO,NAR,AZ,CRE,NEG,ROJ=map(lin,('8C8279','F1B434','101010','0047BB','F2EBDD','1F1F1F','C8102E')); MET=lin('A9ACB0'); PIEL=PIEL*np.array([.85,.76,.69]); AZU=AZ*np.array([1,.86,.66])+np.array([.0085,.002,0]); BLA=lin('EDE6DB'); AZT=lin('1C479C'); ROJT=lin('C4262F')
def puntada(c,d,t,hilo,an=1.5,paso=10.5,fondo=.30):
    """costura visible: surco tenue y puntadas de hilo. d: distancia a la linea; t: recorrido a lo largo"""
    c=c*(1-fondo*np.exp(-(d/3.2)**2))[:,None]; u=np.abs(((np.asarray(t)/paso)%1)-.5)*paso; m=ss(1.5,-.2,np.hypot(np.maximum(u-2.6,0),d*1.5/an)-.9)[:,None]; return c*(1-m)+np.asarray(hilo)*m
def color(n,V):
    """color lineal por vertice"""
    V=descalza(n,V); X,D,Z=np.abs(V[:,0]),V[:,1],V[:,2]; C=lambda c:np.repeat(np.asarray(c,float)[None],len(V),0); mez=lambda A,m,c:A*(1-m[:,None])+np.asarray(c)*m[:,None]
    if n=='oreja':      # piel de oreja: la cara de adentro y el canto un poco mas oscuros y calidos
        from forma import oreja_uv; u,s_=oreja_uv(V); k=.09*ss(.35,-.7,s_)+.05*ss(.55,1.,np.abs(u)); return C(PIEL)*(1-k[:,None]*np.array([.8,1.,1.15]))
    if n in('piernas','cuerpo'): return C(PIEL)
    if n=='cabeza':
        c=C(PIEL); bz,a=boca(V[:,0],D); m=(D>545)*ss(105,101,a)*ss(3.4,1.6,np.abs(Z-bz)); m=np.maximum(m,(D>740)*(Z>400)*ss(bz+2,bz-1,Z)*ss(3.2,1.6,X)); return mez(c,m,(.012,.009,.008))
    if n=='ojos':
        q=np.hypot((X-115)*np.where(X>115,.86,1),Z-309); c=C(lin('EFE8DC')); an=np.arctan2(Z-307,X-113); f=.5+.5*np.sin(an*41+2*np.sin(an*13)); ir=OJO[None]*(.80+.16*f[:,None])*np.array([1,.86,.5]); c=mez(c,ss(39.5,38,q),(.10,.04,.005)); k=ss(37,35,q)[:,None]; c=c*(1-k)+ir*k
        c=mez(c,ss(25.5,24.2,q),(.006,.005,.005)); c=c*(1-.6*ss(14,0,Z-LZ))[:,None]; return mez(c,ss(6,4.8,np.hypot(X-97,(Z-312)*1.1)),(.85,.84,.82))
    if n=='nariz': return C(NAR+.004)*(1-.8*ss(1.25,.85,np.sqrt(((X-31-.25*(Z-388))/14)**2+((D-820)/22)**2+((Z-388)/10)**2)))[:,None]
    if n=='pestana': return C(NAR*1.0+.004)
    if n=='capucha':
        c=C(lin('EFDCC3')*.86); d=1-.26*np.exp(-(X/2.)**2)*(Z<640)+.05*np.exp(-((X-7)/4)**2); c=c*d[:,None]; o_,t_=orilla(V,1); m=(np.abs(o_-46)<9)&(Z<600); c[m]=puntada(c[m],(o_-46)[m],(t_+.8*X)[m],lin('EFDCC3')*.97,1.05,8.5,.20); return c
    if n in('cuello','forro'): return C(lin('EFDCC3')*.86)
    if n=='sudadera':
        c=C(AZU); lado=I(Z,[800,900,962],[128,184,196]); m=np.maximum.reduce([np.exp(-((X-lado-4)/3)**2)*(Z>797)*(Z<960)*(D>465),np.exp(-((Z-796)/3)**2)*(X<130)*(D>465)]); dt=dtorso(V[:,0],D,Z); br=dtubo(V,BRA,BRR,(1,.84,1)); cu=dtubo(V,CUE,CUR,(1,1,.82)); m=np.maximum.reduce([m,np.exp(-((dt-14)/3.1)**2)*(np.abs(br)<14)*ss(800,770,Z),np.exp(-((cu-9)/1.8)**2)*(D>400),.8*np.exp(-((Z-963)/2.)**2)]); c=c*(1-.62*m[:,None]); H=AZU*1.28+np.array([.004,.007,.014]); F=D>465
        for d,t,w in ((X-lado+14,Z,(Z>812)&(Z<955)&F),(Z-812,X,(X<lado-14)&F),(X-lado+21,Z,(Z>819)&(Z<955)&F),(Z-819,X,(X<lado-21)&F),(dt-22,Z*1.15,(np.abs(br)<8)&(Z<800)),(Z-956,np.arctan2(D-425,V[:,0])*185,np.abs(br)>6)):
            q=w&(np.abs(d)<9); c[q]=puntada(c[q],d[q],t[q],H,1.05,8.5,.26) if q.any() else 0
        return c
    if n in('vuelta','cordon'): return C(AZU)
    if n=='punta': return C(MET)
    if n=='shorts': c=C(lin('242220'))*(1-.45*np.maximum.reduce([np.exp(-(X/1.8)**2)*(Z<1064),np.exp(-((D-418)/1.6)**2)*(X>150)]))[:,None]; q=np.abs(Z-1092)<9; c[q]=puntada(c[q],(Z-1092)[q],(np.arctan2(D-418,X-90)*105)[q],lin('3A3735'),1.05,8.5,.26); return c
    if n in('suela','collar'): return C(ROJT)
    if n in('media','correa0','correa1','correa2','lengua'): return C(BLA)
    if n=='corte':
        g=type('g',(),dict(X=V[:,0],D=D)); w,s=pie(g); c=C(BLA); e=lambda f:ss(1.2,-1.2,f)
        p=paneles(w,s,Z); med=(np.sqrt(((s+62)/104)**2+((Z-1318)/96)**2)-1)*90; c=mez(c,e(np.maximum.reduce([p['talon'],med,w+14])),AZT)                    # talon: azul por dentro, blanco con tira por fuera
        a=tira(w,s); at=e(np.maximum.reduce([p['talon'],8-a,a-33])); c=mez(c,at,AZT); c=mez(c,at*ss(16,18,a)*ss(26,24,a),ROJT)
        c=mez(c,e(p['cuarto']),AZT); c=mez(c,e(p['ojal']),ROJT); c=mez(c,e(p['punta']),AZT); c=mez(c,e(p['banda']),BLA)
        ln=lambda d,k=1.1:np.exp(-(d/k)**2); o=np.maximum.reduce([ln(med)*(w<-14)*(p['talon']<0),ln(p['punta']-.8),ln(p['cuarto']-.8),ln(p['banda']-.8)*(s<-98),ln(p['ojal']-.8),ln(p['talon'])*(Z>1206),.55*ln(p['punta']+13),.5*ln(p['cuarto']+7,.9)]); return c*(1-.62*o[:,None])
    if n=='ojal':
        g=type('g',(),dict(X=V[:,0],D=D)); w,s=pie(g); d=spoly(TAB,s,Z,16); e=lambda f:ss(.8,-.8,f); c=C(AZT); c=mez(c,e(d+7),ROJT); q=(s-26)*.70+(Z-1209)*.71; return mez(c,e(np.maximum(d+11.5,np.abs(np.abs(q)-5)-2.6)),BLA)
def rug(n): return dict(ojos=.06,nariz=.46,pestana=.55,punta=.3,cabeza=.55,oreja=.55,piernas=.55,cuerpo=.55,capucha=.95,cuello=.95,forro=.95,vuelta=.92,sudadera=.92,cordon=.85,shorts=.9,suela=.6,media=.5,corte=.45,collar=.8,lengua=.6,ojal=.5,correa0=.5,correa1=.5,correa2=.5)[n]
