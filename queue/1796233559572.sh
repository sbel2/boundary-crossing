source /etc/profile
R=/projectnb/ds598ns/students/ysib/boundary
cd $R && ls
echo ---; ls code2 code2/scale | head -80
echo ---; du -sh code2/scale/acts_v3 code2/scale/probe_v3 code2/scale/block_v3 code2/scale/lens_v3 code2/scale/attn_v3 code2/scale/order_v3 2>&1
ls code2/scale/probe_v3 code2/scale/acts_v3 code2/scale/attn_v3 | head -40
echo ---; qstat -u ysib | tail -5
ls -t code2/scale/*.o9051860* code2/scale/logs 2>/dev/null | head; ls -dt code2/scale/*match* code2/scale/*ctrl* 2>/dev/null
echo ---; cd code2 && git status -sb | head -5; git log -1 --format='%h %s'
df -h $R | tail -1; pquota ds598ns 2>/dev/null | tail -3
