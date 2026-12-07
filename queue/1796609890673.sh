source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
J=$R/src/final_experiment/jobs
date
qstat -u ysib | awk 'NR>2{print $1,$3,$5}' | awk '{c[$3]++} END{for(k in c)print k,c[k]}'
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$6,$7}'
cd $J
for f in v4_*.o*; do
  n=$(grep -ciE "traceback|error|killed|No such file" $f)
  echo "== $f lines=$(wc -l <$f) errs=$n"
done
for f in v4_screen_merge.o* v4_retest_merge.o* v4_finalize.o*; do echo "=== $f"; tail -c 1500 $f; done
for f in v4_retest*.o*; do echo "=== $f"; tail -c 300 $f | tr '\r' '\n' | tail -2; done
ls -la $R/final_v4 $R/final_v4_mistral 2>&1 | head -60
