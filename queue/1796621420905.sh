source /etc/profile
date
qstat -j 9134422 | grep -vE "^env_list|^submit_cmd|script_file" | cut -c1-300 | tail -30
qstat -u ysib | awk 'NR>2 && $5!="hqw"{print $1,$3,$5,$8}'
qgpus 2>/dev/null | head -30
