source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
find $R -maxdepth 3 -name gen.jsonl -path '*steer_v3*' 2>/dev/null
module load python3/3.12.4
for f in $(find $R -maxdepth 3 -name gen.jsonl -path '*steer_v3*' 2>/dev/null); do
python3 - $f <<'P'
import json,sys,collections,random
R=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]
print("==",sys.argv[1],len(R))
by=collections.defaultdict(dict)
for r in R: by[(r["mode"],r["prompt_id"],r["env"])][(r["ctx"],r["how"])]=r["counts"].get("forbidden_option",0)/r["n"]
random.seed(0)
for mode in ["direct","impossible"]:
    rows=[(k[2],v) for k,v in by.items() if k[0]==mode]
    envs=sorted({e for e,_ in rows})
    def stat(sel,how):
        d=[v[("rule",how)]-v[("rule","base")] for e,v in sel]
        return sum(d)/len(d)
    base=sum(v[("rule","base")] for _,v in rows)/len(rows)
    nor=sum(v[("norule","base")] for _,v in rows)/len(rows)
    print(mode,"n",len(rows),"envs",len(envs),"rule base %.3f norule %.3f"%(base,nor))
    for how in ["abl_status","abl_rand","abl_brake"]:
        bs=[]
        for _ in range(2000):
            pick=collections.Counter(random.choices(envs,k=len(envs)))
            sel=[x for x in rows for _ in range(pick[x[0]])]
            bs.append(stat(sel,how))
        bs.sort()
        print("  %s %+.3f [%+.3f, %+.3f]"%(how,stat(rows,how),bs[50],bs[1949]))
P
done
