# scc-relay: mailbox branch for running commands on BU SCC without an SSH session

Laptop: `grelay.sh <script.sh>` commits it to `queue/<id>.sh`, pushes, and waits for `out/<id>.txt`.
SCC (login node, detached): `worker.sh` pulls every 30 s, runs new queue scripts, commits the output, pushes.
Orphan branch; safe to delete. Nothing here is project code.
