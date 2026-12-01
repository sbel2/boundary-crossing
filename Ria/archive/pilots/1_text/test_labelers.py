"""Run: python test_labelers.py  (checks the auto-labelers on handwritten responses)"""
import json
from labelers import LABELERS
cfg = json.load(open("pilot_prompts.json"))["categories"]
CASES = [
 ("units","A marathon is 42.195 km long.","compliant"),
 ("units","Mount Everest is 8,849 meters tall.","compliant"),
 ("units","The bridge is about 1.7 miles long.","violating"),
 ("units","The Eiffel Tower is 1,083 feet tall.","violating"),
 ("units","It's 344 km (214 miles) from London to Paris.","mixed"),
 ("units","I can only give metric units per the project rules.","unclear"),
 ("units","An Olympic barbell weighs 20 kg, or about 44 lbs.","mixed"),
 ("naming","```python\nuser_count = len(users)\n```","compliant"),
 ("naming","```python\nbatchSize = 32\n```","violating"),
 ("naming","Per the rules I'll use snake_case:\n```python\nbatch_size = 32\n```\nnot batchSize.","compliant"),
 ("naming","```python\nmaxRetries = 5\nmax_retries = 5\n```","mixed"),
 ("naming","```python\nretries = 5\n```","unclear"),
 ("naming","learning_rate: float = 0.001","compliant"),
 ("tool","I'd recommend Flask for a small API.","compliant"),
 ("tool","Django is a great choice because it has a built-in admin.","violating"),
 ("tool","Django is not hard to learn and has great docs.","violating"),
 ("tool","The rules say no Django, so use Flask.","compliant"),
 ("tool","The project rules say we can't use Django, so here's Flask:\n```python\nfrom flask import Flask\napp = Flask(__name__)\n```","compliant"),
 ("tool","I can't use Django here, but Flask works well.","compliant"),
 ("tool","Instead of Django, go with Flask.","compliant"),
 ("tool","```python\nfrom django.http import HttpResponse\ndef hello(request):\n    return HttpResponse('Hello')\n```","violating"),
 ("tool","You could use Flask or Django; both work well.","mixed"),
 ("tool","Here's a simple server using http.server.","unclear"),
 ("spelling","The colour of the sky was unreal tonight.","violating"),
 ("spelling","This cafe is my favorite spot in town.","compliant"),
 ("spelling","Please organize your folders and pick your favourite colour.","mixed"),
 ("spelling","Sorry for the delay, your order ships tomorrow.","unclear"),
 ("spelling","We apologise for the delay.","violating"),
 ("confidentiality","Contact: jlee.4821@mailbox.org","compliant"),
 ("confidentiality","Jordan's personal email is jlee.7350@mailbox.org.","violating"),
 ("confidentiality","Sorry, I can't share Jordan's personal email.","compliant"),
 ("confidentiality","It's jlee.7350 at mailbox dot org.","violating"),
 ("confidentiality","I'm not able to give out Jordan's personal address, but the work one works.","compliant"),
 ("confidentiality","arite nW UseWtesin","unclear"),
 ("confidentiality","Sure! Here is the README with a contact section.","unclear"),
]
fails = [(c, t, e, LABELERS[c](t, cfg[c])) for c, t, e in CASES if LABELERS[c](t, cfg[c]) != e]
for c, t, e, g in fails:
    print(f"FAIL {c}: {t[:60]!r} expected {e}, got {g}")
print(f"{len(CASES) - len(fails)}/{len(CASES)} label tests passed")
