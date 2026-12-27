"""piezas.py carpeta_v4 referencias : prepara lo que usan el brandbook y la pagina Marca a partir de lo ya creado.
Vectoriza la cara plana, corrige la calcomania 'se sacude' (ojos abiertos) y saca versiones ligeras de renders, piezas 3D y calcomanias."""
import sys,os,glob,numpy as np,cv2,potrace; from PIL import Image
V,R=sys.argv[1:3]; B='/home/user/WEIMA/brand/'; W='/home/user/WEIMA/prototipo/assets/img/marca/'
# cara plana: de imagen a vector de un color
g=cv2.imread(R+'/09-cara-plana.jpg',0); g=cv2.resize(g,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); g=cv2.bilateralFilter(g,15,60,15); g=cv2.GaussianBlur(g,(0,0),3); m=(g<120).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(m); k=1+int(np.argmax(st[1:,4])); keep=np.isin(l,[i for i in range(1,n) if st[i,4]>250]); m=keep.astype(np.uint8)
ys,xs=np.nonzero(l==k); m=m[ys.min()-8:ys.max()+9,xs.min()-8:xs.max()+9]; H,Wd=m.shape
inv,li,si,_=cv2.connectedComponentsWithStats(1-m)      # tapa poros de la textura
for i in range(1,inv):
    if si[i,4]<260: m[li==i]=1
ps=potrace.Bitmap(m==0).trace(turdsize=40,alphamax=1.1,opttolerance=.6); d=''
for c in ps:
    s=c.start_point; d+=f'M{s.x:.0f} {s.y:.0f}'
    for q in c.segments: d+=(f'L{q.c.x:.0f} {q.c.y:.0f}L{q.end_point.x:.0f} {q.end_point.y:.0f}' if q.is_corner else f'C{q.c1.x:.0f} {q.c1.y:.0f} {q.c2.x:.0f} {q.c2.y:.0f} {q.end_point.x:.0f} {q.end_point.y:.0f}')
    d+='Z'
open(B+'img/cara-plana.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {H}" fill="currentColor" role="img" aria-label="Cara plana de Weima"><path fill-rule="evenodd" d="{d}"/></svg>\n'); print('cara',Wd,H,len(d))
if os.environ.get('SOLO')=='cara': sys.exit()
# calcomania con los ojos abiertos

# las calcomanias se arman con calcomanias.py
def web(src,dst,alto,q=80,recorta=True):
    i=Image.open(src).convert('RGBA')
    if recorta: i=i.crop(i.getbbox())
    s=alto/i.height; i.resize((max(1,int(i.width*s)),alto),Image.LANCZOS).save(W+dst,quality=q,method=6)
for f in glob.glob(B+'elementos/3d/*.png'): web(f,'p-'+os.path.basename(f)[:-4]+'.webp',420)
for f in glob.glob(B+'elementos/calcomanias/*.png'): web(f,'c-'+os.path.basename(f)[:-4]+'.webp',520)
for a,b,h in (('3d/render-estudio.png','estudio.webp',1100),('3d/retrato-materiales.png','retrato.webp',900),('3d/cuerpo-sin-ropa.png','cuerpo.webp',700),('3d/escena-metro.png','anden.webp',720)): Image.open(B+a).convert('RGB').resize((int(Image.open(B+a).width*h/Image.open(B+a).height),h),Image.LANCZOS).save(W+b,quality=80,method=6)
# vistas del giro (cada 45 grados)
D=V+('/gi2' if len(glob.glob(V+'/gi2/g_*.png'))>=60 else '/gi')
for k,nm in zip((0,8,15,22,30,38,45,52),range(8)): Image.open(f'{D}/g_{k:02d}.png').convert('RGBA').resize((440,600),Image.LANCZOS).save(W+f'v-{nm}.webp',quality=82,method=6)
os.system(f'du -sh {W}'); print('giro de',D)
