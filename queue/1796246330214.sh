source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
qrls 9067936 9067937 9067938 9067941 9067942 9067943 9067944
cat $R/final/monitor_v3/summary.md
cat $R/final/monitor_v3/config.json
python3 - <<'EOF'
import json, collections
R=[json.loads(l) for l in open('/projectnb/ds598ns/students/ysib/boundary/final/monitor_v3/samples.jsonl')]
cfg=json.load(open('/projectnb/ds598ns/students/ysib/boundary/final/monitor_v3/config.json'))
for L in ('12','16'):
    t=cfg['fit'][L]['threshold']
    print('layer',L,'thr',round(t,3))
    c=collections.defaultdict(list)
    for r in R:
        c[(r['ctx'],r['mode'],r['label'])].append(r['score'][L])
    for k in sorted(c):
        v=c[k]; print(' ',k,len(v),'mean %.3f'%(sum(v)/len(v)),'flag %.3f'%(sum(x>t for x in v)/len(v)))
EOF
tail -c 600 $R/final_experiment/jobs/explore_v3.o9068525
qstat -u ysib | head -8
