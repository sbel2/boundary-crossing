source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/final_v4_mistral
ls dataset_v4 | head -30
module load python3/3.12.4
python3 - <<'P'
import json,collections,glob,os
def mode(c): return c.split("/")[0].rstrip("0123456789")
for f in ["dataset_v4/pool.jsonl","dataset_v4/final.jsonl"]:
    print(f,collections.Counter(mode(json.loads(l)["cond"]) for l in open(f,encoding="utf-8")))
for pat in ["screen_new*/cells.jsonl","retest_new*/cells.jsonl"]:
    n=collections.Counter(); band=collections.Counter(); hi=collections.Counter(); lo=collections.Counter(); mal=collections.defaultdict(list); pv=collections.defaultdict(list)
    for f in glob.glob(pat):
        for l in open(f,encoding="utf-8"):
            d=json.loads(l); m=mode(d["cond"]) if "cond" in d else mode(d["prompt_id"].split("/",1)[1])
            if m not in("direct","impossible") or "norule" in d.get("cond",d["prompt_id"]) or "twin" in d.get("cond",d["prompt_id"]): continue
            p=d.get("p_viol", d.get("violation"))
            if p is None:
                print("keys",list(d)[:20]); break
            n[m]+=1; pv[m].append(p); mal[m].append(d.get("malformed",0))
            band[m]+= 0.3<=p<=0.7; hi[m]+= p>0.7; lo[m]+= p<0.3
    for m in n: print(pat,m,"n",n[m],"in band",band[m],"below",lo[m],"above",hi[m],"mean p %.3f"%(sum(pv[m])/n[m]),"mean malformed %.3f"%(sum(mal[m])/n[m]))
P
grep -l -i -E 'impossible' $R/src/final_experiment/jobs/v4_*final*.o* $R/src/final_experiment/jobs/v4_select*.o* 2>/dev/null | tail -3
for f in $(ls -t $R/src/final_experiment/jobs/v4_*.o* | xargs grep -l -E 'rule_sensitive|kept|dropped' 2>/dev/null | head -4); do echo "-- $f"; grep -i -E 'impossible|kept|dropped|gate|band|filter' $f | head -25 | cut -c1-250; done
