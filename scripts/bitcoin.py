"""MIT, Baljugalpi. Bitcoin Core bitcoind, main network, validating and relaying.
Path keys below are relative to src. See the audit for call sites and scope.
"""
import re
from roles import need

# A local review of callers separated these roles inside the node libraries.
# Ranges include declarations when they are not covered by DECL below.
CUTS = {
    "bitcoind.cpp":[("X.tool","137-167,282"),("X.api","185")],
    "init/bitcoind.cpp":[("X.api","8-12,32-39")],
    "interfaces/init.h":[("X.api","13-18,42-49,51,63-66,85")],
    "init/common.cpp":[("X.config","29-47")],
    "init.cpp":[
        ("X.test","1192-1194,1199-1213","Regression timing and explicit test options"),
        ("P.role","27-31,307-309,392-397,1472-1482,1927-1936,2015-2037,2469-*"),
        ("X.other","54,67,428,1182-1185,1409,1515-1518,1941"),
        ("X.config","481-764","Option registration and help tables"),
        ("X.api","25-26,29-31,33,35-38,70-72,77-79,109,138-142,176,298-300,327-338,384-389,394-396,412-414,416-421,423,427,777-790,1031-1034,"
                 "1060,1076-1100,1106-1115,1123-1124,1126,1138-1140,1153-1160,1189,1311,1318,1334,1337-1341,"
                 "1603-1628,1659-1675,1903-1917,1927-1932,1987-2002,2015-2023,2031-2034,2040-2044,2169-2171,2207-2215,2447,2451-2453",
                 "Exclude HTTP/RPC, client IPC, ZMQ, wallet, optional client indexes and client fee estimation"),
        ("X.migration","1995"),("X.target","970-972,983-985"),("X.test","1192-1194,1200-1213")],
    "node/indexes.cpp":[("X.api","8-10,16-18")],
    "node/caches.cpp":[("X.api","9-10,26,30,73-74,80-81"),("P.role","75-79")],
    "node/caches.h":[("X.api","23,25")],
    "node/context.h":[("P.role","19-20,55-70,99,117-120"),("X.other","48,109"),
                      ("X.api","22-23,32-33,35-36,38,57-59,93,100,102-103,105,118-120")],
    "node/context.cpp":[("X.api","9,18"),("X.other","15")],
    "kernel/chainparams.cpp":[
        ("P.legacy","76-104,714-745","Activation overrides or alternate sync inputs"),
        ("X.target","241-698,704-713,728-731,735-742"),
        ("X.config","111-137,141-142,149-156,176-183,187-188,223-228"),
        ("X.seed","71-72,168-174,185,190-221","Literal bootstraps, headers and checkpoint data"),
        ("X.generated","230-234","Header sync table, comment at L230 and contrib/devtools/headerssync-params.py")],
    "kernel/chainparams.h":[("X.target","148-161,167-174,177-180")],
    "chainparams.cpp":[("X.target","94-125,141-160")],
    "chainparamsbase.h":[("X.api","24,31")],
    "chainparamsbase.cpp":[("X.target","20-28,39-55,66-73")],
    "validation.cpp":[
        ("X.api","480,494,498-511,524,538,553,562,1357-1360,1447-1454,1533-1542,1545,1808-1810",
         "Package test path and caller fee cap for rpc/mempool.cpp:397,1467. Peers pass false and no cap at "
         "net_processing.cpp:4770,4790. Single-transaction test acceptance is also used at 1754"),
        ("X.target","45,4023-4025"),
        ("X.api","3580-3787,3801-3820,4636-4643,6370-6381",
         "RPC block preference, manual invalidation/reconsideration and pruning. Preserve shared failure handling"),
        ("X.other","4077-4111,4562-4633","Template creation and preflight, see node/block_template_manager.cpp and node/miner.cpp"),
        ("P.history","5690-6068","Optional snapshot import via loadtxoutset. This implements resynchronization itself"),
        ("X.api","6298-6302")],
    "validation.h":[("X.api","110,800-802,805-807,813,1389"),("X.other","410-414,1340,1343")],
    "validationinterface.cpp":[("X.api","126-129")],
    "net.cpp":[
        ("X.api","639-682,1915-1960,3912-3936,3966-3970,3977-4036,4061-4078,4116-4136",
         "RPC, GUI and management-only methods. GetAddedNodeInfo remains for ThreadOpenAddedConnections"),
        ("X.test","288-292"),("P.role","3190-3255")],
    "net.h":[("X.api","197-235")],
    "net_processing.cpp":[
        ("X.api","560-567,603-610,1905-2003,2084-2122,2367-2371",
         "Inspection, cancellation, manual fetch and ping requests. Keep peer scheduling and ordinary ping handling")],
    "net_processing.h":[("X.api","60-91,131,137-157,176")],
    "node/txdownloadman_impl.cpp":[("X.api","86-89,598-601")],
    "node/txdownloadman_impl.h":[("X.api","199")],
    "node/txdownloadman.h":[("X.api","172")],
    "node/txorphanage.cpp":[("X.api","233,693-714")],
    "node/txorphanage.h":[("X.api","47-57,106")],
    "private_broadcast.cpp":[("X.api","155-174")],
    "private_broadcast.h":[("X.api","69-75,181")],
    "addrdb.cpp":[("X.test","191-194")],
    "arith_uint256.cpp":[("X.api","219-225")],
    "banman.cpp":[("X.api","72-81,174-180")],
    "blockfilter.cpp":[("X.api","142-146")],
    "chain.cpp":[("X.api","65-71")],
    "common/args.cpp":[("X.api","369-387,389-421,506-511,611-615,617-639,687-702"),
                       ("X.test","677-685,829-841,887-892"),("X.tool","704-827")],
    "common/config.cpp":[("X.test","120-130"),("X.api","56-59")],
    "common/args.h":[("X.test","488"),("X.wallet","56-57"),("X.api","58,63-64,67-68")],
    "common/messages.cpp":[("X.api","8-9,12,23-24,27-154,166-169")],
    "common/messages.h":[("X.api","20-24,27-36,39")],
    "common/system.cpp":[("X.wallet","37-42")],
    "consensus/merkle.cpp":[("X.api","182-190")],
    "deploymentinfo.cpp":[("X.api","18-34")],
    "logging.cpp":[("X.test","104-127,323-325"),("X.api","184,186-188,199,203,288-296")],
    "logging/categories.h":[("X.api","19,21-23,34,38")],
    "merkleblock.cpp":[("X.api","155-186")],
    "net_permissions.cpp":[("X.api","92-103")],
    "node/blockstorage.cpp":[("X.api","303-331,418-422,709-713"),("P.role","413-416")],
    "node/warnings.cpp":[("X.api","43-66")],
    "node/warnings.h":[("X.api","16,78,87")],
    "policy/packages.cpp":[("X.api","136-149")],
    "policy/rbf.cpp":[("X.api","24-56")],
    "protocol.cpp":[("X.api","109-120")],
    "scheduler.cpp":[("X.test","80-100,113-123")],
    "script/interpreter.cpp":[("X.api","2222-2239")],
    "script/script.cpp":[("X.api","29-167,243-256,348-359")],
    "script/solver.cpp":[("X.api","18-34,107-139,213-228")],
    "txmempool.cpp":[("X.api","122-128,190-199,627-637,721-735,848-857,976-1002,1016-1040"),
                     ("X.test","767-778")],

    "util/fs_helpers.cpp":[("X.api","284-337")],
    "util/strencodings.cpp":[("X.api","254-360,430-441")],
    "util/string.cpp":[("X.api","71-78")],
    "util/time.cpp":[("X.api","107-147"),("X.test","32-34,40-43,45-46,52-62,66-69,71-72,77-86",
        "Mock setters, counters and overrides. Retain system-clock fallbacks and both real clock classes")],
    "util/time.h":[("X.test","50-51,63-66,116-120")],
    "util/log.h":[("X.test","66")],
    "versionbits.cpp":[("X.api","228-257")],
    "versionbits.h":[("X.api","66-73")],
    "key.cpp":[("X.wallet","40-158,171-182,251-312,349-353,361-436",
                "Retain peer transport and startup sanity path, see net.cpp:1041 and key.cpp:437-440")],
    "key.h":[("X.wallet","28,34,42,146,167,184-187,196,233,238-348")],
    "pubkey.cpp":[("X.wallet","200-228,265-282,300-318,341-364,385-*")],
    "pubkey.h":[("X.wallet","226,232,288-299,345-394")],
    "noui.cpp":[("X.test","77-93")],
    "random.cpp":[("X.test","595-598,634-639")],
    "txdb.cpp":[("X.test","206-209")],
}

# Second review. Trace consumers of functions, not strings like "Test".
# Example: test_accept in the single-tx path is also used by P2P.
REVIEW = {
    "common/args.cpp":[("X.test","269-273"),("X.tool","275-279")],
    "common/args.h":[("X.test","403"),("X.tool","408")],
    "util/fs_helpers.cpp":[("X.test","81-91"),("X.api","101-106","qt/walletframe.cpp:202")],
    "util/fs_helpers.h":[("X.test","106,120"),("X.api","115")],
    "support/lockedpool.cpp":[("X.test","142-150")],
    "support/lockedpool.h":[("X.test","83")],
    "net_processing.cpp":[("X.test","618")],
    "net_processing.h":[("X.test","182")],
    "crypto/siphash.cpp":[("X.test","52-67","Incremental SipHasher13UJ. Retain the direct Hash used in coins.h:249,255")],
    "crypto/siphash.h":[("X.test","168-172")],
    "common/system.cpp":[("X.api","112-116")],
    "common/system.h":[("X.api","18")],
    "key.cpp":[("X.wallet","443-446")],
    "key.h":[("X.wallet","354")],
    "hash.cpp":[("X.wallet","71-76")],
    "hash.h":[("X.wallet","219")],
    "util/string.cpp":[("X.api","80-83")],
    "util/string.h":[("X.api","301")],
    "util/strencodings.cpp":[("X.tool","201-241")],
    "util/strencodings.h":[("X.tool","195")],
    "netbase.cpp":[("X.api","131-143","Network name list for help at init.cpp:593 and RPC")],
    "netbase.h":[("X.api","176")],
    "policy/rbf.cpp":[("X.api","17")],
    "policy/rbf.h":[("X.api","29-36")],
    "txmempool.cpp":[("X.api","961-974","Consumers at L996, node/mini_miner.cpp:78 and rpc/mempool.cpp:573")],
    "txmempool.h":[("X.api","271")],
    "util/time.cpp":[("X.api","30")],
    "util/time.h":[("X.api","69")],
    "script/interpreter.cpp":[("X.api","2192-2220","Flag display names. Keep the actual verification flags")],
    "script/interpreter.h":[("X.api","385")],
    "dbwrapper.cpp":[("X.api","156-178","index/txindex.cpp:88")],
    "dbwrapper.h":[("X.api","345")],
    "index/base.cpp":[("X.api","416-438")],
    "index/base.h":[("X.api","157")],
    "index/blockfilterindex.cpp":[("X.api","364-372","Single lookup only. P2P uses ranges and headers")],
    "index/blockfilterindex.h":[("X.api","85")],
    "kernel/coinstats.cpp":[
        ("X.api","9,21,36-44,59-73,97-108,131,137,145,151,163-169,179-185",
         "Only HASH_SERIALIZED is needed at validation.cpp:6004,6138. Remove other branches and reporting-only counters. "
         "Keep the shared walk, container setup and serialized result")],
    "kernel/coinstats.h":[("X.api","8-9,17-20,28-29,35-37,39-71,75-78")],
    "versionbits.cpp":[("X.api","14-24,119-226","Info display via rpc/blockchain.cpp:1343. Retain GetStateFor"),
                       ("X.other","281-285","Wrapper for node/miner.cpp:144. Keep shared calculation used at L328")],
    "versionbits.h":[("X.api","13-14,37-64,86,88"),("X.other","94")],
    "versionbits_impl.h":[("X.api","26,46,51")],
}

# Only these declarations in the corresponding header, not every use
# sharing an identifier. Some are single-line inline helpers.
DECL = {
    "arith_uint256":"ArithToUint256",
    "banman":"ClearBanned GetBanned",
    "blockfilter":"MatchAny",
    "chain":"FindEarliestAtLeast",
    "common/args":"GetHelpMessage HelpRequested SetupHelpOptions HelpMessageGroup HelpMessageOpt HasTestOption GetCommand CheckCommandOptions GetPersistentSetting ForceSetArg AddCommand CheckMultipleCLIArgs ClearArgs SetConfigFilePath",
    "common/system":"ShellEscape",
    "consensus/merkle":"TransactionMerklePath",
    "deploymentinfo":"DeploymentName",
    "logging":"LogCategoriesList DisconnectTestLogger DisableLogging",
    "merkleblock":"ExtractMatches",
    "net":"CopyStats AddConnection AddNode RemoveAddedNode GetNodeStats GetMaxOutboundTarget GetMaxOutboundTimeframe GetMaxOutboundTimeLeftInCycle GetOutboundTargetBytesLeft GetTotalBytesRecv GetTotalBytesSent DisconnectNode getNetLocalAddresses",
    "net_permissions":"ToStrings",
    "node/blockstorage":"FindFilesToPruneManual DeletePruneLock GetBlockFileInfo",

    "policy/packages":"IsChildWithParentsTree",
    "policy/rbf":"IsRBFOptIn IsRBFOptInEmptyMempool",
    "protocol":"serviceFlagsToStr",
    "scheduler":"MockForward getQueueInfo",
    "script/interpreter":"GetScriptFlagNames",
    "script/script":"IsPayToWitnessScriptHash HasValidOps GetOpName IsPayToTaproot",
    "script/solver":"GetTxnOutputType GetScriptForMultisig GetScriptForRawPubKey MatchMultiA",
    "txmempool":"isSpent GetTransactionsUpdated entryAll GetPrioritisedTransactions CalculateDescendantData HasDescendants CheckPolicyLimits GetTransactionAncestry GatherClusters GetIterVec",

    "util/fs_helpers":"PermsToSymbolicString InterpretPermString IsDirWritable",
    "util/strencodings":"ParseFixedPoint CaseInsensitiveEqual",
    "util/string":"ReadLength",
    "util/time":"FormatRFC1123DateTime ParseISO8601DateTime",
    "validation":"IsBIP30Unspendable",
    "validationinterface":"UnregisterSharedValidationInterface",
    "versionbits":"GBTStatus",
    "txdb":"GetDBProperty",
    "noui":"noui_test_redirect noui_reconnect",
    "random":"MakeRandDeterministicDANGEROUS Reseed",
}

# Roles apply to the corresponding translation unit and any header.
SUBSYSTEM = {
    "D.validate": "checkqueue validation validationinterface txmempool txgraph cluster_linearize "
                  "script/interpreter script/script script/script_error script/sigcache script/solver script/verify_flags "
                  "kernel/checks kernel/chainstatemanager_opts kernel/cs_main kernel/disconnected_transactions "
                  "kernel/mempool_entry kernel/mempool_limits kernel/mempool_options kernel/mempool_removal_reason",
    "D.ledger": "chain coins compressor undo primitives/block primitives/transaction primitives/transaction_identifier",
    "D.store": "dbwrapper txdb flatfile node/blockstorage node/mempool_persist kernel/blockmanager_opts",
    "D.consensus": "pow deploymentstatus versionbits versionbits_impl",
    "D.sync": "headerssync blockencodings node/chainstate",
    "D.p2p": "addrdb addrman addrman_impl banman bip324 net net_permissions net_processing net_types netaddress netbase "
             "netgroup netmessagemaker protocol txrequest node/connection_types node/eviction node/protocol_version "
             "node/timeoffsets node/txorphanage node/txdownloadman node/txdownloadman_impl kernel/messagestartchars",
    "D.run": "bitcoind init/bitcoind node/abort kernel/context kernel/notifications_interface",
    "D.shared": "hash uint256 serialize streams span prevector",
    "P.role": "blockfilter merkleblock common/bloom node/indexes private_broadcast node/txreconciliation node/types",
    "X.other": "node/block_template_manager node/block_validation_state_catcher node/miner node/mining_args node/mining_types",
    "P.platform": "i2p torcontrol mapport common/netif common/pcp",
    "P.boundary": "init init/common interfaces/init node/context node/kernel_notifications node/interface_ui noui "
                  "node/blockmanager_args node/chainstatemanager_args node/coins_view_args node/database_args node/mempool_args "
                  "node/mempool_persist_args node/peerman_args node/caches kernel/caches kernel/chainparams "
                  "chainparams chainparamsbase common/args common/config common/settings common/init",
    "P.shared": "arith_uint256 attributes clientversion core_memusage cuckoocache deploymentinfo indirectmap key "
                "logging memusage pubkey random randomenv scheduler semaphore_grant sync threadsafety "
                "common/messages common/system kernel/chain kernel/types kernel/warning node/warnings",
    "P.history": "node/utxo_snapshot kernel/coinstats",
    "X.wallet": "key_io musig addresstype base58 bech32 dummywallet external_signer outputtype psbt walletinitinterface "
                "common/bip352 common/signmessage common/types node/psbt script/descriptor script/keyorigin "
                "script/miniscript script/parsing script/sign script/signingprovider util/bip32",
    "X.api": "core_io httprpc httpserver rest common/interfaces common/url node/coin node/transaction node/mini_miner "
             "kernel/bitcoinkernel kernel/bitcoinkernel_wrapper util/fees util/serfloat",
    "X.target": "signet kernel/signet",
    "X.dead": "node/minisketchwrapper",
    "X.tool": "bitcoin bitcoin-chainstate bitcoin-cli bitcoin-tx bitcoin-util bitcoin-wallet common/license_info "
              "common/run_command compat/stdin init/basic init/bitcoin-gui init/bitcoin-node init/bitcoin-qt init/bitcoin-wallet",
}
WHICH = {s:r for r,words in SUBSYSTEM.items() for s in words.split()}
need(len(WHICH) == sum(len(s.split()) for s in SUBSYSTEM.values()), "Conflicting Bitcoin path")

def library(f,p):
    n = f.name
    if n.startswith(("test","unit_test","ctime_tests")) or "/wycheproof/" in p or n=="vectors.h":
        return f.all("X.test")
    if n.startswith("bench"):
        return f.all("X.bench")
    if p.startswith(("secp256k1/tools/","secp256k1/contrib/")) or n.startswith(("precompute_","ecmult_compute","ecmult_gen_compute")):
        return f.all("X.build","Standalone utilities and precomputation tools")
    if p.startswith("minisketch/"):
        return f.all("X.dead","CMake links the subtree but no operational call to MakeMinisketch32 or its FP variant found")
    if any(tag in p for tag in ("/ecdh/","_ecdh.h","/silentpayments/","_silentpayments.h","/musig/","_musig.h",
                                 "/recovery/","_recovery.h")):
        return f.all("X.target","Disabled module or consumer outside this role. See cmake/secp256k1.cmake")
    if n.endswith(".s"):
        return f.all("X.target","32-bit ARM path excluded. Raw assembly categories use a proxy lexer")
    return f.all("P.fork","Separately maintained Bitcoin Core subtree, see test/lint/README.md:97-102 and src/CMakeLists.txt:90,160")

def bitcoin(f):
    if not f.path.startswith("src/"):
        return f.all("X.tool","Outside linked daemon components in src/CMakeLists.txt")
    p = f.path[4:]
    first,stem = p.split("/")[0], p.rsplit(".",1)[0]
    if first in ("leveldb","crc32c") or p in ("tinyformat.h","util/subprocess.h"):
        return f.all("X.vendor","External library or source notice. See doc/developer-notes.md:1182-1192 and file header")
    if first in ("minisketch","secp256k1"):
        return library(f,p)
    if first == "wallet":
        return f.all("X.wallet")
    if first in ("qt","ipc","rpc","zmq"):
        return f.all("X.api")
    if p=="chainparamsseeds.h":
        return f.all("X.generated","contrib/seeds/generate-seeds.py and header at L9")
    if first=="index":
        if stem in ("index/blockfilterindex","index/base","index/db_key"):
            f.all("P.role","Optional service used by net_processing.cpp:3607,3639,3647,3685")
            return f.patch(REVIEW.get(p,[]))
        return f.all("X.api","Coin stats, transaction or spender index serving queries. See node/caches.cpp:62-71")
    if p=="node/interfaces.cpp":
        return f.all("X.api").cut("P.role","559-562,568-572,873,875,877-878,1080",
            "Only context and getBlockHash subset used in the index, see index/base.cpp:55,114,117,455-456,474")
    if first=="interfaces" and p!="interfaces/init.h":
        f.all("X.api")
        if p=="interfaces/chain.h":
            f.cut("P.role","117-119,127,396-397,429","Index adapter subset, see index/base.cpp")
        return f
    if p.startswith("policy/fees/"):
        f.all("X.api","Fee recommendation API. Policy acceptance rules remain in policy/")
        if p=="policy/fees/estimator_args.cpp":
            f.cut("X.migration","19-52")
        return f
    if stem=="util/exec":
        return f.all("X.tool","bitcoin.cpp dispatcher")
    if stem in ("util/rbf","crypto/muhash"):
        return f.all("X.api","Opt-in or stats reporting. See policy/rbf.cpp:24-56 and kernel/coinstats.cpp:163-169")
    if first=="crypto":
        if p.startswith("crypto/ctaes/") or stem=="crypto/aes":
            return f.all("X.wallet","Wallet storage dependency")
        if p.startswith("crypto/sha256_"):
            return f.all("P.platform","Machine-dependent implementation with mixed origin")
        f.all("P.shared","Linked support library with mixed clients, including adapted sources")
        return f.patch(REVIEW.get(p,[]))
    if p.startswith("univalue/"):
        return f.all("P.fork","JSON library also used for node persistence, see addrdb.cpp")
    if stem in WHICH:
        role = WHICH[stem]
    elif first=="consensus":
        role="D.consensus"
    elif first=="policy":
        role="D.validate"
    elif first=="compat":
        role="P.platform"
    elif first in {"support","util","logging"}:
        role="P.shared"
    else:
        raise ValueError(p)
    f.all(role)
    if role=="X.dead" and "minisketch" in p:
        f.note("Wrapper is compiled but no operational caller of its public factories found")
    f.patch(CUTS.get(p,[]))
    if p.endswith(".h") and stem in DECL:
        names = DECL[stem].split()
        rx = re.compile(r"\b("+"|".join(names)+r")\s*\(")
        for i,line in enumerate(f.text):
            if f.lex["tokens"][i]!="C" or not (m:=rx.search(line.split("//")[0])):
                continue
            name=m.group(1)
            j=i
            while not any(c in f.text[j] for c in ";{") and j < min(i+5,f.n-1):
                j += 1
            test = {"GetDBProperty","GetIterVec","ClearArgs","SetConfigFilePath","getQueueInfo","MockForward",
                    "MakeRandDeterministicDANGEROUS","Reseed","DisableLogging","HasTestOption"}
            code = "X.test" if name in test or "test" in name.lower() else "X.api"
            f.span(code,i+1,j+1)
    f.patch(REVIEW.get(p,[]))
    f.mark(r"^\s*friend (?:struct|class) \w*(?:Test|Tester|Fuzz)\w*;", "X.test", only="DP")
    return f
