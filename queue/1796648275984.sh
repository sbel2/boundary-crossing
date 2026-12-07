source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
for i in $(seq 1 17); do
  [ "$(qstat -u ysib | grep -c v4_gen)" = "0" ] && break
  sleep 60
done
date
echo "LEFT $(qstat -u ysib | grep -c v4_gen)"
qstat -u ysib | awk 'NR>2{print $1,$3,$5,$8}'
wc -l $R/final_v4_mistral/steer_gen_v4/*.jsonl
cd $R/src/final_experiment/jobs
grep -liE "traceback|FAILED|killed" v4_gen*.o913678[2-6] v4_gen_null.o9134445 v4_gen_sweep.o9134446 2>/dev/null
