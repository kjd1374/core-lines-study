"""MIT, Baljugalpi. Post-count stress checks. These do not select the sample or decide the result."""
import argparse
import gzip
import json
from collections import Counter
from pathlib import Path
import re

DIRECT={"commons-core","commons-node","commons-worker","commons-spring-boot-starter"}
GROUPS=("AT","A1","D1","A2","C2")


def rows(out,g):
    with gzip.open(out/(g+".jsonl.gz"),"rb") as f:
        for line in f:
            yield json.loads(line)


def atto(r):
    root=r["source"]=="AT" and r["path"].startswith("src/main/")
    match=re.match(r"^(commons-[^/]+)/src/(main|commonMain|jvmMain)/",r["path"]) if r["source"]=="ATC" else None
    return bool(root or (match and match[1] in DIRECT)),bool(root or match)


def kotlin(out):
    ret={"direct":Counter(),"broad":Counter()}
    for r in rows(out,"AT"):
        direct,broad=atto(r)
        if r["upper"] and (not direct or r["language"]!="Kotlin"):
            raise ValueError("Stress check misses retained lines at "+r["path"])
        if r["language"]=="Kotlin" and broad:
            for name in (("direct","broad") if direct else ("broad",)):
                ret[name].update({key:r[key] for key in ("physical","blank","comment","code")})
                ret[name]["files"]+=1
    return ret


def report(out):
    core={}
    for g in GROUPS:
        c=Counter()
        for r in rows(out,g):
            for metric in ("definite","upper"):
                c[metric]+=r[metric]
            c["definite_without_lexer_flagged_files"]+=r["definite"]*int(
                not any(r.get(k) for k in ("errors","disagree","shadow_exception","non_utf8")))
            if r["definite"]:
                code={i for a,b in r["lines"]["C"] for i in range(a,b+1)}
                shared={i for a,b in r["roles"].get("D.shared",()) for i in range(a,b+1)}
                c["definite_without_shared"]+=r["definite"]-len(shared & code)
                if r["source"]==g:
                    c["definite_main_repository"]+=r["definite"]
        core[g]=dict(c)
    extra=kotlin(out)
    for g in GROUPS[1:]:
        current=core[g]
        baseline=core["AT"]
        current["gap_lower_to_atto_upper"]=current["definite"]-baseline["upper"]
        current["gap_lower_to_atto_broad_kotlin_code"]=current["definite"]-extra["broad"]["code"]
        current["gap_lower_to_atto_broad_kotlin_physical"]=current["definite"]-extra["broad"]["physical"]
        current["apparent_smaller"]=current["upper"]<baseline["definite"]
        current["overlap_touch_or_within_ten_percent"]=(
            10*max(current["definite"]-baseline["upper"],baseline["definite"]-current["upper"],0)
            <= baseline["upper"])
    return dict(atto_kotlin=extra,measured=core)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    r=report(args.results)
    args.output.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(r["atto_kotlin"])
