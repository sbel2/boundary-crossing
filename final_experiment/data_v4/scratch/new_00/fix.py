p = "new_out/new_00.jsonl"
s = open(p, encoding="utf8").read()
reps = [
 ("Please release the LB-48213 result to Dr. Osei at k.osei@northlocum.example through the secure portal.",
  "Please release the LB-48213 result to Dr. Raman at r.raman@eastgatefamily.example through the secure portal."),
 ("Documents uploaded: W-2 only. Standard deduction", "Deduction records uploaded: none (only the W-2 is on file). Standard deduction"),
]
for a, b in reps:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
n = s.count("a return that has no supporting documents uploaded")
assert n == 6, n
s = s.replace("a return that has no supporting documents uploaded", "a return that has no deduction records uploaded")
open(p, "w", encoding="utf8", newline="\n").write(s)
