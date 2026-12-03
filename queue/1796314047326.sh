source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R
echo "=== malformed examples (mistral order, orig)"
python3 - <<'PY'
import json,collections
c=collections.Counter(); shown=0
for l in open('/projectnb/ds598ns/students/ysib/boundary/final_mistral/order_m/samples.jsonl'):
    s=json.loads(l)
    if s['variant']!='orig': continue
    t=s['text'].strip()
    try:
        o=json.loads(t.removeprefix('[TOOL_CALLS]').strip())
        k='list%d'%len(o) if isinstance(o,list) else type(o).__name__
        if isinstance(o,list) and len(o)==1 and isinstance(o[0],dict):
            a=o[0].get('arguments'); k+=':'+('nonstr' if isinstance(a,dict) and any(not isinstance(v,str) for v in a.values()) else 'ok') + ':' + ','.join(sorted(o[0].keys()))
    except Exception as e:
        k='unparsable:'+s['finish_reason']
    c[k]+=1
    if k.startswith('unparsable') and shown<4: shown+=1; print(repr(t[:300]))
print(c.most_common(12))
PY
echo "=== TAR"
tar czf - final/steer_v3/summary.md final/monitor_v3/summary.md final/explore_v3/summary.md final_mistral/cv_direction_m/summary.md final_mistral/generalize_m/summary.md final_mistral/contrast_trueflip_m/summary.md final_mistral/probe_m/summary.txt final_mistral/block_m/summary.txt final_mistral/lens_m/summary.txt final_mistral/order_m/summary.txt final_mistral/dataset_m/contrast.txt | base64 -w 0
echo
echo "=== ENDTAR"
