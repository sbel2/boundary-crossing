source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
for i in $(seq 1 38); do ! qstat -u ysib | grep -q 9134240 && break; sleep 30; done
date; tr "" "
" < v4_finalize.o9134240 | grep "Processed prompts" | tail -1 | cut -c1-120
qstat -u ysib | awk 'NR>2{c[$5]++} END{for(k in c)print k,c[k]}'
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$8}'
f=$(ls v4_finalize.o9134240); tr '\r' '\n' < $f | grep -vE "Processed prompts|Rendering|Capturing|INFO|WARNING|Loading" | tail -60 | cut -c1-400
wc -l $R/final_v4/dataset_v4/*.jsonl $R/final_v4/probe_set_v4/*.jsonl 2>/dev/null
ls v4_screen_merge.o9134246 2>/dev/null && tail -c 1500 v4_screen_merge.o9134246
