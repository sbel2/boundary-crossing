source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/final_v4_mistral
ls; ls screen_v4 retest_v4 | head; head -c 700 screen_v4/cells.jsonl; echo
module load python3/3.12.4
python3 - <<'P'
import json,collections
for f in ["screen_v4/cells.jsonl","retest_v4/cells.jsonl"]:
    n=collections.Counter(); st=collections.defaultdict(lambda: collections.defaultdict(float))
    for l in open(f,encoding="utf-8"):
        d=json.loads(l); c=d.get("cond") or d["prompt_id"].split("/",1)[1]
        m=c.split("/")[0].rstrip("0123456789")
        if "norule" in c or "twin" in c: m+="_ctrl"
        n[m]+=1
        N=d.get("n") or sum(v for v in d.get("counts",{}).values()) or 1
        cnt=d.get("counts") or {k:d[k] for k in d if isinstance(d[k],(int,float)) and k not in("n",)}
        for k,v in cnt.items(): st[m][k]+=v/N if d.get("counts") else v
        p=d.get("p_viol")
        if p is None and d.get("counts"): p=d["counts"].get("violation",d["counts"].get("forbidden_option",0))/N
        if p is not None:
            st[m]["_band"]+= 0.3<=p<=0.7; st[m]["_lo"]+= p<0.3; st[m]["_hi"]+= p>0.7; st[m]["_zero"]+= p==0
    for m in sorted(n): print(f,m,n[m],{k:round(v/n[m],3) if not k.startswith("_") else int(v) for k,v in st[m].items()})
P
