source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
ls -lt $J/m_attn.o* | head -3
f=$(ls -t $J/m_attn.o* | head -1); grep -a -v -E "Warning|warn" $f | tail -n 30
qstat -j 9081211 2>&1 | grep -i -E "error|state" | head -5
