source /etc/profile
J=/projectnb/ds598ns/students/ysib/boundary/final_experiment/jobs
W=/projectnb/ds598ns/students/ysib/boundary/final
for i in $(seq 1 80); do n=$(qstat -u ysib | grep -c "link\|rep_step"); [ "$n" = 0 ] && break; sleep 20; done
qstat -u ysib | tail -4
cd $J; for f in link.o* rep_step2.o* rep_step0.o*; do echo "=== $f"; grep -v "^  L\|^resp L\|^dec  L\|^  [0-9]*/" $f | cut -c1-1500 | tail -150; done
ls $W $W/cv_direction_v3
