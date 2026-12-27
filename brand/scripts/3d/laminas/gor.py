# gor.py w_capucha.npz salida.png : vista rapida del gorro sobre las demas piezas, junto a la lamina
import sys,numpy as np; W,S=sys.argv[1:3]; m=np.load('w64.npz'); g=np.load(W); from pule import acomoda
P={}
for k in 'cabeza oreja ojos nariz pestana cuello forro vuelta sudadera cordon punta'.split(): P[k+'_v']=acomoda(k,m[k+'_v']); P[k+'_t']=m[k+'_t']
import os
if os.environ.get('OREJA'): _o=np.load(os.environ['OREJA']); P['oreja_v']=acomoda('oreja',_o['oreja_v']); P['oreja_t']=_o['oreja_t']
from acaba_v import visera
from pule import pule; F=g['f'] if 'f' in g else None
if F is not None: P['capucha_v']=visera('capucha',pule('capucha',acomoda('capucha',g['v']),F)); P['capucha_t']=np.r_[F[:,:3],F[:,[0,2,3]]]      # malla final, misma cadena que acaba.py
else: P['capucha_v']=visera('capucha',acomoda('capucha',g['capucha_v'].astype(float))); P['capucha_t']=g['capucha_t']
np.savez(S+'.npz',**P); sys.argv=['ver.py',S+'.npz','_n','ninguno']; exec(open('ver.py').read()); sc.cycles.samples=8
o_=bpy.data.objects['capucha']; o_.name='Capucha'; o_.data.attributes.new('id','FLOAT','POINT'); espalda.crea()
o=Image.new('RGB',(2100,860),(205,198,192)); FO={0:-143,45:-106,90:(192-173)*2.77+394-450,131:17,180:-130}
for i,(k,a) in enumerate((('000',0),('045',45),('090',90),('135',131),('180',180))):
    x0={'000':95,'045':115,'090':60,'135':50,'180':100}[k]; w=225; im=Image.open(f'../v3/ref/cuerpo_{k}.png').convert('RGB').crop((x0,10,x0+w,240)).resize((420,430),3); o.paste(im,(i*420,0)); q=foto(a,3,FO[a]+(x0+w/2-192)*2.77,40+(125-16)*2.77+(0 if a<180 else 12),w*2.77,420,430); o.paste(q,(i*420,430),q)
o.save(S)
