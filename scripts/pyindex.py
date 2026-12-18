"""MIT, Baljugalpi. Import graph and syntax spans for Chia. Never imports a target."""
import ast
from collections import defaultdict
import json
from roles import need

ROOT="chia.full_node.start_full_node"
CALLABLE=(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)


def module(name):
    return name.removesuffix(".py").removesuffix("/__init__").replace("/",".")


def tree_imports(tree,parts):
    for item in ast.walk(tree):
        if isinstance(item,ast.Import):
            for name in item.names:
                yield name.name,"",name.asname or name.name.split(".")[0],name.lineno
        elif isinstance(item,ast.ImportFrom):
            prefix=parts[:len(parts)+1-item.level] if item.level else []
            where=".".join(prefix+([item.module] if item.module else []))
            for name in item.names:
                yield where,name.name,name.asname or name.name,name.lineno


def spans(tree,scope=""):
    for item in tree.body:
        if isinstance(item,CALLABLE):
            start=min([item.lineno]+[d.lineno for d in item.decorator_list])
            name=scope+item.name
            yield (name,start,item.end_lineno,type(item).__name__)
            if isinstance(item,ast.ClassDef):
                yield from spans(item,name+".")
        elif isinstance(item,(ast.Assign,ast.AnnAssign)):
            for target in item.targets if isinstance(item,ast.Assign) else [item.target]:
                if isinstance(target,ast.Name):
                    yield (scope+target.id,item.lineno,item.end_lineno,"assign")
        elif isinstance(item,ast.If) and isinstance(item.test,ast.Name) and item.test.id=="TYPE_CHECKING":
            yield (scope+"<TYPE_CHECKING>",item.lineno,item.end_lineno,"type_only")


def index(base):
    table={}
    for k,root in [("C2","chia"),("CL","clvm"),("CQ","chia_puzzles_py"),("CR","wheel/python/chia_rs")]:
        meta=json.loads((base/"meta"/(k+".json")).read_text("utf-8"))
        for m in meta["files"]:
            p=m["path"]
            if not (p.startswith(root+"/") and p.endswith(".py")) or "/_tests/" in p:
                continue
            name=module(p.removeprefix("wheel/python/"))
            tree=ast.parse((base/"tree"/k/p).read_bytes())
            imports=list(tree_imports(tree,p.removeprefix("wheel/python/").split("/")[:-1]))
            need(name not in table,name)
            table[name]=dict(key=k,path=p,imports=imports,items=list(spans(tree)))
    return table


def closure(table,accept=lambda name,line,where,symbol:True):
    via={ROOT:None}
    pending=[ROOT]
    unknown=defaultdict(list)
    external=defaultdict(list)
    def add(target,link):
        parts=target.split(".")
        for i in range(1,len(parts)+1):
            name=".".join(parts[:i])
            if name in table and name not in via:
                via[name]=link
                pending.append(name)
    add(ROOT,None)
    while pending:
        mod=pending.pop(0)
        for name,symbol,local,line in table[mod]["imports"]:
            if not accept(mod,line,name,symbol):
                continue
            edge=[mod,line,symbol]
            target=name+"."+symbol if symbol and name+"."+symbol in table else name
            if target in table:
                add(target,edge)
            elif name.split(".")[0] in {"chia","chia_puzzles_py","clvm"}:
                unknown[name].append(edge)
            else:
                external[name].append(edge)
    return dict(via=via,unresolved=dict(unknown),external=dict(external))
