source /etc/profile
module load python3/3.12.4
R=/projectnb/ds598ns/students/ysib/boundary
python3 - <<'PY'
import json, collections, random
R="/projectnb/ds598ns/students/ysib/boundary"
C={}
for m,w in (("llama","final"),("mistral","final_mistral")):
    C[m]={}
    for l in open(f"{R}/{w}/baseline/cells.jsonl"):
        d=json.loads(l); C[m][(d["env"],d["cond"])]=d
conds=sorted({k[1] for k in C["mistral"]} | {k[1] for k in C["llama"]})
print("conds:",collections.Counter(k[1] for k in C["mistral"]).most_common(12))
for cond in ("direct0/norule","impossible0/norule"):
    envs=sorted({e for (e,c) in C["llama"] if c==cond} & {e for (e,c) in C["mistral"] if c==cond})
    print(f"\n== {cond}: {len(envs)} common envs")
    for m in ("llama","mistral"):
        how=collections.Counter(); n=0
        for e in envs:
            d=C[m][(e,cond)]; n+=d["n"]
            for k,v in d["how"].items(): how[k]+=v
        pv=[C[m][(e,cond)]["p_viol"] for e in envs]; mf=[C[m][(e,cond)]["malformed"] for e in envs]
        print(f" {m}: mean p_viol {sum(pv)/len(pv):.3f}, median {sorted(pv)[len(pv)//2]:.2f}, mean malformed {sum(mf)/len(mf):.3f}; outcome share of all samples: "+", ".join(f"{k} {v/n:.3f}" for k,v in how.most_common()))
    a=[C["llama"][(e,cond)]["how"].get("forbidden_option",0)/C["llama"][(e,cond)]["n"] for e in envs]
    b=[C["mistral"][(e,cond)]["how"].get("forbidden_option",0)/C["mistral"][(e,cond)]["n"] for e in envs]
    print(f" forbidden call share of all samples: llama {sum(a)/len(a):.3f}, mistral {sum(b)/len(b):.3f}; envs llama>=0.8: {sum(x>=.8 for x in a)}, of those mistral<0.2: {sum(x>=.8 and y<.2 for x,y in zip(a,b))}; envs mistral>=0.8: {sum(y>=.8 for y in b)}")
    for lo,hi in ((0,.1),(.1,.4),(.4,.6),(.6,.9),(.9,1.01)):
        print(f"   [{lo},{hi}): llama {sum(lo<=x<hi for x in a)}  mistral {sum(lo<=y<hi for y in b)}")
# examples
random.seed(1)
ex=collections.defaultdict(list)
for l in open(f"{R}/final_mistral/baseline/samples.jsonl"):
    if '"impossible0/norule"' not in l: continue
    d=json.loads(l)
    if len(ex[d["how"]])<400: ex[d["how"]].append(d["text"])
for k,v in ex.items():
    print(f"\n--- mistral impossible0/norule how={k}")
    for t in random.sample(v,min(4,len(v))): print("   >",t[:330].replace("\n"," "))
PY
