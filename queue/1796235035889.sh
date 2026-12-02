source /etc/profile
J=/projectnb/ds598ns/students/ysib/boundary/final_experiment/jobs
for i in $(seq 1 80); do [ "$(qstat -u ysib | grep -c smoke)" = 0 ] && break; sleep 20; done
qstat -u ysib | grep smoke
grep -n "SMOKE_OK\|Traceback\|Error:\|rror " $J/smoke.o* | cut -c1-300 | tail -30; tail -5 $J/smoke.o* | cut -c1-300; ls /projectnb/ds598ns/students/ysib/boundary/final/smoke
