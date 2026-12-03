source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
qstat -u ysib
f=$(ls -t $J/steer_m.o* | head -1); grep -a -E "pass 2|Traceback|Error|FAILED" $f | tail -n 2
f=$(ls -t $J/m_attn.o* | head -1); grep -a -v SyntaxWarning $f | cut -c1-300 | tail -n 4
