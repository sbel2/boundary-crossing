#!/bin/bash
# Mistral replication = Stella's v2 chain "as is" (all 51 prompts/env, same thresholds, pick --per_mode 3), with the
# screen, retest and baseline split over K parallel GPU jobs (sharding by env; results identical to one job).
# Every job is charged to -P ds598ns. Needs envs/specs.jsonl (Stella's 1,074 envs) in this folder.
#
#   screen (N=20, K jobs) -> merge -> quality (Stella's grades reused) -> retest (N=100, K jobs) -> merge
#   -> pick + probe_set + finalize (+ baseline id list) -> baseline controls (N=100, K jobs) -> merge + contrast
#   -> activations (acts.py) -> cluster analysis (cluster.py)
#
# usage: bash submit_chain.sh      (from /projectnb/ds598ns/students/rsonalk/boundary/mistral_replication)
set -e
cd /projectnb/ds598ns/students/rsonalk/boundary/mistral_replication
test -s envs/specs.jsonl || { echo "missing envs/specs.jsonl (from Stella's branch)"; exit 1; }
K=4
SPECS=envs/specs.jsonl
Q="qsub -terse -P ds598ns"
GPU="-l gpus=1 -l gpu_c=8.0 -l gpu_memory=40G"

sharded() {  # name, h_rt, hold, command (gets --shard i/K and --out <dir>_s<i>), out dir -> comma list of job ids
  local name=$1 rt=$2 hold=$3 cmd=$4 out=$5 ids=""
  for i in $(seq 0 $((K - 1))); do
    ids="$ids,$($Q -N ${name}$i -l h_rt=$rt $GPU ${hold:+-hold_jid $hold} job.sh "$cmd --shard $i/$K --out ${out}_s$i")"
  done
  echo "${ids#,}"
}

s=$(sharded m_screen 10:00:00 "" "python3 screen.py --specs $SPECS --n 20" screen)
m1=$($Q -N m_merge_screen -l h_rt=01:00:00 -hold_jid $s job.sh \
  "bash merge.sh screen $K $SPECS && python3 reuse_quality.py --cells screen/cells.jsonl --stella stella_quality --out quality")
r=$(sharded m_retest 06:00:00 $m1 "python3 screen.py --specs $SPECS --only quality/retest_ids.txt --n 100" retest)
m2=$($Q -N m_merge_retest -l h_rt=00:30:00 -hold_jid $r job.sh "bash merge.sh retest $K $SPECS")
f=$($Q -N m_finalize -l h_rt=03:00:00 $GPU -hold_jid $m2 job.sh \
  "python3 pick.py --specs $SPECS --per_mode 3 --out dataset \
   && python3 probe_set.py --specs $SPECS --dataset dataset/pool.jsonl --retest retest --twins quality/twins.jsonl --out probe_set \
   && python3 finalize.py --specs $SPECS --pool dataset/pool.jsonl --pairs probe_set/pairs.jsonl --out dataset --n_per_mode 500 --core_per_mode 250 \
   && python3 make_baseline_ids.py --pool dataset/pool.jsonl --out baseline_ids.txt")
b=$(sharded m_baseline 04:00:00 $f "python3 screen.py --specs $SPECS --only baseline_ids.txt --n 100" baseline)
m3=$($Q -N m_contrast -l h_rt=00:30:00 -hold_jid $b job.sh \
  "bash merge.sh baseline $K $SPECS && python3 contrast.py --final dataset/final.jsonl --baseline baseline/cells.jsonl --out dataset/contrast.txt")
a=$($Q -N m_acts -l h_rt=03:00:00 $GPU -hold_jid $m3 job.sh \
  "python3 acts.py --final dataset/final.jsonl --pairs probe_set/pairs.jsonl --out acts")
c=$($Q -N m_cluster -l h_rt=04:00:00 -pe omp 8 -hold_jid $a job.sh "python3 cluster.py --acts acts --out cluster")

echo "submitted (project ds598ns): screen=$s merge=$m1 retest=$r merge=$m2 finalize=$f baseline=$b contrast=$m3 acts=$a cluster=$c"
qstat -u $USER
