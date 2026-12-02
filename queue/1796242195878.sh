source /etc/profile
J=/projectnb/ds598ns/students/ysib/boundary/final_experiment/jobs
date
qstat -u ysib | awk '$5 !~ /hqw/'
echo "## recent waits of my finished GPU jobs (submit -> start)"
qacct -o ysib -d 2 -j 2>/dev/null | awk '/^jobname/{n=$2} /^qsub_time/{q=$3" "$4" "$5} /^start_time/{s=$3" "$4" "$5} /^end_time/{print n" | submitted "q" | started "s}' | tail -12
echo "## pending GPU jobs ahead by priority"
qstat -u '*' -s p -l gpus=1 | awk 'NR>2 && $5=="qw" && $2>0.10012' | wc -l
echo "## logs"; ls -t $J | head -5
