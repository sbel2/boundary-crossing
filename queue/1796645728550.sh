source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
for i in $(seq 1 17); do
  n=$(qstat -u ysib | grep -c "v4_baselin\|v4_oof")
  [ "$n" = "0" ] && break
  sleep 60
done
date
qstat -u ysib | awk 'NR>2{print $1,$3,$5,$8}'
cd $R/final_v4
ls -la oof_points_v4 benign_baseline_v4
tail -5 oof_points_v4/job.log | cut -c1-300
tr '\r' '\n' < $R/src/final_experiment/jobs/v4_baseline.o9134418 | grep "^done\|FAILED\|Traceback" | tail -3
echo "@@@@FILE v4/benign_baseline_v4/summary.md"; cat benign_baseline_v4/summary.md 2>/dev/null
echo "@@@@FILE v4/oof_points_v4/layers_by_group.json"; cat oof_points_v4/layers_by_group.json 2>/dev/null
echo
echo "@@@@FILE v4/oof_points_v4/check_resp.json"; cat oof_points_v4/check_resp.json 2>/dev/null
echo
echo "@@@@B64 cv"; [ -f oof_points_v4/points_cv_4_12_28.csv.gz ] && base64 -w 76 oof_points_v4/points_cv_4_12_28.csv.gz
echo "@@@@END"
