source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
cd $J
A="--final dataset_v3/final.jsonl --pairs probe_set_v3/pairs.jsonl --ids dataset_v3/trueflip_ids.txt"
c=$(qsub -terse -P cogsci -N mon_cogsci -l h_rt=00:40:00 -l gpu_c=8.0 job.sh "python3 \$FE/step2_direction/monitor.py $A --out smoke/monitor_test_cogsci --n_test 6 --n_ctrl 3 --n 3" 2>&1)
echo "cogsci submit: $c"
sleep 40
qstat -u ysib | awk '$5 !~ /hqw/'
echo "### steer_v3 tail"; tail -5 $J/steer_v3.o9067907
echo "### summary"; cat $R/final/steer_v3/summary.md
