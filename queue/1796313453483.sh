source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
J=$R/final_experiment/jobs
M=$R/final_mistral
for id in 9067940 9067944 9067945; do echo "=== qstat -j $id"; qstat -j $id 2>&1 | egrep 'error reason|job_name|job_args|hard resource' ; done
echo "=== steer_m log"; cat $J/steer_m.o9067940 | tail -n 45
echo "=== m_order log tail"; tail -n 30 $J/m_order.o9067944
echo "=== m_attn log"; cat $J/m_attn.o9067945
echo "=== run_mistral.sh"; cat $J/run_mistral.sh
echo "=== dataset contrast"; cat $M/dataset_m/contrast.txt; wc -l $M/dataset_m/final.jsonl $M/dataset_m/trueflip_ids.txt
ls $M/retest $M/quality $M/order_m $M/steer_m $M/lens_m $M/probe_m
echo "=== cv_direction_m"; head -c 5000 $M/cv_direction_m/summary.md
echo "=== contrast_trueflip_m"; cat $M/contrast_trueflip_m/summary.md
echo "=== generalize_m"; head -c 3500 $M/generalize_m/summary.md
echo "=== probe_m"; cat $M/probe_m/summary.txt 2>/dev/null | head -60
echo "=== block_m"; cat $M/block_m/summary.txt
echo "=== lens_m"; cat $M/lens_m/summary.txt 2>/dev/null | head -60
