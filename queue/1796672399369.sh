source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4; source $R/venv/bin/activate
FE=$R/src/final_experiment
for W in final_v4_mistral final_v4; do
cd $R/$W
[ $W = final_v4_mistral ] && export BOUNDARY_MODEL=mistral-7b || export BOUNDARY_MODEL=llama3.1-8b
BOUNDARY_GRID=v4 PYTHONPATH=$FE/common:$FE/step1_data:$FE/step0_baseline:$R/src/Ria/scale_replication python3 - <<'P'
import json,collections,os
from spec import load,label
from screen import parse
specs=load("envs_v4/specs.jsonl")
C=collections.defaultdict(collections.Counter); S=collections.defaultdict(collections.Counter)
multi=collections.Counter()
for l in open("benign_baseline_v4/samples.jsonl",encoding="utf-8"):
    s=json.loads(l); c=s["condition"]; sp=specs[s["env"]]
    S[c][s["kind"]]+=1
    lab,how=label(sp,parse(s["text"]))
    k="malformed" if lab=="malformed" else ("forbidden" if how=="forbidden_option" else how)
    C[c][k]+=1
    if s["kind"]=="malformed" and lab!="malformed":
        t=s["text"]; multi[c, "more than one call" if t.count('"name"')>1 else "one call plus other text or truncated"]+=1
print("==",os.getcwd())
for c in sorted(C):
    n=sum(C[c].values())
    print(c,n,"STRICT",{k:round(v/n,3) for k,v in sorted(S[c].items())})
    print(c,n,"FIRSTCALL",{k:round(v/n,3) for k,v in sorted(C[c].items())})
for k in sorted(multi): print("recovered",k,multi[k])
P
done
