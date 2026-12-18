"""MIT, Baljugalpi. Historical BSC system-program sources, reviewed as a sensitivity."""
from pathlib import Path
import json
import posixpath
import re

from roles import need

PINS=json.loads((Path(__file__).resolve().parents[1]/"sources.json").read_text("utf-8"))
REF="core/systemcontracts/upgrade.go"
ALIAS={"Validator":"BSCValidatorSet","Slash":"SlashIndicator","Governor":"BSCGovernor",
       "Timelock":"BSCTimelock","LightClient":"TendermintLightClient"}
VENDORED={"BytesLib.sol","BytesToTypes.sol","TypesToBytes.sol","SafeMath.sol","SizeOf.sol"}
TAG=re.compile(r"{%\s*(.*?)\s*%}")


def identity(p):
    """Unify moved programs. Keep older and newer library branches distinct."""
    p=p.removesuffix(".template").removesuffix(".sol")
    p=p.replace("contracts/deprecated/","contracts/")
    p=p.replace("contracts/BC_fusion/System","contracts/SystemV2")
    for folder in ("interface","lib"):
        p=p.replace(f"contracts/BC_fusion/{folder}/",f"contracts/{folder}/0.8.x/")
        p=p.replace(f"contracts/{folder}/0.6.x/",f"contracts/{folder}/")
    p=p.replace("contracts/BC_fusion/","contracts/")
    if p=="contracts/lib/MerkleProof":
        p="contracts/MerkleProof"
    return p


def roots(base):
    """Resolve every mainNet assignment, skipping the explicitly empty Feynman fix."""
    code=(base/"tree"/"A2"/REF).read_text("utf-8").splitlines()
    by_sha={m["commit"]:k for k,m in PINS.items() if re.fullmatch("B[0-9]{2}",k)}
    result={k:[] for k in by_sha.values()}
    assignments=[]
    main=False
    for i,s in enumerate(code,1):
        if re.search(r"\w+Upgrade\[\w+Net\]\s*=",s):
            main="[mainNet]" in s
            if main:
                assignments.append(i)
        if main and "CommitUrl:" in s:
            sha=re.search(r"/commit/([a-f0-9]{40})",s)[1]
            k=by_sha[sha]
            name=re.search(r"\.Mainnet(\w+)Contract,",code[i])[1]
            result[k].append((i,ALIAS.get(name,name)))
    need(len(assignments)==19 and 710 in assignments and "Configs:[]*UpgradeConfig{}" in "".join(code[711].split()),assignments)
    need(len(result)==18 and all(result.values()),"Upgrade references")
    for k,group in result.items():
        ids=[int(i) for i in re.findall(r"\d+",PINS[k]["reason"].split("lines ")[-1])]
        need(ids==[x for x,y in group],k)
    return result


def generation(paths,read):
    """Locate both named paths, render and output statement in the same generator."""
    result={}
    scripts={p:read(p).splitlines() for p in sorted(paths) if re.fullmatch("generate-.*[.]js",p)}
    for src in sorted(p for p in paths if re.fullmatch(r"contracts/[^/]+\.template",p)):
        target=src.removesuffix(".template")+".sol"
        for p,lines in scripts.items():
            hits=[next((i for i,s in enumerate(lines,1) if name in s),None)
                  for name in (src,target,"renderString","writeFile")]
            if all(hits):
                result[target]=(src,f"Rendered by {p} at lines "+", ".join(map(str,hits)))
                break
        need(target in result,(src,target))
    return result


def resolve(base):
    out={}
    for k,groups in roots(base).items():
        meta=json.loads((base/"meta"/(k+".json")).read_text("utf-8"))
        paths={m["path"] for m in meta["files"]}
        def read(p):
            return (base/"tree"/k/p).read_text(encoding="utf-8")
        rendered=generation(paths,read)
        def actual(p):
            return rendered[p][0] if p in rendered else p
        via={}
        external=set()
        for i,name in groups:
            sources={actual(p) for p in paths if p.startswith("contracts/") and p.endswith("/"+name+".sol")}
            need(len(sources)==1,(k,name,sources))
            p=sources.pop()
            need(re.search(r"\bcontract\s+"+re.escape(name)+r"\b",read(p)),(k,p))
            via[p]=f"A2/{REF}:{i}-{i+1} via {name}"
        queue=list(via)
        while queue:
            p=queue.pop(0)
            for i,line in enumerate(read(p).splitlines(),1):
                if not re.match(r"^\s*import\b",line):
                    continue
                m=re.search(r"""["']([^'"]+\.sol)["'].*;""",line)
                need(m,(k,p,i))
                path=m[1]
                if not path.startswith("."):
                    need(path.startswith(("@openzeppelin/","openzeppelin-solidity/")),(p,i,path))
                    external.add(path)
                    continue
                child=actual(posixpath.normpath(posixpath.join(posixpath.dirname(p),path)))
                need(child in paths,(k,p,i,child))
                if child not in via:
                    via[child]=f"Local import from {k}/{p}:{i}"
                    queue.append(child)
        need(len(set(map(identity,via)))==len(via),k+" same-revision collision")
        out[k]=dict(via=via,rendered=rendered,external=sorted(external))
    return out


def templates(f):
    """Mainnet choices only. Tags may share a line with real code."""
    live=True
    stack=[]
    reason="X.build"
    for i,line in enumerate(f.text,1):
        before=0
        present=False
        exclusion=reason
        for tag in TAG.finditer(line):
            present |= live and bool(line[before:tag.start()].strip())
            cmd=tag[1]
            if cmd in {"if mock","if network == 'local'"}:
                stack.append((live,reason))
                live=False
                reason="X.test" if cmd=="if mock" else "X.target"
            elif cmd in {"elif network == 'testnet'","elif network == 'QA'"}:
                live=False
            elif cmd=="else":
                live=stack[-1][0]
            else:
                need(cmd=="endif",cmd)
                live,reason=stack.pop()
            before=tag.end()
        present |= live and bool(line[before:].strip())
        if not present and (before or not live):
            f.span("X.build" if before else exclusion,i)
    need(live and not stack,(f.key,f.path))
    return f


def classify(f,graph):
    p,n=f.path,f.name
    data=graph[f.key]
    if p in data["rendered"]:
        src,m=data["rendered"][p]
        return f.all("X.generated",m+". Prefer "+src)
    if n in VENDORED and "/lib/" in p:
        signs=[i for i,s in enumerate(f.text[:20],1) if "opyright" in s or "eriality" in s]
        return f.all("X.vendor","Third-party library. See "+("line "+str(signs[0]) if signs else "sibling LICENCE"))
    if "/script/" in p or p.startswith("scripts/") or "tool/" in p or n.endswith(".s.sol"):
        return f.all("X.tool")
    if n=="Migrations.sol":
        return f.all("X.migration")
    if n.endswith(".t.sol") or n.startswith("Mock"):
        return f.all("X.test")
    if p not in data["via"]:
        return f.all("X.dead","Outside this revision's assigned mainnet payloads and their imports")
    f.all("P.contract",data["via"][p])
    if n.endswith(".template"):
        templates(f)
        f.note("Authored Solidity inside template. Drop mock, local, QA and testnet branches")
    # Network parameters and allocation constants are inputs. Runtime dispatch
    # and the actual state transitions consuming them remain classified.
    f.mark(r"^\s*(?:pragma\b|.*\bconstant\b.*(?:{{|\bINIT_|\b0x[a-fA-F0-9]{40}\b))","X.config",only="P")
    for i,line in enumerate(f.text,1):
        if f.mask[i-1] in ("X.config","P.contract") and re.match(r"^\s*[^/]*\b(?:INIT_VALIDATORSET_BYTES|INIT_HOLDER_BYTES)\b\s*=",line):
            f.span("X.seed",i)
    return f
