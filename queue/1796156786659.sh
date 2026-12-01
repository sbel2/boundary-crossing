source /etc/profile
qstat -u ysib
cd /projectnb/ds598ns/students/ysib/boundary
ls -la code2/scale/order_ctrl 2>&1 | tail -8
cat code2/scale/order_ctrl/summary.txt 2>&1 | head -80
tail -5 logs/ctrl.9050352.log
