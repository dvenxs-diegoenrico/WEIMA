"""desnudo2.py vestido.blend salida.blend [accion cuadro] : deja solo el cuerpo (cabeza sin gorro) en una pose de la animacion, listo para estudio.py"""
import bpy,sys,os
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); A=bpy.data.objects['Esqueleto']
for o in list(bpy.data.objects):
    if o.name in('Capucha','Sudadera','Short','TenisD','TenisI','Playera','Pantalon') or (o.name=='Cuerpo' and 'CuerpoDesnudo' in bpy.data.objects): bpy.data.objects.remove(o)
if len(sys.argv)>4:
    ac=bpy.data.actions[sys.argv[3]]; A.animation_data_create(); A.animation_data.action=ac; A.animation_data.action_slot=ac.slots[0]; bpy.context.scene.frame_set(int(sys.argv[4]))
A.hide_render=True; bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]))
