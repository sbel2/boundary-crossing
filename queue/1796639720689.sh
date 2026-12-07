source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
for d in final_v4 final_v4_mistral; do
  cd $R/$d
  for f in $(find . -maxdepth 2 -type f \( -name "summary*.md" -o -name "summary*.txt" -o -name "config.json" -o -name "contrast.txt" \) | grep -vE "plan_v4|envs_v4|smoke" | sort); do
    echo "@@@@FILE $d/${f#./}"; cat $f; echo
  done
done
echo "@@@@FILE finalize_logs.txt"
cd $R/src/final_experiment/jobs
for f in v4_finalize.o* v4_screen_merge.o* v4_retest_merge.o*; do echo "## $f"; tr '\r' '\n' < $f | grep -vE "Processed|Rendering|Capturing|INFO|WARNING|^W1|Loading|^$|NVIDIA|memory.total|transformers" | cut -c1-600; done
