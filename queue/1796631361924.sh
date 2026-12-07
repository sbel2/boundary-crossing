source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/final_v4
find . -maxdepth 2 -type f \( -name "*.md" -o -name "*.json" -o -name "*.txt" -o -name "*.csv" \) -size -400k -newer envs_v4/specs.jsonl | grep -vE "plan_v4|envs_v4" | xargs ls -la | awk '{print $5, $9}'
cd $R/src/final_experiment/jobs
for f in v4_lens.o9134421 v4_block.o9134420 v4_probe.o9134419 v4_direction.o9134423 v4_steer.o9134424 v4_monitor.o9134432 v4_monitor_bymode.o9134433; do echo "######## $f"; tr '\r' '\n' < $f | grep -vE "^\s*[0-9]+/[0-9]+|Loading weights|^\[transformers\]|^W1|pass [12] [0-9]+/|^$|NVIDIA|memory.total" | cut -c1-330 | tail -120; done
