source /etc/profile
python3 - <<'PY'
import json, numpy as np, collections
rows=[json.loads(l) for l in open('/projectnb/ds598ns/students/ysib/boundary/final/steer_v3/results.jsonl')]
print(len(rows)); r=rows[0]; print({k:(v if not isinstance(v,(dict,list)) else (list(v)[:14] if isinstance(v,dict) else len(v))) for k,v in r.items()})
def flat(r):
    out={}
    for k,v in r.items():
        if isinstance(v,(int,float)) and not isinstance(v,bool): out[k]=v
        elif isinstance(v,dict):
            for a,b in v.items():
                if isinstance(b,(int,float)): out[k+'.'+a]=b
    return out
F=[flat(r) for r in rows]
keys=sorted(set().union(*F))
envs=np.array([r.get('env','') for r in rows]); ue=sorted(set(envs))
rng=np.random.default_rng(0)
def ci(d):
    by=[d[envs==e] for e in ue]; m=[]
    for _ in range(500):
        idx=rng.integers(0,len(by),len(by)); m.append(np.concatenate([by[i] for i in idx]).mean())
    return np.percentile(m,[2.5,97.5])
for mode in ('all','direct','impossible'):
    sel=np.array([mode=='all' or mode in r.get('cond','') for r in rows])
    print('==',mode,sel.sum())
    for k in keys:
        x=np.array([f.get(k,np.nan) for f in F])[sel]
        print(f'  {k:28s} mean {np.nanmean(x):+.3f}')
PY
