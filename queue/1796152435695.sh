source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
date; qstat -u ysib 2>&1 | tail -n 5
for j in block.9050327 lens.9050351 ctrl.9050352; do echo "--- $j"; tail -c 600 $R/logs/$j.log 2>&1 | tr '\r' '\n' | tail -n 4 | cut -c1-220; done
echo "=== block"; cat block_v3/summary.txt 2>&1
echo "=== lens"; cat lens_v3/summary.txt 2>&1
echo "=== ctrl"; cat order_ctrl/summary.txt 2>&1
