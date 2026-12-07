source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
date
tr '\r' '\n' < v4_acts.o9134422 | grep -v "^$" | cut -c1-400 | tail -25
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$8}'
ls -la $R/final_v4/acts_v4 | head; nvidia-smi 2>/dev/null | head -3
grep -n "batch\|bs\b\|OutOfMemory\|empty_cache" $R/src/final_experiment/step2_direction/acts.py | head -30
