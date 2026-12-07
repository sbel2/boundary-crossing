source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
hostname; date
ls $R
for d in $R/*/; do [ -d "$d/.git" ] && echo "GIT $d $(git -C $d branch --show-current) $(git -C $d log -1 --format='%h %s')"; done
find $R -maxdepth 3 -name final_experiment -type d
ls -la $R/code2/scale/envs/specs.jsonl $R/code2/scale/screen/samples.jsonl $R/code2/scale/retest/samples.jsonl 2>&1
ls -d $R/final* 2>&1
ls $R/hf/hub 2>&1 | head -20
qstat -u ysib 2>&1 | head
df -h $R | tail -1
