source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/src/final_experiment/jobs
for i in $(seq 1 44); do qstat -u ysib | grep -q "v4_smoke_g" || break; sleep 30; done
qstat -u ysib | awk 'NR>2{print $1,$3,$5}' | grep -v hqw
echo "=== smoke gen"; tr '\r' '\n' < v4_smoke_gen.o* | grep -v "Loading weights\|it/s\]" | tail -45
ls -la $R/final/smoke_steer_gen_v4
for f in v4_screen*.o*; do echo "=== $f"; tr '\r' '\n' < $f | grep -v "Loading weights" | tail -4 | cut -c1-300; done
