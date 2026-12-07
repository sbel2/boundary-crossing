source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
for i in $(seq 1 36); do ls v4_retest0.o* >/dev/null 2>&1 && break; sleep 30; done
date
qstat -u ysib | awk 'NR>2{c[$5]++} END{for(k in c)print k,c[k]}'
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5}'
for f in v4_screen_merge.o*; do echo "=== $f"; tail -c 2500 $f; done
for f in v4_retest*.o*; do echo "=== $f"; tr '\r' '\n' < $f | tail -2 | cut -c1-200; done
