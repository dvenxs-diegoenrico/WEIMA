import sys,subprocess,re,shutil
W=sys.argv[1]
for k in sys.argv[2:]:
    b=[]
    for s in ('_1','_2','_3'):
        o=subprocess.run(['python3','dobla.py',W,k,s],capture_output=True,text=True).stdout; m=re.search(r'dobladas (\d+)',o); b.append((int(m[1]) if m else 9999,s))
    d,s=min(b); shutil.copy(f'q_{k}{s}.npz',f'q_{k}.npz'); print(k,b,'->',s,flush=True)
    if d: print('  ',subprocess.run(['python3','alisa.py',W,k,s],capture_output=True,text=True).stdout.strip(),flush=True)
