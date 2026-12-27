# pre.py w.npz salida.png piezas : vista rapida, frente / tres cuartos / perfil / espalda / desde abajo
import sys,numpy as np; W,S,K=sys.argv[1],sys.argv[2],sys.argv[3].split(','); m=np.load(W); np.savez('_pre.npz',**{k:m[k] for k in m.files if k[:-2] in K}); sys.argv=['ver.py','_pre.npz','_n','ninguno']; exec(open('ver.py').read()); sc.cycles.samples=8
o=Image.new('RGB',(2250,480),(205,198,192))
for i,(a,el) in enumerate(((0,3),(45,3),(90,3),(180,3),(20,-40))): q=foto(a,el,0,960,960,450,480); o.paste(q,(i*450,0),q)
o.save(S)
