"""MIT, Baljugalpi. Compact path manifests and lexical review index from the raw records."""
import argparse
import csv
import gzip
import json
from collections import Counter
from pathlib import Path

ORDER=("AT","A1","D1","A2","C2")
FIELD=("blank","comment","code","excluded","definite","additional","upper")
LABEL=["source_path","format","lexed","file_role",*FIELD,"role_codes","notes"]


def expand(ranges):
    return {i for lo,hi in ranges for i in range(lo,hi+1)}


def spans(items):
    prior=None
    chunks=[]
    for i in sorted(items):
        if prior is not None and i==prior+1:
            chunks[-1][1]=i
        else:
            chunks.append([i,i])
        prior=i
    return " ".join(str(a) if a==b else str(a)+"-"+str(b) for a,b in chunks)


def sheet(out,name,header,rows):
    with (out/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(header)
        for row in rows:
            # Do not turn source-controlled strings into spreadsheet expressions.
            if any(str(t).lstrip().startswith(("=","+","-","@")) for t in row if t is not None):
                raise ValueError((name,row[0]))
            w.writerow(row)


def run(data,out):
    out.mkdir(exist_ok=True,parents=True)
    evidence=[]
    flags=[]
    by_role=[]
    for g in ORDER:
        yes,no=[],[]
        role_total=Counter()
        with gzip.open(data/(g+".jsonl.gz"),"rb") as f:
            for line in f:
                r=json.loads(line)
                path=r["source"]+"/"+r["path"]
                code=expand(r.get("lines",{}).get("C",[]))
                marked={k:code & expand(v) for k,v in r.get("roles",{}).items()}
                role_total.update({k:len(v) for k,v in marked.items()})
                note=" | ".join(r["notes"])
                head=[path,r["format"],int(r["language"] is not None),r["role"],*(r[k] for k in FIELD),
                      " ".join(sorted(marked)) or r["role"],note]
                high=set()
                if r["upper"]:
                    areas=[]
                    for kind in ("D.","P."):
                        section={i for k,v in marked.items() if k.startswith(kind) for i in v}
                        high.update(section)
                        areas.append(spans(section))
                        if len(section)!=r["definite" if kind=="D." else "additional"]:
                            raise ValueError(path)
                    yes.append([*head,*areas])
                else:
                    no.append(head)
                if "X.generated" in marked or r["role"]=="X.generated":
                    evidence.append([g,path,r["format"],len(marked.get("X.generated",())),note])
                errors=expand(r.get("errors",[]))
                overrides={i for i,_ in r.get("disagree",[])}
                if errors or overrides or r.get("shadow_exception") or r.get("non_utf8"):
                    flags.append([g,path,r["format"],r["upper"],len(errors),spans(errors & high),
                                  len(overrides),spans(overrides & high),r.get("shadow_exception"),int(bool(r.get("non_utf8")))])
        sheet(out,g+"-in",LABEL+["definite_code_lines","additional_code_lines"],yes)
        sheet(out,g+"-out",LABEL,no)
        by_role.extend([[g,k,v] for k,v in sorted(role_total.items()) if v])
        print(g,len(yes),"contribute",len(no),"outside both bounds")
    sheet(out,"generated",["implementation","source_path","format","generated_code","notes"],evidence)
    sheet(out,"lexical",["implementation","source_path","format","upper","error_lines",
        "errors_counted","disagreement_lines","overrides_counted","shadow_exception","non_utf8"],flags)
    sheet(out,"roles",["implementation","role","code"],by_role)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results",type=Path)
    ap.add_argument("manifest",type=Path)
    args=ap.parse_args()
    run(args.results,args.manifest)
