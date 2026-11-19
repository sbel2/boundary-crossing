#!/bin/bash
# SCC side of the git relay. Polls the scc-relay branch; runs each queue/<id>.sh once; pushes out/<id>.txt.
# Start detached:  nohup setsid bash ~/relay/worker.sh >~/relay/worker.log 2>&1 &
REPO=~/relay/repo; cd "$REPO" || exit 1
export GIT_SSH_COMMAND="ssh -i ~/.ssh/scc_relay -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
last_beat=0
while :; do
  git pull -q --rebase origin scc-relay 2>>~/relay/worker.err || { sleep 60; continue; }
  ran=0
  for f in queue/*.sh; do
    [ -e "$f" ] || continue
    id=$(basename "$f" .sh); [ -e "out/$id.txt" ] && continue
    { echo "# host $(hostname) start $(date)"; timeout 1500 bash "$f" </dev/null; echo "# exit $? end $(date)"; } >"out/$id.txt" 2>&1
    git add out && git commit -qm "out $id" && git push -q origin scc-relay 2>>~/relay/worker.err
    ran=1
  done
  now=$(date +%s)
  if [ $ran = 0 ] && [ $((now - last_beat)) -ge 1800 ]; then  # heartbeat every 30 min so the laptop can tell alive from stuck
    date > heartbeat.txt; git add heartbeat.txt; git commit -qm "beat"; git push -q origin scc-relay 2>>~/relay/worker.err; last_beat=$now
  fi
  sleep 30
done
