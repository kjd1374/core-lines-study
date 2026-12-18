# Reproducing the counts

[Conclusion](README.md) · [Source boundaries](BOUNDARIES.md) · [Plan](PLAN.md) · [Selection](SELECTION.md) · [Run record](audit/run.json)

## Check the published data offline

Use a clean checkout of the report commit with the original line endings. Run from its root. The checksum list covers the tracked files except itself. On systems with GNU coreutils, `sha256sum -c SHA256SUMS` is equivalent to the first command. The arithmetic check uses the standard library alone.

```sh
set -eu
shasum -a 256 -c SHA256SUMS
node scripts/selection.mjs
python3.12 -I -B scripts/check.py results
```

The expected ordered selection is A1, D1, A2, C2. The checker also prints a row for the Atto comparator, AT. It recomputes the two bounds from physical line numbers, verifies the partitions and duplicate references, recalculates the CSV totals and checks hashes. It does not need the lexer or import the measurement code. It can detect broken arithmetic. It cannot decide whether a source line belongs to the core.

## Reading one record

Each of the five `results/ID.jsonl.gz` files contains one JSON object per path, including excluded files, links and submodule references. The pair `source` and `path` identifies the path relative to the source specified in [sources.json](sources.json). Look up its group, repository, revision, UTC committer date and route from the main project there. The corresponding `results/ID.json` records the snapshots and hashes. A digest of a JSONL stream refers to the uncompressed bytes. The artifact table also hashes the files as stored.

1. For a lexed file, expand each inclusive pair `[lo, hi]` from **1** through the physical line count. The `lines` partition assigns every number to blank (`B`), comment only (`M`) or code (`C`). Separately, `roles` assigns each number to one [reason](results/reasons.json). In either partition, every line occurs exactly once.
2. Intersect each role with `C`. Sum the sizes for `D.*` to get definite code. Sum `P.*` to get additional possible code. Their union is the upper count. `X.*` is excluded code. Thus `physical = blank + comment + code`, `code = excluded + upper` and `upper = definite + additional`. Blank and comment counts refer to the entire lexed file, including excluded regions.
3. A file counts toward a bound if it contributes at least one code line to it. A file spanning several roles still counts once. A non-lexed path has null physical statistics and contributes zero to either bound. The CSV row `(unmeasured)` reports how many such paths there are. Its zeros supply no estimate of text length.
4. The [manifests](manifests) provide a flat view. The `-in.csv` files show the two disjoint sets of retained code lines as numbers and ranges. The `-out.csv` files cover all paths contributing zero. For the excluded portion of an included file, use the raw `roles` and `lines` maps. The per-implementation CSV files in [results](results) aggregate by language, source and overall. Use one grouping at a time.

For example, [Atto's entry point](https://github.com/attocash/node/blob/575cfc2f77ad3c699e255f1f8ae732f92acebdf5/src/main/kotlin/cash/atto/node/Application.kt) has 21 physical lines. Four are blank. Of the 17 code lines, 13 are definite startup code and four belong to the separate health command. The [first manifest row](manifests/AT-in.csv) lists the exact line numbers.

## Recount from source

My [environment record](audit/run.json) identifies the host, language tools and observed UTC milestones. I used CPython **3.12.14**, Pygments **2.19.2**, tree-sitter **0.27.0** with Rust **0.24.2** and Go **0.25.0**, Node **26.10.0**, Git **2.54.0** and zlib **1.2.12** on macOS arm64. The Python environment was isolated. The example below installs the same [hashed requirements](requirements.txt) with pip into a new virtual environment. It needs a matching wheel for each dependency and a Git version with `clone --revision`. Different compression libraries can affect compressed hashes. Check uncompressed JSONL digests and the CSV files as well.

The following POSIX shell commands use one empty working directory outside the checkout. `work` remains available for inspection. Run each step to completion in order. I ran compute steps under a local single-job thermal limiter and sometimes partitioned lexical indexing by source key. Neither affects the arguments that determine the counts. No command builds or runs a node.

```sh
set -eu
report=$(pwd -P)
work=$(mktemp -d)
git_exe=$(command -v git)
python3.12 -m venv "$work/env"
py="$work/env/bin/python"
"$py" -I -B -m pip install --only-binary=:all: --require-hashes -r requirements.txt
"$py" -I -B scripts/test_methods.py
node scripts/selection.mjs --documents

acquire_sources() (
  set -eu
  base=$1
  keys=$("$py" -I -B -c 'import json; print(*json.load(open("sources.json")))')
  for key in $keys
  do
    "$py" -I -B scripts/source.py clone "$base" "$key" --git "$git_exe"
    "$py" -I -B scripts/source.py export "$base" "$key" --git "$git_exe"
  done
  "$py" -I -B scripts/lex.py "$base"
)

recount_node_set() (
  set -eu
  base=$1
  out=$2
  "$py" -I -B scripts/measure.py "$base" "$out" AT D1 A1 A2 C2
  "$py" -I -B scripts/check.py "$out" --source "$base" --save "$out/audit.json"
  "$py" -I -B scripts/bsc.py --graph "$base" --out "$out/bsc.json"
  "$py" -I -B scripts/chia_node.py "$base" "$out/chia.json"
  "$py" -I -B scripts/sensitivity.py "$out" "$out/sensitivity.json"
)

acquire_sources "$work/first"
"$py" -I -B scripts/crates.py "$work/first" "$work/packages" "$work/provenance.json"
cmp provenance-crates.json "$work/provenance.json"
recount_node_set "$work/first" "$work/first-out"
acquire_sources "$work/fresh"
recount_node_set "$work/fresh" "$work/fresh-out"
"$py" -I -B scripts/compare.py "$work/first-out" "$work/fresh-out" "$work/repeat.json"
cmp audit/repeat.json "$work/repeat.json"
"$py" -I -B scripts/tables.py "$work/first-out" "$work/manifests"
diff -r manifests "$work/manifests"
```

The [selection checker](scripts/selection.mjs) with `--documents` needs the network for 48 document rechecks. The published snapshots are sufficient for offline validation of ordering. Discovery itself observed a live index once. I used `node scripts/discover.mjs discovery ../cache` with GitHub CLI **2.102.0** before any counting. For a separate contemporary observation, use two new destinations. Do not replace the historical log with a later ranking. The [ordered hits](discovery/order.json), [eligibility decisions](selection.json), evidence hashes and [rejection table](SELECTION.md) document that judgment.

### Reconstruct the first pass and my review

Both [first](https://github.com/kjd1374/core-lines-study/commit/ed3c8b1af5d7297218839260decfcff740b32ee0) and [reviewed](https://github.com/kjd1374/core-lines-study/commit/75e343bc72f6cd8e537e4aef431b5ed037034aab) measurement scripts are archived after the respective runs. To reconstruct the [comparison](audit/changes.json) with the [path log](audit/changes.csv), start from a Git history containing the first pass. Reuse the variables and acquisition function above. This extra run uses its original source metadata, including the archive-only CZ record.

```sh
git worktree add --detach "$work/initial" ed3c8b1af5d7297218839260decfcff740b32ee0
(
  cd "$work/initial"
  acquire_sources "$work/before"
  "$py" -I -B scripts/measure.py "$work/before" "$work/old" AT D1 A1 A2 C2
)
cd "$report"
"$py" -I -B scripts/review.py "$work/old" "$work/first-out" "$work/changes"
cmp audit/changes.csv "$work/changes/changes.csv"
cmp audit/changes.json "$work/changes/changes.json"
```

I checked the archived first method against the original outputs. In the review I revisited exclusion patterns, single-purpose functions in shared files, inactive branches, generated evidence, vendor attribution and the closure of external modules. I changed **358** path records. **265** changed one or both bounds. The review script rejects a change to the file identity or lexical partition. The observed counts changed as follows.

| Group | First lower | First upper | Reviewed lower | Reviewed upper |
| --- | ---: | ---: | ---: | ---: |
| AT | 9,242 | 10,524 | 8,987 | 10,221 |
| A1 | 42,269 | 132,035 | 41,760 | 130,883 |
| D1 | 37,420 | 74,228 | 37,172 | 73,109 |
| A2 | 78,794 | 131,218 | 77,893 | 126,123 |
| C2 | 26,832 | 45,102 | 26,627 | 44,792 |

I applied the reviewed rules to both independent acquisitions, checked each against its own source and compared all 20 result artifacts byte for byte. I had already acquired both sets before seeing the first complete comparison. The second copy has its own Git object stores, exports and lexical cache. Both passes share my classifications and software. The separate recalculation in [check.py](scripts/check.py) expands ranges as sets. With `--source` it also checks source inventory, file bytes, blank lines and duplicate witnesses against the exports. The [repeat record](audit/repeat.json) lists both SHA-256 sets. No discovery rule, stopping condition or selected implementation changed after counts were available.

## Source identity and line rules

The [acquisition script](scripts/source.py) uses HTTPS, one revision, no Git checkout, no submodule recursion, no tags and depth one. It verifies HEAD and the committer timestamp, records tree and blob identities and exports raw bytes with `ls-tree` and `cat-file`. It never follows a symbolic link or invokes a build. An essential separately maintained component gets a separate source pin. The production role and ownership tests are in the [boundary review](BOUNDARIES.md).

**Post-count provenance amendment.** The repository declared for `chia-pos2` returned 404. I initially used the checksum-locked 1.0.1 package and its VCS record. I subsequently located the same commit in [Chia-Network/pos2-chip](https://github.com/Chia-Network/pos2-chip/commit/077c692b51a32cde748e6a8f1ccefe5354c81fa8) and fetched it twice. The revised acquisition script checks the package digest, VCS identity and all **81** source or supporting files against their Git blobs. It maps `Cargo.toml.orig` to the original manifest, packaged `cpp/` to `src/` and `fse/` to `lib/fse/`. Three packaging files have no required byte match, namely `.cargo_vcs_info.json`, normalized `Cargo.toml` and `Cargo.lock`. The [C2 snapshot](results/C2.json) stores the correspondence. I reindexed that package and reran both Chia measurements, both full checks and the artifact comparison. Neither Chia bound changed.

[lex.py](scripts/lex.py) decodes UTF-8, removes an initial BOM, preserves undecodable bytes by surrogate escape and normalizes CRLF and CR to LF. A terminal line break creates no extra line. An empty file has zero lines. The lexer consumes a normalized stream with a sentinel final newline. Any lost or reordered input fails the run. A whitespace-only line stays blank even inside a multiline comment or literal. A line with any non-comment token containing non-whitespace counts once. This includes braces, code mixed with comments, nonblank portions of multiline strings, preprocessor directives and recognized Go compiler, build and line directives. Rust documentation comments are comments. Python docstrings count as strings in raw lexical totals. Standalone documentation lines are excluded from the core using the Python AST.

| Input | Treatment |
| --- | --- |
| Kotlin, Java, Rust, Go, Python, C, C++, CUDA, Solidity, Protobuf, NASM | Named Pygments lexers. `.h` and the two special uint128 include files use the C++ lexer. |
| Go assembly and ARM assembly | The Go lexer approximates slash comments and directives in `.s`. The ARM assembly sources outside the reviewed target are labeled as a proxy and contribute zero. |
| Chialisp | Scheme lexer for `.clsp` and `.clib` with a separate semicolon-comment scan. |
| Aleo and Leo | Custom Pygments lexer for slash comments and quoted strings. It makes no semantic judgments. |
| BSC system-contract templates | The counter explicitly lexes handwritten Solidity in the selected `contracts/*.template` paths and excludes corresponding rendered output. |
| Remaining inputs | Path, format, role and evidence only. These include Kotlin build scripts, SQL migrations, manifests, configurations, lockfiles, payloads, documentation and tools in other languages. |

The [measurement script](scripts/measure.py) combines rules in [common.py](scripts/common.py) with the implementation-specific maps. I used generation headers, build scripts, paired outputs and source provenance, including checks for misleading markers. See all **226** paths with generation evidence in [generated.csv](manifests/generated.csv). A directory match supplies a lead. Exceptions for embedded runtime code, shared helpers and mixed files depend on the actual role. Syntax spans assist the decisions for Rust, Go and Python. The maps also specify individual files, declarations, conditional blocks and inclusive line intervals. A physical line that serves two purposes cannot be split into fractions. A required shared line is kept once. Where its role is uncertain I use a possible role.

Duplicate removal is local to an implementation. A whole-file witness requires equal SHA-256 bytes and the same eligible line numbers in a retained file. For BSC system-program revisions and Chia Rust source versions, the code also matches repeated lines within the same program identity or path. It strips edge whitespace, pairs the first occurrence with the first, the second with the second and so on, and keeps the maximum multiplicity across versions. The raw `duplicates` field records the witness path or pairs of line numbers. This can merge equal text serving different purposes or miss rewritten equivalents. It does not identify semantic clones.

## Lexical and parsing limits

The [flag list](manifests/lexical.csv) covers **1,185** paths, including excluded files. The [arithmetic audit](results/audit.json) distinguishes a flagged file that contributes some lines from the flagged lines themselves. The small second scanner checks comments and strings, with Python tokenization for Python. Agreement cannot exclude a mistake shared by both scanners.

* The retained Pygments error tokens affect **48 Kotlin lines** in 40 files and **30 Solidity lines**. The Kotlin cases involve companion objects, class references and a regular expression. Solidity examples include separators inside numeric literals. The tokens sit on code lines and the secondary scan agrees on their physical status. I kept them and report [a sensitivity check](results/sensitivity.json) removing every flagged file from the candidates.
* The two scans disagreed in nine files. In three Rust command sources I corrected twelve comment lines in attributes. In excluded C, C++ and assembly files the alternate scan preserves physical code around disabled regions and directives. [The allowlist](scripts/measure.py) rejects a disagreement in any other file. **No amended line contributes to either bound.**
* Four Python examples under `BT/abci/example/python` raised syntax errors in the supplementary pass. One C2 file had non-UTF-8 input. Those files are excluded. For unsupported input, assembly proxies and excluded files in particular, raw lexical totals have more uncertainty than the included totals.
* Rust syntax recovery occurred in AV at `ledger/narwhal/batch-certificate/src/lib.rs:188`, `ledger/store/src/helpers/rocksdb/internal/mod.rs:123` and `utilities/src/parallel.rs:17`. Each recovery was inside an excluded test region. The lexical counter is independent of this parsing step. I observed no other Rust or Go recovery in the syntax passes.
* The [19 focused tests](scripts/test_methods.py) exercise lexical and boundary cases. They cannot validate all project-specific decisions. The static maps do not resolve arbitrary runtime dispatch, macros, reflection or every feature combination. See the [per-node uncertainties](BOUNDARIES.md) before generalizing.

[Return to findings](README.md) · [License and reuse](LICENSE)
