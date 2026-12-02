source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
D=$R/hf/hub/models--unsloth--mistral-7b-instruct-v0.3
ls -laL $D/snapshots/*/ | cut -c1-200
cat $R/tmp/dl_mistral.log | tr '\r' '\n' | grep -v "it/s\|s/it" | tail -5 | cut -c1-300
qstat -u ysib | tail -14
