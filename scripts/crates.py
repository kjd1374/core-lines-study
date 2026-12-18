"""MIT, Baljugalpi. Inspect locked Chia runtime package revisions. No build."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tomllib
from urllib.request import Request, urlopen

def observe(base, cache):
    with (base/"tree"/"CR"/"Cargo.lock").open("rb") as f:
        lock = tomllib.load(f)
    cache.mkdir(parents=True, exist_ok=True)
    result = []
    for pkg in lock["package"]:
        k, v = pkg["name"], pkg["version"]
        if k not in {"chia-bls", "chia-pos2", "chia-puzzles", "chia-sha2", "chia-traits",
                     "chia_streamable_macro", "clvmr"} or "source" not in pkg:
            continue
        stem = f"{k}-{v}"
        if not v.replace(".", "").isdigit():
            raise ValueError(v)
        url = f"https://static.crates.io/crates/{k}/{stem}.crate"
        file = cache / (stem + ".crate")
        if not file.exists():
            with urlopen(Request(url, headers={"User-Agent":"Baljugalpi-core-lines-study/1.0"}), timeout=30) as resp:
                data = resp.read(33554432)
        else:
            data = file.read_bytes()
        if hashlib.sha256(data).hexdigest() != pkg["checksum"]:
            raise ValueError(stem)
        if not file.exists():
            file.write_bytes(data)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
            def member(name):
                e = t.getmember(stem + "/" + name)
                if not e.isfile() or e.size > 1000000:
                    raise ValueError(name)
                return t.extractfile(e).read()
            root = tomllib.loads(member("Cargo.toml").decode())["package"]
            vcs = json.loads(member(".cargo_vcs_info.json"))
            result.append(dict(package=k, version=v, url=url, checksum=pkg["checksum"],
                               repo=root.get("repository"), vcs=vcs))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("cache", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    rows = observe(a.base, a.cache)
    for r in rows:
        print(r["package"], r["version"], r["repo"], r["vcs"]["git"]["sha1"][:10], r["vcs"]["git"].get("dirty",False))
    a.output.write_text(json.dumps(rows, indent=2, sort_keys=True)+"\n", "utf-8")
