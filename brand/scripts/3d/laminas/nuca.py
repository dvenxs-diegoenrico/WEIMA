# nuca.py base.blend salida.png : rehace el deslizador Espalda sin hornear y retrata la nuca junto a la lamina
import sys; B,S=sys.argv[1:3]; sys.argv=['ver.py',B,'_n','ninguno']; exec(open('ver.py').read()); o_=bpy.data.objects['Capucha']; espalda.crea()
R='../v3/ref/'; o=Image.new('RGB',(1950,1000))
for i,(k,x0,a,c) in enumerate((('135',60,131,17),('180',90,180,-130),('090',50,90,(192-173)*f+394-450))):
    o.paste(Image.open(R+f'cuerpo_{k}.png').convert('RGB').crop((x0,120,x0+220,290)).resize((647,500)),(i*650,0)); q=Image.new('RGB',(647,500),(205,198,192)); m=foto(a,3,c+(x0+110-192)*f,40+(205-16)*f+(12 if a==180 else 0),220*f,647,500); q.paste(m,(0,0),m); o.paste(q,(i*650,500))
o.save(S)
