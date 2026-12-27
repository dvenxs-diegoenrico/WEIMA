# filma.py esqueleto.blend carpeta tramo : cuadros de las dos animaciones
import sys,os; B0,D_,TR=sys.argv[1:4]; sys.argv=['ver.py',B0,'_n','ninguno']; exec(open('ver.py').read()); os.makedirs(D_,exist_ok=True); A=bpy.data.objects['Esqueleto']; A.hide_render=True; sc.cycles.samples=8; k=bpy.data.objects['Capucha'].data.shape_keys
L=[('Reposo',f,18) for f in range(0,96,3)]+[('Camina',f,55) for f in range(0,24,2)]+[('Gestos',f,22) for f in range(0,144,2)]; a_,b_=map(int,TR.split(','))
for i,(n,f_,a) in list(enumerate(L))[a_:b_]:
    ac=bpy.data.actions[n]; A.animation_data_create(); A.animation_data.action=ac; A.animation_data.action_slot=ac.slots[0]; sc.frame_set(f_); q=foto(a,4,20,400,680,480,480).resize((460,460)) if n=='Gestos' else foto(a,4,0,690,1400,460,480); o=Image.new('RGB',(460,480),(0,71,187)); o.paste(q,(0,0),q); o.save(f'{D_}/{i:03d}.png')
