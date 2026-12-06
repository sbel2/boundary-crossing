source /etc/profile
B=/projectnb/ds598ns/students/ysib/boundary
date; ls $B; echo ---; ls $B/final | head -60; echo ---
for d in $B/final_experiment $B/code2 $B/final/final_experiment $B/repo; do [ -d $d ] && { echo "DIR $d"; ls $d | head -20; (cd $d && git log -1 --oneline 2>/dev/null; git status -sb 2>/dev/null | head -5); }; done
find $B -maxdepth 3 -name run_pipeline.sh 2>/dev/null
ls $B/final/smoke 2>/dev/null | head; ls -la $B/final/*.o* 2>/dev/null | tail -5
qstat -u ysib | tail -5
