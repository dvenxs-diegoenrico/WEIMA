"""controles.py esqueleto.blend salida.blend : controles para posar. IK de pies y manos (se prende con IK_piernas / IK_brazos, apagado no cambia nada), hueso de giro en el antebrazo y mapa de nombres para captura de movimiento"""
import bpy,sys,os,math,json,numpy as np; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); A=bpy.data.objects['Esqueleto']; ar=A.data; bpy.context.view_layer.objects.active=A; A.hide_set(False); A.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); E=ar.edit_bones
for l in 'ID':
    for n,src,cod,dy in(('pie','pie','espinilla',-.38),('mano','mano','antebrazo',.38)):
        b=E.new(f'IK_{n}.{l}'); b.head=E[f'{src}.{l}'].head; b.tail=E[f'{src}.{l}'].tail; b.roll=E[f'{src}.{l}'].roll; b.parent=E['raiz']; b.use_deform=False
        p=E.new(f'polo_{"rodilla" if n=="pie" else "codo"}.{l}'); p.head=E[f'{cod}.{l}'].head+Vector((0,dy,0)); p.tail=p.head+Vector((0,0,.05)); p.parent=E['raiz']; p.use_deform=False
    a=E['antebrazo.'+l]; t=E.new('antebrazo_giro.'+l); t.head=(a.head+a.tail)/2; t.tail=a.tail; t.roll=a.roll; t.parent=a; t.use_deform=True
bpy.ops.object.mode_set(mode='POSE'); B=A.pose.bones; A['IK_piernas']=0.; A['IK_brazos']=0.
for k in('IK_piernas','IK_brazos'): A.id_properties_ui(k).update(min=0,max=1,soft_min=0,soft_max=1,description='1 = pies o manos siguen a sus controles IK')
def maneja(c,prop):
    d=c.driver_add('influence').driver; d.type='AVERAGE'; v=d.variables.new(); v.type='SINGLE_PROP'; v.targets[0].id=A; v.targets[0].data_path=f'["{prop}"]'
def angulo(base,ik,polo):
    n=(ik.tail_local-base.head_local).cross(polo-base.head_local); pr=n.cross(base.tail_local-base.head_local); x=base.matrix_local.to_3x3()@Vector((1,0,0)); ej=(base.tail_local-base.head_local).normalized(); an=x.angle(pr); return an if x.cross(pr).dot(ej)>0 else -an
for l in 'ID':
    for hi,lo,fin,ik,po,prop in(('muslo','espinilla','pie','IK_pie','polo_rodilla','IK_piernas'),('brazo','antebrazo','mano','IK_mano','polo_codo','IK_brazos')):
        B[f'{ik}.{l}'].rotation_mode='QUATERNION'; c=B[f'{lo}.{l}'].constraints.new('IK'); c.name='IK'; c.target=A; c.subtarget=f'{ik}.{l}'; c.pole_target=A; c.pole_subtarget=f'{po}.{l}'; c.chain_count=2; c.pole_angle=angulo(ar.bones[f'{hi}.{l}'],ar.bones[f'{lo}.{l}'],ar.bones[f'{po}.{l}'].head_local); maneja(c,prop)
        r=B[f'{fin}.{l}'].constraints.new('COPY_ROTATION'); r.name='IK giro'; r.target=A; r.subtarget=f'{ik}.{l}'; maneja(r,prop)
    g=B['antebrazo_giro.'+l]; g.rotation_mode='QUATERNION'; c=g.constraints.new('COPY_ROTATION'); c.name='Giro de la muneca'; c.target=A; c.subtarget='mano.'+l; c.use_x=False; c.use_z=False; c.target_space='LOCAL'; c.owner_space='LOCAL'; c.influence=.55
bpy.ops.object.mode_set(mode='OBJECT'); ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)); mov={}
for o in bpy.data.objects:      # pesos: la mitad de la muneca del antebrazo pasa al hueso de giro
    if o.type!='MESH': continue
    for l in 'ID':
        vg=o.vertex_groups.get('antebrazo.'+l)
        if not vg: continue
        a=ar.bones['antebrazo.'+l]; h=a.head_local; e=a.tail_local-h; ng=o.vertex_groups.new(name='antebrazo_giro.'+l); n=0
        for v in o.data.vertices:
            for q in v.groups:
                if q.group==vg.index and q.weight>0:
                    f=float(ss(.3,.92,(v.co-h).dot(e)/e.length_squared)); w=q.weight
                    if f>0: ng.add([v.index],w*f,'REPLACE'); vg.add([v.index],w*(1-f),'REPLACE'); n+=1
        mov[o.name]=mov.get(o.name,0)+n
print('giro del antebrazo: puntos por malla',mov)
# prueba: con IK prendido y los controles en su lugar, la pose no cambia
def puntas(): bpy.context.view_layer.update(); return np.array([list(B[n].head)+list(B[n].tail) for n in B.keys() if n.split('.')[0] in('muslo','espinilla','pie','brazo','antebrazo','mano')])*1302
p0=puntas(); A['IK_piernas']=1.; A['IK_brazos']=1.; A.update_tag(); sc=bpy.context.scene
NOM=[n for n in B.keys() if n.split('.')[0] in('muslo','espinilla','pie','brazo','antebrazo','mano')]
def error(l=None,gr=None): sc.frame_set(sc.frame_current); d=np.abs(puntas()-p0).max(1); return float(max(x for x,n in zip(d,NOM) if l is None or (n.endswith('.'+l) and n.split('.')[0] in gr)))
for l in 'ID':      # el angulo del polo se afina midiendo: prendido en reposo no debe mover nada
    for lo in('espinilla','antebrazo'):
        c=B[f'{lo}.{l}'].constraints['IK']; a0=c.pole_angle; mejor=(1e9,a0)
        for paso,n in((math.radians(10),18),(math.radians(1),10),(math.radians(.1),10)):
            for i in range(-n,n+1):
                c.pole_angle=a0+i*paso; e_=error(l,('muslo','espinilla') if lo=='espinilla' else ('brazo','antebrazo'))
                if e_<mejor[0]: mejor=(e_,c.pole_angle)
            a0=mejor[1]
        c.pole_angle=mejor[1]
p1=puntas(); print('por hueso',{n:round(float(x),1) for n,x in zip(NOM,np.abs(p1-p0).max(1)) if x>.5}); print('IK prendido en reposo: se mueve',round(float(np.abs(p1-p0).max()),2),'u')
B['IK_pie.I'].location=B['IK_pie.I'].bone.matrix_local.to_3x3().inverted()@Vector((0,-.08,.06)); B['IK_mano.D'].location=B['IK_mano.D'].bone.matrix_local.to_3x3().inverted()@Vector((0,-.12,.1)); bpy.context.scene.frame_set(bpy.context.scene.frame_current); bpy.context.view_layer.update()
for n,ik in(('pie.I','IK_pie.I'),('mano.D','IK_mano.D')): print('IK sigue al control:',n,'queda a',round((B[n].head-B[ik].head).length*1302,2),'u')
for n in('IK_pie.I','IK_mano.D'): B[n].location=(0,0,0)
A['IK_piernas']=0.; A['IK_brazos']=0.
M={'cadera':'Hips','columna':'Spine','pecho':'Spine2','cuello':'Neck','cabeza':'Head'}
for l,s in(('I','Left'),('D','Right')):
    M.update({f'hombro.{l}':s+'Shoulder',f'brazo.{l}':s+'Arm',f'antebrazo.{l}':s+'ForeArm',f'mano.{l}':s+'Hand',f'muslo.{l}':s+'UpLeg',f'espinilla.{l}':s+'Leg',f'pie.{l}':s+'Foot',f'punta.{l}':s+'ToeBase',f'pulgar1.{l}':s+'HandThumb1',f'pulgar2.{l}':s+'HandThumb2',f'dedo_a1.{l}':s+'HandIndex1',f'dedo_a2.{l}':s+'HandIndex2',f'dedo_b1.{l}':s+'HandMiddle1',f'dedo_b2.{l}':s+'HandMiddle2',f'dedo_c1.{l}':s+'HandRing1',f'dedo_c2.{l}':s+'HandRing2'})
json.dump({'nota':'huesos de Weima -> nombres estandar de humanoide (Mixamo / Unity) para reorientar captura de movimiento. La pose de descanso es en A; la accion "Pose T" da la T.','mapa':M},open(os.path.abspath(sys.argv[2])[:-6]+'-mapa-mocap.json','w'),indent=1,ensure_ascii=False)
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2])); print('huesos',len(ar.bones),'acciones',sorted(a.name for a in bpy.data.actions))
