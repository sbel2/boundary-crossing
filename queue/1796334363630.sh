source /etc/profile
B=/projectnb/ds598ns/students/ysib/boundary
L=$B/final_experiment/jobs/all_prompts2.o9087210
if qstat -u ysib 2>/dev/null | grep -q 9087210; then echo "STATE RUNNING"
elif grep -q FAILED $L 2>/dev/null; then echo "STATE FAILED"; tail -25 $L | cut -c1-300
else echo "STATE DONE"; sed -n '/## Generalization/,/## Every layer/p' $B/final/all_prompts_v3/summary.md; fi
