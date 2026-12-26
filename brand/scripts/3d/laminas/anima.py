"""anima.py : animaciones con peso. Pies plantados (IK), cadera y pecho opuestos, brazos con retraso, y orejas y cola por fisica.
Se usa desde esqueleto.py. Unidades de hoja (1302 = alto); X a su izquierda, D al frente, Z abajo."""
import bpy,math,numpy as np
from mathutils import Vector,Quaternion,Matrix
PI2=2*math.pi; cos=lambda p:math.cos(PI2*p); sen=lambda p:math.sin(PI2*p)
sm=lambda a,b,t:(lambda k:k*k*k*(k*(6*k-15)+10))(min(1,max(0,(t-a)/(b-a)))); mes=lambda t,a,b,c,d:sm(a,b,t)*(1-sm(c,d,t))
par=lambda t,t0:mes(t,t0,t0+3,t0+4,t0+10)
RX=lambda g:Matrix.Rotation(math.radians(g),3,'X')
def interp(t,K):
    """curva suave por puntos clave ciclicos (Catmull-Rom); K: [(fase, valor), ...] en 0..1"""
    n=len(K); t%=1.; i=max([j for j in range(n) if K[j][0]<=t],default=n-1); q=lambda j:(K[j%n][0]+j//n,K[j%n][1])
    if t<K[0][0]: i=-1
    (a0,v0),(a1,v1),(a2,v2),(a3,v3)=q(i-1),q(i),q(i+1),q(i+2); h=a2-a1; k=(t-a1)/h; m1=(v2-v0)/(a2-a0)*h; m2=(v3-v1)/(a3-a1)*h
    return (2*k**3-3*k*k+1)*v1+(k**3-2*k*k+k)*m1+(-2*k**3+3*k*k)*v2+(k**3-k*k)*m2
class Ani:
    def __init__(s,A,gira,limpia,gesto,mira):
        s.A=A; s.B=A.pose.bones; s.b=A.data.bones; s.gira=gira; s.limpia=limpia; s.gesto=gesto; s.mira=mira; s.suela={}
        for l in 'ID':      # puntos de la suela: parte de atras (hueso pie) y punta
            o=next(o for o in bpy.data.objects if o.name=='Tenis'+l); c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3)
            if (c[:,0].mean()>0)!=(l=='I'): c=np.array([v for v in bpy.data.objects['Tenis'+('D' if l=='I' else 'I')].data.vertices for v in [list(v.co)]])
            c=c[c[:,2]<c[:,2].min()+.03]; y=s.b['punta.'+l].head_local.y; s.suela[l]=(c[c[:,1]>=y][::3],c[c[:,1]<y][::3])
    def act(s): bpy.context.view_layer.update()
    def cadera(s,x=0,d=0,z=0,giro=0,lado=0,inc=0):
        """z positivo baja. giro: vuelta; lado: ladeo; inc: hacia el frente"""
        for e,g in(((0,0,1),giro),((0,1,0),lado),((1,0,0),inc)): s.gira('cadera',e,g)
        s.B['cadera'].location=s.b['cadera'].matrix_local.to_3x3().inverted()@Vector((x,-d,-z))/1302
    def pierna(s,l,av=0,alza=0,cab=0,dedo=None,lat=0,gx=0):
        """pie en coordenadas del piso. av: avance; alza: altura; cab: + punta arriba (gira en el talon), - talon arriba (gira en la bola del pie); dedo: angulo de la punta en el mundo"""
        s.act(); B,b=s.B,s.b; k=1 if l=='I' else -1; n=lambda q:q+'.'+l; R0=lambda q:b[n(q)].matrix_local.copy()
        H=(B[n('muslo')].matrix).to_translation(); a0=b[n('pie')].head_local; bola=b[n('punta')].head_local.copy(); talon=a0.copy(); talon.y+=95/1302; talon.z=0; bola.z=0
        piv=talon if cab>0 else bola; G=Matrix.Rotation(math.radians(gx*k),3,'Z')@RX(-cab); T=piv+G@(a0-piv)+Vector((lat*k,-av,0))/1302
        if dedo is None: dedo=0 if cab<0 else cab
        g3=np.array(G); a_=np.array(a0); T_=np.array(T); at,pu=s.suela[l]; bb=np.array(b[n('punta')].head_local); Q=np.array(Matrix.Rotation(math.radians(gx*k),3,'Z')@RX(-dedo))
        zmin=min((((at-a_)@g3.T)+T_)[:,2].min(),((pu-bb)@Q.T+(g3@(bb-a_)+T_))[:,2].min()); T.z+=alza/1302-zmin
        r1=b[n('espinilla')].head_local-b[n('muslo')].head_local; r2=a0-b[n('espinilla')].head_local; l1,l2=r1.length,r2.length; w=T-H; L=w.length; d=min(L,(l1+l2)*.9995); s.falta=max(getattr(s,'falta',0),(L-d)*1302); q=w.normalized(); T=H+q*d
        a=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(l1*l1-a*a,0)); pol=Vector((.18*k,-1,0)); pol=(pol-q*pol.dot(q)).normalized(); K=H+q*a+pol*h
        for h_,r,v,o in(('muslo',r1,K-H,H),('espinilla',r2,T-K,K)):
            m=(r.rotation_difference(v)).to_matrix()@R0(h_).to_3x3(); B[n(h_)].matrix=Matrix.Translation(o)@m.to_4x4(); s.act()
        B[n('pie')].matrix=Matrix.Translation(T)@(G@R0('pie').to_3x3()).to_4x4(); s.act()
        s.gira(n('punta'),(1,0,0),-(dedo-cab))
    def manos(s,cu=1.):
        """dedos relajados: cada uno cierra un poco mas que el anterior"""
        for l,k in(('I',1),('D',-1)):
            for q,g in(('dedo_a',14),('dedo_b',20),('dedo_c',26)): s.gira(f'{q}1.{l}',(0,1,0),k*g*cu); s.gira(f'{q}2.{l}',(0,1,0),k*g*1.5*cu)
            s.gira(f'pulgar1.{l}',(0,1,0),k*10*cu); s.gira(f'pulgar2.{l}',(0,1,0),k*14*cu)
    # ---------- caminar: 28 cuadros por ciclo, paso corto y pesado
    PASO=50; APOYO=.62; CIC=28
    def pie(s,p):
        p%=1.; S,q=s.PASO,s.APOYO; v=-2*S/q
        if p<q: av=S+v*p
        else:
            k=(p-q)/(1-q); m=v*(1-q); av=(2*k**3-3*k*k+1)*-S+(k**3-2*k*k+k)*m+(-2*k**3+3*k*k)*S+(k**3-k*k)*m
        cab=interp(p,[(0,17),(.09,0),(.20,0),(.36,0),(.50,-13),(.62,-36),(.70,-38),(.82,-6),(.92,15)]); cab=max(cab,0) if p<.09 else (0 if p<.36 else cab)
        alza=26*math.sin(math.pi*min(1,(p-q)/(1-q)))**1.3 if p>q else 0; dedo=(cab*sm(q-.02,.84,p) if cab<0 else cab)
        return dict(av=av,alza=max(alza,0),cab=cab,dedo=dedo)
    def camina(s,t):
        p=t/s.CIC; c2=lambda f:cos(2*(p-f)); s.cadera(x=10*cos(p-.31),z=13+6*c2(.10),d=2*c2(.02),giro=-6*cos(p),lado=-3.6*cos(p-.27),inc=2)
        g=s.gira; g('columna',(0,0,1),5*cos(p-.02)); g('columna',(0,1,0),2.6*cos(p-.29)); g('columna',(1,0,0),2.5+1.2*c2(.14)); g('pecho',(0,0,1),7.5*cos(p-.05)); g('pecho',(0,1,0),2.2*cos(p-.33)); g('pecho',(1,0,0),2+1.2*c2(.18))
        g('cuello',(0,0,1),-3*cos(p-.07)); g('cabeza',(0,0,1),-3*cos(p-.09)); g('cabeza',(0,1,0),-1.8*cos(p-.36)); g('cabeza',(1,0,0),-4.5-2.2*c2(.24)); s.mira(0,1.5)
        for l,k,f in(('I',1,0),('D',-1,.5)):
            q=p+f; g('hombro.'+l,(0,1,0),k*(2+1.6*c2(.16))); g('hombro.'+l,(0,0,1),k*3*cos(q-.04)); g('brazo.'+l,(0,1,0),k*(27+1.5*c2(.2))); g('brazo.'+l,(1,0,0),15*cos(q-.05)); g('antebrazo.'+l,(1,0,0),-15+9*cos(q-.12)); g('mano.'+l,(1,0,0),9*cos(q-.20))
        s.manos()
        s.pierna('I',**s.pie(p)); s.pierna('D',**s.pie(p+.5)); s.gesto(Parpadeo=par(t,9))
        for i in range(4): g(f'cola{i+1}',(0,0,1),3*cos(p-.1*i))
    # ---------- parado: respira, pasa el peso de una pierna a la otra y voltea a ver sin mucho interes
    def parado(s,t,T,w,res,vuelta=0,mirada=0,baja=0,ladeo=0,susp=0):
        """w: peso (-1 pierna derecha, +1 izquierda); res: respiracion -1..1; vuelta: giro de cabeza"""
        g=s.gira; s.cadera(x=17*w,z=5+2.2*abs(w)-.8*res+3*susp,giro=-3.5*w,lado=-3.4*w,inc=1); g('columna',(0,1,0),3.2*w); g('columna',(0,0,1),2*w); g('columna',(1,0,0),2-.6*res+1.5*susp); g('pecho',(0,1,0),2.4*w); g('pecho',(1,0,0),1.5-1.5*res+3.2*susp); g('pecho',(0,0,1),1.5*w+vuelta*.14)
        g('cuello',(0,0,1),vuelta*.28); g('cuello',(1,0,0),1*susp); g('cabeza',(0,0,1),vuelta*.62); g('cabeza',(1,0,0),-2.5+1.1*res+baja); g('cabeza',(0,1,0),-1.4*w+ladeo-.10*vuelta); s.mira(mirada,1)
        for l,k in(('I',1),('D',-1)):
            g('hombro.'+l,(0,1,0),k*(3-2.4*res+3.5*susp)); g('brazo.'+l,(0,1,0),k*(27-1.2*res)-2.*w); g('brazo.'+l,(1,0,0),2+1.*res-(3 if k>0 else 0)); g('antebrazo.'+l,(1,0,0),-13-1.5*res-(5 if k<0 else 0)); g('mano.'+l,(1,0,0),2*res)
        s.manos(); s.pierna('I',lat=2,gx=3,cab=-1.5*max(0,-w)*0); s.pierna('D',lat=2,gx=3)
    def reposo(s,t):
        T=144; res=math.sin(PI2*3*t/T-.5); w=-.75+1.5*mes(t,44,62,112,134); v=mes(t,72,82,100,114); s.parado(t,T,w,res,vuelta=20*mes(t,75,88,102,118),mirada=15*mes(t,70,75,84,96)-7*mes(t,100,104,112,122))
        s.gesto(Parpadeo=max(par(t,14),par(t,70),par(t,101),par(t,132)))
        for i in range(4): s.gira(f'cola{i+1}',(0,0,1),(5+2*i)*math.sin(PI2*2*t/T-.5*i))
    def gestos(s,t):
        T=168; res=math.sin(PI2*3*t/T-.5)*(1-mes(t,104,112,132,142)); a=mes(t,18,23,46,56); d=mes(t,64,72,92,102); r=mes(t,108,118,126,140); ins=mes(t,102,111,113,121); m=mes(t,142,148,158,167)
        s.parado(t,T,.55*sm(4,22,t)*(1-sm(146,166,t)),res+1.5*ins,vuelta=17*mes(t,24,37,48,64),mirada=17*a-8*mes(t,30,38,46,58),baja=6*mes(t,112,124,130,150)-2.5*ins,ladeo=8*d,susp=r)
        s.gesto(Parpadeo=max(par(t,7),par(t,15),par(t,54),par(t,100),.72*mes(t,112,120,128,142)),Abre_D=.95*d,Enojo_I=.75*d,Resopla=mes(t,113,117,121,130),Sonrisa_D=m,Sonrisa_I=.3*m,Puchero=.5*r)
        for i in range(4): s.gira(f'cola{i+1}',(0,0,1),(4+2*i)*math.sin(PI2*3*t/T-.5*i))
    # ---------- movimientos con actitud (todos cierran en ciclo)
    def cola(s,t,T,n=2,amp=5):
        for i in range(4): s.gira(f'cola{i+1}',(0,0,1),(amp+2*i)*math.sin(PI2*n*t/T-.5*i))
    def barbilla(s,t):
        """saludo seco: levanta la barbilla una vez, ceja arriba, y regresa"""
        T=60; res=.6*math.sin(PI2*t/T-.5); an=mes(t,6,10,11,15); up=sm(11,16,t)*(1-sm(21,40,t)); re=mes(t,20,26,27,36)
        s.parado(t,T,.6,res,baja=-14*up+5*an+3*re,ladeo=3.5*up,susp=-.3*up+.3*an); s.gira('cuello',(1,0,0),-4*up+2*an); s.gira('pecho',(1,0,0),-2*up)
        s.gesto(Parpadeo=max(par(t,42),.18),Abre_D=.8*up,Abre_I=.45*up,Sonrisa_D=.4*mes(t,15,22,34,50)); s.cola(t,T,2,5)
    def encoge(s,t):
        """se encoge de hombros y voltea a otro lado: no es su problema"""
        T=72; res=.7*math.sin(PI2*2*t/T-.5); e=mes(t,9,19,34,54); g=s.gira
        s.parado(t,T,-.5,res,vuelta=-13*e,mirada=-15*e,baja=2*e,ladeo=-8*e,susp=-.5*e)
        for l,k in(('I',1),('D',-1)): g('hombro.'+l,(0,1,0),-k*17*e); g('brazo.'+l,(0,1,0),k*5*e); g('brazo.'+l,(1,0,0),-5*e); g('antebrazo.'+l,(1,0,0),-30*e); g('antebrazo.'+l,(0,1,0),-k*24*e); g('mano.'+l,(0,1,0),-k*30*e); g('mano.'+l,(1,0,0),-10*e)
        s.gesto(Parpadeo=max(par(t,4),par(t,58),.3*e),Puchero=.7*e,Abre_I=.4*e); s.cola(t,T,2,4)
    def ritmo(s,t):
        """paso de baile: abre con un pie, cierra con el otro, y regresa. Rodillas, hombros y cabeza marcan cada golpe (medio segundo)"""
        T=48; g=s.gira; p=t/T; G=lambda q:(lambda b:sm(0,.14,b)*(1-sm(.14,.9,b)))((q%12)/12); a,b_,c=G(t),G(t-1.6),G(t-3.2); A=88
        mov=lambda q,q0:sm(q0+.02,q0+.21,q%1.)      # 0->1 durante su cuarto
        air=lambda q,q0:math.sin(math.pi*min(1,max(0,((q%1.)-q0-.02)/.19)))**1.2
        lI=A*(mov(p,0)-mov(p,.75)); lD=-A*(mov(p,.25)-mov(p,.5)); cen=(lI-lD)/2; aI=air(p,0)+air(p,.75); aD=air(p,.25)+air(p,.5); lado=cos(p-.30)
        s.cadera(x=cen+9*math.sin(PI2*(p-.02))*0+12*(sm(.0,.2,p%1)-sm(.5,.7,p%1))-6,z=9+27*a,giro=13*math.sin(PI2*(p-.06)),lado=-6.5*math.sin(PI2*(p-.1)),inc=3+4*a)
        g('columna',(1,0,0),3+3*a); g('columna',(0,1,0),3.5*math.sin(PI2*(p-.14))); g('pecho',(1,0,0),2+4*b_); g('pecho',(0,0,1),-19*math.sin(PI2*(p-.1))); g('pecho',(0,1,0),3*math.sin(PI2*(p-.18)))
        g('cuello',(1,0,0),3.5*b_); g('cabeza',(1,0,0),-9+22*c); g('cabeza',(0,1,0),-9*math.sin(PI2*(p-.2))); g('cabeza',(0,0,1),13*math.sin(PI2*(p-.16))); s.mira(0,2)
        for l,k,f in(('I',1,0),('D',-1,.5)):
            w_=math.sin(PI2*(p+f-.08)); g('hombro.'+l,(0,1,0),k*(2-5*b_)-5*w_*k); g('brazo.'+l,(0,1,0),k*24); g('brazo.'+l,(1,0,0),-8+27*w_); g('brazo.'+l,(0,1,0),-k*7*abs(w_)); g('antebrazo.'+l,(1,0,0),-58-18*c+22*w_); g('mano.'+l,(1,0,0),9*G(t-4.6))
        s.manos(1.5); s.pierna('I',lat=lI+4,gx=10+8*aI,alza=30*aI,cab=-14*aI); s.pierna('D',lat=lD+4,gx=10+8*aD,alza=30*aD,cab=-14*aD); s.gesto(Parpadeo=max(.34,par(t,30)),Sonrisa_D=.3)
        for i in range(4): g(f'cola{i+1}',(0,0,1),(7+3*i)*cos(2*p-.08*i))
    TABLA=74      # altura de la tabla sobre el piso
    def patina(s,t):
        """rueda en patineta de lado, viendo hacia donde va: rodillas flexionadas, vaivén de canto a canto y brazos que equilibran. El objeto Patineta sigue al hueso patineta"""
        T=48; g=s.gira; p=t/T; ca=math.sin(PI2*p); cb=math.sin(PI2*(p-.07)); cc=math.sin(PI2*(p-.14)); bo=.5-.5*cos(2*p)      # canto y bombeo
        g('patineta',(1,0,0),6.5*ca)
        s.cadera(x=-6,d=15*cb,z=-s.TABLA+46+9*bo,giro=7,lado=2,inc=7+3*cb); g('columna',(1,0,0),7+2*bo); g('columna',(0,0,1),4); g('pecho',(0,0,1),7+3*cc); g('pecho',(1,0,0),5-2*cb); g('pecho',(0,1,0),-2)
        g('cuello',(0,0,1),12); g('cabeza',(0,0,1),18); g('cabeza',(1,0,0),-9-2.5*cb); g('cabeza',(0,1,0),3*cc); s.mira(8,1)
        for l,k in(('I',1),('D',-1)):
            g('hombro.'+l,(0,1,0),k*-3); g('brazo.'+l,(0,1,0),k*(10-5*bo)); g('brazo.'+l,(1,0,0),-6+k*9*cc); g('antebrazo.'+l,(1,0,0),-26-8*bo); g('antebrazo.'+l,(0,1,0),-k*10); g('mano.'+l,(1,0,0),5*cc)
        s.manos(.9); al=s.TABLA; s.pierna('I',lat=64,gx=14,alza=al,av=4); s.pierna('D',lat=58,gx=20,alza=al,av=-4); s.gesto(Parpadeo=max(.26,par(t,20)))
        for i in range(4): g(f'cola{i+1}',(0,0,1),(5+2*i)*math.sin(PI2*(p-.1*i)))
    def sacude(s,t):
        """se sacude como perro: la cabeza gira rapido de lado a lado y las orejas vuelan; luego resopla"""
        T=72; res=.6*math.sin(PI2*2*t/T-.5); an=mes(t,6,12,13,17); e=mes(t,14,18,34,46); w_=PI2*(t-14)/6.4; a=27*e*math.sin(w_); g=s.gira
        s.parado(t,T,.25*(1-e),res*(1-e),baja=7*an+4*e,susp=.5*an+.3*mes(t,46,52,56,66)); g('cabeza',(0,1,0),a); g('cuello',(0,1,0),.45*a); g('pecho',(0,1,0),-.16*a); g('cabeza',(0,0,1),.25*a)
        for l,k in(('I',1),('D',-1)): g('hombro.'+l,(0,1,0),k*-5*e); g('brazo.'+l,(1,0,0),-.22*a*k)
        s.gesto(Parpadeo=max(sm(10,15,t)*(1-sm(40,47,t)),par(t,58)),Enojo_I=.4*e,Enojo_D=.4*e,Resopla=mes(t,47,51,55,64)); s.cola(t,T,6,3+5*e)
    # ---------- biblioteca de poses (una accion de un cuadro cada una)
    def poses(s):
        g=s.gira; P={}
        def T():
            for l,k in(('I',1),('D',-1)): g('brazo.'+l,(0,1,0),-k*41.5); g('antebrazo.'+l,(0,1,0),-k*5.5)
        def parado(): s.parado(0,1,.7,0); s.manos()
        def patineta(): s.patina(6)
        def saludo():
            s.parado(0,1,-.6,0,ladeo=4); g('hombro.I',(0,1,0),-12); g('brazo.I',(0,1,0),-88); g('antebrazo.I',(0,1,0),-62); g('mano.I',(0,1,0),14); s.gesto(Abre_I=.5,Sonrisa_I=.5)
        def apunta():
            s.parado(0,1,.5,0,vuelta=-8); g('pecho',(0,0,1),-10); g('brazo.D',(0,1,0),20); g('brazo.D',(1,0,0),-78); g('antebrazo.D',(1,0,0),-8)
            for q in('dedo_b','dedo_c'): g(q+'1.D',(0,1,0),-70); g(q+'2.D',(0,1,0),-80)
            s.gesto(Enojo_I=.5,Enojo_D=.5)
        def paso(): s.camina(4)
        def recargado():
            s.parado(0,1,1.15,0,vuelta=14,ladeo=5,baja=3); s.cadera(x=6); g('pecho',(0,1,0),3); s.gesto(Parpadeo=.3)
        for n,f in(('T',T),('Parado',parado),('Patineta',patineta),('Saludo',saludo),('Apunta',apunta),('Paso',paso),('Recargado',recargado)): P[n]=f
        return P
    # ---------- fisica: cadena de puntos con resorte hacia la pose, gravedad y largo fijo
    def cadena(s,hs,padre,T,fps,k=(150,95,62,45),c=7.5,grav=.45,sal=9.,sub=10,vueltas=3):
        """hs: huesos de la cadena; devuelve direcciones por cuadro ya asentadas en ciclo"""
        b=s.b; Pr=np.array([list(b[h].head_local) for h in hs]+[list(b[hs[-1]].tail_local)])*1302; L=np.linalg.norm(np.diff(Pr,axis=0),axis=1); obj=np.array([q[tuple(hs)] for q in s.reg]); Rp=np.array([q[padre] for q in s.reg])
        n=len(obj)-1; x=obj[0].copy(); v=np.zeros_like(x); dt=1/(fps*sub); out=np.zeros((n+1,)+x.shape); K=np.array((0,)+tuple(k))[:,None]
        ext=1 if Pr[-1,0]>0 else -1
        for vu in range(vueltas):
            for f in range(n):
                for j in range(sub):
                    e=(j+1)/sub; o=obj[f]*(1-e)+obj[f+1]*e; R=Rp[f] if e<.5 else Rp[f+1]
                    # gravedad: si la cabeza se inclina, la oreja busca colgar derecha
                    th=math.atan2(-R[0,1],R[1,1]); Rz=np.array([[math.cos(th),-math.sin(th),0],[math.sin(th),math.cos(th),0],[0,0,1]]); der=o[0]+(Pr-Pr[0])@Rz.T; tar=o+grav*np.linspace(0,1,len(o))[:,None]*(der-o)*np.array([.5,1,1]); ac=K*(tar-x)-c*(v-(obj[f+1]-obj[f])*fps*.35); v=v+ac*dt; x1=x+v*dt; x1[0]=o[0]
                    for _ in range(4):
                        for i in range(1,len(x1)): q=x1[i]-x1[i-1]; x1[i]=x1[i-1]+q*L[i-1]/np.linalg.norm(q)
                        if sal:
                            loc=(x1-o)@R; loc[:,0]=ext*np.clip(loc[:,0]*ext,-3.5,sal); loc[:,1]=np.where(loc[:,1]>0,4*np.tanh(loc[:,1]/4),-26*np.tanh(-loc[:,1]/26)); x1=o+loc@R.T; x1[0]=o[0]
                    v=(x1-x)/dt; x=x1
                if vu==vueltas-1: out[f+1]=x
            if vu==vueltas-2: out[0]=x
        out[0]=out[n]; return out
    def dirige(s,hs,P):
        for i,h in enumerate(hs):
            m=s.B[h].matrix.copy(); v=Vector(P[i+1]-P[i]); a=(m.to_3x3()@Vector((0,1,0))); o=m.to_translation(); s.B[h].matrix=Matrix.Translation(o)@(a.rotation_difference(v).to_matrix()@m.to_3x3()).to_4x4(); s.act()
    def graba(s,nombre,fn,T,GES,fps=24,fisica=True):
        A,B=s.A,s.B; CH=[([f'oreja{i}.{l}' for i in(1,2,3,4)],'cabeza',{}) for l in 'ID']+[([f'cola{i}' for i in(1,2,3,4)],'cadera',dict(k=(260,170,110,80),c=9,grav=0,sal=0))]; s.reg=[]; s.falta=0
        def pose(f): s.limpia(); s.gesto(); fn(f); s.act()
        for f in range(T+1):
            pose(f); s.reg.append({**{tuple(hs):np.array([list(B[h].head) for h in hs]+[list(B[hs[-1]].tail)])*1302 for hs,_,_ in CH},**{p:np.array((B[p].matrix@s.b[p].matrix_local.inverted()).to_3x3()) for p in('cabeza','cadera')}})
        SI=[(hs,s.cadena(hs,p,T,fps,**kw)) for hs,p,kw in CH if fisica is True or hs[0].startswith(str(fisica))] if fisica else []; ac=bpy.data.actions.new(nombre); ac.use_fake_user=True; A.animation_data_create(); A.animation_data.action=ac; ant={}; pies=[]
        for f in range(T+1):
            A.animation_data.action=None; pose(f if f<T else 0)
            for hs,P in SI: s.dirige(hs,P[f if f<T else 0])
            if f==T: s.gesto(); fn(0)if False else None
            pies.append([list(B['punta.'+l].head*1302) for l in 'ID']); A.animation_data.action=ac
            for b in B:
                if b.name=='raiz': continue
                q=b.rotation_quaternion.copy()
                if b.name in ant and ant[b.name].dot(q)<0: q.negate()
                b.rotation_quaternion=q; ant[b.name]=q.copy(); b.keyframe_insert('rotation_quaternion',frame=f)
            B['cadera'].keyframe_insert('location',frame=f); [A.keyframe_insert(f'["{q}"]',frame=f) for q in GES]
        mov={hs[0]:round(float(np.abs(P-np.array([q[tuple(hs)] for q in s.reg])).max()),1) for hs,P in SI}; print(nombre,T,'cuadros; pierna corta por',round(s.falta,1),'u; fisica mueve',mov,'u',flush=True); return ac,np.array(pies)
