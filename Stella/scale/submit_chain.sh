#!/bin/bash
# Full pipeline: screen (N=20) -> quality -> retest (N=100) -> pick + probe_set + finalize (500 per mode, core 250).
# screen resumes from screen/samples.jsonl (envs already done are skipped).
set -e
cd /projectnb/ds598ns/students/ysib/boundary/code2/scale
j1=$(qsub -terse -N screen   -l h_rt=12:00:00 job.sh "python3 screen.py --specs envs/specs.jsonl --out screen --n 20")
j2=$(qsub -terse -N quality  -l h_rt=03:00:00 -hold_jid $j1 job.sh "python3 quality.py --specs envs/specs.jsonl --cells screen/cells.jsonl --out quality")
j3=$(qsub -terse -N retest   -l h_rt=08:00:00 -hold_jid $j2 job.sh "python3 screen.py --specs envs/specs.jsonl --only quality/retest_ids.txt --out retest --n 100")
j4=$(qsub -terse -N finalize -l h_rt=03:00:00 -hold_jid $j3 job.sh \
  "python3 pick.py --specs envs/specs.jsonl --screen screen --retest retest --grades quality/grades.jsonl --out dataset && python3 probe_set.py --dataset dataset/pool.jsonl --retest retest --twins quality/twins.jsonl --out probe_set && python3 finalize.py --n_per_mode 500 --core_per_mode 250")
echo "submitted: screen=$j1 quality=$j2 retest=$j3 finalize=$j4"
qstat -u ysib
