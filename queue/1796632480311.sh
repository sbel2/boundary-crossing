source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
n0=$(qstat -u ysib | awk 'NR>2' | wc -l)
for i in $(seq 1 36); do
  grep -lE "FAILED|Traceback" v4_*.o* 2>/dev/null | grep -q . && break
  n=$(qstat -u ysib | awk 'NR>2' | wc -l); [ $((n0 - n)) -ge 5 ] && break
  sleep 30
done
date
qstat -u ysib | awk 'NR>2{c[$5]++} END{for(k in c)print k,c[k]}'
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$8}'
echo "=== failures"; grep -lE "FAILED|Traceback" v4_*.o*
for f in $(grep -lE "FAILED|Traceback" v4_*.o*); do echo "--- $f"; tr '\r' '\n' < $f | grep -vE "Processed|INFO|it/s" | tail -15 | cut -c1-300; done
echo "=== latest logs"
for f in $(ls -t v4_*.o* | head -14); do echo "-- $f: $(tr '\r' '\n' < $f | grep -v '^$' | tail -1 | cut -c1-170)"; done
echo "=== sampled steering rows"; wc -l $R/final_v4/steer_gen_v4/*.jsonl $R/final_v4_mistral/steer_gen_v4/*.jsonl 2>/dev/null
wc -l $R/final_v4_mistral/dataset_v4/*.jsonl 2>/dev/null
