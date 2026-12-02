source /etc/profile
J=/projectnb/ds598ns/students/ysib/boundary/final_experiment/jobs
qstat -u ysib | grep -c smoke; ls $J/smoke.o*; grep -n "SMOKE_OK\|Traceback\|Error\|^+ " $J/smoke.o* | cut -c1-220 | tail -40; ls /projectnb/ds598ns/students/ysib/boundary/final/smoke
