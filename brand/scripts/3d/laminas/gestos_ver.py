# gestos_ver.py b.blend salida.png : catalogo de gestos de cerca
import sys; B,S=sys.argv[1:3]; sys.argv=['ver.py',B,'_n','ninguno']; exec(open('ver.py').read()); sc.cycles.samples=12
def pon(**d):
    for n in('Cabeza','Cara','Parpados'):
        for k in bpy.data.objects[n].data.shape_keys.key_blocks[1:]: k.value=d.get(k.name.replace('.','_'),0) or d.get(k.name.split('.')[0],0)
L=[('base',{},0),('medio',dict(Parpadeo=.5),0),('cerrado',dict(Parpadeo=1),0),('cerrado',dict(Parpadeo=1),45),('guino',dict(Parpadeo_I=1,Sonrisa_I=1),25),('abre',dict(Abre=1),0),('duda',dict(Abre_I=1,Enojo_D=.6),0),('enojo',dict(Enojo=1),0),('pena',dict(Pena=1,Puchero=.8),0),('sonrisa',dict(Sonrisa=1),45),('puchero',dict(Puchero=1),45),('resopla',dict(Resopla=1,Parpadeo=.6),45)]
o=Image.new('RGB',(2400,1500),(205,198,192))
for i,(n,d,a) in enumerate(L): pon(**d); q=foto(a,3,0 if a==0 else 60*a/45,360,470,600,500); o.paste(q,(i%4*600,i//4*500),q)
o.save(S)
