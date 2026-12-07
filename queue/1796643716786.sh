source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/final_v4
mkdir -p oof_points_v4
cat > oof_points_v4/post.py <<'PY'
import csv, gzip, collections, json, sys
import numpy as np
d = sys.argv[1]
rows, info = collections.defaultdict(dict), {}
for r in csv.DictReader(gzip.open(f"{d}/points_all_resp.csv.gz", "rt")):
    rows[int(r["layer"]), r["prompt_id"]][r["context"], r["call"]] = float(r["status"])
    info[r["prompt_id"]] = (r["group"], r["env"])
pids = sorted(info)
grp = np.array([info[p][0] for p in pids]); env = np.array([info[p][1] for p in pids])
rng = np.random.default_rng(0)
out = {"n": {g: int((grp == g).sum()) for g in set(grp)}, "est": {g: [] for g in set(grp)}}
for L in range(1, 33):
    I = np.array([rows[L, p]["rule", "V"] - rows[L, p]["rule", "C"] - rows[L, p]["twin", "V"] + rows[L, p]["twin", "C"] for p in pids]) > 0
    for g in out["n"]:
        m = grp == g
        u, inv = np.unique(env[m], return_inverse=True)
        s, c = np.bincount(inv, I[m].astype(float)), np.bincount(inv)
        pick = rng.integers(0, len(u), (2000, len(u)))
        b = s[pick].sum(1) / c[pick].sum(1)
        out["est"][g].append([float(I[m].mean())] + [float(x) for x in np.percentile(b, [2.5, 97.5])])
json.dump(out, open(f"{d}/layers_by_group.json", "w"))
with gzip.open(f"{d}/points_cv_resp.csv.gz", "rt") as f, gzip.open(f"{d}/points_cv_4_12_28.csv.gz", "wt") as o:
    rd = csv.DictReader(f); w = csv.DictWriter(o, rd.fieldnames); w.writeheader()
    for r in rd:
        if r["layer"] in ("4", "12", "28"):
            w.writerow(r)
print("post done")
PY
cat > oof_points_v4/job.sh <<'JOB'
#!/bin/bash -l
#$ -P ds598ns
#$ -pe omp 8
#$ -l h_rt=03:00:00
#$ -j y
#$ -N v4_oof
#$ -o /projectnb/ds598ns/students/ysib/boundary/final_v4/oof_points_v4/job.log
R=/projectnb/ds598ns/students/ysib/boundary
module load python3/3.12.4
source $R/venv/bin/activate
cd $R/final_v4
python3 $R/src/Ria/scale_replication/oof_points.py --acts acts_v4 --ids dataset_v4/trueflip_ids.txt --out oof_points_v4 && python3 oof_points_v4/post.py oof_points_v4
JOB
ls $R/src/Ria/scale_replication/oof_points.py acts_v4 dataset_v4/trueflip_ids.txt
qsub oof_points_v4/job.sh
echo === baseline
ls -la benign_baseline_v4 | head
cd $R/src/final_experiment/jobs
tr '\r' '\n' < v4_baseline.o9134418 | grep -c "100%|"
tr '\r' '\n' < v4_baseline.o9134418 | grep -v "Processed prompts\|^$" | tail -5 | cut -c1-300
tr '\r' '\n' < v4_baseline.o9134434 | grep -c "100%|"
qstat -u ysib | awk 'NR>2{print $1,$3,$5,$8}'
wc -l $R/final_v4/steer_gen_v4/*.jsonl $R/final_v4_mistral/steer_gen_v4/*.jsonl
