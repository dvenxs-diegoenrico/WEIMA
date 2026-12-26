import bpy,sys,math,mathutils,numpy as np,os
from PIL import Image,ImageDraw
sys.path.insert(0,'.'); from color import *; import espalda
sal=sys.argv[2]; modo=sys.argv[3] if len(sys.argv)>3 else "todo"; BL=sys.argv[1].endswith("blend"); M=None if BL else np.load(sys.argv[1]); (bpy.ops.wm.open_mainfile(filepath=sys.argv[1]) if BL else bpy.ops.wm.read_factory_settings(use_empty=True)); sc=bpy.context.scene
U=lambda V:np.stack([V[:,0]/1302,(450-V[:,1])/1302,1-(V[:,2]-40)/1302],1)
for k in [f[:-2] for f in ([] if BL else M.files) if f.endswith('_v')]:
    V,T=M[k+'_v'],M[k+'_t']; m=bpy.data.materials.new(k); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rug(k); p.inputs['Specular IOR Level'].default_value=.35; a=m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; m.node_tree.links.new(a.outputs[0],p.inputs['Base Color'])
    if k=='punta': p.inputs['Metallic'].default_value=.8
    C=np.c_[color(k,V),np.ones(len(V))].astype(np.float32)
    for s in ((1,-1) if k in('oreja','suela','media','corte','collar','lengua','correa0','correa1','correa2','ojal') else (1,)):
        P=U(V*[s,1,1]); t=T if s>0 else T[:,::-1]; me=bpy.data.meshes.new(k); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3)); me.update(); me.validate()
        me.polygons.foreach_set('use_smooth',np.ones(len(t),bool)); me.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',C.ravel()); o=bpy.data.objects.new(k,me); sc.collection.objects.link(o); me.materials.append(m)
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.96,1); w.node_tree.nodes['Background'].inputs[1].default_value=.44
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; l=bpy.data.lights.new('l','SUN'); l.energy=2.0; l.angle=.6; lo=bpy.data.objects.new('l',l); sc.collection.objects.link(lo)
def foto(a,el,cx,cz,an,W,Hh):
    """cx,cz: centro en unidades de hoja medido en la vista; an: ancho que se ve"""
    espalda.pon(a) if el>-45 else None; sc.render.resolution_x=W; sc.render.resolution_y=Hh; cd.ortho_scale=max(an,an*Hh/W)/1302; t,e=math.radians(a),math.radians(el); d=mathutils.Vector((-math.sin(t)*math.cos(e),-math.cos(t)*math.cos(e),math.sin(e))); q=(-d).to_track_quat('-Z','Y'); r,u=q.to_matrix()@mathutils.Vector((1,0,0)),q.to_matrix()@mathutils.Vector((0,1,0))
    c=mathutils.Vector((0,0,1-(cz-40)/1302)); cam.location=c+r*(cx/1302)+d*4; cam.rotation_euler=q.to_euler(); ld=d*.8+u*.9-r*.55; lo.rotation_euler=(-ld).to_track_quat('-Z','Y').to_euler(); f=f'/tmp/claude-0/s/675601328287/scratchpad/v4/_{os.getpid()}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGBA').copy()
R='../v3/ref/'; f=2.77
if modo in('todo','cabeza'):
    o=Image.new('RGB',(1890,1290),(165,160,155))
    for i,(a,el,cx,cz) in enumerate(((0,8,0,385),(45,2,0,390),(90,0,0,390))):
        # la foto esta en px de hoja: ventana de 860 x 860 ; frente centrado en X=0
        im=Image.open(R+f'foto2_{a}.png').convert('RGB'); x0={0:20,45:-20,90:10}[a]; im=im.crop((x0,0,x0+840,860)).resize((630,645)); o.paste(im,(i*630,0))
        ce={0:(20+420-450,430-31),45:(-20+420-450*.7071-147,430-8),90:(10+420-450,430)}[a]; m=foto(a,el,ce[0],ce[1],840,630,645); o.paste(m,(i*630,645),m)
    o.save(sal+'_cabeza.png')
if modo in('todo','cuerpo'):
    o=Image.new('RGB',(5*384,1024),(205,198,192))
    for i,(k,a) in enumerate((('000',0),('045',45),('090',90),('135',131),('180',180))):
        o.paste(Image.open(R+f'cuerpo_{k}.png').convert('RGB'),(i*384,0)); cx={0:-51.5,45:0,90:19*f-0,131:20,180:-47*f*0-47*2.77*0}[a]; m=foto(a,3,{0:-143,45:-106,90:-(173-192)*0+(192-173)*f+394-450,131:17,180:-130}[a]*(1 if a==90 else 1)+(0 if a==90 else 0),40+(256-16)*f+(0 if a<180 else 12),384*f,384,512); o.paste(m,(i*384,512),m)
    o.save(sal+'_cuerpo.png')

if modo=='detalle':
    o=Image.new('RGB',(1920,1500),(205,198,192)); FO={'000':-143,'045':-106,'090':(192-173)*f+394-450,'135':17,'180':-130}
    # tenis (fila 1-2) y ropa (fila 3-4): misma ventana en foto y modelo
    for fil,(y0,al,esc) in enumerate(((395,100,(384,170)),(165,250,(384,420)))):
        yb=[0,340][fil]
        for i,(k,a) in enumerate((('000',0),('045',45),('090',90),('135',131),('180',180))):
            x0={'000':110,'045':130,'090':60,'135':80,'180':120}[k] if fil==0 else {'000':85,'045':85,'090':50,'135':55,'180':85}[k]; an=225
            im=Image.open(R+f'cuerpo_{k}.png').convert('RGB').crop((x0,y0,x0+an,y0+al)).resize(esc,Image.LANCZOS); o.paste(im,(i*384,yb))
            m=foto(a,3,FO[k]+(x0+an/2-192)*f,40+(y0+al/2-16)*f+(0 if a<180 else 12),an*f,*esc); o.paste(m,(i*384,yb+esc[1]),m)
    p=Image.open('/home/user/WEIMA/brand/3d/referencias/hoja-poses-y-detalles.png').convert('RGB').crop((845,870,1049,985)).resize((568,320),Image.LANCZOS); o.paste(p,(0,1180)); m=foto(90,3,-18,1245,430,568,320); o.paste(m,(570,1180),m); m=foto(0,-89,0,1342,560,320,320); o.paste(m,(1140,1180),m); m=foto(20,20,-146,1260,420,420,320); o.paste(m,(1470,1180),m)
    o.save(sal+'_detalle.png')
