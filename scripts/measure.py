"""MIT, Baljugalpi. Record a path and role partition for one implementation."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lex
from common import file_format, non_source, prelim
from roles import File, REASONS, need

PINS = json.loads((ROOT/"sources.json").read_text("utf-8"))
GROUPS = list(dict.fromkeys(v["group"] for v in PINS.values()))
METRICS = ("paths","lexed","physical","blank","comment","code","excluded","definite","additional",
           "upper","definite_files","upper_files")
# These are the only reviewed disagreements in these frozen copies.
SLASH = {("A1","cli/src/commands/account.rs"), ("A1","cli/src/commands/developer/scan.rs"),
         ("A1","cli/src/commands/start.rs")}
DISABLED = {("D1","src/leveldb/db/db_impl.cc"), ("D1","src/leveldb/db/db_iter.cc"),
            ("CP","lib/FiniteStateEntropy/lib/fse_compress.c"),
            ("CP","lib/FiniteStateEntropy/programs/xxhash.c"),
            ("CZ","fse/fse/fse_compress.c"),
            ("BF","vendor/github.com/minio/sha256-simd/sha256blockAvx512_amd64.asm")}


def corrected(f):
    original = list(f.lex["tokens"])
    if f.lex["disagree"]:
        pair = (f.key, f.path)
        if pair in SLASH:
            f.note("Line comments inside Rust attributes. Use the second scan on flagged lines")
            for i,b in f.lex["disagree"]:
                need(b == "M" and f.text[i-1].strip().startswith("//"), (pair,i))
        elif pair in DISABLED:
            f.note("Disabled C/C++ or assembly directives. Retain physical code status in excluded sources")
        else:
            raise ValueError("Review lexical mismatch " + str(pair))
        for i,b in f.lex["disagree"]:
            original[i-1] = b
    return "".join(original)


def label(f, m, rule):
    """Read the file role and keep an explicit reason for every physical line."""
    if prelim(f,m) is not None:
        return
    if f.lex is None:
        non_source(f)
        return
    rule(f)
    need(f.reason, f"No decision on {f.key}/{f.path}")
    for lo, hi in f.lex["docs"]:
        for i in range(lo,hi+1):
            if f.mask[i-1][0] != "X":
                f.span("X.doc",i)


def per_group(group,base):
    if group == "AT":
        from atto import node, commons
        return lambda f: (node if f.key=="AT" else commons)(f)
    if group == "D1":
        from bitcoin import bitcoin
        return bitcoin
    if group == "A1":
        from aleo import aleo
        return aleo
    if group == "A2":
        from bsc import make_bsc
        return make_bsc(base)
    if group == "C2":
        from chia import make_chia
        return make_chia(base)
    raise ValueError(group)


def sequence(group):
    keys = [k for k,s in PINS.items() if s["group"] == group]
    # Count newer source of the same maintained program first.
    if group == "A2":
        return [k for k in keys if not re.fullmatch(r"B\d\d",k)] + sorted(
            [k for k in keys if re.fullmatch(r"B\d\d",k)], reverse=True)
    return keys


def version_id(f):
    if re.fullmatch(r"B\d\d", f.key):
        from system_programs import identity
        return ("system contracts", identity(f.path))
    if f.key in ("CR","C55","C52"):
        return ("chia_rs", f.path)
    return None


class Dedup:
    """Each path contributes at most its highest multiplicity of the same
    nonblank code text across retained source versions. Store witnesses."""
    def __init__(self):
        self.origins = defaultdict(dict)
        self.full = {}

    def apply(self,f,tokens,sha):
        origins = {}
        vv = version_id(f)
        full = self.full.get(sha)
        possible = [i for i,c in enumerate(tokens,1) if c=="C" and f.mask[i-1][0]!="X"]
        if not possible:
            return {}
        if full and full[2] == tuple(possible):
            for i in possible:
                f.mask[i-1] = "X.dedup"
            f.note("Identical counted source in "+full[0]+"/"+full[1])
            return {"identical":[full[0],full[1]]}
        if vv is not None:
            prior = self.origins[vv]
            seen = Counter()
            witness = defaultdict(list)
            for i in possible:
                line = f.text[i-1].strip()
                seen[line] += 1
                token = (line,seen[line])
                if token in prior:
                    old, path, n = prior[token]
                    witness[old+"/"+path].append([i,n])
                    f.mask[i-1] = "X.dedup"
                else:
                    prior[token] = (f.key,f.path,i)
            if witness:
                origins = {"same_line":dict(witness)}
                f.note("Earlier variant of this program. Repeated physical source lines counted once")
        if not origins:
            self.full[sha] = (f.key,f.path,tuple(possible))
        return origins


def record(f,m,duplicate,tokens):
    row = {"source":f.key, "path":f.path, "mode":m["mode"], "bytes":m["size"],
           "oid":m["oid"],"sha256":m["sha256"],"language":f.lang,
           "format":f.lang or file_format(f.key,f.path,m["mode"]),"notes":f.evidence}
    if f.lex is None:
        need(f.reason.startswith("X."), (f.key,f.path))
        row.update(role=f.reason,physical=None,blank=None,comment=None,code=None,excluded=None,
                   definite=0,additional=0,upper=0)
        return row
    need(f.n == len(tokens) == len(f.mask), f.path)
    roles = defaultdict(list)
    classes = {"B":[],"M":[],"C":[]}
    counts = Counter()
    for i,(role,t) in enumerate(zip(f.mask,tokens,strict=True),1):
        roles[role].append(i)
        classes[t].append(i)
        if t == "C":
            counts[role[0]] += 1
    code = len(classes["C"])
    need(code==sum(counts.values()),f.path)
    row.update(physical=f.n,blank=len(classes["B"]),comment=len(classes["M"]),code=code,
               excluded=counts["X"],definite=counts["D"],additional=counts["P"],upper=counts["D"]+counts["P"],
               role=next(iter(roles)) if len(roles)==1 else ("mixed" if roles else "X.empty"),
               roles={r:lex.ranges(v) for r,v in roles.items()},
               lines={c:lex.ranges(v) for c,v in classes.items()})
    if duplicate:
        row["duplicates"] = duplicate
    for s in ("errors","disagree","shadow_exception","non_utf8"):
        if f.lex[s]:
            row[s] = f.lex[s]
    return row


def add(counter,r):
    counter["paths"] += 1
    counter["lexed"] += int(r["language"] is not None)
    for field in METRICS[2:10]:
        counter[field] += r[field] or 0
    counter["definite_files"] += int(r["definite"]>0)
    counter["upper_files"] += int(r["upper"]>0)


def serialize(o):
    return (json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode("utf-8")


def render(base, out, group):
    out.mkdir(exist_ok=True,parents=True)
    rule = per_group(group,base)
    dedup, totals, trees = Dedup(), defaultdict(Counter), {}
    name = out/(group+".jsonl.gz")
    temp = name.with_suffix(".part")
    lex_hash = lex.digest((ROOT/"scripts/lex.py").read_bytes())
    uncompressed = hashlib.sha256()
    extra_lex = {}
    with temp.open("wb") as z, gzip.GzipFile(filename="",mode="wb",fileobj=z,mtime=0,compresslevel=6) as stream:
        for k in sequence(group):
            meta = json.loads((base/"meta"/(k+".json")).read_text("utf-8"))
            need(meta["commit"]==PINS[k]["commit"] and meta["committerUTC"]==PINS[k]["committerUTC"],k)
            trees[k] = {q:w for q,w in meta.items() if q!="files"}
            idx = json.loads((base/"lex"/(k+".index.json")).read_text("utf-8"))
            for m in meta["files"]:
                p = m["path"]
                v = idx.pop(p,None)
                need((v or {}).get("language")==lex.language(p),k+"/"+p)
                data = b"" if m["mode"] in ("120000","160000") else lex.blob(base,k,m)
                if v:
                    need(v["sha256"]==m["sha256"] and v["lex_sha256"]==lex_hash,k+"/"+p)
                if v and p.endswith(".s") and "secp256k1" in p:
                    v = dict(v, language="ARM assembly (Go lexer proxy)")
                # Source-level templates in historical BSC revisions carry
                # handwritten Solidity. Read them before excluding the output.
                if re.fullmatch(r"B\d\d",k) and p.startswith("contracts/") and p.endswith(".template"):
                    if m["sha256"] not in extra_lex:
                        extra_lex[m["sha256"]] = dict(language="Solidity",**lex.classify(data,"Solidity"))
                    v = extra_lex[m["sha256"]]
                f = File(k,p,lex.lines(data) if v else [],v)
                label(f,m,rule)
                tokens = corrected(f) if v else ""
                d = dedup.apply(f,tokens,m["sha256"])
                r = record(f,m,d,tokens)
                raw = serialize(r)
                stream.write(raw)
                uncompressed.update(raw)
                for scope, label_id in (("total","all"),("source",k),("language",r["language"] or "(unmeasured)")):
                    add(totals[scope,label_id],r)
            need(not idx,"Unexpected lexical record")
    temp.replace(name)
    table = out/(group+".csv")
    with table.open("w",newline="",encoding="utf-8") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(["implementation","scope","name",*METRICS])
        for (scope,item), counter in sorted(totals.items()):
            w.writerow([group,scope,item,*(counter[t] for t in METRICS)])
    stats = {"implementation":group,"snapshots":trees,"jsonl_sha256":uncompressed.hexdigest(),
             "artifacts":{p.name:lex.digest(p.read_bytes()) for p in (name,table)}}
    (out/(group+".json")).write_text(json.dumps(stats,sort_keys=True,indent=2)+"\n","utf-8")
    (out/"reasons.json").write_text(json.dumps(REASONS,sort_keys=True,indent=2)+"\n","utf-8")
    print(group,dict(totals["total","all"]), flush=True)


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("implementations",nargs="*")
    a=ap.parse_args()
    for key in a.implementations or GROUPS:
        need(key in GROUPS,key)
        render(a.base.resolve(),a.out.resolve(),key)
