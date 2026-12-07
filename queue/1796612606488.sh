source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
for i in $(seq 1 16); do tr "" "
" < $(ls v4_retest0.o* | head -1) | grep -q "Processed prompts" && break; grep -q FAILED v4_retest0.o* && break; sleep 15; done; date
for f in v4_retest[0-9].o*; do echo "=== $f"; head -3 $f | cut -c1-200; grep -ciE "traceback|FAILED" $f; tr '\r' '\n' < $f | tail -1 | cut -c1-170; done
ok=$(tr '\r' '\n' < $(ls v4_retest0.o* | head -1) | grep -c "Processed prompts")
echo "progress lines: $ok"
if [ "$ok" -gt 0 ]; then
  for j in $(qstat -u ysib | awk 'NR>2 && ($5=="hqw"||$5=="qw"){print $1}'); do
    rl=$(qstat -j $j | grep "hard resource_list" | sed 's/.*: *//')
    case "$rl" in *gpus=1*gpu_compute_capability=8.9*)
      t=$(echo "$rl" | sed 's/.*h_rt=\([0-9]*\).*/\1/')
      qalter -l gpus=1,gpu_c=8.0,gpu_memory=40G,h_rt=$t $j >/dev/null && echo "widened $j h_rt=$t";;
    esac
  done
fi
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$8}'
