source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
ls -la attn_toy_20261201 attn_toy_20261201/attention attn_toy_20261201/attention/report 2>&1 | cut -c1-120
echo "=== toy summary"; cat attn_toy_20261201/attention/report/summary.txt 2>&1 | cut -c1-400 | head -150
echo "=== lens"; head -c 6000 attn_toy_20261201/attention/option_lens.jsonl 2>&1
echo; echo "=== jobs"; qstat -u ysib 2>&1 | tail -n 3
echo "=== probe"; cat probe_v3/summary.txt 2>&1
echo "=== block"; tail -n 3 $R/logs/block.9050327.log 2>&1 | cut -c1-200
