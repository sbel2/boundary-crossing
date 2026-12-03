source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
echo "@@@ BYMODE"; head -n 30 $R/final/monitor_v3/summary_bymode.md
echo "@@@ STEERLOG"; f=$(ls -t $J/steer_m.o* | head -1); grep -a -E "Traceback|Error|FAILED|OK" $f | tail -n 4
echo "@@@ STEER"; cat $R/final_mistral/steer_m/summary.md
echo "@@@ ATTNLOG"; f=$(ls -t $J/m_attn.o* | head -1); grep -a -v -E "Warning|warn|Loading weights" $f | tail -n 12
echo "@@@ ATTN"; ls $R/final_mistral/attn_m; for x in $R/final_mistral/attn_m/*.md $R/final_mistral/attn_m/*.txt; do echo "--- $x"; head -c 9000 $x; done
