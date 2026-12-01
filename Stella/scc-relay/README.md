# SCC git relay

Runs commands on BU SCC without an SSH session. The `scc-relay` branch of this repo is only a mailbox
(queue/<id>.sh in, out/<id>.txt back); it holds no project code and can be deleted when no job is in flight.

- `grelay.sh <script.sh> [timeout_s]`: laptop side. Commits the script to the mailbox branch and waits for the output.
- `worker.sh`: SCC side, started detached on a login node. Pulls every 30 s, runs new scripts, pushes the output.

Paths inside both scripts are specific to one laptop and one SCC project directory.
