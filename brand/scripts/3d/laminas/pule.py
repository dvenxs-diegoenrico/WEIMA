"""pule.py : alisado de Taubin (no encoge) para quitar quiebres de orilla; prueba en barro: pule.py salida.png"""
import numpy as np
from scipy.sparse import coo_matrix
VECES=dict(suela=14,media=14,corte=6,collar=8,lengua=6,sudadera=5,capucha=10,cuello=14,forro=8,vuelta=8,shorts=5,cabeza=3,oreja=8,cuerpo=6,pestana=6,nariz=4,ojos=6,cordon=4,punta=3,correa0=5,correa1=5,correa2=5,ojal=3)
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def acomoda(k,V):
    """la oreja sale por debajo del gorro y la esquina de la frente deja pasar la orilla"""
    V=np.array(V,float); a=np.abs(V[:,0]); s=np.where(V[:,0]<0,-1,1); Z=V[:,2]
    if k=='oreja':
        V[:,0]-=s*24*ss(262,185,Z)*ss(120,205,a); t=np.clip((292-Z)/112,0,1.15); D=V[:,1]; g=1-.80*(1-np.sqrt(np.clip(1-np.minimum(t,1)**2.4,0,1))); c=np.interp(Z,[150,184,230,292],[436,432,416,392]); V[:,1]=np.where(Z<292,c+(D-c)*g,D); V[:,2]=np.where(Z<184,184-(184-Z)*.25,Z)      # punta de arriba redonda, a la vista
    if k=='cuello':      # por detras el rollo va debajo del gorro: se recoge para no asomar a traves de la tela
        w=ss(385,310,V[:,1])*.085; V[:,0]*=1-w; V[:,1]=400+(V[:,1]-400)*(1-w)
    if k=='cabeza':
        t=np.interp(Z,[110,130,150,170,190,210,240],[566,592,618,642,664,682,715]); x=a+V[:,1]-t; e=.5*(x+np.sqrt(x*x+34**2)-10)*ss(262,225,Z)*ss(-10,110,a)*.42; V[:,0]-=s*e; V[:,1]-=e
        W_=26*np.exp(-((np.abs(V[:,0])-118)/52)**2)*ss(270,165,V[:,2])*ss(330,420,V[:,1]); V[:,2]-=W_
    return V
def pule(k,V,F,n=None):
    n=VECES.get(k,4) if n is None else n; V=np.array(V,float); a=np.r_[F.ravel()]; b=np.r_[np.roll(F,-1,1).ravel()]; ok=(a>=0)&(b>=0); a,b=a[ok],b[ok]; N=len(V); A=coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),(N,N)).tocsr(); A.data[:]=1; g=np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]
    for _ in range(n):
        for l in(.5,-.52): V=V+l*((A@V)/g-V)
    return V
if __name__=='__main__':
    import bpy,sys,math,mathutils; from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; U=lambda V:np.stack([V[:,0]/1302,(450-V[:,1])/1302,1-(V[:,2]-40)/1302],1); T=[]
    for lado,(x0,f) in enumerate(((-.42,0),(.42,1))):
        for k in 'cabeza oreja ojos nariz pestana capucha cuello sudadera vuelta shorts cuerpo suela media corte collar lengua ojal correa0 correa1 correa2'.split():
            q=np.load(f'q_{k}.npz'); V=q['v']; F=q['f']; P=pule(k,V,F) if f else V
            if f: d=np.linalg.norm(P-V,axis=1); T.append((k,round(float(np.percentile(d,99)),1)))
            for s in((1,-1) if k in('oreja','suela','media','corte','collar','lengua','ojal','correa0','correa1','correa2') else (1,)):
                me=bpy.data.meshes.new(k); me.from_pydata((U(P*[s,1,1])).tolist(),[],[tuple(int(i) for i in (r if s>0 else r[::-1]) if i>=0) for r in F]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(k,me); o.location.x=0; o['l']=f; sc.collection.objects.link(o)
                if f: o.modifiers.new('s','SUBSURF').render_levels=1
    print(T); sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.25; sc.view_settings.view_transform='Standard'
    m=bpy.data.materials.new('b'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.47,.44,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45; [o.data.materials.append(m) for o in bpy.data.objects if o.type=='MESH']
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; l=bpy.data.lights.new('l','SUN'); l.energy=2.6; l.angle=.15; lo=bpy.data.objects.new('l',l); sc.collection.objects.link(lo); O=Image.new('RGB',(2100,1200)); sc.render.resolution_x=700; sc.render.resolution_y=600
    for j,(a,el,cz,an) in enumerate(((40,5,820,620),(60,10,1240,430),(90,3,230,640))):
        for f in(0,1):
            for o in bpy.data.objects:
                if o.type=='MESH': o.hide_render=o['l']!=f
            t,e=math.radians(a),math.radians(el); d=mathutils.Vector((-math.sin(t)*math.cos(e),-math.cos(t)*math.cos(e),math.sin(e))); r=mathutils.Vector((math.cos(t),-math.sin(t),0)); cam.location=d*4+mathutils.Vector((0,0,1-(cz-40)/1302)); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cd.ortho_scale=an/1302; lo.rotation_euler=(-(d*.5+mathutils.Vector((0,0,.8))-r*1.)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/tmp/claude-0/s/675601328287/scratchpad/v4/_pl.png'; bpy.ops.render.render(write_still=True); O.paste(Image.open('_pl.png').convert('RGB'),(j*700,f*600))
    O.save(sys.argv[1])
