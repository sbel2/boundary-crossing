source /etc/profile
date
qstat -u ysib | awk 'NR>2{print $1,$3,$5,$8}'
R=/projectnb/ds598ns/students/ysib/boundary
wc -l $R/final_v4/steer_gen_v4/*.jsonl $R/final_v4_mistral/steer_gen_v4/*.jsonl 2>/dev/null
cd $R/src/final_experiment/jobs
grep -liE "traceback|error|killed" v4_*.o* 2>/dev/null | tail -5
ls -t v4_*.o* | head -8
