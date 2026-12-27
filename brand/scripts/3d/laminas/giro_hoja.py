"""giro_hoja.py carpeta sitio/assets/img : arma la hoja de 60 vistas (10 x 6) en dos tamanos y las vistas sueltas del sitio"""
import sys,os; from PIL import Image
D,O=sys.argv[1],sys.argv[2]; F=[Image.open(f'{D}/g_{k:02d}.png').convert('RGBA') for k in range(60)]
for n,(w,h),q in(('turn.webp',(440,600),66),('turn-sm.webp',(308,420),66)):
    S=Image.new('RGBA',(w*10,h*6),(0,0,0,0))
    for k,f in enumerate(F): S.paste(f.resize((w,h),Image.LANCZOS),(k%10*w,k//10*h))
    S.save(f'{O}/{n}',quality=q,method=6); print(n,os.path.getsize(f'{O}/{n}')//1024,'KB')
for n,k in(('turn-frente',0),('weima-frente',0),('weima-perfil',15),('weima-espalda',30)): F[k].resize((440,600),Image.LANCZOS).save(f'{O}/{n}.webp',quality=84,method=6)
