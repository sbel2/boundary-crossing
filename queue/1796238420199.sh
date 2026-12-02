source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R; ls; ls final | head -40
for f in $(find . -maxdepth 4 -name "cells.jsonl" 2>/dev/null | head -12); do echo "== $f $(wc -l < $f)"; head -c 600 $f; echo; done
qstat -u ysib | tail -12
