source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R/src/final_experiment/jobs
for f in v4_screen0.o9134242 v4_screen1.o9134243; do echo "=== $f"; grep -iE "traceback|error|killed|No such file" $f | cut -c1-300 | sort | uniq -c | head -8; tr '\r' '\n' < $f | tail -3 | cut -c1-300; done
for f in v4_screen0.o9134230 v4_screen3.o9134233; do echo "=== $f"; tr '\r' '\n' < $f | tail -4 | cut -c1-300; done
ls -la $R/final_v4/screen_new* $R/final_v4_mistral/screen_new*
qacct -j 9134230 2>/dev/null | grep -E "exit_status|failed|ru_wallclock"
