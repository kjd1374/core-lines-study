"""MIT, Baljugalpi. Recompute from published ranges, without importing the counter."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re


KEYS = ("paths lexed physical blank comment code excluded definite additional upper "
        "definite_files upper_files").split()
HERE = Path(__file__).resolve().parents[1]
PINS = json.loads((HERE/"sources.json").read_bytes())


def demand(condition, context):
    if not condition:
        raise ValueError(context)


def digest(buf):
    return hashlib.sha256(buf).hexdigest()


def expand(intervals, limit):
    items = set()
    last = 0
    for lo, hi in intervals:
        demand(type(lo)==type(hi)==int and last < lo <= hi <= limit, (lo, hi, last, limit))
        items.update(range(lo, hi+1))
        last = hi
    return items


def partition(mapping, size):
    remaining = set(range(1, size+1))
    parts = {}
    for name, intervals in mapping.items():
        entries = expand(intervals, size)
        demand(entries <= remaining, ("overlap", name))
        remaining -= entries
        parts[name] = entries
    demand(not remaining, ("unclassified", min(remaining, default=None)))
    return parts


def validate(row, reasons):
    """Return counts, included lines and duplicate lines. No counter code or lexer."""
    n = row["physical"]
    if row["language"] is None:
        demand(row["role"] in reasons and row["role"].startswith("X."), row["role"])
        demand(all(row.get(k,0) is None for k in KEYS[2:7]), "Non-source has lexical counts")
        demand(all(row[k]==0 for k in KEYS[7:10]), "Included without language")
        demand(not {"roles","lines","duplicates"} & row.keys(), "Non-source ranges")
        return [1]+[0]*11, {}, set(), set(), set()
    demand(type(n)==int and n>=0, n)
    lex = partition(row["lines"], n)
    demand(set(lex)=={"B","M","C"}, "Unexpected line class")
    roles = partition(row["roles"], n)
    demand(roles.keys() <= reasons.keys(), set(roles)-set(reasons))
    single = next(iter(roles)) if len(roles)==1 else ("mixed" if n else "X.empty")
    demand(row["role"]==single, "Role summary")
    per_role = {k:len(ids & lex["C"]) for k,ids in roles.items()}
    core, additional = set(), set()
    for name, ids in roles.items():
        if name.startswith("D."):
            core |= ids
        elif name.startswith("P."):
            additional |= ids
        else:
            demand(name.startswith("X."), name)
    low = lex["C"] & core
    high = lex["C"] & (core | additional)
    pairs = roles.get("X.dedup", set())
    demand(pairs <= lex["C"], "Duplicate covers non-code")
    summary = [1, 1, n, len(lex["B"]), len(lex["M"]), len(lex["C"]), len(lex["C"] - high),
               len(low), len(high - low), len(high), int(bool(low)), int(bool(high))]
    for tag, count in zip(KEYS[2:10], summary[2:10], strict=True):
        demand(row[tag] == count, (tag, count, row[tag]))
    return summary, per_role, high, pairs, lex["B"]


def original(base, row, blank):
    if base is None or row["mode"] in {"160000","120000"}:
        return
    buf = (base/"tree"/row["source"]/row["path"]).read_bytes()
    demand(len(buf)==row["bytes"] and digest(buf)==row["sha256"], "Export hash")
    if row["oid"] is not None:
        prefix = b"blob " + str(len(buf)).encode("ascii") + b"\0"
        demand(hashlib.sha1(prefix+buf).hexdigest()==row["oid"], "Git blob")
    if row["language"] is not None:
        data = buf.decode("utf-8-sig",errors="surrogateescape")
        lines = re.split(r"\r\n|\r|\n",data)
        if not lines[-1]:
            lines.pop()
        demand(len(lines)==row["physical"], "Physical length")
        demand({i for i,s in enumerate(lines,1) if s.isspace() or not s} == blank, "Blank lines")
        return lines


def witnesses(row, origins, high, pairs, source):
    here = row["source"]+"/"+row["path"]
    proof = row.get("duplicates",{})
    confirmed = set()
    if "identical" in proof:
        previous = "/".join(proof["identical"])
        sha, ids, _ = origins[previous]
        demand(sha==row["sha256"] and ids==pairs and not high, "Whole duplicate witness")
        confirmed |= pairs
    else:
        for previous, matches in proof.get("same_line",{}).items():
            _, ids, text = origins[previous]
            used = set()
            for new, old in matches:
                demand(new in pairs and new not in confirmed and old in ids and old not in used,
                       ("Repeated line witness",previous,new,old))
                if source is not None:
                    demand(text[old]==source[new-1].strip(), ("Content witness",previous,new,old))
                confirmed.add(new)
                used.add(old)
    demand(confirmed==pairs, "Duplicate evidence coverage")
    if high:
        indexed = {}
        if source is not None and re.fullmatch(r"B\d\d|CR|C55|C52", row["source"]):
            indexed = {i:source[i-1].strip() for i in high}
        origins[here] = row["sha256"], high, indexed


def check(out, group, base, reasons):
    info = json.loads((out/(group+".json")).read_bytes())
    demand(group==info["implementation"], "Wrong implementation")
    archives = {group+".csv",group+".jsonl.gz"}
    demand(archives==info["artifacts"].keys(),"Missing artifact")
    for path, expected in info["artifacts"].items():
        demand(digest((out/path).read_bytes())==expected, path)
    sources = {k for k,v in PINS.items() if v["group"]==group}
    demand(sources==info["snapshots"].keys(),"Missing snapshot")
    inventory = {}
    for key in sources:
        spec = PINS[key]
        header = info["snapshots"][key]
        for field in ("commit","committerUTC","archiveSHA256"):
            demand(spec.get(field)==header.get(field), (key,field))
        if base is not None:
            manifest = json.loads((base/"meta"/(key+".json")).read_bytes())
            files = manifest.pop("files")
            demand(manifest==header, "Snapshot identity")
            for item in files:
                inventory[(key,item["path"])] = [item[k] for k in ("size","sha256","oid","mode")]
    totals = defaultdict(lambda:[0]*len(KEYS))
    roles, flags = Counter(), Counter()
    origins, seen = {}, set()
    sha = hashlib.sha256()
    with gzip.open(out/(group+".jsonl.gz"),"rb") as f:
        for raw in f:
            sha.update(raw)
            r = json.loads(raw)
            src, p = r["source"], r["path"]
            demand(src in sources and (src,p) not in seen, (src,p))
            seen.add((src,p))
            try:
                if base is not None:
                    demand(inventory.pop((src,p)) == [r[k] for k in ("bytes","sha256","oid","mode")],
                           "Source identity")
                counts, rs, high, duplicate, blank = validate(r, reasons)
                text = original(base, r, blank)
                witnesses(r, origins, high, duplicate, text)
            except Exception as error:
                raise ValueError(src+"/"+p) from error
            roles.update(rs)
            for tag in ("disagree","non_utf8","shadow_exception","errors"):
                if r.get(tag):
                    flags[tag+"_files"]+=1
                    flags[tag+"_included_files"]+=int(bool(high))
            if r.get("errors"):
                flags["error_rows_included"] += len(high & expand(r["errors"], r["physical"]))
            if r.get("disagree"):
                flags["amended_rows_included"] += len(high & {i for i,_ in r["disagree"]})
            name = r["language"] or "(unmeasured)"
            for label in (("total","all"), ("source",src), ("language",name)):
                totals[label] = list(map(int.__add__, totals[label], counts))
    demand(not inventory, "Missing raw records")
    demand(sha.hexdigest()==info["jsonl_sha256"], "JSONL hash")
    grand = dict(zip(KEYS,totals["total","all"],strict=True))
    demand(sum(roles.values())==grand["code"], "Role total")
    with (out/(group+".csv")).open("r",encoding="utf-8",newline="") as f:
        reader = csv.DictReader(f)
        demand(reader.fieldnames==["implementation","scope","name",*KEYS], "Column names")
        for entry in reader:
            demand(entry["implementation"]==group,"CSV implementation")
            key = entry["scope"],entry["name"]
            demand(totals.pop(key)==[int(entry[field]) for field in KEYS], key)
    demand(not totals, "Missing CSV rows")
    return dict(totals=grand, lexical_flags=dict(flags), code_by_role=dict(roles),
                snapshots=len(sources), jsonl_sha256=sha.hexdigest())


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results",type=Path)
    parser.add_argument("--source",type=Path,help="Optional exported snapshots for source and duplicate checks")
    parser.add_argument("--save",type=Path,help="Write the recalculation here")
    args = parser.parse_args()
    meanings = json.loads((args.results/"reasons.json").read_bytes())
    audit = {}
    for g in dict.fromkeys(v["group"] for v in PINS.values()):
        audit[g] = check(args.results,g,args.source,meanings)
        a = audit[g]["totals"]
        print(g, a["paths"], "paths", a["definite"], "to", a["upper"], "verified", flush=True)
    if args.save:
        args.save.write_text(json.dumps(audit,sort_keys=True,indent=2)+"\n",encoding="utf-8")
