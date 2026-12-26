# alisa cada candidata del gorro y se queda con la cerrada que tenga menos dobleces
import subprocess,re,shutil,sys,numpy as np
from collections import Counter
W=sys.argv[1]; R=[]
for s in sys.argv[2:]:
    o=subprocess.run(['python3','alisa.py',W,'capucha',s],capture_output=True,text=True).stdout; n=re.search(r'dobladas \[([\d, ]+)\]',o)
    q=np.load('q_capucha.npz'); F=[q[k] for k in q.files if q[k].dtype.kind in 'iu' and q[k].ndim==2][0]
    C=Counter(); [C.update([(min(a,b),max(a,b))]) for f in F for a,b in zip(f,np.roll(f,-1)) if a!=b]; ab=sum(v==1 for v in C.values())
    d=int(n[1].split(',')[-1]) if n else 9999; shutil.copy('q_capucha.npz',f'q_capucha_f{s}.npz'); R.append((ab>0,d,ab,s)); print(s,'dobladas',d,'abiertas',ab,flush=True)
b=min(R); shutil.copy(f'q_capucha_f{b[3]}.npz','q_capucha.npz'); print('->',b)
