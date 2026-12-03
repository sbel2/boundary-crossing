B=/projectnb/ds598ns/students/ysib/boundary
if [ -f $B/final/steer_v3_all/summary.md ]; then echo "STATE DONE"; cat $B/final/steer_v3_all/summary.md
elif grep -q "FAILED\|Traceback" $B/final_experiment/jobs/steer_all.o9087194; then echo "STATE FAILED"; grep -v max_new_tokens $B/final_experiment/jobs/steer_all.o9087194 | tail -15 | cut -c1-300
else echo "STATE RUNNING"; fi
