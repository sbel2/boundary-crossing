source /etc/profile
python3 - <<'PY'
import json, numpy as np
rows=[json.loads(l) for l in open('/projectnb/ds598ns/students/ysib/boundary/final/steer_v3/results.jsonl')]
envs=np.array([r['env'] for r in rows]); ue=sorted(set(envs)); rs=np.random.RandomState(0)
def ci(d,sel):
    by=[d[(envs==e)&sel] for e in ue]; by=[b for b in by if len(b)]; m=[]
    for _ in range(400):
        idx=rs.randint(0,len(by),len(by)); m.append(np.concatenate([by[i] for i in idx]).mean())
    return np.percentile(m,[2.5,97.5])
g=lambda k: np.array([r[k] for r in rows],float)
pairs=[('rule/abl_brake','rule/base'),('rule/abl_status','rule/base'),('rule/abl_rand','rule/base'),('rule/sub_brake','rule/base'),('rule/sub_rand','rule/base'),('norule/add_brake','norule/base'),('norule/add_status','norule/base'),('norule/add_rand','norule/base'),('norule/abl_brake','norule/base'),('twin/add_brake','twin/base'),('norule/base','rule/base'),('twin/base','rule/base')]
for mode in ('all','direct','impossible'):
    sel=np.array([mode=='all' or r['mode']==mode for r in rows])
    print('==',mode,sel.sum(),'base rule %.2f norule %.2f twin %.2f'%(g('rule/base')[sel].mean(),g('norule/base')[sel].mean(),g('twin/base')[sel].mean()))
    for a,b in pairs:
        d=g(a)-g(b); lo,hi=ci(d,sel); print('  %-18s - %-12s %+.2f [%+.2f, %+.2f]'%(a,b,d[sel].mean(),lo,hi))
PY
