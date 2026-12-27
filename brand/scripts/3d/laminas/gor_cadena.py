"""misma cadena que acaba.py para el gorro final"""
import numpy as np; from pule import pule,acomoda
def capucha_final(q):
    from acaba_v import visera
    F=q['f']; V=visera('capucha',pule('capucha',acomoda('capucha',q['v']),F)); return V,[tuple(int(i) for i in r if i>=0) for r in F]
