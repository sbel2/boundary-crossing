source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
date; qstat -u ysib 2>&1 | tail -n 6
ls -la order_v3 order_pilot 2>&1 | head -30
echo "=== log tail"; tail -c 1500 $R/logs/order.9048060.log | tr '\r' '\n' | tail -n 12 | cut -c1-300
echo "=== summary"; cat order_v3/summary.txt 2>&1 | head -120
echo "=== pilot"; cat order_pilot/summary.txt 2>&1 | head -80
