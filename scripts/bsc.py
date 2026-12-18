"""MIT, Baljugalpi. BSC geth (main network), historical system programs and in-tree calls."""
from pathlib import Path
import json
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

import goindex
import system_programs
from roles import need

# Package path relative to go.mod. File exceptions precede package rules.
# The full closure and our narrower closure can both be inspected with --graph.
OMIT = {
    "X.tool": ("console","internal/jsre","internal/web3ext","internal/download","internal/tablewriter",
               "internal/era/execdb","internal/era/eradl","core/state/pruner","ethdb/remotedb"),
    "X.wallet": ("accounts","signer"),
    "X.monitor": ("ethstats","internal/telemetry","metrics","core/monitor","eth/tracers"),
    "X.api": ("graphql","ethclient","eth/filters","eth/gasprice","eth/catalyst","core/filtermaps",
              "core/types/builder/mevpb","rpc","internal/ethapi","miner/builderclient"),
    "X.target": ("beacon","consensus/beacon","consensus/ethash","consensus/clique","trie/bintrie","trie/transitiontrie"),
    "X.vendor": ("crypto/secp256k1/libsecp256k1","crypto/bn256/google"),
}
# Same service helpers can have an additional, in-process consumer.
RPC_SHARED={
    "rpc/types.go":[
        ("P.bridge","17-20,63,69,146-150,215-220,232-253","Selectors used by Parlia. Keep selector constructors and getters")],
    "internal/ethapi/api.go":[
        ("P.bridge","17-20,22-25,27,29,33-35,37,39,41,45,47,49,51-52,54,56,58,64,1183-1235,1243-1249",
         "Optional registration through stakehub.go:164,242 calls EstimateGas"),
        ("D.shared","311-318,948-998,1000-1133",
         "In-process validator calls via eth/backend.go:330-331, consensus/parlia/parlia.go:1984 and other fork rules"),
        ("X.api","1002-1010,1121-1124,1190-1196,1204-1206","Null overrides and explicit selector in protocol callers")],
    "internal/ethapi/override/override.go":[
        ("P.bridge","41-51,59-62,137-148","Signature and nil case only. No protocol caller supplies overrides")],
    "internal/ethapi/backend.go":[
        ("P.bridge","43,55-56,64-65,67,72-73,78,95-96,136","Subset of Backend used by retained services")],
    "internal/ethapi/errors.go":[
        ("P.bridge","32-35,58-69","Wrap failure in the direct contract calls. Omit RPC error rendering")],
    "internal/ethapi/transaction_args.go":[
        ("P.bridge","42-64,72-92,394-443,449-501","CallDefaults and ToMessage also serve consensus contract calls")],
    "eth/api_backend.go":[
        ("P.bridge","17-23,27-28,31,34-36,39-40,47-49,52,55,57,60-62,73,83-85,100,104,106-107,126-128,"
                    "226,236-264,268-278,308-319,490-496,514-516,528-530","Read state for protocol calls by hash, latest or height"),
        ("P.role","406-408,422-424,536-538","Startup, registration and producer")],
}
FILES={
    "X.seed":"core/genesis_alloc.go core/mkalloc.go params/bootnodes.go",
    "X.config":"cmd/utils/flags_legacy.go",
    "X.api":"eth/api.go eth/api_admin.go eth/api_debug.go eth/api_miner.go eth/state_accessor.go "
            "eth/downloader/api.go consensus/parlia/api.go core/vm/lightclient/v1/utils.go "
            "node/api.go node/endpoints.go node/jwt_auth.go node/jwt_handler.go node/rpcstack.go "
            "core/types/transaction_marshalling.go",
    "X.tool":"common/debug.go trie/inspect.go trie/levelstats.go internal/debug/api.go "
             "internal/debug/pyroscope.go internal/era/accumulator.go internal/era/onedb/iterator.go internal/era/onedb/builder.go",
    "X.test":"core/chain_makers.go common/test_utils.go",
    "X.target":"eth/downloader/beacondevsync.go consensus/misc/dao.go params/dao.go crypto/keccak_ziren.go miner/payload_building.go",
    "X.asset":"consensus/parlia/abi.go",
    "X.doc":"core/vm/doc.go node/doc.go",
    "P.role":"cmd/utils/prompt.go core/vote/vote_signer.go core/vote/vote_manager.go core/vote/vote_journal.go consensus/parlia/bid_block.go "
             "consensus/parlia/stakehub.go eth/builder_registry.go",
    "P.history":"core/txindexer.go internal/era/era.go internal/era/proof.go internal/era/e2store/e2store.go "
                "internal/era/onedb/reader.go core/rawdb/eradb/eradb.go",
    "P.boundary":"cmd/geth/config.go cmd/geth/main.go cmd/utils/flags.go cmd/utils/cmd.go eth/backend.go "
                 "node/config.go node/defaults.go node/node.go eth/ethconfig/config.go",
    "P.shared":"core/blockchain_reader.go core/genesis.go core/rawdb/schema.go core/rawdb/schema_legacy.go "
               "core/overlay/state_transition.go core/types/hashes.go core/rawdb/accessors_indexes.go "
               "core/history/historymode.go",
    "P.instrument":"core/blockchain_stats.go",
}
BY_NAME={p:r for r,s in FILES.items() for p in s.split()}
need(len(BY_NAME)==sum(len(s.split()) for s in FILES.values()),"BSC file collision")
SKIP_TEST=("test_util.go","testing_logger.go","fuzz.go","testutils.go","testutil.go")

def under(s,p):
    return s==p or s.startswith(p+"/")


def decide(k,p):
    d,_,n=p.rpartition("/")
    if n in SKIP_TEST or ("fuzz" in d.split("/")):
        return "X.test"
    if k!="A2":
        if k=="BF":
            return "X.tool"
        if k=="BG" and d=="light":
            return "P.fork" if n=="verifier.go" else "X.other"
        if d.startswith(("rpc","node","proxy","abci/client","privval","light/","p2p","votepool","blocksync","mempool")):
            return "X.other"
        if d=="types" and n.split(".")[0] in {"test_util","event_bus","priv_validator","genesis","events","results"}:
            return "X.other"
        if k=="BT" and d=="lite/errors":
            return "P.legacy"
        return "P.fork"
    if p in RPC_SHARED:
        return "X.api"
    if p in BY_NAME:
        return BY_NAME[p]
    if d=="accounts/keystore" and n not in {"plain.go","presale.go"}:
        return "P.role"
    if d=="core/state/pruner":
        return "P.history"
    if d=="cmd/geth" or (d.startswith("cmd/") and d!="cmd/utils") or d=="build":
        return "X.tool"
    if d=="accounts/abi":
        return "P.shared"
    if d=="accounts" and n in ("accounts.go","manager.go","url.go","errors.go"):
        return "P.role"
    if d.startswith("core/systemcontracts/"):
        return "X.asset"
    for code,prefixes in OMIT.items():
        if any(under(d,t) for t in prefixes):
            return code
    if n.startswith(("metrics.","metrics_")):
        return "P.instrument"
    if n.endswith(("_windows.go","_darwin.go","_bsd.go","_openbsd.go","_freebsd.go","_plan9.go","_nocgo.go")):
        return "P.platform"
    if d in ("consensus","consensus/parlia","core/vote"):
        return "D.consensus"
    if d.startswith("consensus/misc"):
        return "P.legacy"
    if d=="core/systemcontracts":
        return "D.consensus"
    if d.startswith("core/vm"):
        return "P.legacy" if "/lightclient/" in p else "D.vm"
    if d in ("core/paymentlane","core/paymentlanemeta","core/types","core/types/bal"):
        return "D.ledger"
    if d in ("core/types/builder","miner","miner/minerconfig") or d=="common/bidutil":
        return "P.role"
    if d=="core" or d.startswith("core/txpool"):
        return "D.validate"
    if d.startswith(("core/state","core/rawdb","trie","ethdb")):
        return "D.store"
    if d in ("eth/downloader","eth/fetcher","eth/protocols/snap"):
        return "D.sync"
    if d.startswith(("p2p","eth/protocols")) or d in ("eth","core/forkid"):
        return "D.p2p"
    if d in ("node","eth/ethconfig","internal/shutdowncheck","cmd/utils"):
        return "P.boundary"
    return "P.shared"



# Most files use their default. For mixed paths use ordered exceptions.
CUTS={
    "cmd/geth/main.go":[
        ("X.config","52-268,317-324"), ("X.tool","24,30,275-315,337"),
        ("X.api","32,41-43"), ("X.wallet","385-425"),
        ("X.target","351-357,367"),
        ("P.role","27-28,384,428-439,443-470","Optional producer via eth/backend.go:833-838. No wallet derivation"),
        ("D.run","342-347,362-366,368-374,379-381")],
    "cmd/geth/config.go":[
        ("P.role","33,35,197-199,489-497,508-512,541-543"),
        ("X.wallet","34,36-37,498-507,513-540"),
        ("X.config","55-127,261-330"),("X.api","148-150,355-360"),
        ("X.monitor","45,48,161,202-205,333-335,341-352,362-364,381-387,420-487"),
        ("X.target","30,221-256,366-379"),("X.tool","392-418"),
        ("D.run","190-196,201,208-217,259-260,338,388-389")],
    "cmd/geth/accountcmd.go":[("P.role","19-20,23-25,27,29,223-276","Optional key use via main.go:468")],
    "cmd/utils/cmd.go":[
        ("X.tool","38-45,47,50-52,56-63,155-*","Keep node startup and shutdown, remove file conversion and chain utilities"),
        ("P.boundary","44"),("X.api","117-127")],
    "cmd/utils/flags.go":[
        ("X.config","90-1431"),
        ("X.api","29,52-53,58,73,1568-1671,1836-1839,1848-1853,1982-1995,2134,2270-2275,2279-2282,"
                 "2314-2328,2371-2373,2576-2581,2611-2622,2843-2865",
         "Some gas and time limits also govern direct calls from consensus. See internal/ethapi/api.go"),
        ("X.wallet","78,1842,1855-1858,1868-1873,1906-1924"),
        ("X.monitor","54,57,63-65,1674-1681,1843,1846,1898-1903,1926-1953,2535-2540,2569-2573,2585-2608,2624-2784"),
        ("X.tool","56,2787-2831,2867-3029"),
        ("X.target","40,1862-1864,2395-2488,2502-2504"),
        ("P.role","38-39,1712-1771,1844-1845,1859-1861,1865-1867,1883-1888,1964-1980,2055-2093,2133,2137")],
    "node/node.go":[
        ("X.api","24,41,60-66,141-142,145,153,179-193,311-315,322,372-576,609-660,699-728"),
        ("P.role","33,48,50-51,159-167,277-284,689-696"),
        ("D.run","170,304-309")],
    "node/config.go":[("X.config","47-260"),("X.api","281-301,312-357"),("P.role","500-542")],
    "node/defaults.go":[("X.config","31-90")],
    "eth/backend.go":[
        ("X.api","42,56,73,141-142,151,327-329,424-443,540,543,546,549-568,606-640,875,925-926,"
                 "930-995,1073-1076"),
        ("X.monitor","44,60,399-409,412-414,523-526,919,1092-*"),
        ("P.instrument","34,106-113"),
        ("P.role","37,122,139,146-148,167-171,184-187,316,318-319,502-506,528-538,575-602,642-868,"
                  "909-911,1058-1063,1078"),
        ("D.run","326,330-334,417-420,509-522,547-548","Shared in-process API backend feeds consensus")],
    "eth/handler.go":[("X.monitor","38,172,200,705-708,730-745,753-755")],
    "eth/ethconfig/config.go":[
        ("X.config","22,31-33,38-39,41,45-283"),("X.api","34"),
        ("D.consensus","288-291"),("X.target","21,26-28,292-300")],
    "consensus/parlia/parlia.go":[
        ("X.api","1943-1950","Internal calls at 1984 retained"),
        ("P.role","1073-1172,1186-1189,1542-1545,1709-1716,1755-1844")],
    "core/genesis.go":[("X.target","699-708,727-783")],
    "core/systemcontracts/upgrade.go":[
        ("X.config","107-1145","Per-fork declarations and payload assignments. Count run-time application below"),
        ("X.target","1181-1186")],
    "core/state/pruner/pruner.go":[
        ("X.tool","50,59-120,239-341,411-472","Keep disk recovery by eth/backend.go:227 and helpers it calls")],
    "core/state/pruner/bloom.go":[("X.tool","58-65,79-117")],
    "internal/era/e2store/e2store.go":[("X.tool","40-65")],
    "internal/era/onedb/reader.go":[("X.tool","85-116,162-211","Ancient block reads by core/rawdb/chain_freezer.go:572-579")],
    "accounts/accounts.go":[("X.wallet","39-41,43,57,70,86-102,120-138,154,185-203")],
    "accounts/manager.go":[("X.wallet","197-211,244-246")],
    "accounts/keystore/key.go":[("X.wallet","59-64,93-*")],
    "accounts/keystore/keystore.go":[("X.wallet","234-254,289-309,403-503")],
    "accounts/keystore/passphrase.go":[("X.wallet","100-130,140-197")],
    "accounts/keystore/wallet.go":[("X.wallet","42-54,74-81,102-126,143-150")],
}

# Negative checks on public methods, subscribers and selected utility modules.
BY_NAME.update({
    "interfaces.go":"X.api",
    "core/txindexer.go":"X.api",
    "core/rawdb/accessors_indexes.go":"X.api",
    "core/state/dump.go":"X.tool",
    "core/state/snapshot/utils.go":"X.tool",
    "core/state/state_sizer.go":"X.monitor",
    "core/types/transaction_options.go":"X.api",
    "core/vm/cas20_info.go":"X.api",
    "p2p/config.go":"X.config",
    "core/txpool/blobpool/config.go":"X.config",
    "core/state/database_ubt.go":"X.target",
    "common/mclock/simclock.go":"X.test",
    "common/range.go":"X.api",
    "common/bitutil/compress.go":"X.dead",
    "common/prque/lazyqueue.go":"X.dead",
    "accounts/abi/topics.go":"X.dead",
    "accounts/abi/selector_parser.go":"X.tool",
    "internal/flags/categories.go":"X.config",
    "internal/era/proof.go":"X.tool",
    "crypto/blake2b/blake2x.go":"X.dead",
    "trie/list_hasher.go":"X.dead",
    "eth/protocols/snap/gentrie.go":"P.shared",
    "core/tracing/hooks.go":"P.instrument",
    "core/tracing/journal.go":"P.instrument",
})
CUTS.update({
    "core/blockchain_reader.go":[
        ("D.shared","41-49,95-109,122-124,204-219,373-375,490-492,518-531,569,658-660",
         "Protocol, state and producer consumers. See e.g. core/txpool/blobpool/blobpool.go:444-446"),
        ("X.dead","242-257,363-370,535-556,673-675"),
        ("X.api","262-295,394-432,610-620,648-650,678-691,703-710",
         "API-only transaction/receipt queries and client feed subscriptions. ChainEvent also goes to eth/fetcher/tx_fetcher.go:450")],
    "core/blockchain.go":[
        ("X.config","202-283"),
        ("X.test","286-301,3688-3691"),
        ("P.instrument","349-362,425,509,1348,3710-3717"),
        ("X.monitor","41,445,451,669-677,693-696,1578-1580,2013,2027-2029,3346-3365,3605-3608,3706-3708"),
        ("P.instrument","2012,2015-2026"),
        ("X.api","162,344-347,391,394,397-401,405,427-428,510,664-666,1201,1349,1471-1505,1530-1541,"
                 "1567-1569,2169-2171,2266-2273,2533,3045-3071,3156-3157,3161-3167,3173-3205,3215-3225,"
                 "3229-3231,3237-3239,3258,3268-3330,3696-3703",
         "Remove tx lookup writes, filter feeds, export, engine API and debug setters. Keep canonical hash and head batch at 1519-1528"),
        ("X.dead","3720-3745")],
    "core/txindexer.go":[
        ("X.api","1-*","Read back through core/blockchain_reader.go:394-432,610-615. The peer pool asks its own pool at eth/protocols/eth/handlers.go:691 onward")],
    "core/events.go":[("X.api","36,42,69-73")],
    "core/headerchain.go":[("X.dead","400-419")],
    "core/rawdb/accessors_chain.go":[
        ("X.api","207-230,725-759,1017-1035"), ("X.tool","994-1013")],
    "core/rawdb/schema.go":[("X.api","88,93,117-118,154-161,173-177,232-234,365-393")],
    "core/rawdb/chain_iterator.go":[
        ("X.api","89-388,422-426","Transaction index and repair only. Keep freezer initialization"),
        ("X.test","290-292,389-391"),("X.tool","394-420")],
    "core/rawdb/database.go":[
        ("X.tool","38,494-907"), ("X.test","78-92,195-275"), ("X.dead","320-326"),
        ("X.monitor","358,397,400,410,423,442,910-946","Diagnostics also print tx index and map metadata")],
    "core/rawdb/ancient_utils.go":[("X.tool","156-187")],
    "core/state/database.go":[("X.test","176-179")],
    "core/state/statedb.go":[("X.api","527-551,1599-1605")],
    "core/state/snapshot/conversion.go":[("X.tool","58-97")],
    "core/state/snapshot/journal.go":[("X.tool","73-94")],
    "core/types/transaction.go":[("X.api","133-140,691-706"),("X.dead","340-347,497-499,585-587")],
    "core/types/transaction_signing.go":[("X.test","126-132")],
    "core/types/tx_blob.go":[("X.api","82-89")],
    "core/types/tx_legacy.go":[("X.dead","52-60")],
    "core/types/vote.go":[("X.tool","109-131")],
    "core/vm/cas20.go":[("X.api","33-36")],
    "core/vm/eips.go":[("X.tool","60-71")],
    "eth/downloader/downloader.go":[("X.api","284-318")],
    "eth/protocols/snap/sync.go":[("X.api","402-405,946-955")],
    "eth/protocols/snap/peer.go":[("X.test","57-66")],
    "eth/protocols/bsc/handler.go":[("X.api","70-72,256-261")],
    "eth/protocols/snap/handler.go":[("X.api","96-98,193-198")],
    "eth/protocols/eth/handler.go":[("X.api","121-123,136-156")],
    "p2p/server.go":[
        ("X.api","39,96,113-116,126,224-308,421-424,666-672,700-721,1037-1041,1053-1058,1072-1078,1082-1140",
         "Admin subscriptions and node descriptor via node/api.go:142,319. Keep initial trusted peer list and runtime dials"),
        ("X.test","87,1050-1052")],
    "p2p/peer.go":[
        ("X.test","125,138-172,217-222,229-235"),
        ("X.api","75-106,123,531-533","Keep Peer.Info, also used at eth/handler.go:482")],
    "p2p/message.go":[("X.test","122-265"),("X.api","269-337")],
    "p2p/protocol.go":[("X.api","52")],
    "p2p/discover/v4_udp.go":[("X.api","398-400")],
    "p2p/enode/idscheme.go":[("X.test","37-40")],
    "p2p/netutil/addrutil.go":[("X.test","55-68")],
    "p2p/netutil/net.go":[("X.config","97-110")],
    "p2p/dnsdisc/client.go":[("X.tool","109-121")],
    "p2p/dnsdisc/tree.go":[("X.tool","58-70,83-104,155-189,415-421")],
    "params/config.go":[
        ("X.config","30-601,621-781,784-804,1009-1013,1024-1035"),
        ("X.target","606-607,610-613,1258-1263"),("X.monitor","811-832"),("X.api","1975-1997")],
    "common/hexutil/json.go":[("X.api","79-95,214-230,322-336")],
    "common/types.go":[("X.test","165-171"),("X.api","174-204,351-381,398-454")],
    "common/bytes.go":[("X.api","99-105")],
    "common/format.go":[("X.monitor","84-92")],
    "miner/miner.go":[("X.api","169-171,207-209,227-229")],
    "miner/miner_mev.go":[("X.api","38-50,63-73,88-223")],
    "internal/era/era.go":[("X.tool","35,38-39,49-155")],
    "internal/flags/helpers.go":[("X.tool","224-263")],
})
CUTS["eth/backend.go"].extend([
    ("X.api","84,376,394-397,853-863,871,874,884"),
    ("X.monitor","387")])
CUTS["cmd/utils/flags.go"].extend([
    ("X.api","2243-2252,2264-2269"),("X.monitor","2384-2386,2583")])
CUTS["core/genesis.go"].extend([
    ("X.tool","92-129,367-369,667-673"),("X.config","262-274")])
CUTS["node/config.go"].append(("X.config","263-276"))
CUTS["node/defaults.go"].append(("X.config","91-114"))

BY_NAME.update({
    "core/types/account.go":"P.shared",
    "core/stateless.go":"P.feature",
    "core/state/access_events.go":"P.feature",
    "core/overlay/state_transition.go":"X.target",
    "core/rawdb/accessors_overlay.go":"X.target",
    "miner/minerconfig/config.go":"X.config",
    "params/verkle_params.go":"X.target"
})
CUTS.update({
    "core/txpool/blobpool/slotter.go":[("X.migration","31-54,102-119")],
    "core/txpool/blobpool/blobpool.go":[("X.migration","96"),("P.shared","455-461")],
    "core/txpool/blobpool/config.go":[("P.boundary","39-50")],
    "triedb/pathdb/config.go":[("X.config","1-112"),("P.boundary","116-131"),("X.monitor","134-162")],
    "core/types/account.go":[("X.config","43-48")],
    "core/types/block.go":[("X.config","141-153")],
    "core/types/log.go":[("X.config","60-66")],
    "core/types/receipt.go":[("X.config","83-94")],
    "core/types/tx_setcode.go":[("X.wallet","91-109"),("X.config","82-88")],
    "core/types/withdrawal.go":[("X.config","40-44")],
    "core/vm/stack.go":[("X.test","72-77")],
    "miner/bid_simulator.go":[("X.api","8-10,30,33,79-94,129-130,133,155-156,241-251,301-318,1031,1290-1356",
        "Omit outgoing builder and sentry issue reports. Candidate selection retained as optional producer code")],
    "miner/minerconfig/config.go":[("P.role","45-52,143-161,199-264")],
    "consensus/beacon/consensus.go":[("P.feature","61-79,382-397,438-443","Optional self-validation, core/stateless.go:65")],
    "consensus/ethash/ethash.go":[("P.feature","29-40","Optional self-validation, core/stateless.go:65")],
    "consensus/ethash/consensus.go":[("P.feature","95-97,522-527","Optional self-validation, core/stateless.go:65")],
    "eth/fetcher/tx_fetcher.go":[("D.sync","198-232","Despite name, constructor at 205 used by production wrapper at 199")],
})
CUTS["miner/miner_mev.go"].extend([("X.api","20-21,53-60,228-292")])
CUTS["cmd/utils/flags.go"].append(("X.api","1880-1882,2208-2210,2564"))
CUTS["p2p/peer.go"].append(("X.test","124,245-247"))
CUTS["core/blockchain.go"].extend([
    ("P.feature","2470,2697-2708,2761-2783,2834-2836"),
    ("X.target","2627-2628")])
CUTS["eth/handler.go"].append(("X.target","35,257-261,776-780"))


# Follow-up review after initial counts. Check mixed APIs by caller.
# Declarations alone, method receiver matches and interfaces are not proof.
VENDOR_PREFIXES=("common/bitutil/bitutil","common/prque/","crypto/blake2b/","crypto/bn256/",
                 "crypto/bls12381/","crypto/ecies/","graphql/graphiql.go","internal/jsre/deps",
                 "log/","metrics/","signer/rules/deps","internal/reexec")
BY_NAME.update({
    "core/txpool/locals/errors.go":"X.api",
    "core/types/builder/bid_error.go":"X.api",
    "triedb/generate.go":"X.dead",
})
REVIEW = {
    "accounts/accounts.go":[("X.wallet","216")],
    "accounts/errors.go":[("X.wallet","30,34")],
    "accounts/keystore/keystore.go":[("X.wallet","49")],
    "consensus/misc/eip4844/eip4844.go":[("X.api","217-219"),("X.dead","232-238")],
    "core/forkid/forkid.go":[("X.dead","128-137")],
    "core/rawdb/accessors_chain.go":[("X.dead","107-111,162-168,716-720"),
        ("X.api","413-432,560-579","Canonical RLP lookups used by accessors_indexes.go:189,276 and chain_iterator.go:127")],
    "core/rawdb/accessors_state.go":[("X.dead","71-79,97-101")],
    "core/rawdb/accessors_trie.go":[("X.dead","49-55,89-95,181-202,227-240")],
    "core/rawdb/chain_freezer.go":[("X.test","69,105,150,165-168,173-174","Manual trigger through database.go:78")],
    "core/rawdb/database.go":[("X.api","960-1015","Range delete for optional lookup indexes in accessors_indexes.go")],
    "core/rawdb/schema.go":[("X.tool","148-149,307-312,332-335,359-362")],
    "core/state/stateupdate.go":[("X.target","252-288")],
    "core/txpool/blobpool/blobpool.go":[("X.api","1481-1573","Engine client through eth/catalyst/api.go:574,642,653")],
    "core/txpool/legacypool/legacypool.go":[
        ("X.test","257,287,359,911-929,970-972","Init notification, detached add helpers and synchronous wait per L933-934")],
    "core/types/bloom9.go":[("X.api","163-165"),("X.dead","48-52,138-142")],
    "core/types/builder/bid.go":[("X.api","4,19-81,96-154,201-256,308-320",
        "Ingress argument types, decoding and outward params via miner/miner_mev.go. Retain producer's internal bid types")],
    "core/types/receipt.go":[("X.api","53-56"),("X.tool","417-432")],
    "core/types/transaction_signing.go":[("X.test","120-122")],
    "core/types/vote.go":[("X.tool","103-107")],
    "core/vm/errors.go":[("X.api","95-100","RPC interface check only. The VM wrapper is also returned to execution tracing")],
    "eth/downloader/queue.go":[("X.dead","244-269")],
    "eth/protocols/eth/dispatcher.go":[("X.test","67-69")],
    "eth/protocols/eth/receipt.go":[("X.dead","145-153")],
    "eth/protocols/eth/receipt68.go":[("X.dead","215-226")],
    "miner/bid_block_permission.go":[("X.api","295-312,329-340")],
    "miner/bid_simulator.go":[("X.api","325-335,744-871,932-957,962-985",
        "Sender checks and entry wrappers through miner_mev.go:137,169,181,199,217. Retain producer loop starting 874")],
    "miner/miner.go":[("X.dead","222-224")],
    "node/node.go":[("X.dead","764-771")],
    "p2p/discover/table.go":[("X.test","116,359-367,589-592","Only addFoundNode caller at v5_udp.go:282")],
    "p2p/discover/v5_udp.go":[("X.dead","237-263,266-277,317-327"),("X.test","281-283"),("X.api","286-288")],
    "p2p/enode/iter.go":[("X.dead","73-89")],
    "p2p/enode/node.go":[("X.dead","136-142,227-238,347-353")],
    "p2p/enode/nodedb.go":[("X.dead","420-425,428-433")],
    "p2p/enode/urlv4.go":[("X.dead","39-45")],
    "p2p/netutil/net.go":[("X.config","88-94"),("X.dead","225-235")],
    "trie/trie_reader.go":[("X.test","30,59-63")],
    "trie/iterator.go":[("X.api","604-723","Diff traversal through eth/api_debug.go:352"),
                        ("X.dead","21,725-*","Unused union, prefix and bounded iterators")],
    "trie/trie.go":[("X.dead","145-152,157-163,273-279")],
    "trie/secure_trie.go":[("X.dead","47-54")],
}

def role(f):
    p=f.path
    f.all(decide(f.key,p))
    if f.key=="A2":
        if p in RPC_SHARED:
            f.patch(RPC_SHARED[p])
        if p in CUTS:
            f.patch(CUTS[p])
        if p.startswith(VENDOR_PREFIXES):
            return f.all("X.vendor","Repository identifies these prefixes as vendored at build/update-license.go:66-78. "
                         "Conservatively omit each whole subtree, including local changes")
        if p.startswith("crypto/keccak/"):
            return f.all("X.vendor","Explicitly described as vendored and modified at crypto/keccak/README.md:1-3")
        if p=="crypto/secp256k1/curve.go":
            return f.all("X.vendor","Source attribution at L1-3,42-43. Keep local wrapper and binding separately")
        f.patch(REVIEW.get(p,[]))
        if p.startswith("core/systemcontracts/") and p.count("/")>1:
            f.note("Payload declarations for embedded assets. See core/systemcontracts/upgrade.go and the linked source pins")
        if p=="consensus/parlia/abi.go":
            f.note("Embedded JSON interface constants, lines 3 onward")
        if p.startswith("core/stateless/"):
            f.all("P.feature","Optional self-validation via core/blockchain.go:2773")
        if p not in RPC_SHARED:
            f.mark(r'(?:\bmetrics[.]|\btelemetry[.]|/metrics"|/internal/telemetry"|(?:Gauge|Timer|Meter|Counter)[.]|[Ss]panEnd\b)',
                   "P.instrument", only="DP")
            f.mark(r'(?:\b(?:bintrie|transitiontrie)[.]|/trie/(?:bintrie|transitiontrie)"|[.]IsUBT\()',
                   "X.target", only="DP")
    if f.key=="BG" and p=="light/verifier.go":
        f.all("X.other","Only the default trust level goes to core/vm/lightclient/v2/lightclient.go:181").cut("X.config","16")
    return f


def graph(base,table=None):
    # Filter both whole files and the import lines of mixed source files.
    # Unpruned paths remain available for comparison. No build is invoked.
    if table is None:
        table=goindex.index(base)
    from roles import File
    excluded=set()
    for path,item in table.items():
        k,p=path.split("/",1)
        if item["generated"] and not decide(k,p).startswith("X."):
            continue
        lines=(base/"tree"/path).read_text(encoding="utf-8",errors="replace").splitlines()
        f=role(File(k,p,lines,None))
        for name,alias,i in item["imports"]:
            if f.mask[i-1].startswith("X."):
                excluded.add((path,name))
    via,unknown=goindex.closure(table,["A2/cmd/geth"],omit=lambda p,path:(p,path) in excluded)
    return table,via,unknown


def golang(f,via):
    k,p=f.key,f.path
    package=k+"/"+p.rpartition("/")[0]
    role(f)
    if package not in via and any(s[0]!="X" for s in f.mask):
        f.all("X.dead","Outside retained Go import closure from cmd/geth")
    if any(s[0]!="X" for s in f.mask):
        parent=via[package]
        f.note(f"Reached via {parent[0]}:{parent[1]}" if parent else "Selected entry package")
    return f


def make_bsc(base):
    table,via,unknown=graph(base)
    need(not unknown,sorted(unknown))
    programs=system_programs.resolve(base)
    return lambda f: system_programs.classify(f,programs) if f.key in programs else golang(f,via)


if __name__=="__main__":
    import argparse,sys
    ap=argparse.ArgumentParser()
    ap.add_argument("--graph",required=True,type=Path)
    ap.add_argument("--out",type=Path)
    args=ap.parse_args()
    base=args.graph.resolve()
    t,v,u=graph(base)
    before,unresolved=goindex.closure(t,["A2/cmd/geth"])
    payload=json.dumps(dict(root="A2/cmd/geth",unfiltered=before,unresolved_before=sorted(unresolved),
              system_programs=system_programs.resolve(base),
              filtered=v,unresolved_after=sorted(u),errors={p:i["errors"] for p,i in t.items() if i["errors"]}),
              indent=2,sort_keys=True)+"\n"
    if args.out:
        args.out.write_text(payload,encoding="utf-8")
    else:
        sys.stdout.write(payload)
