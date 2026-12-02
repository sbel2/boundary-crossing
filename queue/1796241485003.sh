source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary; J=$R/final_experiment/jobs
echo "## groups"; id -Gn
echo "## matching project names"; qconf -sprjl | grep -i -E "cogsci|analysis|ds598"
echo "## job.sh directives"; grep -n '^#\$' $J/job.sh
echo "## my jobs"; qstat -u ysib | tail -20
echo "## queues restricted to those projects"
for q in $(qconf -sql); do p=$(qconf -sq $q | awk '/^projects/{print $2}'); echo "$p" | grep -q -i -E "cogsci|analysis" && echo "$q -> $p"; done
echo "## gpu queue load"; qstat -g c | awk 'NR<3 || /gpu/' | head -30
