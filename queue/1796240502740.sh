source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
qhold 9067936 9067937 9067938 9067941 9067942 9067943 9067944 | tail -2
for i in $(seq 1 60); do qstat -u ysib | grep -q "explore_te" || break; sleep 20; done
qstat -u ysib | tail -14
echo "### explore_test"; grep -v "^W1\|Warn\|warn\|^\[transformers\]" $J/explore_test.o* 2>/dev/null | tail -90 | cut -c1-260
