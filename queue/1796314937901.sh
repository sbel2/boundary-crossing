source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
qstat -u ysib
echo "=== steer_m"; f=$(ls -t $J/steer_m.o* | head -1); grep -a -E "Traceback|Error" $f | tail -n 3; tail -c 300 $f
cat $R/final_mistral/steer_m/summary.md 2>/dev/null | head -100
echo "=== attn"; f=$(ls -t $J/m_attn.o* | head -1); tail -c 300 $f
