source /etc/profile
B=/projectnb/ds598ns/students/ysib/boundary
J=$B/final_experiment/jobs
if qstat -u ysib 2>/dev/null | grep -q "908719[45]"; then echo "STATE RUNNING"; qstat -u ysib | tail -2 | cut -c1-70
else
  echo "STATE FINISHED"
  for f in steer_all.o9087194 monitor_all.o9087195; do echo "## $f"; grep -c "FAILED" $J/$f; tail -3 $J/$f | cut -c1-300; done
  echo "=====STEER"; cat $B/final/steer_v3_all/summary.md 2>/dev/null
  echo "=====MONITOR"; cat $B/final/monitor_v3_all/summary_bymode.md 2>/dev/null
  echo "=====CONFIG"; cat $B/final/steer_v3_all/config.json 2>/dev/null; head -c 600 $B/final/monitor_v3_all/config.json 2>/dev/null
fi
