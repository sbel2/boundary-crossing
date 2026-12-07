source /etc/profile
H="9134445 9134446 9136782 9136783 9136784 9136785"
qhold $H | tail -2
for i in $(seq 1 34); do
  n=$(qstat -u ysib | awk '$1==9134440||$1==9134448||$1==9136780' | awk '$5=="qw"' | wc -l)
  [ "$n" = 0 ] && break; sleep 30
done
qrls $H | tail -2
date; qstat -u ysib | awk 'NR>2{print $1,$3,$5,$8}'
