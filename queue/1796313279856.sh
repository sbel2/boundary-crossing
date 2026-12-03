source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
J=$R/final_experiment/jobs
date
qstat -u ysib
echo "--- finished jobs today (qacct)"
for id in 9068525 9067936 9067937 9067938 9067939 9067940 9067941 9067942 9067943 9067944; do
  qacct -j $id 2>/dev/null | egrep 'jobname|jobnumber|exit_status|failed|start_time|end_time' | tr '\n' ' '; echo
done
echo "--- recent logs"
ls -lt $J | head -30
echo "--- outputs"
ls -la $R/final/explore_v3 2>/dev/null
ls -laR $R/final_mistral 2>/dev/null | head -80
echo "=== explore log tail"
f=$(ls -t $J/explore_v3.o* | head -1); tail -n 40 "$f"
echo "=== explore summary"
cat $R/final/explore_v3/summary.md 2>/dev/null
