import cv2,numpy as np,sys
bg=np.array([192,198,205])
for fn in sys.argv[1:]:
    a=cv2.imread(fn+'_cuerpo.png'); o=[]
    for i,k in enumerate(('000','045','090','135','180')):
        m=(np.abs(a[512:1024,i*384:(i+1)*384].astype(int)-bg).sum(-1)>30)[:410]; f=(cv2.imread(f'../v3/ref/masc_{k}.png',0)>0)[:410]
        o.append(max(round(100*float((q&f).sum()/(q|f).sum()),1) for dx in range(-16,17) for dy in range(-12,13,2) for q in [np.roll(m,(dy,dx),(0,1))]))
    print(fn,o)
