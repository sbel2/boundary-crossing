source /etc/profile
cd /projectnb/ds598ns/students/ysib/boundary/code2/scale || exit 1
module load python3/3.12.4
which python3; python3 -c "import numpy, matplotlib; print(numpy.__version__, matplotlib.__version__)" || exit 1
sha1sum ria_v3/*.py
rm -rf ria_v3/out ria_v3/*.log; mkdir -p ria_v3/out
set -x
python3 ria_v3/make_trueflip_ids.py --final dataset_v3/final.jsonl --specs envs/specs.jsonl --out ria_v3/out/trueflip_ids_v3.txt 2>&1
python3 ria_v3/contrast_analysis.py --acts acts_v3 --only_ids ria_v3/out/trueflip_ids_v3.txt --out ria_v3/out/contrast_trueflip > ria_v3/contrast.log 2>&1; echo "exit $?"; tail -25 ria_v3/contrast.log
python3 ria_v3/robustness.py mode --acts acts_v3 --ids ria_v3/out/trueflip_ids_v3.txt --out ria_v3/out/robust_mode > ria_v3/robust.log 2>&1; echo "exit $?"; tail -22 ria_v3/robust.log
python3 ria_v3/plot_core.py --acts acts_v3 --only_ids ria_v3/out/trueflip_ids_v3.txt --model "Llama-3.1-8B (v3)" --out ria_v3/out/llama_v3_panelA.png --csv ria_v3/out/llama_v3_panelA_points.csv 2>&1; echo "exit $?"
set +x
cp ria_v3/contrast.log ria_v3/out/contrast_trueflip/stdout.log; cp ria_v3/robust.log ria_v3/out/robust_mode/stdout.log
find ria_v3/out -type f | xargs ls -l; du -sh ria_v3/out
echo "=====TAR====="
tar czf - -C ria_v3 out | base64 -w 76
echo "=====END====="
