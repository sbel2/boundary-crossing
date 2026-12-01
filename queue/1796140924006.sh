source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary
for i in 1 2 3 4 5 6; do out=$(qstat -u ysib 2>&1); echo "$out" | grep -q -i "error" || break; sleep 20; done
echo "--- qstat"; echo "$out"
for j in 9048059 9048060; do echo "--- qstat -j $j"; qstat -j $j 2>&1 | grep -E "error|job_state|submission_time|hard resource|scheduling info|cannot run|usage|not exist" | head -n 8; done
echo "--- logs"; ls -lt $R/logs | head -n 6
ls -la $R/code2/scale/attn_v3 $R/code2/scale/order_v3 2>&1 | head -n 20
