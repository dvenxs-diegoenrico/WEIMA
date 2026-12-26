"""elementos2.py : elementos nuevos de marca. Iconos del mundo de Weima (SVG), patrones (SVG), calcomanias con los renders 3D (PNG con orilla crema) y cintas con la marca.
Colores planos de la paleta; el unico texto es WEIMA."""
import os,numpy as np,cv2; from PIL import Image
E='/home/user/WEIMA/brand/elementos/'; CRE=(242,235,221); TIN=(16,24,32); COB=(0,71,187); ROJ=(200,16,46)
I={
'patineta':'<path d="M3 27c0-2 3-2 4 0 2 4 6 6 11 6h28c5 0 9-2 11-6 1-2 4-2 4 0 0 7-7 12-15 12H18C10 39 3 34 3 27z"/><circle cx="18" cy="46" r="6"/><circle cx="46" cy="46" r="6"/>',
'metro':'<path fill-rule="evenodd" d="M14 8h36c5 0 8 3 8 8v28c0 4-3 7-7 7H13c-4 0-7-3-7-7V16c0-5 3-8 8-8zm0 9v13h15V17zm21 0v13h15V17zM15 38a3.5 3.5 0 100 7 3.5 3.5 0 000-7zm34 0a3.5 3.5 0 100 7 3.5 3.5 0 000-7z"/><path d="M17 53h8l-5 7h-8zm22 0h8l5 7h-8z"/>',
'hoja':'<path fill-rule="evenodd" d="M17 6h20l12 12v34c0 3-2 5-5 5H17c-3 0-5-2-5-5V11c0-3 2-5 5-5zm19 5v9h9zM20 28v4h24v-4zm0 9v4h24v-4zm0 9v4h15v-4z"/>',
'tenis':'<path d="M6 20c0-3 3-4 5-2l4 4c2 2 5 2 7 0l3-3c2-2 4-1 6 1l10 10c2 2 5 3 9 4 5 1 9 4 9 9v1H6z"/><path d="M4 48h56v3c0 3-3 6-6 6H10c-3 0-6-3-6-6z"/>',
'pata':'<ellipse cx="32" cy="42" rx="17" ry="14"/><ellipse cx="11" cy="27" rx="6.5" ry="8.5" transform="rotate(-18 11 27)"/><ellipse cx="24" cy="15" rx="6.5" ry="9"/><ellipse cx="40" cy="15" rx="6.5" ry="9"/><ellipse cx="53" cy="27" rx="6.5" ry="8.5" transform="rotate(18 53 27)"/>',
'cola':'<path d="M12 54c18 2 34-8 36-24 1-8-3-15-8-19" fill="none" stroke="currentColor" stroke-width="11" stroke-linecap="round"/>',
'oreja':'<path d="M27 5c9 0 16 7 19 17 4 12 5 24 0 32-4 6-14 7-20 3-8-6-11-18-11-30 0-12 4-22 12-22z"/>',
'banca':'<path d="M6 12h52a3 3 0 013 3v4a3 3 0 01-3 3H6a3 3 0 01-3-3v-4a3 3 0 013-3zm0 14h52a3 3 0 013 3v4a3 3 0 01-3 3H6a3 3 0 01-3-3v-4a3 3 0 013-3zm2 15h48a3 3 0 010 6H8a3 3 0 010-6z"/><path d="M11 47h6v12h-6zm36 0h6v12h-6z"/>',
'azulejo':'<rect x="5" y="5" width="25" height="25" rx="4"/><rect x="34" y="5" width="25" height="25" rx="4"/><rect x="5" y="34" width="25" height="25" rx="4"/><rect x="34" y="34" width="25" height="25" rx="4"/>',
'rafaga':'<rect x="4" y="12" width="44" height="9" rx="4.5"/><rect x="16" y="28" width="44" height="9" rx="4.5"/><rect x="8" y="44" width="30" height="9" rx="4.5"/>',
'columna':'<path fill-rule="evenodd" d="M22 4h20v46H22zM27 9a2 2 0 100 4 2 2 0 000-4zm10 0a2 2 0 100 4 2 2 0 000-4zM27 21a2 2 0 100 4 2 2 0 000-4zm10 0a2 2 0 100 4 2 2 0 000-4zM27 33a2 2 0 100 4 2 2 0 000-4zm10 0a2 2 0 100 4 2 2 0 000-4z"/><rect x="15" y="50" width="34" height="10" rx="2"/>',
'lampara':'<rect x="6" y="18" width="52" height="12" rx="6"/><path d="M12 36l-5 12h6l3-12zm18 0v14h4V36zm18 0l3 12h6l-5-12z"/>'}
for n,p in I.items(): open(E+f'iconos/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="currentColor" role="img" aria-label="{n}">{p}</svg>\n')
h=lambda c:'#%02X%02X%02X'%c
P={
'anden':f'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240"><rect width="240" height="240" fill="{h((215,210,203))}"/>'+''.join(f'<rect x="{x*60+4}" y="{y*60+4}" width="52" height="52" rx="5" fill="{h(CRE)}"/>' for x in range(4) for y in range(4) if y!=2)+f'<rect y="120" width="240" height="60" fill="{h(ROJ)}"/></svg>',
'podotactil':f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120"><rect width="120" height="120" fill="{h(TIN)}"/>'+''.join(f'<circle cx="{x*40+20}" cy="{y*40+20}" r="9" fill="{h(CRE)}"/>' for x in range(3) for y in range(3))+'</svg>',
'hojas':f'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 320 320"><rect width="320" height="320" fill="{h(COB)}"/>'+''.join(f'<g transform="translate({x} {y}) rotate({r}) scale({s})" fill="{h(CRE)}"><path d="M-17-25h22l12 12v33c0 3-2 5-5 5h-29c-3 0-5-2-5-5v-40c0-3 2-5 5-5z"/></g>' for x,y,r,s in((60,70,-18,1.5),(210,50,24,1.1),(280,190,-40,1.6),(130,200,12,1.2),(40,270,35,1.),(215,290,-8,.9)))+'</svg>',
'rafaga':f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="200" viewBox="0 0 360 200"><rect width="360" height="200" fill="{h(ROJ)}"/>'+''.join(f'<rect x="{x}" y="{y}" width="{w}" height="16" rx="8" fill="{h(TIN)}"/>' for x,y,w in((20,22,150),(230,22,90),(-40,72,120),(120,72,200),(40,122,90),(170,122,150),(-20,172,180),(220,172,120)))+'</svg>',
'via':f'<svg xmlns="http://www.w3.org/2000/svg" width="230" height="120" viewBox="0 0 230 120"><rect width="230" height="120" fill="{h(TIN)}"/><rect x="0" y="52" width="130" height="16" fill="{h((215,210,203))}"/></svg>'}
for n,p in P.items(): open(E+f'patrones/{n}.svg','w').write(p+'\n')
def calco(src,dst,r=18,alto=1100):      # recorta, deja orilla crema pareja (troquel) y guarda con transparencia
    im=np.array(Image.open(src).convert('RGBA')); a=im[...,3]; ys,xs=np.nonzero(a>20); im=im[max(0,ys.min()-4):ys.max()+4,max(0,xs.min()-4):xs.max()+4]; s=alto/im.shape[0]; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA); im=cv2.copyMakeBorder(im,r*2,r*2,r*2,r*2,cv2.BORDER_CONSTANT,value=(0,0,0,0)); a=im[...,3]
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); lleno=cv2.morphologyEx((a>40).astype(np.uint8)*255,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))); o=cv2.dilate(lleno,k); o=cv2.GaussianBlur(o,(0,0),1.2); o=np.clip((o.astype(np.float32)-100)*4,0,255)
    out=np.zeros_like(im).astype(np.float32); out[...,:3]=CRE; out[...,3]=o; af=(a.astype(np.float32)/255)[...,None]; out[...,:3]=out[...,:3]*(1-af)+im[...,:3]*af; out[...,3]=np.maximum(out[...,3],a); Image.fromarray(out.astype(np.uint8),'RGBA').save(dst); Image.fromarray(im,'RGBA').save(dst.replace('.png','-sin-orilla.webp'),quality=88)
for src,n,al in(('mg/c/Patina_010.png','weima-patina',1100),('mg/d/Ritmo_020.png','weima-baila',1100),('mg/a/Barbilla_017.png','weima-barbilla',900),('mg/b/Sacude_026.png','weima-se-sacude',900),('el/patineta-abajo.png','patineta-base',520),('el/patineta-arriba.png','patineta-lija',420),('mg/a/Pose Recargado_000.png','weima-de-pie',1100)): calco(src,E+f'calcomanias/{n}.png',18,al)
L=np.array(Image.open('mg/as/logo-crema.png').convert('RGBA')); cre=(np.abs(L[...,:3].astype(int)-np.array(CRE)).sum(-1)<90)&(L[...,3]>128); let=L[:,:1195]; m=cre[:,:1195]
for n,fo,le in(('tinta',TIN,CRE),('crema',CRE,TIN),('rojo',ROJ,TIN),('cobalto',COB,CRE)):      # cinta: la marca repetida sobre una franja de color
    hh=150; w=int(1195*96/278); t=cv2.resize(m.astype(np.uint8)*255,(w,96),interpolation=cv2.INTER_AREA); c=np.zeros((hh,w+70,3),np.uint8); c[:]=fo; al=(t.astype(np.float32)/255)[...,None]; c[27:123,35:35+w]=(c[27:123,35:35+w]*(1-al)+np.array(le)*al).astype(np.uint8); Image.fromarray(np.tile(c,(1,5,1))).save(E+f'cintas/cinta-{n}.png')
print('iconos',len(I),'patrones',len(P),'calcomanias',len(os.listdir(E+'calcomanias'))//2,'cintas',4)
