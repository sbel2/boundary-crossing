source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
for i in $(seq 1 64); do qstat -u ysib | grep -q "steer_test\|m_pairs" || break; sleep 20; done
qstat -u ysib | tail -14
echo "### m_pairs"; tail -4 $J/m_pairs.o* | cut -c1-300
echo "### steer_test"; grep -v "^W1\|Warn\|warn\|^\[transformers\]" $J/steer_test.o* 2>/dev/null | cut -c1-400 | tail -70
