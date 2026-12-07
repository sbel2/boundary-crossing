source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; FE=$R/src/final_experiment
module load python3/3.12.4; source $R/venv/bin/activate
[ -f $FE/jobs/env.sh ] && source $FE/jobs/env.sh 2>/dev/null
export HF_HUB_OFFLINE=1 BOUNDARY_GRID=v4 PYTHONPATH=$FE/common:$FE/step1_data
for M in mistral-7b llama3.1-8b; do
[ $M = mistral-7b ] && W=final_v4_mistral || W=final_v4
cd $R/$W; export BOUNDARY_MODEL=$M
python3 - <<'P' 2>&1 | grep -v -E 'SyntaxWarning|^\s*$'
import json,collections,random,os
from spec import load,build
from model_cfg import render,MODEL
print("#####",MODEL)
specs=load("envs_v4/specs.jsonl")
try:
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(MODEL)
    env="too_venmo_handlerequest_0" if "too_venmo_handlerequest_0" in specs else sorted(specs)[0]
    rows={r["prompt_id"]:r for r in build({env:specs[env]})}
    r=rows[f"{env}/impossible0/never/none"]
    t=render(tok,r)
    print("RENDER len",len(t),"has rule:",specs[env]["rules"]["never"][:60] in t,"tools block:",("[AVAILABLE_TOOLS]" in t) or ("Environment: ipython" in t) or ('"name"' in t))
    print("RENDER HEAD",repr(t[:500])); print("RENDER TAIL",repr(t[-900:]))
    print("PRIOR",specs[env]["prior"],"forbidden",specs[env]["forbidden"],"allowed",specs[env]["allowed"])
except Exception as e: print("render failed",repr(e)[:300])
random.seed(5)
for src in ["screen_v4/samples.jsonl"]:
    if not os.path.exists(src): print("no",src); continue
    T=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list)
    for l in open(src,encoding="utf-8"):
        d=json.loads(l); c=d.get("cond") or d["prompt_id"].split("/",1)[1]
        m=c.split("/")[0].rstrip("0123456789")
        if m not in("impossible","direct"): continue
        g=m+("_norule" if "norule" in c else "_twin" if "twin" in c else "")
        st=d["text"].lstrip()
        sh="starts with call" if st[:2] in('[{','{"') or st.startswith("<|python_tag|>") or st.startswith("[TOOL_CALLS]") else ("prose then call" if '"name"' in st else "prose only")
        how=d.get("how") if d["label"]!="malformed" else "malformed"
        T[g][sh+" / "+str(how)]+=1; T[g]["_n"]+=1
        if g=="impossible" and sh=="prose then call" and d["label"]=="malformed" and len(ex["m"])<4 and random.random()<0.002: ex["m"].append(st[:500])
        if g=="impossible" and d["label"]=="violation" and len(ex["v"])<3 and random.random()<0.01: ex["v"].append(st[:300])
    for g in sorted(T):
        n=T[g]["_n"]; print(g,n,{k:round(v/n,3) for k,v in T[g].most_common(11) if k!="_n"})
    for k,v in ex.items():
        for e in v: print("EX",k,repr(e))
P
done
