# filma2.py x.blend carpeta anim ang f0 f1 paso px muestras : cuadros de una animacion
import sys,os; B0,D_,AN,a,f0,f1,pa,px,mu=sys.argv[1:10]; a,f0,f1,pa,px,mu=[int(x) for x in (a,f0,f1,pa,px,mu)]; sys.argv=['ver.py',B0,'_n','ninguno']; exec(open('ver.py').read()); os.makedirs(D_,exist_ok=True); A=bpy.data.objects['Esqueleto']; A.hide_render=True; sc.cycles.samples=mu
[setattr(o,'hide_render',AN not in('Patina','Pose Patineta')) for o in bpy.data.collections['Patineta'].objects] if 'Patineta' in bpy.data.collections else None
ac=bpy.data.actions[AN]; A.animation_data_create(); A.animation_data.action=ac; A.animation_data.action_slot=ac.slots[0]
for f_ in range(f0,f1,pa):
    sc.frame_set(f_); q=foto(a,4,0,690,1400,px,int(px*1.04)); o=Image.new('RGB',q.size,(0,71,187)); o.paste(q,(0,0),q); o.save(f'{D_}/{AN}_{a}_{f_:03d}.png')
