"""MIT, Baljugalpi. Import closures and source spans without calling go list or building."""
from collections import defaultdict
from pathlib import PurePosixPath
import json
import re
import lex
from roles import need, File
from common import prelim
import syntax

MODULES={
    "A2":"github.com/ethereum/go-ethereum",
    "BF":"github.com/bnb-chain/fastssz",
    "BI":"github.com/bnb-chain/ics23",
    "BG":"github.com/cometbft/cometbft",
    "BT":"github.com/tendermint/tendermint",
}

def local_package(path):
    for k,root in MODULES.items():
        if path==root:
            return k+"/"
        if path.startswith(root+"/"):
            return k+path[len(root):]
    return None


def parsed(f):
    tree=syntax.root(f,"go")
    specs=[]
    decl=[]
    package=None
    for n in tree.named_children:
        if n.type=="package_clause":
            package=syntax.raw(n.named_children[-1])
        elif n.type=="import_declaration":
            for item in n.named_children:
                for m in (item.named_children if item.type=="import_spec_list" else [item]):
                    if m.type=="import_spec":
                        path=syntax.named(m,"path")[1:-1]
                        alias=syntax.named(m)
                        specs.append((path,alias,syntax.rows(m)[0]))
        elif n.type in {"method_declaration","function_declaration"}:
            recv=syntax.named(n,"receiver")
            decl.append((syntax.named(n),*syntax.rows(n),recv))
        elif n.type in {"const_declaration","type_declaration","var_declaration"}:
            for part in n.named_children:
                for m in (part.named_children if part.type=="var_spec_list" else [part]):
                    if m.type in {"var_spec","const_spec","type_spec","type_alias"}:
                        # Include the declaration keyword for a single declaration.
                        span=n if len(n.named_children)==1 and part.type!="var_spec_list" else m
                        decl.append((syntax.named(m),*syntax.rows(span),m.type))
    return dict(package=package,imports=specs,declarations=decl,errors=list(syntax.errors(tree)))


def index(base):
    result={}
    for key,module in MODULES.items():
        db=json.loads((base/"meta"/(key+".json")).read_text("utf-8"))
        idx=json.loads((base/"lex"/(key+".index.json")).read_text("utf-8"))
        for m in db["files"]:
            p=m["path"]
            if not p.endswith(".go") or p.endswith("_test.go"):
                continue
            f=File(key,p,lex.lines(lex.blob(base,key,m)),idx[p])
            prelim(f,m)
            if f.reason and f.reason!="X.generated":
                continue
            item=parsed(f)
            item.update(generated=bool(f.reason),tags=[s.strip() for s in f.text[:36]
                        if s.startswith(("//go:build ","// +build "))])
            result[key+"/"+p]=item
    return result


def closure(table,roots,ignore=lambda p,d:False,omit=lambda p,path:False):
    groups=defaultdict(list)
    for p,data in table.items():
        groups[p.rsplit("/",1)[0] if p.count("/")>1 else p.split("/")[0]+"/"].append((p,data))
    via={k:None for k in roots}
    pending=list(roots)
    while pending:
        here=pending.pop(0)
        for p,d in groups[here]:
            if ignore(p,d):
                continue
            for path,alias,line in d["imports"]:
                key=local_package(path)
                if key and key not in via and not omit(p,path):
                    via[key]=[p,line,path]
                    pending.append(key)
    unresolved=set(via)-{k for k in groups if groups[k]}
    return via,unresolved
