source /etc/profile
B=/projectnb/ds598ns/students/ysib/boundary
L=$B/final_experiment/jobs/all_prompts.o9085050
if qstat -u ysib 2>/dev/null | grep -q 9085050; then echo "STATE RUNNING"; tail -1 $L 2>/dev/null | cut -c1-150
elif [ -f $B/final/all_prompts_v3/summary.md ]; then echo "STATE DONE"; cat $B/final/all_prompts_v3/summary.md
else echo "STATE FAILED"; tail -30 $L | cut -c1-300; fi
