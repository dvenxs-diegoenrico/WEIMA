import sys; from camara import *
CAM={'000':(0,0,52,-2),'045':(45,0,40,-6),'090':(90,0,0,-4),'135':(131,1,-6,-4),'180':(180,1,48,-12)}
def tabla(P,ver=True):
    o={}
    for k,(a,e,dx,dy) in CAM.items():
        f=(cv2.imread(f'../v3/ref/masc_{k}.png',0)>0).astype(np.uint8); m=np.roll(sil(P[e],a,3),(dy,dx),(0,1)); o[k]=round(100*float((m&f)[:410].sum()/(m|f)[:410].sum()),1)
        if ver:
            L=[]
            for y in range(16,232,9):
                A,B=np.nonzero(f[y])[0],np.nonzero(m[y])[0]
                if len(A) and len(B): L.append((round((y-dy-0-(490-1302/2.77))*2.77+40),round((B[0]-A[0])*2.77),round((B[-1]-A[-1])*2.77)))
            print(k,o[k],'(Z, izq modelo-foto, der modelo-foto) u:',L)
    return o
if __name__=='__main__': tabla(carga(sys.argv[1]))
