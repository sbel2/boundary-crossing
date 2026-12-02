source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4 2>/dev/null
source $R/venv/bin/activate
export HF_HOME=$R/hf XDG_CACHE_HOME=$R/cache TMPDIR=$R/tmp
cat > $R/tmp/dl_mistral.py <<'PY'
from huggingface_hub import snapshot_download
p = snapshot_download("unsloth/mistral-7b-instruct-v0.3", allow_patterns=["*.json", "model-*.safetensors", "tokenizer*", "*.model", "*.model.v3"])
print("DONE", p)
PY
nohup python3 $R/tmp/dl_mistral.py > $R/tmp/dl_mistral.log 2>&1 &
sleep 45; tail -c 400 $R/tmp/dl_mistral.log; du -sh $R/hf/hub/models--unsloth--mistral* 2>&1
qstat -u ysib | tail -3
ls $R/code2/scale/ | head -40; ls $R/code2/scale/quality 2>&1 | head
