#!/bin/bash
# Laptop side: grelay.sh <script.sh> [timeout_s]  -> queues it on the scc-relay branch and prints SCC's output.
L=/c/Users/ysib/scc-relay; T=${2:-1500}; cd "$L" || exit 1
git pull -q --rebase origin scc-relay
id=$(date +%s%3N); cp "$1" "queue/$id.sh"; git add queue; git commit -qm "queue $id"; git push -q origin scc-relay
t0=$(date +%s)
while [ ! -f "out/$id.txt" ]; do
  sleep 20; git pull -q --rebase origin scc-relay 2>/dev/null
  [ $(( $(date +%s) - t0 )) -gt "$T" ] && { echo "[grelay] no reply after ${T}s (id $id); last heartbeat: $(cat heartbeat.txt 2>/dev/null)"; exit 2; }
done
cat "out/$id.txt"
