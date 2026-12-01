source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
shuf -n 60 --random-source=<(yes) dataset_v3/final.jsonl > dataset_v3/pilot60.jsonl
wc -l dataset_v3/pilot60.jsonl
sub() { for i in 1 2 3 4 5 6; do j=$(qsub -terse "$@" 2>&1) && { echo "$j"; return; }; sleep 30; done; echo "SUBMIT_FAILED $j"; }
RES="-l gpu_c=8.0 -l gpu_memory=40G -l h_rt=01:00:00"
a=$(sub -N attnp $RES job.sh "python3 attn.py --final dataset_v3/pilot60.jsonl --retest retest --baseline baseline --out attn_pilot && python3 attn_report.py --attn attn_pilot")
o=$(sub -N orderp $RES job.sh "python3 order.py --final dataset_v3/pilot60.jsonl --out order_pilot --n 100")
sed -i 's/dtype=torch.bfloat16, device_map=args.device/dtype=(torch.float32 if args.device == "cpu" else torch.bfloat16), device_map=args.device/' attn.py
grep -c 'torch.float32 if args.device' attn.py
head -n 20 dataset_v3/pilot60.jsonl > dataset_v3/pilot20.jsonl
c=$(sub -N attnc -pe omp 16 -l h_rt=08:00:00 cpu_job.sh 'export HF_HOME=$ROOT/hf HF_HUB_OFFLINE=1 OMP_NUM_THREADS=16; python3 attn.py --device cpu --final dataset_v3/pilot20.jsonl --retest retest --baseline baseline --out attn_cpu && python3 attn_report.py --attn attn_cpu')
echo "cpu job: $c"
echo "pilot jobs: attn=$a order=$o"
for i in $(seq 1 40); do
  { [ -e attn_pilot/summary.txt ] || [ -e attn_cpu/summary.txt ] || [ -e order_pilot/summary.txt ] || [ -e attn_v3/summary.txt ] || grep -q FAILED $R/logs/attnp.$a.log $R/logs/orderp.$o.log 2>/dev/null; } && break
  sleep 30
done
qstat -u ysib 2>&1
ls -lt $R/logs | head -n 6
for f in $R/logs/attnp.$a.log $R/logs/orderp.$o.log $R/logs/attnc.$c.log; do echo "--- $f"; tail -n 15 $f 2>&1; done
echo "=== attn_pilot summary"; cat attn_pilot/summary.txt 2>&1
echo "=== attn_cpu summary"; cat attn_cpu/summary.txt 2>&1
echo "=== order_pilot summary"; cat order_pilot/summary.txt 2>&1
