source /etc/profile
W=/projectnb/ds598ns/students/ysib/boundary/final; J=/projectnb/ds598ns/students/ysib/boundary/final_experiment/jobs
cd $W
echo "### SMOKE"; qstat -u ysib | grep smoke; tail -c 1500 $J/smoke.o* | cut -c1-400
echo "### SIZES"; find cv_direction_v3 generalize_v3 contrast_trueflip_v3 robust_mode_v3 probe_v3 lens_v3 block_v3 order_v3 -maxdepth 1 -type f \( -name '*.md' -o -name '*.txt' -o -name '*.json' -o -name '*.png' \) -size -3000k | xargs ls -la | awk '{print $5, $9}'
echo "### TAR"
find cv_direction_v3 generalize_v3 contrast_trueflip_v3 robust_mode_v3 probe_v3 lens_v3 block_v3 order_v3 dataset_v3/contrast.txt dataset_v3/trueflip_ids.txt -maxdepth 1 -type f \( -name '*.md' -o -name '*.txt' -o -name '*.json' -o -name '*.png' \) -size -1500k | tar czf - -T - | base64 -w 0
echo
