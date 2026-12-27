# desnudo.py modelo.blend salida : revision del cuerpo sin ropa (frente, tres cuartos, perfil, espalda)
import sys; B,S=sys.argv[1:3]; sys.argv=['ver.py',B,'_nada','ninguno']; exec(open('ver.py').read())
for o in bpy.data.objects:
    if o.name in('Capucha','Sudadera','Short','TenisD','TenisI'): o.hide_render=True
o=Image.new('RGB',(1600,560),(205,198,192))
for i,a in enumerate((0,45,90,180)): m=foto(a,3,{0:0,45:0,90:0,180:0}[a],690,970,400,560); o.paste(m,(i*400,0),m)
o.save(S)
