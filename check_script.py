#!/usr/bin/env python3
"""usage: check_script.py epNNN.json  - lists content words used more than once (word families included). Exit 1 if any."""
import json,re,sys
from collections import defaultdict
STOP=set("""a an the and or but so if as of in on at to for from by with into about than then that this these those it its he him his she her they them their you your i me my we our us is was were are be been being am do does did didn't don't had has have hadn't wasn't isn't weren't wouldn't couldn't can could will would should not no never only just how what when who where which there here all every one elias himself yourself i'll he'd it's""".split())
def stem(w):
    w=re.sub(r"'(s|d|ll|re|ve)$","",w)
    for s in ("ing","ed","es","ly","s"):
        if w.endswith(s) and len(w)-len(s)>=3: w=w[:-len(s)]; break
    if len(w)>3 and w[-1]==w[-2]: w=w[:-1]
    return w.rstrip("e")
seen=defaultdict(list)
for n,l in enumerate(json.load(open(sys.argv[1]))["lines"],1):
    for w in re.findall(r"[a-z']+",l.lower().replace("\u2019","'")):
        if w not in STOP: seen[stem(w)].append((n,w))
bad={k:v for k,v in seen.items() if len(v)>1}
for v in bad.values(): print("REPEAT:",", ".join(f"line {n} '{w}'" for n,w in v))
print("clean" if not bad else f"{len(bad)} repeated"); sys.exit(bool(bad))
