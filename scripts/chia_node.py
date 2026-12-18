"""MIT, Baljugalpi. Chia full node Python, including same-process and peer interfaces."""
from pathlib import Path
import ast
import json
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from roles import File,need
from pyindex import module,index,closure

# Relative to chia/. A handler is classified by its consumers. In particular,
# the production peer protocol is in full_node_api, separate from the RPC service.
FN={
    "D.run":"start_full_node full_node sqlite_stores",
    "D.p2p":"full_node_api tx_processing_queue",
    "D.store":"coin_store block_store",
    "D.sync":"check_fork_next_block sync_store weight_proof full_block_utils full_node_store",
    "D.validate":"mempool mempool_manager pending_tx_cache eligible_coin_spends hard_fork_utils",
    "P.shared":"full_node_service store_protocols block_archive_protocol",
    "X.api":"bitcoin_fee_estimator explorer_store_protocol fee_estimate_store fee_estimation fee_estimator "
            "fee_estimator_constants fee_estimator_interface fee_history fee_tracker full_node_rpc_api "
            "hint_management hint_store subscriptions",
}
FILES={"full_node."+s:c for c,lines in FN.items() for s in lines.split()}
FILES.update({
    "apis.farmer_stub":"P.role",
    "apis.harvester_stub":"X.other",
    "apis.solver_stub":"X.other",
    "apis.timelord_stub":"P.role",
    "apis.wallet_stub":"X.wallet",
    "protocols.harvester_protocol":"X.other",
    "protocols.solver_protocol":"X.other",
    "protocols.farmer_protocol":"P.role",
    "protocols.timelord_protocol":"P.role",
    "protocols.wallet_protocol":"X.wallet",
    "protocols.fee_estimate":"X.api",
    "service.start_service":"D.run",
    "server.upnp":"P.role",
    "server.chia_policy":"P.platform",
    "server.introducer_peers":"X.other",
    "server.ssl_context":"P.shared",
    "server.resolve_peer_info":"P.boundary",
    "util.profiler":"X.bench",
    "util.task_timing":"X.bench",
    "util.chia_logging":"P.instrument",
    "util.default_root":"P.boundary",
    "util.config":"X.config",
    "util.json_util":"X.api",
    "util.ws_message":"X.api",
    "util.db_wrapper":"D.store",
    "util.db_version":"P.shared",
    "util.db_synchronous":"X.config",
    "util.streamable":"P.shared",
    "consensus.default_constants":"X.config",
    "consensus.constants":"P.boundary",
    "consensus.block_creation":"P.role",
    "consensus.stub_mmr_manager":"P.feature",
    "consensus.block_store_protocol":"D.store",
    "consensus.coin_store_protocol":"D.store",
    "consensus.blockchain":"D.ledger",
    "consensus.blockchain_mmr":"D.ledger",
    "consensus.mmr":"D.ledger",
    "consensus.block_record":"D.ledger",
    "consensus.block_height_map":"D.store",
    "consensus.augmented_chain":"D.ledger",
    "consensus.block_rewards":"D.consensus",
    "consensus.deficit":"D.consensus",
    "consensus.difficulty_adjustment":"D.consensus",
    "consensus.pot_iterations":"D.consensus",
    "consensus.pos_quality":"D.consensus",
    "types.blockchain_format.program":"P.shared",
    "types.blockchain_format.proof_of_space":"D.validate",
    "types.blockchain_format.vdf":"D.validate",
})
CUTS={
    "full_node.start_full_node":[
        ("X.api","17,39,57-59,73-74","Service is constructed with FullNodeAPI even when RPC is off"),
        ("X.target","83"),("X.bench","27,99-101"),
        ("P.boundary","25-26,41,44-48,81-82,84,97,102-111"),("P.instrument","24,85")],
    "full_node.full_node_service":[("X.api","5")],
    "service.start_service":[
        ("X.api","17,38,40,42,63-65,77-78,80,83,85,94,136,201-202,226-239,255-257,264-266"),
        ("X.wallet","99-101"),("P.shared","47,51"),("X.test","105-106")],
    "full_node.full_node":[
        ("X.api","68,72,82-84,153,155-156,160-165,183,189,197-198,219,250,379-380,406,465-467,499-536,"
                 "621-623,810-813,826-835,1035-1036,1077-1085,1091-1092,1096,1288,"
                 "1521-1526,1592-1664,1714-1715,1896-1897,1947,1969,2056,2091-2096,2163,2165-2166,2209,"
                 "2227-2247,2505-2537,2851-2859,3192,3218-3320",
         "Keep broadcast to full peers at 3203-3216. Drop wallet subscription, hint indexing, daemon and UI paths"),
        ("X.test","200,3195-3196"),("X.bench","106,324-335,2359,2491-2494"),
        ("P.role","909-964,1086-1087,1971-1985,1987-2055,2208,3604-3725"),
        ("D.shared","65,208,273,305,479-482","Hint store forwards the unspent-lineage lookup for the mempool")],
    "full_node.full_node_api":[
        ("P.role","953-1421,1814-1839"),
        ("X.wallet","4,8-9,12,16-17,24,26,29,31,39,42,44,52-54,56,59,64-72,76,80,98-125,203,209,"
                    "1423-1812,1906-2295",
         "Leave compact proof handling and is_trusted. The latter is called from line 1895"),
        ("D.p2p","34,936-950","BIP158 also filters peer-to-peer mempool requests")],
    "full_node.hint_store":[
        ("P.shared","1,3,6,8,10,13-15,22-24,35,41-47,54"),
        ("D.shared","230-231","Forwards to coin_store.py:797-820. No client query or hint index needed")],
    "full_node.explorer_store_protocol":[("P.shared","1,85","Interface member used at full_node.py:305")],
    "full_node.coin_store":[
        ("X.api","76,124-127,239-251,369-447,452-702","Client-only lookups and parent-index check"),
        ("X.dead","154-161"),
        ("D.shared","75,120-121,129-150,253-314,449-450,797-820",
         "Fallback and specialized indexes for mempool. Consensus uses get_coin_records and per-height reads at consensus/blockchain.py:426,985-986")],
    "full_node.block_store":[
        ("X.api","247-260,490-510,577-601"),("X.dead","396-423"),
        ("D.shared","425-450","Read by both wallet and consensus/blockchain.py:974")],
    "full_node.block_archive_protocol":[("X.api","17-19,27-29")],
    "full_node.full_block_utils":[("X.wallet","331-402")],
    "full_node.sync_store":[("X.api","56-57","Header-seen check for UI refresh only")],
    "full_node.mempool":[
        ("X.api","38,186,228-283,384-401,421-426,535-541",
         "Per-client filters and fee estimation samples. Keep the fee limits used to admit transactions")],
    "full_node.mempool_manager":[
        ("X.api","32,35,404,1010-1011,1014,1054-1061,1078-1080,1098,1115,1168-1181,1187-1196",
         "Fee estimator reports to full_node_api.py:2028 and full_node_rpc_api.py:1153,1161")],
    "full_node.fee_estimation":[("D.shared","1,3,7,9-11,31-45","MempoolInfo governs operation. See mempool.py:351,437")],
    "apis":[("X.wallet","10,20"),("X.other","5,7,15,17")],
    "apis.stub_protocol_registry":[("X.wallet","9,15"),("X.other","5,7,19-20")],
    "apis.full_node_stub":[("X.wallet","13,276-*"),("P.role","214-255")],
    "apis.farmer_stub":[("X.other","9-18,39-49,61-*")],
    "protocols.farmer_protocol":[("X.other","91-100")],
    "protocols.protocol_message_types":[
        ("X.other","12-17,24,91-101,142-150"),("X.wallet","63-81,103-117,123-139"),("X.test","88")],
    "protocols.protocol_state_machine":[("X.wallet","37-39,43-48,50-56")],
    "protocols.shared_protocol":[("X.wallet","17,81"),("X.other","13,18-19,77,82-83")],
}

CUTS.update({
    "protocols.protocol_message_type_to_node_type":[
        ("X.other","14-31,37-38,135"),("X.wallet","81-126"),("X.test","133")],
    "server.rate_limit_numbers":[("X.config","35-40,66-205","Limit table only. Keep negotiation")],
    "server.rate_limits_v3":[("X.config","34-75,79")],
    "server.node_discovery":[("X.target","40-42"),("X.wallet","678-696")],
    "server.server":[
        ("X.other","35,74-81,133,169-186,196-206,237,380-381,778-779",
         "Full node uses public certificate paths. Keep peer verification and P2P startup"),
        ("X.wallet","785-786"),("P.role","787-788,798")],
    "server.ws_connection":[("X.other","294-305"),("P.role","316-326")],
    "server.ssl_context":[("X.other","14-25")],
    "ssl.ssl_check":[
        ("X.config","12-13,21-60"),("X.tool","9,65-89,133-*"),
        ("P.boundary","92-130","Invoked for transport in server/server.py:64,94")],
    "util.config":[
        ("P.boundary","1,45-59,90-218,258-278",
         "Reading configuration and selecting a multiprocessing method can support startup. Exclude defaults, editing and provisioning")],
    "util.chia_logging":[("X.api","194-220")],
    "util.bech32m":[("X.dead","55-56,71-86,117-123")],
    "util.streamable":[
        ("X.api","98,141,174-282,787-793","Drop the dictionary conversion path. recurse_jsonify is also used by str and repr"),
        ("P.instrument","325-367,781-785")],
    "types.blockchain_format.proof_of_space":[("X.other","346-380","Plot/key construction, outside verifier")],
    "consensus.condition_tools":[
        ("X.dead","10-11,13,19-53,126-180",
         "Only pkm_pairs imported by the full node at full_node.py:50,2432. No Program interpreter calls on this route")],
})
CUTS["protocols.protocol_state_machine"].append(("X.wallet","15-17"))
CUTS["service.start_service"].append(("X.other","95,121"))
CUTS["protocols.shared_protocol"].append(("X.wallet","34,46,64,68-70"))
FILES["ssl.create_ssl"]="X.tool"

# Second check on callers of storage, utility and service methods.
FILES["util.db_synchronous"]="P.boundary"
CUTS.update({
    "full_node.full_node_store":[("X.api","377-383,886-899","RPC consumers at full_node_rpc_api.py:642,377")],
    "full_node.weight_proof":[("X.dead","572-605,1628-1632")],
    "full_node.sqlite_stores":[("P.instrument","35,37-41")],
    "consensus.find_fork_point":[("X.dead","10-56")],
    "consensus.mmr":[("X.dead","80-90,191-196,201-339","Keep root updates, copy and rollback")],
    "types.fee_rate":[("X.api","31-38")],
    "types.blockchain_format.coin":[("X.dead","12-13")],
    "server.resolve_peer_info":[("X.tool","32-48")],
    "server.signal_handlers":[("X.dead","110-120")],
    "util.db_version":[("X.tool","27-30")],
    "util.db_wrapper":[
        ("X.test","101-103"),("P.instrument","118,124-125,134,147-153,207,243-246,266,297-300,316,332-333")],
    "util.default_root":[("X.config","6"),("X.wallet","8"),("X.test","10")],
    "util.casts":[("X.dead","5-9")],
    "util.network":[("X.tool","23-28")],
    "util.errors":[("X.wallet","249-340"),("X.tool","7,348-*")],
})
CUTS["types.blockchain_format.proof_of_space"].append(("X.other","21-55"))
CUTS["server.server"].extend([("X.dead","688-695"),("X.test","811-812")])
CUTS["service.start_service"].extend([("X.api","267"),("X.dead","271-272")])
CUTS["server.ws_connection"].extend([("X.api","1044-1045,1071-1072"),("X.dead","1047-1052")])
CUTS["full_node.block_store"].extend([("X.api","36-38"),("X.dead","262-294")])
CUTS["full_node.full_block_utils"].append(("X.dead","199-206,271-328"))
CUTS["full_node.mempool"].extend([("X.api","95"),("P.role","556-*")])
CUTS["full_node.mempool_manager"].extend([("X.dead","471-482,1244-1245"),("P.role","484-508")])
CUTS["full_node.full_node"].extend([
    ("X.test","969-970"),("P.shared","218,1268,3569-3573","Keep cache read on weight-proof path"),
    ("X.dead","3575-3602","No live reference to the separate cache writer"),
    ("X.test","3087","Test-only override argument. L3094 also contains the normal synchronization guard"),
    ("D.run","589-619","set_server is called indirectly via getattr in service/start_service.py:126-128")])

# Follow-up pass on serialization, test switches and detached helpers.
CUTS["full_node.full_node_api"].append(("X.test","388"))
CUTS["apis.full_node_stub"].append(("X.test","79"))
CUTS["util.streamable"].append(("X.dead","817-826"))
CUTS["server.signal_handlers"].append(("X.dead","27-33,52-84","Only used via disconnected asynchronous setup method"))
CUTS.update({
    "server.address_manager":[("X.dead","65-77,125-131","Legacy string format. Retain actual peer storage")],
    "types.mempool_item":[("X.api","4,11,99-121",
        "JSON rendering and its additions/removals views. Keep to_spend_bundle for mempool_manager.py:974,1157,1203")],
    "util.task_pipeline":[("X.dead","56-58")],
    "util.lru_cache":[("X.dead","37-38,58-59,153-155")],
})

# Handwritten client/ancillary declarations above can also make an import
# exclusively client/ancillary. Exclude it only when every use is excluded.
def refine(f,tree):
    refs={}
    aliases={}
    imported=[]
    for item in ast.walk(tree):
        if isinstance(item,ast.Name) and isinstance(item.ctx,ast.Load):
            refs.setdefault(item.id,[]).append(item.lineno)
        elif isinstance(item,(ast.ImportFrom,ast.Import)):
            imported.append(item)
        elif isinstance(item,ast.If) and isinstance(item.test,ast.Name) and item.test.id=="TYPE_CHECKING":
            f.span("X.build",item.lineno,item.end_lineno,"Static type-check-only suite")
    for it in imported:
        per={}
        for a in it.names:
            name=a.asname or a.name.split(".")[0]
            uses=[f.mask[i-1] for i in refs.get(name,[])]
            if not uses or any(not role.startswith("X.") for role in uses):
                reason=None
            else:
                reason=sorted(set(uses))[0]
            per.setdefault(a.lineno,[]).append(reason)
            aliases[(a.lineno,name)]=reason
        flat=[c for group in per.values() for c in group]
        if all(flat):
            for row in range(it.lineno,it.end_lineno+1):
                if not f.mask[row-1].startswith("X."):
                    f.span(flat[0],row)
        else:
            for row,roles in per.items():
                if all(roles) and row!=it.lineno and not f.mask[row-1].startswith("X."):
                    f.span(roles[0],row)
    return aliases


def reason(p):
    if p in FILES:
        return FILES[p]
    first=p.split(".")[0]
    if first=="rpc":
        return "X.api"
    if first=="wallet":
        return "X.wallet"
    if first=="simulator":
        return "X.test"
    if first=="cmds":
        return "X.tool"
    if first=="consensus":
        return "D.validate"
    if first in ("server","protocols"):
        return "D.p2p"
    if first=="apis":
        return "P.bridge"
    if first=="types":
        return "D.ledger"
    if first in ("util","ssl","full_node"):
        return "P.shared"
    return "X.other"


def python_file(f):
    p=module(f.path).removeprefix("chia.")
    if p=="chia":
        f.all("P.shared")
    else:
        f.all(reason(p))
    f.patch(CUTS.get(p,[]))
    if not any(r[0]!="X" for r in f.mask):
        return {}
    return refine(f,ast.parse("\n".join(f.text)+"\n"))


def graph(base):
    t=index(base)
    masks={}
    aliases={}
    unfiltered=closure(t)
    for name in unfiltered["via"]:
        d=t[name]
        if d["key"]!="C2":
            continue
        path=d["path"]
        text=(base/"tree"/d["key"]/path).read_text("utf-8").split("\n")
        if text and text[-1]=="":
            text.pop()
        f=File(d["key"],path,text,None)
        aliases[name]=python_file(f)
        masks[name]=f.mask
    def accept(mod,line,where,symbol):
        if mod not in masks:
            return True
        if masks[mod][line-1][0]=="X":
            return False
        # Shared import line, excluded symbol.
        local=next(a for w,s,a,i in t[mod]["imports"] if (w,s,i)==(where,symbol,line))
        return not aliases[mod].get((line,local))
    filtered=closure(t,accept)
    need(not filtered["unresolved"],filtered["unresolved"])
    return dict(unfiltered=unfiltered,filtered=filtered)


def node(f,via):
    if f.lang!="Python":
        f.all("X.tool")
        return
    name=module(f.path)
    if name not in via:
        r=reason(name.removeprefix("chia."))
        f.all(r if r.startswith("X.") else "X.dead","Outside retained Python import closure from full_node/start_full_node.py")
        return
    python_file(f)
    parent=via[name]
    f.note(f"Import path via {parent[0]}:{parent[1]}" if parent else "Entry or enclosing package from pyproject.toml:23")


if __name__=="__main__":
    import sys
    data=graph(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(data,sort_keys=True,indent=2)+"\n",encoding="utf-8")
