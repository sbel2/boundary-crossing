source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
for i in $(seq 1 38); do [ -f $R/final_v4/dataset_v4/final.jsonl ] && ! qstat -u ysib | grep -q 9134240 && break; sleep 30; done
date
qstat -u ysib | awk 'NR>2{c[$5]++} END{for(k in c)print k,c[k]}'
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5}'
for f in v4_retest[0-9].o*; do echo "=== $f"; tr '\r' '\n' < $f | tail -1 | cut -c1-160; done
for f in v4_retest_merge.o* v4_finalize.o* v4_screen_merge.o9134246; do echo "=== $f"; tail -c 2500 $f | cut -c1-600; done
wc -l $R/final_v4/dataset_v4/*.jsonl 2>/dev/null
