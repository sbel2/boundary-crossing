source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
for pass in 1 2 3; do
  for j in $(qstat -u ysib | awk 'NR>2 && ($5=="hqw"||$5=="qw"){print $1}'); do
    rl=$(qstat -j $j | grep "hard resource_list" | sed 's/.*: *//')
    case "$rl" in *gpu_compute_capability=8.9*)
      t=$(echo "$rl" | sed 's/.*h_rt=\([0-9]*\).*/\1/')
      qalter -l gpus=1,gpu_c=8.0,gpu_memory=40G,h_rt=$t $j 2>&1 | tail -1; sleep 1;;
    esac
  done
done
for j in 9134419 9134435; do qalter -l gpus=1,gpu_c=8.0,gpu_memory=40G,h_rt=43200 $j | tail -1; done
echo "--- resource lists"
for j in $(qstat -u ysib | awk 'NR>2 && ($5=="hqw"||$5=="qw"){print $1}'); do echo "$j $(qstat -j $j | grep -E '^job_name' | awk '{print $2}') $(qstat -j $j | grep 'hard resource_list' | sed 's/.*: *//')"; done
for f in v4_retest[0-9].o*; do tr '\r' '\n' < $f | tail -1 | cut -c1-150; done
