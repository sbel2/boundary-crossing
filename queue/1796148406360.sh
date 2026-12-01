source /etc/profile >/dev/null 2>&1
R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
grep -n "^NO_RULE\|^URGENCY" spec.py; grep -n "^def segment\|^S = \|^SEGS" attn.py
qstat -u ysib 2>&1 | tail -n 3
tail -n 3 $R/logs/probe.9049969.log | cut -c1-200
