source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
for W in final final_mistral; do echo "@@@ $W"; ls $R/$W | head -60; for d in baseline retest screen; do echo "-- $d"; ls -la $R/$W/$d 2>/dev/null | head -12; done; done
for W in final final_mistral; do for f in $R/$W/baseline/cells.jsonl; do echo "@@@ $f"; wc -l $f; head -c 1500 $f; echo; done; done
ls $R/final_mistral/baseline/ | head; f=$(ls $R/final_mistral/baseline/*.jsonl | grep -v cells | head -1); echo "@@@ $f"; head -c 2500 $f
