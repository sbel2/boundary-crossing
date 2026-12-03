source /etc/profile
B=/projectnb/ds598ns/students/ysib/boundary
echo "--- qstat"; qstat -u ysib 2>&1; echo "qstat rc=$?"
echo "--- smoke"; grep -l SMOKE_OK $B/logs/* $B/final/logs/* $B/final_experiment/jobs/*.o* 2>/dev/null | tail -3
echo "--- newest logs"; ls -lt $B/logs | head -12
echo "--- last lines of newest 6 logs"; for f in $(ls -t $B/logs/* | head -6); do echo "## $f"; tail -2 $f; done
echo "--- result files"; for d in monitor_v3 explore_v3 steer_v3 cv_direction_v3 generalize_v3; do echo "## $d"; ls -l $B/final/$d | awk '{print $5, $6, $7, $8, $9}'; done
