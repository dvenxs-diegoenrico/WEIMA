# poses.py esqueleto.blend salida.png : poses exigentes, con estiron maximo por pieza y bordes que atraviesan
import sys,os; B0,S=sys.argv[1:3]; sys.argv=['ver.py',B0,'_n','ninguno']; exec(open('ver.py').read())
O=bpy.data.objects; A=O['Esqueleto']; ar=A.data; Vector=mathutils.Vector; Quaternion=mathutils.Quaternion; T=open('esqueleto.py').read(); exec(T[T.index('# --- poses'):T.index('if __name__')]); from anima import Ani; an=Ani(A,gira,limpia,gesto,mira)
A=bpy.data.objects['Esqueleto']; an.A=A; A.animation_data and setattr(A.animation_data,'action',None); A.hide_render=True; sc.cycles.samples=10
def arriba():
    gira('brazo.I',(0,1,0),-75); gira('antebrazo.I',(0,1,0),-45); gira('brazo.D',(0,1,0),-30); gira('cabeza',(0,0,1),25)
def sentado():
    for l in 'ID': gira('muslo.'+l,(1,0,0),-80); gira('espinilla.'+l,(1,0,0),75)
    for l,k in(('I',1),('D',-1)): gira('brazo.'+l,(0,1,0),25*k); gira('antebrazo.'+l,(1,0,0),-55)
def puno():
    for l,k in(('I',1),('D',-1)):
        for d in 'abc': gira(f'dedo_{d}1.{l}',(0,1,0),60*k); gira(f'dedo_{d}2.{l}',(0,1,0),70*k)
        gira('antebrazo.'+l,(1,0,0),-90)
    gira('cabeza',(1,0,0),15)
def cola(): [gira(f'cola{i+1}',(1,0,0),30) for i in range(4)]; gira('pecho',(0,0,1),25); gira('cabeza',(0,0,1),30); [gira(f'oreja{i}.{l}',(1,0,0),12) for i in(2,3,4) for l in 'ID']
L=[('base',lambda:None,20),('reposo',lambda:an.reposo(92),20),('paso',lambda:an.camina(0),60),('paso',lambda:an.camina(18),90),('arriba',arriba,0),('sentado',sentado,45),('puno',puno,20),('giro y cola',cola,150)]
o=Image.new('RGB',(2240,1240),(205,198,192)); ob=[x for x in bpy.data.objects if x.type=='MESH']; base={}
def vv(x): e=x.evaluated_get(bpy.context.evaluated_depsgraph_get()); c=np.empty(len(e.data.vertices)*3); e.data.vertices.foreach_get('co',c); return c.reshape(-1,3)*1302
for i,(n,fn,a) in enumerate(L):
    limpia(); fn(); bpy.context.view_layer.update(); r=[]
    for x in ob:
        c=vv(x); e=np.empty(len(x.data.edges)*2,np.int32); x.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); q=np.linalg.norm(c[e[:,0]]-c[e[:,1]],axis=1)
        if i==0: base[x.name]=q
        z=q/np.maximum(base[x.name],.5); r.append((x.name,round(float(np.percentile(z,99.9)),2)))
    print(n,[y for y in r if y[1]>1.6]); q=foto(a,4,0,700,1340,560,620); o.paste(q,((i%4)*560,(i//4)*620),q)
o.save(S)
