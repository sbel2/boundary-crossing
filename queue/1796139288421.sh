source /etc/profile >/dev/null 2>&1
cd /projectnb/ds598ns/students/ysib/boundary/code2/scale
for i in 1 2 3 4 5 6; do qstat -u ysib >/dev/null 2>&1 && break; echo "qmaster not answering, try $i"; sleep 30; done
bash submit_attn.sh 2>&1
