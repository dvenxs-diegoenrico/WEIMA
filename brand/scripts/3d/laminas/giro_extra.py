"""giro_extra.py carpeta_giro sitio/assets/img [flip] : del giro de 60 vistas saca la cabeza que sigue al cursor (23 vistas) y el Weima de la esquina de la pagina Marca. Con `flip`, tambien los cuadros sueltos del brandbook."""
import sys,os; from PIL import Image
D,O=sys.argv[1:3]; G=lambda k:Image.open(f'{D}/g_{k%60:02d}.png').convert('RGBA'); C=360
S=Image.new('RGBA',(C*6,C*4),(0,0,0,0))
for i in range(23):
    f=G(49+i).crop((70,18,590,538)).resize((C,C),Image.LANCZOS); S.paste(f,(i%6*C,i//6*C))
    if i==11: f.save(O+'/cabeza-frente.webp',quality=84,method=6)
S.save(O+'/cabeza.webp',quality=74,method=6); S=Image.new('RGBA',(1100,900),(0,0,0,0))
for k in range(60):
    f=G(k); S.paste(f.resize((110,150),Image.LANCZOS),(k%10*110,k//10*150))
    if len(sys.argv)>3: f.resize((220,300),Image.LANCZOS).save(f'{sys.argv[3]}/{k:02d}.png')
S.save(O+'/marca/esquina.webp',quality=76,method=6); print('cabeza',os.path.getsize(O+'/cabeza.webp')//1024,'KB, esquina',os.path.getsize(O+'/marca/esquina.webp')//1024,'KB')
