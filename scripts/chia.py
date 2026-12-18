"""MIT, Baljugalpi. Full-node roots, Python import closure and native consumers."""
import chia_node
import chia_runtime
from roles import need


def compact_filter(f):
    p=f.path
    if p.startswith("src/"):
        return f.all("X.vendor","Imported Bitcoin filter implementation. See src/blockfilter.cpp:1-3, "
                     "src/blockfilter.h:1-3 and build list at setup.py:29-37")
    if not p.startswith("python-bindings/"):
        return f.all("X.other","Non-Python interface or separate utility")
    f.all("D.shared","setup.py:38-39. GetEncoded at C2/chia/consensus/block_body_validation.py:496 "
          "and Match at C2/chia/full_node/mempool_manager.py:1234")
    f.cut("X.dead",{"PyBIP158.cpp":"58-*","PyBIP158.h":"33","chiabip158.cpp":"30"}[f.name],
          "No retained reference to MatchAny")


def space(f):
    p=f.path
    if p.startswith(("lib/","uint128_t/")):
        return f.all("X.vendor","External support. See e.g. the notice in lib/include/picosha2.hpp")
    if p=="python-bindings/chiapos.cpp":
        return f.all("X.other","Proving, plotting and their resources").cut(
            "P.bridge","1-24,28-33,150-184,189-190",
            "Verifier via C2/chia/types/blockchain_format/proof_of_space.py:234")
    if p=="src/verifier.hpp":
        return f.all("D.validate","See python-bindings/chiapos.cpp:28,150-184")
    if p=="src/calculate_bucket.hpp":
        return f.all("P.shared","See src/verifier.hpp:88,111,117").cut(
            "X.other","167-186","Batch path outside single bucket verification")
    if p=="src/util.hpp":
        return f.all("X.other","Plotting utilities and timer").cut(
            "P.shared","1-82,145,153,188-203,215-248,376-378",
            "Selected byte and size operations in bits, calculate_bucket and verifier")
    if p in {"src/pos_constants.hpp","src/bits.hpp","src/exceptions.hpp","src/chacha8.h","src/chacha8.c"}:
        return f.all("P.shared","Via src/verifier.hpp or src/calculate_bucket.hpp, CMakeLists.txt:105")
    if p.startswith(("tools/","hellman_example/")) or p=="src/cli.cpp":
        return f.all("X.tool")
    return f.all("X.other","Plotting, proving or non-Python interface")


# Traced through src/verifier.h:4-10, src/proof_common.h:3-4 and equivalents.
CV_SUPPORT=set("""include.h generic.h generic_macros.h integer_common.h primetest.h checked_cast.h
    util.h vdf_new.h nucomp.h xgcd_partial.c xgcd_lehmer_step.h xgcd_partial.h chiavdf_profile.h
    nucomp_phases.h proof_common.h Reducer.h ClassGroup.h bqfc.c bqfc.h create_discriminant.h""".split())


def time_proof(f):
    p=f.path
    if p.startswith(("src/refcode/","src/uint128_t/")) or p=="src/picosha2.h":
        return f.all("X.vendor","See src/refcode/README.md, src/uint128_t/uint128_t.include and src/picosha2.h notices")
    if p=="src/pprods.h":
        return f.all("X.generated","Line 4 names gen_pprods.py")
    if p=="chiavdf/__init__.py":
        return f.all("X.other").cut("P.bridge","1,3,8,11,13,15,20,23","C2/chia/types/blockchain_format/vdf.py:11")
    if p=="src/python_bindings/fastvdf.cpp":
        return f.all("X.other","Prover and alternative entry points").cut(
            "P.bridge","1-2,6,52,56-68,91-106,189",
            "See src/CMakeLists.txt:282-287 and C2/chia/types/blockchain_format/vdf.py:11,20-44")
    if p=="src/verifier.h":
        return f.all("D.validate","src/python_bindings/fastvdf.cpp:91-106 calls the entry at line 55").cut(
            "X.other","103-197","Other verification entry points")
    if p.startswith("src/") and p[4:] in CV_SUPPORT:
        if f.name=="chiavdf_profile.h":
            return f.all("P.instrument","Inline hooks in src/nucomp.h:41,113-116")
        return f.all("P.fork","Verifier include closure. Retained fork with historical competition code "
                     "(README_BACKGROUND_COMPETITION.md:8), local integration and mixed authorship. "
                     "See src/nucomp.h:41-84, src/proof_common.h:3-4")
    if "test" in f.name or "regression" in f.name:
        return f.all("X.test")
    if "bench" in f.name:
        return f.all("X.bench")
    if p.startswith(("scripts/","tools/")) or f.name in {"gen_pprods.py","tl_emu.py","verify_vdf_corpus.cpp"}:
        return f.all("X.tool")
    return f.all("X.other","Prover, timelord services, hardware support or other non-verification path")


CZ_SUPPORT=set("""pos/ProofValidator.hpp pos/Chainer.hpp pos/ProofCore.hpp pos/ProofConstants.hpp
    pos/ProofFragment.hpp pos/FeistelCipher.hpp pos/ProofParams.hpp common/Utils.hpp pos/ProofHashing.hpp
    pos/BlakeHash.hpp pos/aes/AesHash.hpp pos/aes/endian.h pos/sha/sha256.hpp""".split())


def new_space(f):
    p=f.path
    if p.startswith("fse/") or p in {"cpp/pos/aes/soft_aes.hpp","cpp/pos/aes/intrin_portable.h",
                                    "cpp/pos/sha/sha256.c","cpp/pos/sha/sha256.h"}:
        return f.all("X.vendor","See FSE licenses and headers for tevador and public-domain SHA source")
    if p=="cpp/api.cpp":
        return f.all("X.other","Plotting and proving calls").cut(
            "P.bridge","3-5,8,10-45,112-132,312","src/lib.rs:50-59,73-79 and build.rs:32-34")
    if p.startswith("cpp/") and p[4:] in CZ_SUPPORT:
        return f.all("P.shared","Closure from cpp/api.cpp calls to ProofValidator and ProofFragmentCodec, "
                     "including shared parameters and hash support")
    if p.startswith("cpp/tools/"):
        return f.all("X.tool")
    return f.all("X.other","Prover, plotting, solver or alternative interface")


def make_chia(base):
    via=chia_node.graph(base)["filtered"]["via"]

    def classify(f):
        if f.key=="C2":
            return chia_node.node(f,via)
        if f.key=="CL":
            return f.all("X.dead","Only disconnected Program convenience calls in the Python import graph. "
                         "See C2/chia/consensus/condition_tools.py:19-53,99-123,126-180. Runtime VM in CM")
        if f.key=="CQ":
            return chia_runtime.embedded(f)
        if f.key in {"CR","C55","C52","CM"} or f.key=="CZ" and f.lang=="Rust":
            return chia_runtime.rust(f)
        dispatch={"CZ":new_space,"CP":space,"CV":time_proof,"CB":compact_filter}
        need(f.key in dispatch,f.key)
        return dispatch[f.key](f)
    return classify
