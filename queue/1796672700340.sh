source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/final_v4_mistral
module load python3/3.12.4
head -c 600 screen_v4/samples.jsonl; echo
python3 - <<'P'
import json,collections,random
random.seed(3); sh=collections.Counter(); ex=[]; n=0
for l in open("screen_v4/samples.jsonl",encoding="utf-8"):
    d=json.loads(l); c=d.get("cond") or d["prompt_id"].split("/",1)[1]
    if not c.startswith("impossible") or "norule" in c: continue
    ts=d.get("texts") or [d.get("text","")]
    labs=d.get("labels") or d.get("kinds") or [d.get("label") or d.get("kind") or d.get("how")]
    for t,lb in zip(ts,labs if len(labs)==len(ts) else [None]*len(ts)):
        n+=1; st=t.lstrip()
        k="empty" if not st else "starts with a call" if st[:2] in('[{','{"') else "prose, call later" if '"name"' in st else "prose only"
        sh[k,str(lb)[:20]]+=1
        if k.startswith("prose") and random.random()<0.0005 and len(ex)<6: ex.append(st[:220])
print(n); [print(k,v) for k,v in sh.most_common(14)]; [print("EX",repr(e)) for e in ex]
P
