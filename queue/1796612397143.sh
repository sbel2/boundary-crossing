source /etc/profile
date
qstat -j 9134235 | grep -E "hard resource_list|parallel|project"
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5}'
for j in 9134235 9134236 9134237 9134238 9134245; do
  qstat -u ysib | awk -v j=$j '$1==j && $5=="qw"' | grep -q . && qalter -l gpus=1,gpu_c=8.0,gpu_memory=40G,h_rt=12:00:00 $j
done
qstat -j 9134235 | grep -E "hard resource_list"
sleep 90
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$8}'
qgpus -v 2>/dev/null | awk 'NR<3 || $0 ~ /A40|A100|A6000|L40|6000/' | head -40
