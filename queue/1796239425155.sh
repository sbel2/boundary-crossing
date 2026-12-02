source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
qstat -u ysib | tail -12
ls -la $R/final/steer_v3 2>/dev/null
cat $R/final/steer_v3/summary.md 2>/dev/null | cut -c1-400
echo "### log tail"; grep -v "^W1\|Warn\|warn\|^\[transformers\]" $R/final_experiment/jobs/steer_v3.o* 2>/dev/null | tail -12 | cut -c1-300
