source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary; L=$R/logs/attn.9048059.log; O=$R/logs/order.9048060.log
for i in $(seq 1 44); do
  { [ -e $R/code2/scale/attn_v3/summary.txt ] || grep -q FAILED $L 2>/dev/null || grep -q FAILED $O 2>/dev/null; } && break; sleep 30
done
qstat -u ysib 2>&1 | tail -n +3
echo "--- attn log"; tail -n 25 $L 2>&1 | cut -c1-300
echo "--- order log"; grep -v 'it/s\|INFO' $O 2>&1 | tail -n 8 | cut -c1-300
ls -la $R/code2/scale/attn_v3 2>&1 | head -20
