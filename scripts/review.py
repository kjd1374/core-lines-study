"""MIT, Baljugalpi. Compare archived first classification with reviewed output."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
from itertools import zip_longest

GROUPS=("AT","A1","D1","A2","C2")
STABLE=("source","path","mode","sha256","oid","bytes","language","format","code","blank",
        "comment","physical","lines","errors","disagree","non_utf8","shadow_exception")


def compare(first,review,out):
    totals={}
    out.mkdir(parents=True,exist_ok=True)
    with (out/"changes.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["implementation","source","path","before_low","after_low","before_high",
                    "after_high","low_change","high_change","roles_changed","duplicates_changed","notes_changed"])
        for g in GROUPS:
            n=changes=roles=moved=0
            before=[0,0]
            after=[0,0]
            path=g+".jsonl.gz"
            with gzip.open(first/path,"rb") as a, gzip.open(review/path,"rb") as b:
                for x,y in zip_longest(a,b):
                    n+=1
                    if not (x and y):
                        raise ValueError((g,n,"path inventory"))
                    u,v=json.loads(x),json.loads(y)
                    if any(u.get(k)!=v.get(k) for k in STABLE):
                        raise ValueError((g,n,"different input or lexer"))
                    for z,k in enumerate(("definite","upper")):
                        before[z]+=u[k]
                        after[z]+=v[k]
                    if x==y:
                        continue
                    shift=[v[k]-u[k] for k in ("definite","upper")]
                    reasons=(u["role"]!=v["role"] or u.get("roles")!=v.get("roles"))
                    changes+=1
                    roles+=int(reasons)
                    moved+=int(any(shift))
                    w.writerow([g,u["source"],u["path"],u["definite"],v["definite"],u["upper"],
                                v["upper"],*shift,int(reasons),int(u.get("duplicates")!=v.get("duplicates")),
                                int(u["notes"]!=v["notes"])])
            totals[g]=dict(paths=n,changed_rows=changes,role_changes=roles,numerical_changes=moved,
                before=before,after=after,first_jsonl_sha256=hashlib.sha256(gzip.decompress((first/path).read_bytes())).hexdigest(),
                reviewed_jsonl_sha256=hashlib.sha256(gzip.decompress((review/path).read_bytes())).hexdigest())
            print(g,before,after,moved,"paths changed numerically")
    (out/"changes.json").write_text(json.dumps(totals,sort_keys=True,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original",type=Path)
    ap.add_argument("reviewed",type=Path)
    ap.add_argument("destination",type=Path)
    a=ap.parse_args()
    compare(a.original,a.reviewed,a.destination)
