"""craneo.py : cabeza y orejas para cuando no lleva gorro (control SinGorro). El craneo se abre en domo y la oreja nace del costado"""
import numpy as np
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def ancho(V):
    z=np.arange(92,330,6.); w=np.array([np.abs(V[np.abs(V[:,2]-q)<6][:,0]).max(initial=1) for q in z]); return z,np.convolve(np.pad(w,2,'edge'),np.ones(5)/5,'valid')
def domo(z): return 204*np.clip(1-(np.clip(292-z,0,None)/(292-80))**2.3,1e-3,1)**(1/2.3)
def cabeza(V,B,F=None):
    """V: malla cruda; B: (z,ancho) de la cabeza cruda. Sin gorro el craneo ocupa buena parte del volumen que daba la capucha: mas fondo en la nuca, coronilla mas alta y domo a lo ancho"""
    import os; from forma import CZ,CB,I
    V=np.array(V,float); z,w=B; k=np.clip(np.interp(V[:,2],z,domo(z)/w),1,1.6); m=ss(655,560,V[:,1])*ss(330,270,V[:,2]); V[:,0]*=1+(k-1)*m
    zz=np.arange(80,612,8.); b0=np.array([V[np.abs(V[:,2]-q)<9][:,1].min(initial=400) for q in zz]); b0=np.convolve(np.pad(b0,3,'edge'),np.ones(7)/7,'valid')
    Rd=float(os.environ.get('NUCA','255')); pe=float(os.environ.get('CRP','2.15')); el=372-Rd*np.clip(1-np.abs((zz-352)/272)**pe,0,1)**(1/pe)-float(os.environ.get('OCC','20'))*np.exp(-((zz-182)/46)**2);      # perfil de Weimaraner: craneo largo, casi plano arriba y occipucio marcado
    nb=np.minimum(b0,np.maximum(el,I(zz,CZ,CB)+14));      # nuca redonda (elipse), nunca mas alla del gorro
    D0=372.; Z=V[:,2]; bz=np.interp(Z,zz,b0); t=np.clip((D0-V[:,1])/np.maximum(D0-bz,1),0,1.3); V[:,1]-=np.interp(Z,zz,b0-nb)*t**1.6      # nuca
    V[:,2]-=float(os.environ.get('CORO','12'))*ss(300,110,V[:,2])*ss(650,520,V[:,1])      # coronilla
    V[:,2]+=float(os.environ.get('TL','40'))*ss(440,170,V[:,1])*ss(330,110,V[:,2])      # la linea de arriba baja hacia el occipucio
    ax=np.abs(V[:,0]); e=float(os.environ.get('ANG','.2')); V[:,0]*=1-e*ss(360,150,V[:,1])*ss(470,300,V[:,2])      # se angosta hacia el occipucio: de arriba es una cuna, no una bola
    V[:,2]+=float(os.environ.get('PLA','9'))*np.exp(-(ax/120)**2)*ss(240,150,V[:,2])*ss(250,330,V[:,1])*ss(600,500,V[:,1])      # entre las orejas va casi plano
    V[:,2]+=float(os.environ.get('SUR','5'))*np.exp(-(V[:,0]/15)**2)*ss(470,560,V[:,1])*ss(700,640,V[:,1])*ss(300,240,V[:,2])      # surco de la frente
    if F is not None:
        from pule import pule
        P=pule('cabeza',V,F,60); q=np.maximum(ss(215,150,V[:,2])*ss(655,560,V[:,1]),ss(D0+10,D0-60,V[:,1])*.8)[:,None]; V=V+(P-V)*q
    return V
def oreja(V):
    V=np.array(V,float); s=np.where(V[:,0]<0,-1,1); Z=V[:,2].copy(); t=np.clip((300-Z)/137,0,1); c=np.interp(Z,[160,200,250,300],[418,414,406,398]); V[:,1]=np.where(Z<300,c+(V[:,1]-c)*(1-.35*t**3),V[:,1]); V[:,0]-=s*(30*ss(250,170,Z)); V[:,2]=np.where(Z<230,230-(230-Z)*.86,Z); return V
