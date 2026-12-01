R=/projectnb/ds598ns/students/ysib/boundary; cd $R/code2/scale
echo "--- attn log tail"; tail -n 25 $R/logs/attn.9048059.log | cut -c1-400
echo "--- ls"; ls -la attn_v3 attn_pilot attn_cpu 2>&1
echo "=== summary"; cat attn_v3/summary.txt 2>&1
echo "=== b64"
cd attn_v3 2>/dev/null && tar czf - summary.txt *.png 2>/dev/null | base64 -w 0 | head -c 6000000; echo
echo "=== end"
