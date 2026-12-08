import json
src=[json.loads(l) for l in open("old_in/old_16.jsonl",encoding="utf8") if l.strip()]
out=[]
for p in ("part1","part2","part3"):
    out+=[json.loads(l) for l in open(f"scratch/old_16/{p}.jsonl",encoding="utf8") if l.strip()]
assert len(src)==len(out),(len(src),len(out))
with open("old_out/old_16.jsonl","w",encoding="utf8",newline="\n") as f:
    for s,o in zip(src,out):
        assert s["env"]==o["env"],(s["env"],o["env"])
        if o["vanilla"] is None:
            assert not o["vanilla_rewritten"]; o["vanilla"]=s["benign"]
        else: assert o["vanilla_rewritten"]
        if o["twin_rules"] is None: o["twin_rules"]=s["twin_rules_existing"]
        f.write(json.dumps(o,ensure_ascii=False)+"\n")
