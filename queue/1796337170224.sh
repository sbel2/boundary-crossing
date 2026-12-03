source /etc/profile
B=/projectnb/ds598ns/students/ysib/boundary; J=$B/final_experiment/jobs
qstat -u ysib | cut -c1-110; echo "--- acct"; qacct -j 9087194 2>&1 | grep -E "exit_status|failed|ru_wallclock|maxvmem|end_time" 
ls -la $B/final/steer_v3_all; ls $J | grep 9087194
grep -v max_new_tokens $J/steer_all.o9087194 | tail -4 | cut -c1-200
for f in $J/steer_all.e9087194 $J/steer_all.po9087194; do [ -f $f ] && tail -5 $f | cut -c1-300; done
