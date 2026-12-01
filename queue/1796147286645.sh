source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
date; qstat -u ysib 2>&1 | tail -n 5
tail -n 6 $R/logs/probe.9049969.log 2>&1 | cut -c1-300
echo "=== probe"; cat probe_v3/summary.txt 2>&1
echo "=== order"; cat order_v3/summary.txt 2>&1 | head -60
