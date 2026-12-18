"""MIT, Baljugalpi. Physical source lines. Pinned lexers, no language guessing."""
import ast
import hashlib
import io
import json
import re
import sys
import tokenize
from pathlib import Path

import pygments
from pygments.lexers.asm import NasmLexer
from pygments.lexers.c_cpp import CLexer, CppLexer
from pygments.lexers.c_like import CudaLexer
from pygments.lexers.dsls import ProtoBufLexer
from pygments.lexers.go import GoLexer
from pygments.lexers.jvm import JavaLexer, KotlinLexer
from pygments.lexers.lisp import SchemeLexer
from pygments.lexers.python import PythonLexer
from pygments.lexers.rust import RustLexer
from pygments.lexers.solidity import SolidityLexer
from pygments.lexer import RegexLexer
from pygments.token import Comment, Error, String, Text

if pygments.__version__ != "2.19.2" or sys.version_info[:3] != (3, 12, 14):
    raise RuntimeError("Use CPython 3.12.14 and Pygments 2.19.2")

ROOT = Path(__file__).resolve().parents[1]
class SlashSourceLexer(RegexLexer):
    """Physical-line support for the two embedded Aleo program syntaxes.

    Only recognize C-style comments, quoted strings and code. No attempt to
    infer program semantics. Also checked by the independent scanner.
    """
    tokens = {
        "root": [
            (r"//[^\n]*(?:\n|$)", Comment.Single),
            (r"/\*(?:[^*]|\*(?!/))*\*/", Comment.Multiline),
            (r'"(?:\\.|[^"\\])*"', String.Double),
            (r'[^/"]+', Text),
            (r'.', Text),
        ]
    }


LANG = {
    "Aleo": (SlashSourceLexer, [".aleo"]),
    "Leo": (SlashSourceLexer, [".leo"]),
    "Kotlin": (KotlinLexer, [".kt"]),
    "Java": (JavaLexer, [".java"]),
    "Rust": (RustLexer, [".rs"]),
    "Go": (GoLexer, [".go"]),
    "C++": (CppLexer, [".cpp", ".cc", ".hpp", ".hh", ".hxx", ".cxx"]),
    "C": (CLexer, [".c"]),
    "C/C++ header": (CppLexer, [".h"]),
    "Python": (PythonLexer, [".py"]),
    "Solidity": (SolidityLexer, [".sol"]),
    "Chialisp": (SchemeLexer, [".clsp", ".clib"]),
    "Protobuf": (ProtoBufLexer, [".proto"]),
    "CUDA": (CudaLexer, [".cu", ".cuh"]),
    "NASM": (NasmLexer, [".asm"]),
    "Go assembly": (GoLexer, [".s"]),
}
EXT = {suffix: k for k, (_, suffixes) in LANG.items() for suffix in suffixes}
DIRECTIVE = re.compile(r"^//(?:go:[a-zA-Z0-9_]+|[ \t]+\+build(?:\s|$)|line[ \t])")
RAW = re.compile(r'(?:(?:br|cr|r)(#{0,255})")')
CXX_RAW = re.compile(r'R"([^ ()\\\t\r\n]{0,16})\(')
RUST_CHAR = re.compile(r"'(?:\\(?:u\{[0-9a-fA-F_]+\}|x[0-9a-fA-F]{2}|.)|[^\\'])'")


def language(path):
    if path.endswith(("uint128_t.include", "uint128_t_config.include")):
        return "C/C++ header"
    return EXT.get(Path(path).suffix)


def lines(data):
    """Normalize CRLF/CR, ignore a single leading UTF-8 BOM. Never add a final physical line."""
    s = data.decode("utf-8-sig", errors="surrogateescape").replace("\r\n", "\n").replace("\r", "\n")
    return s.removesuffix("\n").split("\n") if s else []


def ranges(numbers):
    result = []
    for i in sorted(set(numbers)):
        if result and result[-1][1] + 1 == i:
            result[-1][1] = i
        else:
            result.append([i, i])
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pygments_pass(src, lang):
    # A sentinel newline makes matching terminal // and directive tokens
    # independent of the presence of a final terminator on disk.
    text = "".join(s + "\n" for s in src)
    states = ["B" if not s.strip() else "M" for s in src]
    errors = set()
    row, pos = 0, 0
    lexer = LANG[lang][0](stripnl=False, ensurenl=False, tabsize=0)
    for idx, t, val in lexer.get_tokens_unprocessed(text):
        if idx != pos or text[idx:idx+len(val)] != val:
            raise ValueError(f"{lang} lexer lost input at {pos}/{idx}")
        pos += len(val)
        comment = t in Comment and t not in Comment.Preproc and t not in Comment.PreprocFile
        if lang == "Rust" and t in String.Doc:
            comment = True
        if lang in ("Go", "Go assembly") and t in Comment.Single and DIRECTIVE.match(val):
            comment = False
        if "\n" not in val:
            if val.strip():
                if t in Error:
                    errors.add(row + 1)
                if not comment:
                    states[row] = "C"
            continue
        for i, chunk in enumerate(val.split("\n")):
            if i:
                row += 1
            if chunk.strip():
                if t in Error:
                    errors.add(row + 1)
                if not comment:
                    states[row] = "C"
    if pos != len(text) or row != len(src):
        raise ValueError(f"Input mismatch {lang} {pos}, {len(text)}, {row}, {len(src)}")
    return "".join(states), ranges(errors)


def python_shadow(src):
    s = "".join(line + "\n" for line in src)
    states = ["B" if not line.strip() else "M" for line in src]
    skip = {tokenize.ENCODING, tokenize.ENDMARKER, tokenize.INDENT, tokenize.DEDENT,
            tokenize.COMMENT, tokenize.NEWLINE, tokenize.NL}
    for tok in tokenize.generate_tokens(io.StringIO(s).readline):
        if tok.type not in skip:
            for i in range(tok.start[0] - 1, min(len(src), tok.end[0])):
                if states[i] != "B":
                    states[i] = "C"
    return "".join(states)


def docstring_rows(src):
    # Standalone document expressions are string tokens in the raw counts.
    # Mark whole documentation-only lines for exclusion at the role stage.
    tree = ast.parse("\n".join(src) + "\n")
    docs = []
    for node in ast.walk(tree):
        if type(node) not in (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef):
            continue
        if not node.body:
            continue
        e = node.body[0]
        if not (isinstance(e, ast.Expr) and isinstance(e.value, ast.Constant) and
                isinstance(e.value.value, str)):
            continue
        start, end = e.lineno, e.end_lineno
        if src[start-1].encode()[:e.col_offset].strip():
            start += 1
        tail = src[end-1].encode()[e.end_col_offset:].strip()
        if tail and not tail.startswith(b"#"):
            end -= 1
        docs.extend(range(start, end+1))
    return ranges(docs)


def shadow(src, lang):
    """Independent, deliberately small comment/quote scanner to flag suspect lines."""
    if lang == "Python":
        return python_shadow(src)
    rust = lang == "Rust"
    go = lang in ("Go", "Go assembly")
    nested = rust or lang == "Kotlin"
    cxx = lang in ("C++", "C/C++ header", "CUDA", "C")
    semi = lang in ("Chialisp", "NASM")
    out, depth, quote, escape = [], 0, "", False
    for s in src:
        i, code = 0, False
        while i < len(s):
            c = s[i]
            if depth:
                if s.startswith("*/", i):
                    depth -= 1
                    i += 2
                elif nested and s.startswith("/*", i):
                    depth += 1
                    i += 2
                else:
                    i += 1
                continue
            if quote:
                code |= not c.isspace()
                if escape and c == "\\":
                    i += 2
                elif s.startswith(quote, i):
                    i += len(quote)
                    quote = ""
                else:
                    i += 1
                continue
            if c.isspace():
                i += 1
                continue
            if semi and c == ";":
                break
            if not semi and s.startswith("//", i):
                if go and DIRECTIVE.match(s[i:]):
                    code = True
                break
            if not semi and s.startswith("/*", i):
                depth = 1
                i += 2
                continue
            code = True
            if rust and c in "brc":
                m = RAW.match(s, i)
                if m and (i == 0 or not (s[i-1].isalnum() or s[i-1] == "_")):
                    quote, escape, i = '"' + m[1], False, m.end()
                    continue
            if cxx and c == "R":
                m = CXX_RAW.match(s, i)
                if m:
                    quote, escape, i = ')' + m[1] + '"', False, m.end()
                    continue
            if rust and c == "'":
                m = RUST_CHAR.match(s, i)
                i = m.end() if m else i+1
                continue
            if lang in ("Kotlin", "Java") and s.startswith('"""', i):
                quote, escape, i = '"""', False, i + 3
                continue
            if go and c == chr(96):
                quote, escape = c, False
            elif c == '"' or (c == "'" and lang != "Chialisp" and
                              not (cxx and i and s[i-1].isdigit() and i+1 < len(s) and s[i+1].isdigit())):
                quote, escape = c, True
            i += 1
        if quote and escape and not rust and not s.endswith("\\"):
            quote = ""
        out.append("B" if not s.strip() else ("C" if code else "M"))
    return "".join(out)


def classify(data, lang):
    src = lines(data)
    states, errors = pygments_pass(src, lang)
    try:
        other = shadow(src, lang)
        doc = docstring_rows(src) if lang == "Python" else []
        flag = None
    except (SyntaxError, tokenize.TokenError, UnicodeError, ValueError) as exc:
        other = states
        doc = []
        flag = type(exc).__name__
    return {"tokens":states, "errors":errors, "docs":doc, "shadow_exception":flag,
            "non_utf8":any(0xDC80 <= ord(c) <= 0xDCFF for s in src if not s.isascii() for c in s),
            "disagree":[[i,b] for i,(a,b) in enumerate(zip(states,other,strict=True),1) if a != b]}


def blob(base, key, meta):
    data = (base / "tree" / key / meta["path"]).read_bytes()
    if digest(data) != meta["sha256"]:
        raise ValueError("Data checkout modified: " + key + "/" + meta["path"])
    return data


def build(base, keys):
    cache = base / "lex"
    cache.mkdir(exist_ok=True)
    signature = digest(Path(__file__).read_bytes())
    for key in keys:
        db = json.loads((base / "meta" / (key+".json")).read_text("utf-8"))
        out = {}
        for m in db["files"]:
            p = m["path"]
            lang = language(p)
            if not lang or m["mode"] in ("120000", "160000"):
                continue
            data = blob(base, key, m)
            dest = cache / (m["sha256"] + "-" + lang.replace("/","_") + ".json")
            if not dest.exists():
                try:
                    rec = dict(language=lang, lex_sha256=signature, sha256=m["sha256"], **classify(data,lang))
                except Exception as exc:
                    print(key, p, type(exc).__name__, str(exc)[:160], flush=True)
                    raise
                temp = dest.with_suffix(".part")
                temp.write_text(json.dumps(rec, separators=(",", ":")) + "\n", "utf-8")
                temp.replace(dest)
            else:
                rec = json.loads(dest.read_text("utf-8"))
            if rec["lex_sha256"] != signature or rec["sha256"] != m["sha256"] or rec["language"] != lang:
                raise ValueError("Discard stale lexical cache and rebuild")
            out[p] = rec
        def count(field):
            return sum(bool(z[field]) for z in out.values())
        print(key, "lexed", len(out), "files,", sum(len(t["tokens"]) for t in out.values()),
              "physical lines, flagged files", count("errors"), count("disagree"),
              count("shadow_exception"), count("non_utf8"), flush=True)
        (cache / (key+".index.json")).write_text(json.dumps(out,separators=(",", ":"))+"\n","utf-8")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("keys", nargs="*")
    a = p.parse_args()
    build(a.base.resolve(), a.keys or list(json.loads((ROOT/"sources.json").read_text("utf-8"))))
