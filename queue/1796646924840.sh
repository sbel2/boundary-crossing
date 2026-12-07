source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
for i in $(seq 1 17); do
  [ "$(qstat -u ysib | grep -c v4_baselin)" = "0" ] && break
  sleep 60
done
date
qstat -u ysib | awk 'NR>2{print $1,$3,$5,$8}'
wc -l $R/final_v4_mistral/steer_gen_v4/*.jsonl
ls -la $R/final_v4/benign_baseline_v4
tr '\r' '\n' < $R/src/final_experiment/jobs/v4_baseline.o9134418 | grep -v "Processed prompts\|Rendering\|^$" | tail -6 | cut -c1-300
echo "@@@@FILE v4/benign_baseline_v4/summary.md"; cat $R/final_v4/benign_baseline_v4/summary.md 2>/dev/null
