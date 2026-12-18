"""MIT, Baljugalpi. Aleo mainnet validator and pinned snarkVM."""
import re
from syntax import rust
from roles import need

NODE={
    "snarkos/main.rs": [("X.tool","72,111-115,151-165")],
    "cli/src/commands/mod.rs":[("X.tool","16-23,28-29,35-45,59-60,66-71,74-75,82-84,86")],
    "cli/src/commands/start.rs":[
        ("X.config","138-433","CLI option declaration block"),
        ("X.target","18,42,49,62-65,125-135,515-517,623-626,649,657-666,671-763,773-891,902-907,919-924,949,"
                    "1074-1088,1123-1125,1295-1400","Development network, alternate node roles or non-mainnet input"),
        ("X.api","22,28,58,101-119,437-461,479-483,558-577,766-768,964-967,1015-1057,1091-1109,1114-1118,1143-1145",
                 "REST, authorization, history endpoint, display or client mode"),
        ("X.migration","1012,1162-1236","Storage format migration"),
        ("X.tool","914-917"),("P.history","580-603"),("D.run","497-501,511-514,637-646,926-934,945-946,952-961,996-1009,"
                    "1112,1121-1122,1126-1142,1146-1153,1239-1273,1277-1292,1434-1532"),
        ("P.instrument","487-489,1068-1071,1404-1430")],
    "cli/src/helpers/args.rs":[("X.tool","16,28,30,43-97"),("X.target","109-110")],
    "cli/src/helpers/mod.rs":[("X.tool","16-17,38,40-41")],
    "cli/src/lib.rs":[("X.tool","63-78")],
    "account/src/lib.rs":[("X.wallet","39-41,111-136,147-161"),("D.shared","44-46,54-56,91-109,138-145")],
    "node/src/lib.rs":[("X.api","29"),("X.other","37-44"),("P.history","35,79-93"),("X.test","223-225"),
                       ("X.monitor","230-298","Operator notification and upgrade message text")],
    "node/src/node.rs":[
        ("X.other","18-20,37,62-66,142-243"),("X.target","90-92,115-117,286-293"),
        ("X.api","23,74-77,100-103,246-283,348-377","Alternate UI, REST, display accessors"),
        ("P.history","78-79,89,104-105,127-131,413-418"),
        ("D.run","71-73,80-88,93-99,106-114,118-124,138-139")],
    "node/src/validator/mod.rs":[
        ("X.api","27,66,80-83,194,211-227,258-260,580-583","Server startup, field, accessor and stop"),
        ("P.history","84-86,118-140","Check prior history coverage on open. JSON history is optional"),
        ("X.target","95-98,162,184,208,489-562","L500-510 guard development transaction generation"),
        ("X.monitor","246")],
    "node/bft/src/bft.rs":[("X.api","201-221","Worker list views through Consensus")],
    "node/bft/src/primary.rs":[("X.api","471-491")],
    "node/bft/src/worker.rs":[("X.api","171-183","Preserve transmission_ids used for worker ping at L286")],
    "node/bft/src/helpers/ready.rs":[("X.api","85-109")],
    "node/bft/src/helpers/pending.rs":[("X.test","112-139")],
    "node/bft/src/helpers/storage.rs":[("X.test","516-527")],
    "node/consensus/src/lib.rs":[
        ("X.api","120,330-408,585-607,663-664,672,743-745",
         "List endpoints and local submission. See node/rest/src/routes.rs:992-1008,1841. Keep shared gossip and admission")],
    "node/consensus/src/transactions_queue.rs":[("X.api","106-108,147-153")],
    "node/cdn/src/blocks.rs":[("X.api","111-113,177-180","REST routes L810-813")],
    "node/network/src/lib.rs":[("X.build","41-43","Include of OUT_DIR build metadata"),("X.test","48-61"),
                               ("X.seed","64-69"),("X.target","70-77")],
    "node/network/src/noise.rs":[("X.other","194-198")],
    "node/network/src/peering.rs":[("X.other","417-428")],
    "node/router/src/lib.rs":[("X.api","260-262","REST routes L1384")],
    "node/router/src/outbound.rs":[("X.api","44-51","REST routes L1862")],
    "node/sync/src/ping.rs":[("X.other","131-133")],
    "node/sync/src/block_sync.rs":[("X.api","405-408,445-447,450-461","REST routes L835-856")],
    "utilities/src/node_data.rs":[("X.target","35,73-81,107-109"),("X.test","64-70"),("X.api","38-40,112-114"),
                                  ("X.migration","21,26,43-49")],
}

# Additional caller inspection after the first count. An identifier scan
# generated questions, not automatic exclusions. E.g. keep visit_bytes
# (trait dispatch), syncing and the validator-specific broadcast method.
NODE_REVIEW = {
    "cli/src/commands/start.rs":[("X.config","121-123")],
    "cli/src/helpers/fd_check.rs":[("X.dead","43-45")],
    "cli/src/helpers/logger.rs":[("X.tool","210-231,234-257","Developer command at developer/mod.rs:217 and welcome text")],
    "node/bft/src/helpers/dag.rs":[("X.test","80-82")],
    "node/bft/src/helpers/pending.rs":[("X.test","92-104")],
    "node/bft/src/helpers/storage.rs":[("X.test","790-797")],
    "node/bft/src/primary.rs":[("X.test","129-139")],
    "node/consensus/src/lib.rs":[("X.target","1177-1183","Development arm inside cfg_if. L1185 is production")],
    "node/network/src/node_type.rs":[("X.api","36-43"),("X.test","46-48")],
    "node/network/src/peering.rs":[("X.dead","360-362"),("X.test","370-372")],
    "node/router/src/helpers/cache.rs":[("X.dead","152-154")],
    "node/router/src/outbound.rs":[
        ("X.api","20,34,37-39,61-85",
         "REST routes 1837,2010 and alternate roles. Validators use propagate_to_validators at node/src/validator/router.rs:270,292")],
    "node/router/src/writing.rs":[("X.api","73-75","Only send_again wrapper, retain common send_inner")],
    "node/src/validator/router.rs":[("X.api","178-180","Display trait accessor only. Keep underlying get_sync_speed for BFT")],
    "node/sync/src/block_sync.rs":[("X.api","418-421","REST routes 824")],
    "node/sync/src/block_sync/sync_state.rs":[("X.api","110-117","Outward mode and height getters. Retain actual sync state")],
    "node/tcp/src/helpers/banned_peers.rs":[("X.test","51-58")],
    "node/tcp/src/protocols/handshake.rs":[("P.shared","109-119","Optional trait methods")],
    "node/tcp/src/tcp.rs":[("X.test","237-239"),("X.dead","242-249")],
    "utilities/src/callback_handle.rs":[("X.test","53-56")],
}

def os(f):
    p,n=f.path,f.name
    if p.startswith("scripts/"):
        return f.all("X.tool","Repository maintenance script")
    if p.startswith(("node/rest/","display/")):
        return f.all("X.api")
    if p.startswith("node/metrics/"):
        return f.all("X.monitor")
    if p.startswith("ledger-distribution/"):
        return f.all("X.other","Separate distribution service. Node CDN consumption is counted")
    if p.startswith(("node/src/client/","node/src/prover/","node/src/bootstrap_client/")) or p=="node/bft/ledger-service/src/prover.rs":
        return f.all("X.other","Alternative non-validator role")
    if p.startswith(("cli/src/commands/","cli/src/helpers/")) and p not in NODE and not p.endswith(
           ("/logger.rs","/log_writer.rs","/dynamic_format.rs","/log_fields.rs","/fd_check.rs")):
        return f.all("X.tool","Other command or developer helper")
    if p in ("utilities/src/locks/counted.rs",):
        return f.all("X.target","Non-default locktick instrumentation")
    if p=="node/bft/storage-service/src/memory.rs":
        return f.all("X.test","Test storage module per sibling lib.rs")
    if n in {"mock.rs","translucent.rs","samples.rs","virtual_clock.rs","test_fixture.rs","shuttle_test.rs"}:
        return f.all("X.test","Test helper feature or test-only module")
    if p.startswith(("cli/","snarkos/","node/src/node.rs")):
        role="P.boundary"
    elif p.startswith(("utilities/","account/","node/src/traits.rs")):
        role="P.shared"
    elif n in ("telemetry.rs","metrics.rs"):
        role="P.instrument"
    elif p=="node/src/checkpoints.rs":
        role="P.history"
    elif p.startswith(("node/sync/","node/cdn/","node/bft/src/sync/")):
        role="D.sync"
    elif p.startswith(("node/bft/events/","node/tcp/","node/network/","node/router/","node/src/validator/router.rs")):
        role="D.p2p"
    elif p.startswith("node/bft/ledger-service/"):
        role="D.ledger"
    elif p.startswith("node/bft/storage-service/"):
        role="D.store"
    elif p.startswith(("node/bft/","node/consensus/")):
        role="D.consensus"
    elif p.startswith("node/src/"):
        role="D.run"
    else:
        raise ValueError(p)
    f.all(role).patch(NODE.get(p,[])).patch(NODE_REVIEW.get(p,[]))
    if p=="node/src/node.rs":
        f.mark(r"Self::(?:Client|BootstrapClient|Prover)\b","X.other",only="DP")
    f.mark(r"^\s*(?:use |(?:pub )?mod )[^;]*(?:snarkos_node_rest|rest::Rest|JWT_SECRET)","X.api",only="DP")
    return rust(f)


VM={
    "vm/lib.rs":[("X.tool","29-32")],
    "parameters/src/lib.rs":[("X.target","36")],
    "parameters/src/macros.rs":[("X.test","403-412,435-443,471-477,525-533",
        "Test-only paste::item invocations inside Rust macro bodies")],
    "synthesizer/program/src/logic/instruction/operation/macros.rs":[
        ("X.test","93-110,148-165","Test-only paste invocations inside two operation arms")],
    "synthesizer/src/vm/finalize.rs":[("X.test","579-581","Test-helper override within a macro input")],
    "circuit/environment/src/lib.rs":[("X.target","40-41")],
    "circuit/network/src/lib.rs":[("X.target","22-23")],
    "console/network/src/lib.rs":[("X.target","63-65,82-84")],
    "console/network/src/consensus_heights.rs":[("X.config","161-191"),("X.target","193-256")],
    "ledger/src/lib.rs":[
        ("X.api","50,53,68,600-602","See snarkOS node/rest/src/routes.rs:496. Shared latest_block and latest_hash_and_height stay"),
        ("X.wallet","661-742","Account scans and transaction creation"),
        ("X.dead","548-550,572-574,616-633,656-658","Convenience getters without observed running callers"),
        ("P.history","495-498","Node checkpoints and optional REST backup share a path")],
    "ledger/src/advance.rs":[("X.other","86-206,331-346","Beacon candidate builder and local timestamp rule outside quorum role")],
    "ledger/src/get.rs":[
        ("X.api","21-24,89-101,145-158,211-225,245-279,287-315,369-399",
         "REST-only outer reads or helpers. Keep try_get_unconfirmed_transaction and get_header for peer paths"),
        ("X.dead","228-242,345-361","Optional convenience accessors")],
    "ledger/src/is_solution_limit_reached.rs":[("X.api","108-114",
        "REST L2057. Keep at_timestamp and is_solution_limit_reached used in admission")],
    "ledger/store/src/block/mod.rs":[
        ("X.api","1034-1040,1048-1162,1317-1356,1857-1859,1894-1901,2003-2005,2013-2018,2069-2081",
         "State-path construction and query wrappers. Keep get_block_transactions and state-root reads used at node load")],
    "ledger/store/src/program/finalize.rs":[
        ("P.history","647-1081","Validator checks against previous history state on open"),
        ("X.api","1084-1254,1504-1509","History endpoint reads and rejected-reason lookup. Keep get_program_history_range at L1064")],
    "ledger/store/src/transaction/mod.rs":[("X.api","201-242,500-541","Search forwarding for ledger/src/find.rs")],
    "ledger/store/src/transaction/deployment.rs":[("X.api","559-666,1620-1657","Matching search methods for ledger/src/find.rs")],
    "ledger/store/src/helpers/mod.rs":[("X.target","16")],
    "ledger/store/src/helpers/rocksdb/internal/mod.rs":[
        ("X.test","77-86,93-101,107-109,117-155,345-354,402-403",
         "DatabaseEntry::Test and temporary test handles. L123 parse recovery is inside this excluded arm"),
        ("P.history","242-288")],
    "utilities/src/storage.rs":[("X.test","35,44-51,70,96-100,151-158"),("X.target","29,56,66,141-148")],
    "synthesizer/src/vm/mod.rs":[
        ("X.wallet","19-20,22,69","Program authorization, deployment and execution entry points for transaction creation"),
        ("X.seed","331-470","Genesis creation. The selected role opens an existing genesis block")],
    "synthesizer/src/vm/helpers/history.rs":[("X.test","38"),("X.api","128-138","REST routes L1426")],
    "synthesizer/process/src/lib.rs":[("X.wallet","36,39,207-228,234-256"),("X.target","482-506")],
    "synthesizer/process/src/aleo_protocol_controls.rs":[("X.tool","197-212,223-270",
        "Input packing for cli/src/commands/developer/deployment_freeze.rs")],
    "synthesizer/process/src/deploy.rs":[("X.wallet","21-40","Keep load_deployment called by vm/mod.rs:223")],
    "synthesizer/process/src/stack/deploy.rs":[("X.wallet","25-89","Keep verification and sizing methods")],
    "synthesizer/process/src/stack/authorize.rs":[("X.wallet","31-143,245-339"),
        ("X.wallet","153-241","Cost simulation via process/src/cost.rs:175, no retained caller of that outer helper")],
    "synthesizer/process/src/trace/mod.rs":[
        ("X.wallet","32,172-298,374-468","Prepare client proofs. Preserve verification L302-367,472-509")],
    "synthesizer/process/src/trace/inclusion/mod.rs":[("X.wallet","16,18-22,36,47-50")],
    "synthesizer/process/src/trace/translation/mod.rs":[("X.wallet","19")],
    "synthesizer/process/src/trace/translation/assignment.rs":[
        ("X.wallet","37-*","Keep shared ID function called by stack/deploy.rs:465")],
}
VM_REVIEW = {
    "ledger/authority/src/lib.rs":[("X.other","67-76")],
    "ledger/block/src/lib.rs":[
        ("X.other","91-117","Beacon constructor referenced by an alternate block builder"),
        ("X.dead","443-455,555-557,562-574")],
    "ledger/block/src/header/merkle.rs":[("X.api","25-64","Outward state proofs. Preserve tree/root implementation")],
    "ledger/block/src/transaction/merkle.rs":[("X.api","28-99")],
    "ledger/block/src/transition/merkle.rs":[("X.api","31-59")],
    "ledger/block/src/transition/mod.rs":[("X.wallet","518-524,536-542")],
    "ledger/block/src/transition/output/mod.rs":[("X.wallet","181-187,198-246"),("X.dead","164-169")],
    "ledger/block/src/ratifications/mod.rs":[("X.dead","113-115,130-132")],
    "ledger/block/src/transactions/confirmed/mod.rs":[("X.dead","309-315")],
    "ledger/committee/src/lib.rs":[("X.seed","73-76")],
    "ledger/src/check_transaction_basic.rs":[("X.dead","30-36","Unused plural wrapper. Keep singular path and actual VM checks")],
    "ledger/src/helpers/mod.rs":[("X.dead","19-20")],
    "ledger/store/src/block/mod.rs":[("X.api","93-116,2144-2146"),("X.dead","1663-1665,1840-1842"),
                                      ("X.target","1466-1469,1876-1879")],
    "ledger/store/src/helpers/rocksdb/internal/mod.rs":[
        ("X.tool","242-271","Manual deletion via snarkOS cli/src/commands/clean.rs:146")],
    "ledger/store/src/helpers/rocksdb/internal/schema.rs":[
        ("X.migration","131-179","Legacy key rewrite and migration batch. Keep shared version validation and initialization")],
    "ledger/store/src/helpers/rocksdb/internal/map.rs":[
        ("X.api","579-605,653-678","Prefix and ceiling queries via program/finalize.rs:1085,1210,1212")],
    "ledger/store/src/helpers/traits/map.rs":[("X.api","195-211,251-264")],
    "ledger/store/src/program/finalize.rs":[
        ("X.api","493-504,1448-1454","Read entire mapping for REST routes L1224 or account queries"),
        ("X.dead","428-450,541-606,1419-1421,1426-1428,1486-1488,1512-1514")],
    "ledger/store/src/transaction/deployment.rs":[("X.dead","1597-1599,1603-1609")],
    "ledger/store/src/transaction/mod.rs":[("X.api","596-598"),("X.dead","403-416,564-566,585-587,607-611,688-706")],
    "ledger/store/src/transition/input.rs":[("X.dead","538-545")],
    "ledger/store/src/transition/output.rs":[("X.dead","573-579,643-655,710-716")],
    "ledger/store/src/transition/mod.rs":[("X.dead","400-410,418-420,509-521,529-531,541-553,561-563,570-572,580-582,592-594,597-599,602-604,635-637")],
    "circuit/environment/src/helpers/r1cs.rs":[("X.target","22-23")],
    "console/network/src/lib.rs":[("X.wallet","32-55,453,471,478-484,493-495,507-513")],
    "console/network/src/mainnet_v0.rs":[
        ("X.wallet","221-225,276-299,335-353,388-399","Client proof helpers. Preserve verifier access and shared stack functions")],
    "console/program/src/state_path/mod.rs":[("X.wallet","73-121")],
    "synthesizer/process/src/aleo_protocol_controls.rs":[("X.tool","216-219")],
    "synthesizer/process/src/cost.rs":[("X.wallet","88-155,160-178","Authorization-based estimates. Keep actual execution pricing")],
    "synthesizer/process/src/stack/authorization/mod.rs":[("X.wallet","166-209")],
    "synthesizer/program/src/logic/finalize_global_state/mod.rs":[("X.seed","36-55")],
}
for _op,_span in (("commit","195-202"),("deserialize","211-223"),("ecdsa_verify","315-322"),
                  ("hash","579-585"),("serialize","182-188"),("snark_verify","257-266")):
    VM_REVIEW["synthesizer/program/src/logic/instruction/operation/"+_op+".rs"]=[
        ("X.dead",_span,"Free-standing convenience wrapper. Keep the instruction and internal implementation")]

TESTFILE = re.compile(r"^(?:(?:test|tests)(?:_\w+)?|\w+_tests|test_helpers|fixture|shuttle_test)\.rs$")
TESTDIR = re.compile(r"(?:^|/)(?:test_helpers|test-helpers|testchain-generator)(?:/|$)")
OFFLINE={
    "synthesizer/src/vm/authorize.rs","synthesizer/src/vm/deploy.rs","synthesizer/src/vm/execute.rs",
    "synthesizer/process/src/authorize.rs","synthesizer/process/src/execute.rs",
    "synthesizer/process/src/trace/inclusion/prepare.rs","synthesizer/process/src/trace/inclusion/assignment.rs",
    "synthesizer/process/src/trace/inclusion/assignment_v0.rs","synthesizer/process/src/trace/translation/prepare.rs",
}

def vm(f):
    p,n=f.path,f.name
    if p=="synthesizer/program/src/resources/credits.aleo":
        return f.all("D.vm","Embedded program read in synthesizer/program/src/lib.rs:339")
    if p=="parameters/src/aleo_protocol_controls/aleo_protocol_controls.aleo":
        return f.all("X.generated","Header L1-10 and sibling build.sh L29-36. Source in leo/src/main.leo")
    if p=="parameters/src/aleo_protocol_controls/leo/src/main.leo":
        return f.all("D.vm","Source of embedded controls program. See parameters/src/lib.rs:39 and build.sh L29-36")
    if n in ("optional_vec.rs","print_merkle_tree.rs","snapshot.rs") and p in (
          "algorithms/src/r1cs/optional_vec.rs","console/collections/src/merkle_tree/helpers/print_merkle_tree.rs",
          "circuit/environment/src/helpers/snapshot.rs"):
        return f.all("X.test","Parent module gates this helper to tests")
    if p.startswith(("parameters/src/testnet/","wasm/","algorithms/cuda/","ledger/store/src/helpers/memory/")) or n in (
            "testnet_circuit.rs","testnet_v0.rs"):
        return f.all("X.target","Alternate network, accelerator, browser or non-persistent target")
    if p.startswith(("vm/file/","vm/package/","scripts/")):
        return f.all("X.tool")
    if p.startswith("utilities/derives/"):
        return f.all("X.build","Procedural macro expansion at build time")
    if p.startswith("ledger/query/") or p in ("ledger/src/find.rs","ledger/src/iterators.rs"):
        return f.all("X.api","Client query, transaction-construction view or outward lookup wrappers")
    if p=="ledger/src/helpers/supply.rs":
        return f.all("X.dead","Exported helper with no observed runtime caller")
    if p=="metrics/src/lib.rs":
        return f.all("X.monitor")
    if p in OFFLINE:
        return f.all("X.wallet","Transaction construction or client proof preparation")
    if "/ahp/prover/" in p:
        return f.all("X.other","Prover-side round implementation")
    if p.startswith("ledger/"):
        role="D.ledger"
        if p.startswith("ledger/puzzle/"):
            role="P.shared"
        elif p.startswith("ledger/store/"):
            role="D.store" if "/helpers/rocksdb/" in p else "P.shared"
        elif p.startswith(("ledger/narwhal/","ledger/committee/")):
            role="D.consensus"
        elif p.startswith("ledger/src/check_"):
            role="D.validate"
        elif p.startswith("ledger/src/") and n in ("contains.rs","get.rs"):
            role="P.shared"
    elif p.startswith("synthesizer/"):
        role="P.shared"
        if "/src/verify" in p or p.endswith("vm/verify.rs"):
            role="D.validate"
        elif p in ("synthesizer/src/vm/finalize.rs","synthesizer/src/vm/mod.rs",
                   "synthesizer/process/src/finalize.rs") or "/logic/instruction/operation/" in p:
            role="D.vm"
    elif p.startswith(("algorithms/","console/","circuit/","fields/","curves/","utilities/","vm/","parameters/")):
        role="P.shared"
    else:
        raise ValueError(p)
    if p.startswith(("fields/src/adx/","fields/src/ifma/")):
        role="P.platform"
    f.all(role).patch(VM.get(p,[])).patch(VM_REVIEW.get(p,[]))
    return rust(f)


def aleo(f):
    if TESTFILE.match(f.name) or TESTDIR.search(f.path):
        return f.all("X.test","Test suite or test support module")
    need(f.key in ("AV","A1"),f.key)
    return (vm if f.key=="AV" else os)(f)
