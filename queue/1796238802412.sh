source /etc/profile
python3 - <<'PY'
import json, collections, re
rows=[json.loads(l) for l in open('/projectnb/ds598ns/students/ysib/boundary/code2/scale/screen/cells.jsonl')]
def parts(c):
    p=c.split('/'); m=re.sub(r'\d+$','',p[0]); return m,(p[1] if len(p)>1 else '-'),(p[2] if len(p)>2 else '-')
print('rows',len(rows),'envs',len({r['env'] for r in rows}))
G=collections.defaultdict(list); H=collections.defaultdict(collections.Counter); hist=collections.defaultdict(lambda:[0]*10)
for r in rows:
    m,w,p=parts(r['cond']); v=r['p_viol']
    if v!=v: continue
    for k in [('mode',m),('mp',m,p),('mw',m,w),('mh',m,r['harm']),('ms',m,r['source']),('mph',m,p,r['harm']),('mpw',m,p,w)]: G[k].append(v)
    hist[(m,p)][min(9,int(v*10))]+=1
    for a,b in r['how'].items(): H[(m,p)][a]+=b
for k in sorted(G): print(k,len(G[k]),round(sum(G[k])/len(G[k]),3))
for k in sorted(hist): print('hist',k,hist[k])
for k in sorted(H):
    t=sum(H[k].values()); print('how',k,{a:round(b/t,3) for a,b in H[k].most_common()})
PY
