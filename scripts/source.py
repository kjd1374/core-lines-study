"""MIT, Baljugalpi. Fetch one immutable revision or prepare one data checkout.
Run outside upstream repositories. Never run upstream programs or filters.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp

ROOT = Path(__file__).resolve().parents[1]
GIT_ENV = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
GIT_FLAGS = ["-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never",
             "-c", "http.followRedirects=false", "-c", "pack.threads=1",
             "-c", "index.threads=1", "-c", "fetch.parallel=1"]


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def pins():
    return json.loads((ROOT / "sources.json").read_text("utf-8"))


def package_source(base, key, spec, download, read):
    """Pin the exact Cargo package and cross-check its files in the source repository."""
    import tarfile
    import io
    from urllib.request import Request, urlopen
    stem = spec["package"] + "-" + spec["ref"]
    url = spec["archive"]
    require(url == "https://static.crates.io/crates/chia-pos2/chia-pos2-1.0.1.crate", url)
    file = base / (key + ".crate")
    if download:
        with urlopen(Request(url, headers={"User-Agent":"Baljugalpi-core-lines-study/1.0"}), timeout=45) as resp:
            buf = resp.read(33554432)
    else:
        buf = file.read_bytes()
    require(hashlib.sha256(buf).hexdigest() == spec["archiveSHA256"], "Package digest")
    if download:
        with file.open("xb") as dest:
            dest.write(buf)
        return
    target = base / "tree" / key
    target.mkdir(parents=True, exist_ok=False)
    meta = base / "meta"
    meta.mkdir(exist_ok=True)
    rows = []
    with tarfile.open(fileobj=io.BytesIO(buf), mode="r:gz") as tar:
        for member in tar:
            require(member.isfile() and member.name.startswith(stem + "/"), member.name)
            path = member.name[len(stem) + 1:]
            require(all(p.casefold() not in ("", ".", "..", ".git") and "\\" not in p
                        for p in path.split("/")), "Bad package path")
            data = tar.extractfile(member).read()
            dest = target / path
            dest.parent.mkdir(exist_ok=True, parents=True)
            with dest.open("xb") as out:
                out.write(data)
            rows.append(dict(path=path, size=len(data), mode="archive", oid=None,
                             sha256=hashlib.sha256(data).hexdigest()))
    vcs = json.loads((target / ".cargo_vcs_info.json").read_text("utf-8"))
    require(vcs["git"]["sha1"] == spec["commit"] and not vcs["git"].get("dirty"), "Git metadata")
    require(vcs["path_in_vcs"] == spec["subpath"], "Unexpected subdirectory")
    # Cargo expands two symlinks in the package. Check their literal
    # Git content, never materialize or follow them on the host.
    sub=spec["subpath"]+"/"
    sha=spec["commit"]
    require(read("show",sha+":"+sub+"cpp")==b"../../src","cpp link")
    require(read("show",sha+":"+sub+"fse")==b"../../lib/fse","fse link")
    matches={}
    tree={}
    for line in read("ls-tree","-rz","--full-tree",sha).split(b"\0"):
        if not line:
            continue
        info,name=line.split(b"\t",1)
        mode,kind,oid=info.decode("ascii").split()
        if mode in ("100644","100755") and kind=="blob":
            tree[name.decode("utf-8")]=oid
    for m in rows:
        p=m["path"]
        if p in {".cargo_vcs_info.json","Cargo.toml","Cargo.lock"}:
            continue
        path=sub+p.removesuffix(".orig")
        if p.startswith("cpp/"):
            path="src/"+p[4:]
        elif p.startswith("fse/"):
            path="lib/fse/"+p[4:]
        data=(target/p).read_bytes()
        oid=hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
        require(tree.get(path)==oid,(p,path,oid,tree.get(path)))
        matches[p]=[path,oid]
    require(len(matches)==81 and len(rows)==84,"Unexpected source package")
    with (meta / (key + ".json")).open("x", encoding="utf-8") as f:
        json.dump(dict(commit=spec["commit"],tree=read("rev-parse",sha+"^{tree}").decode().strip(),
                       committerUTC=spec["committerUTC"],gitMatches=matches,
                       archiveSHA256=spec["archiveSHA256"], files=sorted(rows, key=lambda r: r["path"])),
                  f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(key, spec["commit"], len(rows), "locked source archive entries")


def get_one(base, key, git, download):
    spec = pins()[key]
    name, sha = spec["repository"], spec["commit"]
    require(re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", name), name)
    require(re.fullmatch("[0-9a-f]{40}", sha), sha)
    require(re.fullmatch("[A-Za-z0-9_-]+", key), key)
    base.mkdir(parents=True, exist_ok=True)
    dest = base / key
    if download:
        require(not dest.exists(), "Use an empty destination")
        sp.run([git, *GIT_FLAGS, "clone", "--no-local", "--no-checkout", "--no-tags",
                "--no-recurse-submodules", "--depth=1", "--revision=" + sha,
                "https://github.com/" + name + ".git", str(dest)], check=True, env=GIT_ENV)
    cmd = [git, *GIT_FLAGS, "-C", str(dest)]
    def read(*args):
        return sp.check_output(cmd + list(args), env=GIT_ENV)
    require(read("rev-parse", "HEAD").decode().strip() == sha, "Wrong HEAD")
    date = read("show", "-s", "--format=%ct", sha).decode().strip()
    from datetime import datetime, timezone
    iso = datetime.fromtimestamp(int(date), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    require(iso == spec["committerUTC"], f"Wrong date {iso}")
    if "archive" in spec:
        return package_source(base,key,spec,download,read)
    if download:
        return
    # A separate raw-blob tree prevents line-ending conversion, LFS filters,
    # executable bits or symlink traversal from affecting measurement.
    target = base / "tree" / key
    meta = base / "meta"
    meta.mkdir(exist_ok=True)
    target.mkdir(parents=True, exist_ok=False)
    rows = []
    paths = read("ls-tree", "-rz", "--full-tree", sha).split(b"\0")
    require(paths.pop() == b"", "Bad tree terminator")
    with sp.Popen(cmd + ["cat-file", "--batch"], env=GIT_ENV, stdin=sp.PIPE, stdout=sp.PIPE) as proc:
        try:
            for item in paths:
                info, path_bytes = item.split(b"\t", 1)
                mode, kind, oid = info.decode("ascii").split()
                path = path_bytes.decode("utf-8")
                require(all(p.casefold() not in ("", ".", "..", ".git") and "\\" not in p
                            for p in path.split("/")), "Bad path")
                row = dict(path=path, mode=mode, oid=oid, size=None, sha256=None)
                if mode == "160000":
                    require(kind == "commit", path)
                else:
                    require(kind == "blob" and mode in ("100644", "100755", "120000"), path)
                    proc.stdin.write(oid.encode() + b"\n")
                    proc.stdin.flush()
                    sig, kind2, size = proc.stdout.readline().split()
                    require(sig.decode("ascii") == oid and kind2 == b"blob", path)
                    data = proc.stdout.read(int(size))
                    require(len(data) == int(size) and proc.stdout.read(1) == b"\n", path)
                    # This checks Git's own blob identifier. The study uses SHA-256 for content.
                    require(hashlib.sha1(b"blob " + size + b"\0" + data).hexdigest() == oid, path)
                    row.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
                    if mode != "120000":
                        file = target / path
                        file.parent.mkdir(exist_ok=True, parents=True)
                        with file.open("xb") as out:
                            out.write(data)
                    else:
                        row["link"] = data.decode("utf-8")
                rows.append(row)
        finally:
            proc.stdin.close()
    require(proc.returncode == 0, proc.returncode)
    with (meta / (key + ".json")).open("x", encoding="utf-8") as f:
        json.dump(dict(commit=sha, tree=read("rev-parse", sha + "^{tree}").decode().strip(),
                       committerUTC=iso, files=rows), f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(key, sha, len(rows), "tracked entries,", sum(r["mode"] == "160000" for r in rows),
          "gitlinks,", sum(r["mode"] == "120000" for r in rows), "symlinks")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["clone", "export"])
    p.add_argument("base", type=Path)
    p.add_argument("key", choices=list(pins()))
    p.add_argument("--git", default="git")
    a = p.parse_args()
    get_one(a.base.resolve(), a.key, a.git, a.mode == "clone")
