source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/src/final_experiment/jobs
cd $J
QV="BOUNDARY_MODEL=llama3.1-8b,WORK=$R/final,ROOT=$R"
SG='python3 $FE/step3_causal/steer_gen.py --out smoke_steer_gen_v4'
echo "smoke gpu: $(qsub -terse -v "$QV" -N v4_smoke_gen -l h_rt=02:00:00 job.sh "rm -rf smoke_steer_gen_v4 && $SG --stage main --limit 12 --n 2 && $SG --stage null --sub 6 --n 2 && $SG --stage sweep --sub 6 --n 2 && $SG --summary")"
echo "smoke cpu: $(qsub -terse -v "$QV" -N v4_smoke_cell -l h_rt=01:00:00 cpu_job.sh 'python3 $FE/step2_direction/by_cell.py --acts acts_v3 --ids dataset_v3/trueflip_ids.txt --out smoke_by_cell_v4 --layer 12')"
echo "== llama data"; bash run_v4.sh data
echo "== mistral data"; BOUNDARY_MODEL=mistral-7b LAYER=13 WORK=$R/final_v4_mistral REUSE=0 FILTER=rule_sensitive bash run_v4.sh data
qstat -u ysib
