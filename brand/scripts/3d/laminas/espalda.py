"""espalda.py modelo.blend : deslizador 'Espalda' en la capucha. 0 = envuelve la oreja (frente de la lamina); 1 = oreja afuera (espalda de la lamina)"""
import bpy,sys,os,numpy as np
sys.path.insert(0,'.')
def peso(a):
    """cuanto deslizador toca en cada angulo de camara"""
    t=abs((a+180)%360-180); k=min(max((t-70)/55,0),1); return k*k*(3-2*k)
def pon(a):
    o=bpy.data.objects.get('Capucha')
    if o and o.data.shape_keys: o.data.shape_keys.key_blocks['Espalda'].value=peso(a)
def crea():
    from forma import I,ss,RZ,RD,FL,AZ,AW,RX,RXZ,CZ,top,descalza
    o=bpy.data.objects['Capucha']; me=o.data; n=len(me.vertices); C=np.empty(n*3); me.vertices.foreach_get('co',C); C=C.reshape(-1,3); at=me.attributes['id']; ids=np.empty(n,np.float32); at.data.foreach_get('value',ids); m=ids==ids.min() if len(np.unique(np.round(ids)))>1 else np.ones(n,bool)
    V=np.stack([C[:,0]*1302,450-C[:,1]*1302,40+(1-C[:,2])*1302],1); Q=descalza('capucha',V); D,Z=Q[:,1],Q[:,2]
    Zt=np.where(D>380,32+(Z-top(D))*(168/(200-top(D)))*(Z<200)+(Z>=200)*(Z-32),Z); R=I(Z,RZ,RD)
    def ancho(fl): W=I(Zt,AZ,AW)+I(Z,RZ,fl)*ss(R-170,R+2,D); return np.where(Z<262,W+(np.minimum(I(Z,RXZ,RX)+12,W)-W)*ss(R-75,R,D),W)
    k=np.where(m,ancho([0]*len(RZ))/np.maximum(ancho(FL),1),1); k=np.where(m,k*(1+.035*np.exp(-((Z-525)/26)**2)-.035*ss(550,600,Z)),k); N=C.copy(); N[:,0]*=k
    Xn=np.abs(N[:,0]*1302); ca=474+46*(Xn/180)**1.3; PA=1.       # pliegues que bajan hacia los lados, como en la lamina
    pl=lambda z0,c,an,al:al*np.exp(-((Z-(z0+c*(Xn/200)**2))/an)**2)     # pliegues hondos de la nuca, solo de espaldas
    col=np.interp(Xn,[0,60,120,190],[648,644,634,620]); N[:,2]-=np.where(m,(col-612)*ss(540,608,Z)*ss(340,250,D),0)/1302      # la tela cae de corrido sobre el cuello
    N[:,1]-=np.where(m,5*ss(560,600,Z)*ss(300,230,D)*ss(120,40,Xn),0)/1302
    if me.shape_keys: o.shape_key_clear()
    o.shape_key_add(name='Basis'); s=o.shape_key_add(name='Espalda'); s.data.foreach_set('co',N.astype(np.float32).ravel()); s.value=0; print('espalda: vertices movidos',int((np.abs(k-1)>.002).sum()),'de',n,'recorrido max',round(float(np.abs(N-C).max()*1302)),'u')
if __name__=='__main__': bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); crea(); bpy.ops.wm.save_mainfile()
