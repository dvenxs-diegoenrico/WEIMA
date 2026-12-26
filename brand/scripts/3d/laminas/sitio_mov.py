"""sitio_mov.py sitio/assets/img : hojas de cuadros de las animaciones de Weima para el sitio (6 columnas, fondo transparente),
el primer cuadro suelto de cada una, y las piezas 3D, calcomanias y patrones que usa el sitio."""
import sys,os,glob,shutil,numpy as np; from PIL import Image
O=sys.argv[1]; os.makedirs(O+'/mov',exist_ok=True); os.makedirs(O+'/patrones',exist_ok=True); CW,CH,COLS=300,375,6; B='/home/user/WEIMA/brand/elementos/'
for n,pat,paso,tope in(('patina','mg/c/Patina_*.png',2,48),('baila','mg/d/Ritmo_*.png',2,48),('saluda','mg/a/Barbilla_*.png',2,60),('sacude','mg/b/Sacude_*.png',2,54)):
    fs=sorted(glob.glob(pat))[:tope][::paso]; ims=[Image.open(f).convert('RGBA') for f in fs]; a=np.max([np.array(i)[...,3] for i in ims],0); ys,xs=np.nonzero(a>8); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    w,h=x1-x0,y1-y0; s=min(CW*.96/w,CH*.97/h); nw,nh=int(w*s),int(h*s); rows=-(-len(ims)//COLS); S=Image.new('RGBA',(CW*COLS,CH*rows),(0,0,0,0))
    for k,i in enumerate(ims): S.paste(i.crop((x0,y0,x1,y1)).resize((nw,nh),Image.LANCZOS),(k%COLS*CW+(CW-nw)//2,k//COLS*CH+CH-nh-4))
    S.save(f'{O}/mov/{n}.webp',quality=72,method=6); S.crop((0,0,CW,CH)).save(f'{O}/mov/{n}-quieto.webp',quality=82,method=6); print(n,len(ims),'cuadros',rows,'filas',os.path.getsize(f'{O}/mov/{n}.webp')//1024,'KB')
def pieza(src,dst,alto,q=84):
    i=Image.open(src).convert('RGBA'); b=i.getbbox(); i=i.crop(b); s=alto/i.height; i.resize((int(i.width*s),alto),Image.LANCZOS).save(dst,quality=q,method=6)
for s,d,al in(('3d/sudadera-3d.png','prendas/sudadera-3d.webp',560),('3d/patineta-3d.png','prendas/tabla-3d.webp',420),('3d/estrella-3d.png','estrella-3d.webp',300),('calcomanias/weima-patina.png','mov/calco-patina.webp',420),('calcomanias/weima-baila.png','mov/calco-baila.webp',420),('calcomanias/patineta-base.png','mov/calco-patineta.webp',260),('calcomanias/weima-se-sacude.png','mov/calco-sacude.webp',380)): pieza(B+s,f'{O}/{d}',al)
for f in glob.glob(B+'patrones/*.svg'): shutil.copy(f,O+'/patrones/')
