source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
J=$R/final_experiment/jobs
date
qstat -u ysib
echo "--- recent logs"
ls -lt $J | head -12
for n in explore_test monitor_test mon_cogsci explore_v3 monitor_v3; do
  f=$(ls -t $J/$n.o* 2>/dev/null | head -1)
  if [ -n "$f" ]; then echo "=== $f"; tail -n 25 "$f"; fi
done
echo "--- outputs"
ls -la $R/final/smoke 2>/dev/null | tail -8
ls -la $R/final/explore_v3 $R/final/monitor_v3 2>/dev/null
