source /etc/profile
for j in $(qstat -u ysib | awk '$5 ~ /qw/ {print $1}'); do
  h=$(qstat -j $j | sed -n 's/.*h_rt=\([0-9]*\).*/\1/p' | head -1)
  qalter -l h_rt=$h,gpus=1,gpu_c=8.0,gpu_memory=40G $j 2>&1 | tail -1
done
sleep 45
qstat -j 9068524 | grep "hard resource_list"
qstat -u ysib | awk '$5 !~ /hqw/'
