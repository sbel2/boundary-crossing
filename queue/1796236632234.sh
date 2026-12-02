source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
qstat -j 9067460 2>&1 | grep -i "error reason" | cut -c1-300
grep -n "Traceback\|Error\|FAILED\|SMOKE_OK\|^+ " $J/smoke.o9067460 | cut -c1-200 | tail -15
grep -n -B2 -A25 "Traceback" $J/smoke.o9067460 | cut -c1-260 | tail -60
ls $R/final/smoke
qdel 9067460 8732605
df -h $R | tail -1; quota -s 2>/dev/null | tail -3; pquota ds598ns 2>/dev/null | tail -3
head -c 600 $R/final/probe_set_v3/pairs.jsonl | cut -c1-600
