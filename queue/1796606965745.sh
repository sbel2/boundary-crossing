source /etc/profile
RL=/projectnb/ds598ns/students/ysib/relay; R=/projectnb/ds598ns/students/ysib/boundary
export GIT_SSH_COMMAND="ssh -i $RL/key/scc_relay -o IdentitiesOnly=yes -o BatchMode=yes -o UserKnownHostsFile=$RL/known_hosts"
cd $R
if [ -d src/.git ]; then git -C src fetch -q origin Stella && git -C src reset -q --hard origin/Stella; else git clone -q --depth 1 --single-branch -b Stella git@github.com:sbel2/boundary-crossing.git src; fi
git -C src log -1 --format='%h %s'
diff -rq src/final_experiment final_experiment 2>&1 | grep -v __pycache__ | head -60
cat final_experiment/jobs/env.sh 2>&1
