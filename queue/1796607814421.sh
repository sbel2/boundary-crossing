source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/src/final_experiment/jobs
echo "== llama"; bash run_v4.sh analysis 9134240
echo "== mistral"; BOUNDARY_MODEL=mistral-7b LAYER=13 WORK=$R/final_v4_mistral REUSE=0 FILTER=rule_sensitive bash run_v4.sh analysis 9134252
qstat -u ysib | awk 'NR>2{print $5}' | sort | uniq -c
