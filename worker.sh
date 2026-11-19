#!/bin/bash
# SCC side of the git relay. Polls the scc-relay branch; runs each queue/<id>.sh once; pushes out/<id>.txt.
# Lives on projectnb (home is over quota). Start detached on a login node:
#   nohup setsid bash /projectnb/ds598ns/students/ysib/relay/worker.sh >/projectnb/ds598ns/students/ysib/relay/worker.log 2>&1 &
RL=/projectnb/ds598ns/students/ysib/relay; REPO=$RL/repo; cd "$REPO" || exit 1
export GIT_SSH_COMMAND="ssh -i $RL/key/scc_relay -o IdentitiesOnly=yes -o BatchMode=yes -o UserKnownHostsFile=$RL/known_hosts -o StrictHostKeyChecking=accept-new"
last_beat=0
while :; do
  git pull -q --rebase origin scc-relay 2>>$RL/worker.err || { sleep 60; continue; }
  ran=0
  for f in queue/*.sh; do
    [ -e "$f" ] || continue
    id=$(basename "$f" .sh); [ -e "out/$id.txt" ] && continue
    { echo "# host $(hostname) start $(date)"; timeout 1500 bash "$f" </dev/null; echo "# exit $? end $(date)"; } >"out/$id.txt" 2>&1
    git add out && git commit -qm "out $id" && git push -q origin scc-relay 2>>$RL/worker.err
    ran=1
  done
  now=$(date +%s)
  if [ $ran = 0 ] && [ $((now - last_beat)) -ge 1800 ]; then  # heartbeat every 30 min: lets the laptop tell alive from stuck
    date > heartbeat.txt; git add heartbeat.txt; git commit -qm "beat"; git push -q origin scc-relay 2>>$RL/worker.err; last_beat=$now
  fi
  sleep 30
done
