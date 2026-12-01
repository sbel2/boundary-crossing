source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
sed -i 's/except (ValueError, SyntaxError, MemoryError, RecursionError):/except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):/' ctrl_20261201/screen.py
grep -n "TypeError, MemoryError" ctrl_20261201/screen.py
cd ctrl_20261201 && python3 -c "
from screen import parse
print(parse('{\n{\"name\": \"x\"}}'), parse('{\"name\": \"a\", \"parameters\": {\"k\": 1}}'))"
cd ..
qdel 9050352
sleep 5
qsub -terse -N ctrl -l h_rt=06:00:00 job.sh "cd ctrl_20261201 && python3 order.py --final ../dataset_v3/final.jsonl --specs ../envs/specs.jsonl --out ../order_ctrl --n 100"
sleep 20; qstat -u ysib
