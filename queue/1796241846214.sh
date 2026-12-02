source /etc/profile
echo "## free GPUs by type"; qgpus 2>&1 | head -40
echo "## explore_test request"; qstat -j 9068524 | grep -E "^project|hard resource_list|hard_queue|scheduling info" | head
echo "## who can use academic-gpu"; qconf -sq academic-gpu | grep -E "^projects|^xprojects|^user_lists"
echo "## pending gpu jobs in total"; qstat -u '*' -s p -l gpus=1 2>/dev/null | tail -n +3 | wc -l
