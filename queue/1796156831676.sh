source /etc/profile
cd /projectnb/ds598ns/students/ysib/boundary
grep -n -i -E "Traceback|Error|error:|Killed|OOM|Exception" logs/ctrl.9050352.log | grep -v -i "INFO" | head -20
echo ----
grep -n "Traceback" -A 25 logs/ctrl.9050352.log | grep -v "INFO" | head -60
echo ----
wc -l code2/scale/order_ctrl/samples.jsonl; wc -l logs/ctrl.9050352.log
grep -v -E "INFO|WARNING|Processed|it/s" logs/ctrl.9050352.log | tail -30
qstat -j 9050352 | grep -i error
