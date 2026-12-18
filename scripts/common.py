"""MIT, Baljugalpi. Shared classification and evidence for excluded paths."""
import re
from pathlib import PurePosixPath

from roles import need

MARKER = re.compile(
    r"^(?://+|/\*+|\*+|#|;|--)\s*(?:"
    r"(?:code|file|source)?\s*(?:automatically |auto[- ]?)?generated (?:by|from|code|file|with|using)|"
    r"this (?:code|file|source file|source) (?:is |was )?(?:automatically |auto[- ]?)?generated\b|"
    r"automatically generated\b|auto-generated\b|@generated\b|"
    r"(?:[\w .()/\-]+ )?do not edit(?: by hand| manually)?[!.]?$)", re.I)
TESTDIRS = {"test", "tests", "_tests", "testing", "unittests", "fuzz", "fuzzers", "fuzz_targets",
            "testapp", "testutil", "testutils", "mocks", "mock", "tracetest", "spectests"}
BENCHDIRS = {"benchmark","benchmarks","bench","benches","benchmarking","benchmarks_criterion"}
EXAMPLES = {"example","examples","sample","samples","tutorial","tutorials"}
CI = {".github",".gitlab","ci",".ci",".circleci",".buildkite",".vscode",".devcontainer",".cursor",".claude"}
VECTORS = {"test-vectors","vectors","testdata","test_data","fixtures","fixture","testvectors","test-bundles"}
BUILD = {"build_scripts","build-aux","cmake","buildSrc","gradle","depends","autotools"}
TAGS = {"md":"Markdown","org":"Org","rst":"reStructuredText","mdc":"Markdown","adoc":"AsciiDoc",
        "sh":"Shell","bash":"Shell","ps1":"PowerShell","fish":"Shell","mjs":"JavaScript",
        "cjs":"JavaScript","js":"JavaScript","ts":"TypeScript","kts":"Kotlin script",
        "json":"JSON","jsonl":"JSONL","sql":"SQL","toml":"TOML","yml":"YAML","yaml":"YAML",
        "html":"HTML","css":"CSS","xml":"XML","svg":"SVG","cmake":"CMake","mk":"Make",
        "capnp":"Cap'n Proto","cl":"OpenCL","clvm":"CLVM","yul":"Yul","mm":"Objective-C++",
        "tla":"TLA+","pyi":"Python stub","sage":"Sage","ini":"INI","asm":"Assembly",
        "m4":"M4","patch":"Patch","diff":"Patch","txt":"Text","tpl":"Template",
        "template":"Template","in":"Template","j2":"Template","sol":"Solidity"}


def file_format(key, path, mode):
    if mode == "160000":
        return "Gitlink"
    if mode == "120000":
        return "Symlink"
    if key == "D1" and path.endswith(".ts") and "/qt/locale/" in path:
        return "Qt translation"
    ext = PurePosixPath(path).suffix[1:].lower()
    return TAGS.get(ext, "."+ext if ext and len(ext)<20 else "Data or metadata")


# Review marker hits in context. Some refer to outputs or appear in a template.
MENTIONS = {
    ("D1","test/lint/test_runner/src/lint_docs.rs"): "X.test",
    ("A2","core/filtermaps/matcher_backend.go"): "X.api",
    ("CP","rust-bindings/src/lib.rs"): "X.other",
    ("CV","tools/gen_pprods.py"): "X.build",
    ("CQ","puzzles/cat_puzzles/cat_v2.clsp"): "X.other",
}


def generated(f):
    for i, s in enumerate(f.text[:90],1):
        if MARKER.search(s.strip()):
            return i
    return None


def prelim(f, meta):
    """Return a reason only when the path AND artifact role warrant it."""
    p, n = f.path, f.name
    parts = set(p.split("/")[:-1])
    if meta["mode"] in ("120000","160000"):
        why = {"tests/evm-benchmarks":"EVM benchmark submodule",
               "tests/testdata":"Ethereum test vectors",
               "chia-blockchain-gui":"Separate GUI submodule"}.get(p)
        need(why,p)
        return f.all("X.link",why+" per .gitmodules")
    if f.lang and (g := generated(f)):
        r = MENTIONS.get((f.key,p))
        if p.endswith("secp256k1/tools/test_vectors_musig2_generate.py"):
            r="X.build"
        if r:
            return f.all(r, f"Reviewed marker at {g} describes something else or is inside output text")
        return f.all("X.generated", "Generator or no-edit marker at line "+str(g))
    if parts & {"vendor","node_modules"}:
        return f.all("X.vendor","Upstream dependency distribution")
    if parts & CI or n.startswith((".pre-commit", ".clang-", ".travis", ".dependabot", ".coverage")):
        return f.all("X.ci")
    if parts & BENCHDIRS or n.endswith(("_bench.rs","_bench.cpp","_benchmark.py","Benchmark.kt")):
        return f.all("X.bench")
    if parts & VECTORS:
        return f.all("X.fixture")
    if parts & EXAMPLES:
        return f.all("X.example")
    if p.startswith(("src/test/","src/benchmark/")) or parts & TESTDIRS or n.endswith("_test.go"):
        return f.all("X.test")
    if "doc" in parts or "docs" in parts or n.startswith(("README","CHANGELOG","LICEN","COPYING",
                        "AUTHORS","CONTRIBUTING","INSTALL.","NEWS.","CODEOWNERS","SECURITY.","NOTICE")):
        return f.all("X.doc")
    if n in {"build.rs","build.gradle.kts","CMakeLists.txt","Makefile","setup.py","configure",
             "configure.ac","gradlew","gradlew.bat"} or parts & BUILD:
        return f.all("X.build")
    if "migrations" in parts or "db/migration/" in p:
        return f.all("X.migration")
    if n.startswith("Dockerfile") or parts & {"debian","packaging","installers","docker","deployment"}:
        return f.all("X.package")
    if meta["size"] == 0:
        return f.all("X.empty")
    return None


def non_source(f):
    p,n,k = f.path,f.name,f.key
    ext = PurePosixPath(p).suffix.lower()
    parts = set(p.split("/")[:-1])
    if k == "A2" and p.startswith("core/systemcontracts/"):
        return f.all("X.asset","Compiled contract payload. See upgrade.go:107-110 and the linked Solidity inputs")
    if k == "A2" and "tracers" in parts:
        return f.all("X.tool","Debug tracing support")
    if k == "A2" and (p.startswith(("internal/jsre/","graphql/","cmd/faucet/"))):
        return f.all("X.api","Interactive client or application assets")
    if k == "D1" and ("/qt/" in p or ".capnp" in n or "/ipc/" in p):
        return f.all("X.api","GUI or separate IPC protocol")
    if k == "AV" and (ext in {".verifier",".metadata",".genesis",".usrs",".checksum"}):
        return f.all("X.asset","Parameter, checksum or bootstrap data")
    if k == "ATC" and ext == ".cl":
        return f.all("X.other","OpenCL worker outside the selected node role")
    if ext in {".snap",".out",".input",".expected",".generator",".spend",".envhex",".ssz",".bundle"}:
        return f.all("X.fixture")
    if n.lower().startswith(("genesis","init_holders","validators.template")) or "seeds" in parts:
        return f.all("X.seed")
    if ext in {".md",".mdc",".rst",".adoc",".org",".tla",".tex",".bib",".gnuplot",".spec",".sty",".dot"}:
        return f.all("X.doc")
    if n.startswith((".git",".env")) or ext in {".json",".jsonl",".yaml",".yml",".ini",".toml",
            ".lock",".cfg",".xml",".conf",".config",".properties",".mod",".sum",".service",".imports",
            ".plist",".rc",".example",".abi",".allowlist",".pyi",".vcxproj",".sln"}:
        return f.all("X.config")
    if n.startswith(("Makefile","requirements","Dockerfile")) or ext in {".mak",".in",".cmake",".m4",
            ".mk",".kts",".nix",".ac",".am",".diff",".patch",".j2",".tpl",".include"}:
        return f.all("X.build")
    if ext in {".sh",".bash",".fish",".mjs",".js",".cjs",".cmd",".ps1",".ts",".bat",".sage",
               ".sql",".asmpp",".go-bak",".s-bak",".template",".scm"} or "scripts" in parts:
        return f.all("X.tool")
    return f.all("X.asset","Non-implementation artifact. See path, format and blob digest")
