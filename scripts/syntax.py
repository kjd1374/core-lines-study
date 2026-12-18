"""MIT, Baljugalpi. Supplementary syntax spans. Does not replace the line counter."""
from functools import lru_cache
from importlib.metadata import version
import re

from tree_sitter import Language, Parser
from roles import need

@lru_cache(maxsize=2)
def parser(kind):
    need(version("tree-sitter")=="0.27.0", "Tree-sitter version")
    if kind=="rs":
        import tree_sitter_rust as grammar
        need(version("tree-sitter-rust")=="0.24.2","Rust grammar")
    else:
        import tree_sitter_go as grammar
        need(kind=="go" and version("tree-sitter-go")=="0.25.0","Go grammar")
    return Parser(Language(grammar.language()))


def root(f,kind="rs"):
    data=("\n".join(f.text)+"\n").encode("utf-8","surrogateescape")
    node=parser(kind).parse(data).root_node
    if node.has_error:
        f.note("Syntax recovery while identifying items. See syntax recovery log")
    return node


def raw(n):
    return n.text.decode("utf-8","surrogateescape") if n is not None else ""


def named(n,field="name"):
    return raw(n.child_by_field_name(field))


def rows(n):
    return n.start_point.row+1,n.end_point.row+int(n.end_point.column>0)


def errors(n):
    if n.is_error or n.is_missing:
        yield n.type,rows(n)
    if n.has_error:
        for child in n.children:
            if child.has_error or child.is_missing:
                yield from errors(child)


def rust_groups(node,all_items=False):
    """Return an item, its contiguous outer attributes and inclusive span.
    Deliberately skip interiors of strings and comments. Rust token trees
    for macro input are not type checked or expanded into declarations.
    """
    pending=[]
    for n in node.named_children:
        if n.type in {"line_comment","block_comment"}:
            continue
        if n.type=="attribute_item":
            pending.append(n)
            continue
        if n.type=="inner_attribute_item":
            yield node,[raw(n)],*rows(node)
            continue
        items=pending
        pending=[]
        if items or (all_items and (n.type.endswith("_item") or n.type in
                      ("function_signature_item","macro_definition","enum_variant","field_declaration"))):
            yield n,[raw(a) for a in items],rows(items[0] if items else n)[0],rows(n)[1]
        if n.type in {"token_tree","string_literal","raw_string_literal","char_literal"}:
            continue
        if n.named_child_count and (all_items or b"#" in n.text):
            yield from rust_groups(n,all_items)


def cfg_role(attrs,name,kind):
    # Only positive, inspected gates. Never infer a test from not(test).
    a=[re.sub(r"\s+", "", s).replace("#![","#[") for s in attrs]
    if kind=="mod_item" and name in {"tests","test","test_helpers","prop_tests","shuttle_tests","test_utils","test_util"}:
        return "X.test"
    for s in a:
        if re.match(r"#\[(?:(?:\w+::)*test(?:\(|\])|rstest\b|tokio::test|test_case\b|serial_test::test|proptest\b)",s):
            return "X.test"
        if s.startswith(("#[bench]","#[divan::bench","#[criterion")):
            return "X.bench"
        if s.startswith(("#[cfg(test)","#[cfg(any(test,","#[cfg(all(test,","#[cfg(shuttle)",
                         '#[cfg(feature="test-helpers")','#[cfg(feature="mock")','#[cfg(feature="arbitrary")')):
            return "X.test"
        if s.startswith("#[cfg(doc)"):
            return "X.doc"
    for s in a:
        if s.startswith(('#[cfg(feature="dev-committee-override")','#[cfg(feature="dev-network")',
                         '#[cfg(all(feature="dev_skip_checks",','#[cfg(feature="save_r1cs_hashes")',
                         '#[cfg(feature="wasm")','#[cfg(target_family="wasm")','#[cfg(feature="allocator-debug")',
                         '#[cfg(feature="no-fastpath")','#[cfg(feature="cuda")','#[cfg(all(feature="cuda",',
                         '#[cfg(not(feature="rocks"))','#[cfg(debug_assertions)','#[cfg(all(debug_assertions,',
                         '#[cfg(locktick)','#[cfg(all(locktick,','#[cfg(feature="large_params")')):
            return "X.target"
        if s.startswith(('#[cfg(feature="metrics")','#[cfg(all(feature="rocks",feature="metrics")',
                         '#[cfg(feature="counters")')):
            return "P.instrument"
        if s.startswith(('#[cfg(feature="py-bindings")','#[cfg(feature="serde")')):
            return "P.bridge"
        if s.startswith(('#[cfg(feature="async")','#[cfg(feature="filesystem")','#[cfg(feature="pre-eval")')):
            return "P.feature"
        if s.startswith(("#[cfg(target_", "#[cfg(unix)", "#[cfg(windows)", "#[cfg(all(target_")):
            return "P.platform"
    return None


def subset(f,code,start,end):
    """A possible-only refinement cannot bring back excluded code."""
    if code.startswith("X."):
        f.span(code,start,end)
    else:
        for j in range(start-1,end):
            if not f.mask[j].startswith("X."):
                f.mask[j]=code


def rust(f,visit=None,tree=None):
    if f.lang!="Rust" or not f.text:
        return f
    if tree is None:
        tree=root(f)
    for n,attrs,start,end in rust_groups(tree,visit is not None):
        name=named(n)
        why=cfg_role(attrs,name,n.type)
        if why:
            subset(f,why,start,end)
        if visit is not None:
            visit(f,n,name,attrs,start,end)
    return f
