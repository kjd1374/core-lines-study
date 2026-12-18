"""MIT, Baljugalpi. Require identical artifacts from two frozen runs."""
import argparse
import hashlib
import json
from pathlib import Path

EXPECTED={g+ext for g in ["AT","A1","D1","A2","C2"] for ext in [".jsonl.gz",".csv",".json"]}
EXPECTED.update(["reasons.json","audit.json","bsc.json","chia.json","sensitivity.json"])


def fingerprint(root):
    return {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sorted(EXPECTED)}


def compare(left,right):
    a,b=fingerprint(left),fingerprint(right)
    for p in sorted(EXPECTED):
        if (left/p).samefile(right/p):
            raise ValueError("Same file used twice: "+p)
        if a[p]!=b[p] or (left/p).read_bytes()!=(right/p).read_bytes():
            raise ValueError("Difference: "+p)
    return {"identical_files":len(a),"first_sha256":a,"fresh_sha256":b}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("first",type=Path)
    ap.add_argument("fresh",type=Path)
    ap.add_argument("output",type=Path)
    a=ap.parse_args()
    result=compare(a.first,a.fresh)
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(result["identical_files"],"files identical")
