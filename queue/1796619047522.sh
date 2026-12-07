source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
sub() { # model layer work direction null sweep oldgen... 
  local model=$1 layer=$2 work=$3 d=$4 n=$5 w=$6; shift 6
  qdel "$@" >/dev/null
  local QV="BOUNDARY_MODEL=$model,BOUNDARY_GRID=v4,WORK=$work,ROOT=$R" js=""
  for i in 0 1 2 3; do
    j=$(qsub -terse -v "$QV" -N v4_gen$i -l h_rt=12:00:00 -l gpu_c=8.0 -hold_jid $d job.sh "python3 \$FE/step3_causal/steer_gen.py --final dataset_v4/final.jsonl --specs envs_v4/specs.jsonl --pairs probe_set_v4/pairs.jsonl --acts acts_v4 --ids dataset_v4/trueflip_ids.txt --layer $layer --out steer_gen_v4 --stage main --limit 600 --shard $i/4")
    js="$js${js:+,}$j"
  done
  s=$(qsub -terse -v "$QV" -N v4_gen_summary -l h_rt=00:30:00 -hold_jid $js,$n,$w cpu_job.sh "python3 \$FE/step3_causal/steer_gen.py --summary --out steer_gen_v4")
  echo "$model main=$js summary=$s"
  qstat -j ${js%%,*} | grep -E "hard resource_list|jid_predecessor|job_args" | cut -c1-400
}
sub llama3.1-8b 12 $R/final_v4 9134423 9134429 9134430 9134425 9134426 9134427 9134428 9134431
sub mistral-7b 13 $R/final_v4_mistral 9134439 9134445 9134446 9134441 9134442 9134443 9134444 9134447
qstat -u ysib | awk 'NR>2{c[$5]++} END{for(k in c)print k,c[k]}'
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$8}'
