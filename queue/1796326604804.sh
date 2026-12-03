source /etc/profile
for i in 1 2 3; do qstat -u ysib && break; sleep 20; done
echo "--- final work dir"
ls -lt /projectnb/ds598ns/students/ysib/boundary/final 2>/dev/null | head -40
echo "--- recent logs"
ls -lt /projectnb/ds598ns/students/ysib/boundary/final/logs 2>/dev/null | head -25
echo "--- code on scc"
ls /projectnb/ds598ns/students/ysib/boundary/final/code 2>/dev/null; ls -d /projectnb/ds598ns/students/ysib/boundary/*/ 2>/dev/null
find /projectnb/ds598ns/students/ysib/boundary -maxdepth 4 -name "*.py" -newermt "2026-12-02" 2>/dev/null | head -60
