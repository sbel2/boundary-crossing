source /etc/profile
J=/projectnb/ds598ns/students/ysib/boundary/src/final_experiment/jobs; cd $J
for i in $(seq 1 40); do qstat -u ysib | grep -qE "v4_prep|v4_smoke_c" || break; sleep 30; done
qstat -u ysib | awk 'NR>2{print $1,$3,$5}' | head -30
for f in v4_prep.o* v4_smoke_cell.o* v4_smoke_gen.o* v4_screen0.o*; do [ -f $f ] && { echo "=== $f"; tail -12 $f; }; done
