source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
echo "@@@ BYMODE"; cat $R/final/monitor_v3/summary_bymode.md
echo "@@@ ATTNREP"; ls $R/final_mistral/attn_m/report | head -30
f=$(ls -t $J/m_attn.o* | head -1); grep -a -v -E "Warning|warn|Loading weights" $f | grep -a -n -E "share|rule|wrote|pairs|branch|benign|press" | head -60
