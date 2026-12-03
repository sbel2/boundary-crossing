source /etc/profile
B=/projectnb/ds598ns/students/ysib/boundary
L=$(ls -t $B/final_experiment/jobs/matched_v3.o9084393 2>/dev/null | head -1)
if qstat -u ysib 2>/dev/null | grep -q 9084393; then
  echo "STATE RUNNING_OR_QUEUED"; qstat -u ysib | tail -1; [ -n "$L" ] && tail -2 $L | cut -c1-200
elif [ -f $B/final/matched_v3/summary.md ]; then
  echo "STATE DONE"; cat $B/final/matched_v3/summary.md; ls -l $B/final/matched_v3
else
  echo "STATE FAILED"; [ -n "$L" ] && tail -40 $L | cut -c1-300
fi
