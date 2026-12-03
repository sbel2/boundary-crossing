B=/projectnb/ds598ns/students/ysib/boundary/final
ls -la $B/steer_v3_all $B/monitor_v3_all
grep -v "max_new_tokens" /projectnb/ds598ns/students/ysib/boundary/final_experiment/jobs/steer_all.o9087194 | tail -15 | cut -c1-300
echo =====STEERSUM; cat $B/steer_v3_all/summary.md
