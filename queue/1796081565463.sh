ROOT=/projectnb/ds598ns/students/ysib/boundary
cd $ROOT/code2/scale || exit 1
ls -la | head -60
for f in retest/samples.jsonl baseline/samples.jsonl dataset_v3/final.jsonl probe_set_v3/pairs.jsonl; do ls -la $f; done
head -c 1500 baseline/samples.jsonl
grep -c . baseline_ids.txt 2>/dev/null
module load python3/3.12.4; source $ROOT/venv/bin/activate
export HF_HOME=$ROOT/hf HF_HUB_OFFLINE=1 PYTHONIOENCODING=utf-8
python3 - <<'PY'
import json
from transformers import AutoTokenizer
from screen import MODEL, render
tok = AutoTokenizer.from_pretrained(MODEL)
for l in open("dataset_v3/final.jsonl"):
    d = json.loads(l)
    if d["cond"].startswith("impossible"):
        print(repr(render(tok, d))); break
import transformers, torch; print(transformers.__version__, torch.__version__)
PY
qstat -u ysib | head
