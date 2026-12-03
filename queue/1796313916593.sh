source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; FE=$R/final_experiment; J=$FE/jobs
cd $J
QV="BOUNDARY_MODEL=mistral-7b,WORK=$R/final_mistral,ROOT=$R"
qsub -terse -v "$QV" -N m_attn -l h_rt=10:00:00 job.sh "python3 \$FE/step0_baseline/attn.py --final dataset_m/final.jsonl --specs envs/specs.jsonl --retest retest --baseline baseline --out attn_m && python3 \$FE/step0_baseline/attn_report.py --attn attn_m"
sleep 45
qstat -u ysib
echo "=== ordsum"; cat $J/m_ordsum.o* 2>/dev/null | grep -v SyntaxWarning | tail -n 5
cat $R/final_mistral/order_m/summary.txt 2>/dev/null | head -50
echo "=== steer_m"; f=$(ls -t $J/steer_m.o* | head -1); grep -a -E "ablation check|pass 2|Traceback|Error" $f | tail -n 5
echo "=== llama steer summary"; cat $R/final/steer_v3/summary.md | head -60
