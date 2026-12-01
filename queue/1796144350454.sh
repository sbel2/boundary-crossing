R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
ls -la attn_v3/report; cat attn_v3/info.json; echo
cp $R/logs/attn.9048059.log attn_v3/report/_log.txt
echo "=== b64"
tar czf - -C attn_v3 report | base64 -w 0 | head -c 20000000; echo
echo "=== end"
