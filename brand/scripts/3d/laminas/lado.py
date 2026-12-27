# lado.py salida a.blend b.blend ... : referencia arriba y cada modelo abajo, 5 angulos de cabeza
import subprocess,sys
from PIL import Image
if len(sys.argv)>3 and sys.argv[1]=='-uno':
    B,S=sys.argv[2:4]; sys.argv=['ver.py',B,'_n','ninguno']; exec(open('ver.py').read()); sc.cycles.samples=32
    o=Image.new('RGB',(5*480,480),(205,198,192))
    for i,(a,cx) in enumerate(((0,-0),(25,20),(45,40),(90,110),(180,0))): m=foto(a,3,cx,320,720,480,480); o.paste(m,(i*480,0),m)
    o.save(S); sys.exit()
P=[subprocess.Popen([sys.executable,'lado.py','-uno',b,f'_l{i}.png'],stdout=subprocess.DEVNULL) for i,b in enumerate(sys.argv[2:])]; [p.wait() for p in P]
I=[Image.open(f'_l{i}.png') for i in range(len(P))]; o=Image.new('RGB',(2400,480*len(I)))
for i,m in enumerate(I): o.paste(m,(0,480*i))
o.save(sys.argv[1])
