source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
qacct -o ysib -d 12 -j 2>/dev/null | awk '/^jobname/{n=$2} /^ru_wallclock/{w=$2} /^exit_status/{e=$2} /^end_time/{print n, w, e}' | grep -iE "steer|monitor|probe|block|lens|acts|direction|baseline|gen" | sort | tail -60
echo ---
qstat -u ysib | awk 'NR>2{c[$5]++} END{for(k in c)print k,c[k]}'
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5}'
cd $R/src/final_experiment/jobs; for f in v4_screen_merge.o*; do tail -c 1800 $f; done
