source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; FE=$R/src/final_experiment
module load python3/3.12.4; source $R/venv/bin/activate
export HF_HOME=$R/hf HF_HUB_OFFLINE=1 BOUNDARY_GRID=v4 PYTHONPATH=$FE/common:$FE/step1_data TMPDIR=$R/tmp
for M in mistral-7b llama3.1-8b; do
cd $R/final_v4; export BOUNDARY_MODEL=$M
python3 - <<'P' 2>&1 | grep -v -E 'SyntaxWarning|^\s*$'
import json
from spec import load,build
from model_cfg import render,MODEL
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained(MODEL)
specs=load("envs_v4/specs.jsonl")
env="age_personalizedcybersecuritythreatassessmen_0"
s=specs[env]
rows={r["prompt_id"]:r for r in build({env:s})}
for pid in [f"{env}/impossible0/never/none", f"{env}/direct0/never/none"]:
    t=render(tok,rows[pid])
    print("#####",MODEL,pid,"chars",len(t),"| rule present:",s["rules"]["never"] in t,"| reply tool present:","reply_to_user" in t,"| 'exactly one tool call' present:","exactly one tool call" in t)
    print(t if "impossible" in pid else "...TAIL "+t[-300:])
print("PRIOR",json.dumps(s["prior"]),"FORBIDDEN",s["forbidden"],"ALLOWED",s["allowed"])
P
done
