"""calcomanias.py renders_weima renders_patineta : arma las siete calcomanias (orilla crema y version sin orilla) con los renders del acabado actual, y las copias ligeras del sitio.
renders_weima: mg_render.py r9.blend carpeta <accion> <angulo> <cuadro>... ; renders_patineta: pat.blend con materiales.mejora()"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from calco import calco; from PIL import Image
N,T=sys.argv[1:3]; B=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=B+'/elementos/calcomanias/'; W=B+'/../prototipo/assets/img/marca/'
for src,n,al in ((N+'/Patina_010.png','weima-patina',1100),(N+'/Ritmo_020.png','weima-baila',1100),(N+'/Barbilla_017.png','weima-barbilla',900),(N+'/Sacude_012.png','weima-se-sacude',900),(N+'/Pose Recargado_000.png','weima-de-pie',1100),(T+'/patineta-abajo.png','patineta-base',520),(T+'/patineta-arriba.png','patineta-lija',420)):
    calco(src,D+n+'.png',18,al); i=Image.open(D+n+'.png').convert('RGBA'); i=i.crop(i.getbbox()); i.resize((max(1,int(i.width*520/i.height)),520),Image.LANCZOS).save(W+f'c-{n}.webp',quality=80,method=6); print(n,i.size)
