source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
date
qstat -u ysib | awk 'NR>2{print $1,$3,$5,$8}'
wc -l $R/final_v4/steer_gen_v4/*.jsonl | cut -c1-120
cd $R/src/final_experiment/jobs; grep -lE "FAILED|Traceback" v4_*.o*
for f in v4_baseline.o*; do tr '\r' '\n' < $f | grep -vE "^$" | tail -1 | cut -c1-150; done
