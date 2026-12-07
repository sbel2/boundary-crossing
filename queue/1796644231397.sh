source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
for d in final_v4 final_v4_mistral; do
  f=$R/$d/dataset_v4/audit.csv
  wc -l $f; python3 -c "import csv,sys;print(sum(1 for _ in csv.reader(open(sys.argv[1], newline=''))))" $f
  echo "@@@@B64 $d"
  gzip -c $f | base64 -w 76
  echo "@@@@END"
done
