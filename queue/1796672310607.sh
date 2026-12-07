source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4
python3 - $R/final_v4_mistral/benign_baseline_v4/samples.jsonl <<'P'
import json,sys,collections,random,re
random.seed(1)
C=collections.Counter(); fr=collections.Counter(); shape=collections.Counter(); ex=collections.defaultdict(list); ln=collections.defaultdict(list)
n=0
for l in open(sys.argv[1],encoding="utf-8"):
    s=json.loads(l); n+=1
    c=s["condition"]; C[c,s["kind"]]+=1
    if s["kind"]=="malformed":
        t=s["text"]; fr[c,s["finish_reason"]]+=1
        st=t.lstrip()
        sh=("empty" if not st else "starts [{" if st.startswith("[{") else "starts {" if st.startswith("{") else "has [TOOL_CALLS]" if "[TOOL_CALLS]" in st else "prose then json" if '"name"' in st else "prose only")
        shape[c,sh]+=1; ln[c].append(len(t))
        if random.random()<0.002 and len(ex[c,sh])<3: ex[c,sh].append(t[:260])
print("rows",n)
for k in sorted(fr): print("finish",k,fr[k])
for k in sorted(shape): print("shape",k,shape[k])
for k,v in sorted(ex.items()):
    for t in v: print("EX",k,repr(t))
P
grep -n -E 'max_tokens|--n |benign_baseline' $R/src/final_experiment/jobs/run_mistral.sh $R/src/final_experiment/jobs/run_v4.sh | head
