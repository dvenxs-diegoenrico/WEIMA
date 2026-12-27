# hoja_poses.py x.blend salida.png [angulo] : una imagen por cada accion "Pose ..."
import sys,os; B0,S=sys.argv[1:3]; ang=int(sys.argv[3]) if len(sys.argv)>3 else 30; sys.argv=['ver.py',B0,'_n','ninguno']; exec(open('ver.py').read()); A=bpy.data.objects['Esqueleto']; A.hide_render=True; sc.cycles.samples=12
P=sorted(a.name for a in bpy.data.actions if a.name.startswith('Pose ')); o=Image.new('RGB',(480*4,560*((len(P)+3)//4)),(205,198,192)); from PIL import ImageDraw
for i,n in enumerate(P):
    ac=bpy.data.actions[n]; A.animation_data_create(); A.animation_data.action=ac; A.animation_data.action_slot=ac.slots[0]; sc.frame_set(0); q=foto(ang,5,0,720,1420,480,560); o.paste(q,((i%4)*480,(i//4)*560),q); ImageDraw.Draw(o).text(((i%4)*480+12,(i//4)*560+10),n[5:],fill=(16,24,32))
o.save(S)
