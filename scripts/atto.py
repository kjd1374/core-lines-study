"""MIT, Baljugalpi. Atto direct-signing voter, live profile, with peer catch-up."""
from roles import need

# Line numbers refer to the frozen node. Whole-file rules are overridden only
# where a different role has evidence in the same physical source.
NODE_CUTS = {
    "NetworkMessage": [
        ("X.api","27","Only TransactionPublicationController:274 creates REST input. Compare NodeConnectionManager:134")],
    "TransactionPrioritizer": [
        ("X.api","90","REST arm only. Peer source and shared processing at 91-93"),
        ("P.instrument","44-58,148-150","Priority gauges. See 47,55")],
    "TransactionQueue":[("P.instrument","101-104,156"),
                        ("X.test","106-110,158-160","Called by TransactionPrioritizer.clear:153")],
    "VoteQueue":[("X.test","59-64","VotePrioritizer:67,188 and VotePrioritizerTest:105-106")],
    "VotePrioritizer":[("X.test","67-69","Only tests use these sizes. See VotePrioritizerTest:105-106")],
    "VoteService":[("X.test","51","Only VoteServiceTest consumes this accessor")],
    "VoteCleaner":[("X.test","55","Only tests use the getter. See VoteCleanerTest:45,72")],
    "VoteTimestampRecorder":[("X.test","36","VoteTimestampRecorderTest:64,98")],
    "VoteWeighter":[("X.api","109","Only production caller at VoteWeightController:41"),
                    ("X.monitor","151","VoteWeightInfoContributor:12"),
                    ("D.consensus","46-56,162-198","Keep initialization and online-weight calculation")],
    "VoteRepository":[("P.history","4,6,10,17-26,44-74,81-84","VoteNetworkProvider:117, VoteKeeper:73")],
    "Guardian":[("X.test","134","GuardianTest:227,241,257")],
    "GapSession":[("X.test","54","GapSessionTest:58. Retain remainingResponseCount for GapDiscoverer:143")],
    "ChallengeStore":[("X.dead","37-39","No retained clearer found")],
    "DuplicateDetector":[("X.test","23-25","Only called by queue and priority resets")],
    "DiscoveryQueue":[("X.test","90-96","Only reset call at DiscoveryPersistenceWorker:40"),
                      ("P.instrument","98,102","DiscoveryMetrics:56,66")],
    "BootstrapController":[("P.instrument","39-52,55-59,142,168")],
    "BootstrapLoadMonitor":[("P.instrument","15-19,28-34,80,93,106-107")],
    "GapDiscoverer":[("P.instrument","52-56,92")],
    "SendDiscoverer":[("P.instrument","42-46,116")],
    "Election":[("P.instrument","61-69"),("X.monitor","71-74","ElectionInfoContributor:13")],
    "ElectionProcessor":[("P.instrument","50-69,115,117-121"),
                         ("D.consensus","106-112,116","getBufferSize also controls draining at 109")],
    "MeteredAttoSigner":[("X.other","5,51-54,69-72","No retained signing of blocks or arbitrary messages")],
    "Application": [("X.monitor", "7,16-18", "Separate health command")],
    "ApplicationConfiguration": [
        ("X.api", "5-7,19,52-71", "OpenAPI metadata only"),
        ("X.build", "3,9-12,16,23-25,74-84", "Native-image reflection hints for metrics")],
    "NodeConfiguration": [("P.role","35,37,42-44","Remote, forced and historical alternatives")],
    "SignatureConfiguration": [
        ("X.other","23-25,38","Remote signer branch outside local profile"),
        ("P.role","29-35","Fallback for a node without a configured voter key"),
        ("P.instrument","20,40","Metered delegation to the local signer")],
    "DiscoveryProperties": [("X.config","5-6,8-9,11-14","Property bindings and defaults"),
                            ("D.run","16-32","Live queue size and batch checks")],
    "Account": [("X.api","3,7,11,45-57","toAttoAccount is consumed by AccountController")],
    "AccountRepository": [
        ("X.monitor","41-42","sumHeight is used by AccountMetricProvider"),
        ("X.api","44-46","Only AccountController:186 calls the top-100 query"),
        ("X.test","147-150","Repository reset in CucumberConfiguration:61"),
        ("D.store","153-175","Shared by TransactionValidationManager:37, LastDiscoverer:75 and UncheckedTransactionProcessor:98")],
    "AccountService": [
        ("X.api","4,7-9,13-15,19,27,29,31,108-158,187-190",
         "History projection for AccountEntryController:101,147 only. Peer streams read transaction and vote instead"),
        ("D.ledger","160-186,191-195","Atomic account changes and event publication")],
    "TransactionConfiguration": [
        ("X.seed","3-5,7,10,14,42,57-58,119-147","New-network fallback only. LIVE provides genesis at application-live.yaml:12"),
        ("D.store","61-117","Check network and initialize committed state from the existing chain")],
    "TransactionRepository": [
        ("X.api","48-53","findAsc for TransactionController:172"),
        ("P.history","55-62","findDesc for TransactionNetworkProvider:78, a peer protocol")],
    "Receivable": [("X.api","10,34-45","Only ReceivableController:121 needs this direction"),
                   ("D.ledger","48-59","Reverse mapping used by TransactionService")],
    "ReceivableRepository": [
        ("X.api","3,31-39,54-78,161-169","Descending amount queries for the receivables API"),
        ("X.test","171-174","Reset from the test harness")],
    "VoteNetworkProvider": [
        ("P.history","4,17-22,25-26,28,33,40,43,45,91-135","Historical peer stream and cancellation, distinct from voter get"),
        ("D.consensus","51-89","Vote responses by a voter")],
    "AttoRepository": [("X.test","9-11","Reset contract consumed by CucumberConfiguration:61")],
}

# Keep clear() where a production shutdown path uses it (NetworkProcessor,
# NodeConnectionManager and ElectionVoter). The other listed reset methods
# have a test harness consumer and no required path found in production.
RESETS = {
    "DependencyDiscoverer":"120-123", "DiscoveryPersistenceWorker":"36-43",
    "GapDiscoverer":"122-124", "LastDiscoverer":"51-53", "SendDiscoverer":"138-140",
    "Election":"262-270", "ExpectedResponses":"59-61", "Guardian":"152-158",
    "PeerBans":"50-52", "TransactionRebroadcaster":"84-87", "TransactionPrioritizer":"152-156",
    "VoteCleaner":"63-66", "VoteNetworkProvider":"47-49", "VoteRebroadcaster":"144-147",
    "VoteService":"39-44", "VoteKeeper":"121-123", "VotePrioritizer":"187-193",
    "VoteWeighter":"58-60",
}
API = set("""AccountController AccountEntryController AccountEntry AccountEntryRepository AccountEntryService ReceivableController TransactionController
TransactionPublicationController VoteWeightController InstantController GlobalRequestInterceptor
PendingTransactionRegistry ApplicationProperties""".split())
HIST = set("""TransactionNetworkProvider VoteKeeper FinalVoteRecorder BootstrapHeadBroadcaster""".split())


def node(f):
    p = f.path
    if p.startswith("src/test/"):
        return f.all("X.test")
    if p.startswith("src/benchmark/"):
        return f.all("X.bench")
    if "/db/migration/" in p:
        return f.all("X.migration")
    if not p.startswith("src/main/kotlin/cash/atto/"):
        return None
    stem = f.name[:-3]
    if "/protocol/" in p:
        return f.all("D.p2p", "Internal protocol, including stream requests consumed during catch-up")
    if stem=="CacheSupport":
        return f.all("X.test","Harness type in CucumberConfiguration:33,66-67. Keep production init and stop methods")
    if stem in API:
        return f.all("X.api", "Client adapter or dedicated support. No required peer consumer found")
    if stem.endswith(("InfoContributor", "MetricProvider", "HealthIndicator")) or stem == "HealthCheckCommand":
        return f.all("X.monitor")
    if stem in {"RemoteSignerHttpTransport", "NettyRemoteSigner"}:
        return f.all("X.other","Remote signing transport is optional for a direct-key voter")
    if stem.endswith("Properties") and stem != "DiscoveryProperties":
        return f.all("X.config","Declarative settings. Executable initialization is classified separately")
    if stem in HIST:
        f.all("P.history","Additional historical persistence or peer service enabled by node role")
    elif stem in {"DiscoveryMetrics","ElectionPersistenceMetrics","MeteredAttoSigner"}:
        f.all("P.instrument","Meter collection coupled to an active processor or signer")
    elif stem in {"DiscoveryProperties","NodeConfiguration","ApplicationConfiguration","Application",
                  "SignatureConfiguration","DemandDrivenWorker","Event","TransactionConfiguration"}:
        f.all("D.run")
    elif stem == "BootstrapController":
        f.all("D.sync","Scheduled control of sync work. No client endpoints")
    elif "/bootstrap/" in p:
        f.all("D.sync")
    elif "/network/" in p or stem == "JvmAddressResolverGroup":
        f.all("D.p2p")
    elif "/validation/" in p:
        f.all("D.validate")
    elif "Repository" in stem or "/convertion/" in p or stem == "LedgerTransaction":
        f.all("D.store")
    elif "/vote/" in p or "/election/" in p:
        f.all("D.consensus")
    elif any(x in p for x in ("/account/", "/transaction/", "/receivable/")):
        f.all("D.ledger")
    elif stem=="DuplicateDetector":
        f.all("D.shared")
    else:
        raise ValueError("Review Atto file " + p)
    f.patch(NODE_CUTS.get(stem, []))
    if stem in RESETS:
        f.cut("X.test",RESETS[stem],"CucumberConfiguration.kt:33-34,53,61,66 resets caches between scenarios")
    # Distinguish mandatory work from optional meter reporting within it.
    f.mark(r"(?i)(micrometer|meterRegistry|\.counter\(|\.timer\(|\.gauge\(|\bmetrics\.|persistenceMetrics|\.recordMetric|\.increment\(\)|\.recordMetrics)", "P.instrument", only="D")
    f.mark(r"^import .*\.(?:CacheSupport|AttoRepository)$|^\s+AttoRepository[, {]", "X.test", only="DP")
    return f

# The build brings in :commons-core, :commons-node, :commons-worker and
# :commons-spring-boot-starter at 8.0.0. A declared dependency alone is
# insufficient. Match the common/JVM source sets and inspect actual importers.
UNUSED_CORE = {
    "AttoAccount":"X.api", "AttoAccountEntry":"X.api", "AttoJson":"X.api",
    "AttoMnemonic":"X.wallet", "AttoMnemonicDictionary":"X.wallet", "AttoSeed":"X.wallet",
    "AttoKeyIndex":"X.wallet", "AttoJob":"X.dead", "AttoSocketAddress":"X.dead",
    "AttoVoterWeight":"X.api", "AttoJvmExtensions":"X.dead",
    "AttoMnemonic.jvm":"X.wallet", "AttoPrivateKey.jvm":"X.wallet", "AttoSeed.jvm":"X.wallet",
    "AttoPublicKey.jvm":"X.api", "AttoTransaction.jvm":"X.api", "AttoVote.jvm":"X.api",
    "JsExportForJs":"X.build", "JsExportForJs.jvm":"X.build",
}
SHARED = set("""AttoAlgorithm AttoAmount AttoBlock AttoBufferExtensions AttoChallenge AttoHash AttoHasher
AttoHeight AttoInstant AttoNetwork AttoPrivateKey AttoPublicKey AttoReceivable AttoSerializable
AttoSignature AttoSigner AttoTransaction AttoValidation AttoVersion AttoVote AttoWork AttoWorkTarget
Extensions AttoHasher.jvm AttoInstant.jvm AttoSignature.jvm AttoSigner.jvm""".split())
POSSIBLE = {"AttoAddress":"P.shared", "Base32":"P.shared", "SecureRandom":"P.shared",
            "SecureRandom.jvm":"P.shared", "Extensions.jvm":"P.bridge"}
CORE_CUTS = {
    "AttoAddress":[("X.dead","7-9,12,84-87,101-105,118-119,123-127,133-139,154-*",
                    "Unused path and byte-array helpers and compatibility forwarders"),
                   ("D.shared","35-44,89-98","Constructed by the block types")],
    "AttoAmount":[("X.api","22-31,62-114,117-130","Human unit conversion outside raw ledger arithmetic"),
                  ("P.shared","154-165","Number and text constructors")],
    "AttoBlock":[("X.api","87-88,192","JSON convenience adapters"),
                 ("X.seed","430-447,564-573","Alternate genesis creation and compatibility alias")],
    "AttoChallenge":[("X.dead","45-51")],
    "AttoBufferExtensions":[("X.dead","94-100","No retained AttoSocketAddress consumer")],
    "AttoHash":[("X.dead","25-35","No retained hashVote reference"),("P.bridge","57-81")],
    "AttoHeight":[("P.shared","62-73")],
    "AttoInstant":[("X.dead","37"),("P.shared","66-93","Time and presentation helpers with mixed serializers")],
    "AttoPrivateKey":[("P.role","4,23-26","Auxiliary key generation at SignatureConfiguration:30"),
                      ("X.dead","5-6,21,29-30","No separate parser or public-key convenience call"),
                      ("X.wallet","36-43,48-155","Wallet convenience, seed derivation and legacy overloads")],
    "AttoPublicKey":[("X.dead","44-50"),("P.bridge","52-76")],
    "AttoReceivable":[("X.api","23-26,31,34-40","API conversions and shadowed alias. Retain the incoming value type")],
    "AttoSignature":[("X.api","58-63,111-123","General message helper outside peer protocol"),
                     ("X.dead","74-109","Deprecated forwarders"),("P.bridge","125-137"),("X.dead","6,138-149","Unreferenced byte-array adapter")],
    "AttoSigner":[("X.other","19-24,40-42","Block creation and free-message signing outside vote/challenge path"),
                  ("X.dead","72-151","Compatibility and unreferenced decoding helpers")],
    "AttoTransaction":[("X.dead","104"),("X.api","41-42,116","JSON convenience adapters")],
    "AttoVersion":[("X.dead","33-39"),("P.shared","41-48")],
    "AttoVote":[("X.dead","104-118")],
    "AttoWork":[("X.dead","130-154"),("P.bridge","155-167"),("X.dead","14,168-179","Unreferenced byte-array adapter")],
    "AttoWorkTarget":[("X.dead","40-73"),("P.bridge","75-87")],
    "Extensions":[("X.dead","16-22,47-53")],
    "AttoSignature.jvm":[("X.api","5,22-36","Blocking Java adapters")],
    "AttoSigner.jvm":[("X.api","5,27-60","Blocking Java adapters")],
    "AttoConverters":[
        ("X.wallet","9,93-104","Wallet index converters in the shared registry"),
        ("X.api","3,53-58,67-69,86-91,106-108,116-118,136-138,146-148,156-161","String-facing and display adapters"),
        ("D.store","47-52,60-65,70-75,109-114,119-124,126-134,139-144",
         "ConversionsConfiguration.kt:24 registers common DB conversions in the node")],
}


def commons(f):
    p, stem = f.path, f.name[:-3]
    if "/src/" not in p:
        if p.startswith("examples/"):
            return f.all("X.example")
        if p.startswith("buildSrc/"):
            return f.all("X.build")
        return None
    module, sub = p.split("/src/", 1)
    if "test" in sub.split("/",1)[0].lower() or module == "commons-test":
        return f.all("X.test")
    if module.startswith("examples/"):
        return f.all("X.example")
    if module not in {"commons-core","commons-node","commons-worker","commons-spring-boot-starter"}:
        return f.all("X.other","Outside node build.gradle.kts:60-63 and retained JVM dependency closure")
    if not sub.startswith(("commonMain/", "jvmMain/", "main/")):
        return f.all("X.target","JVM production source sets only")
    if module == "commons-node":
        return f.all("X.api","Imports originate in REST controllers. Node-to-node messages live in AT/protocol")
    if module == "commons-worker":
        return f.all("X.seed","Only use in AT is createGenesis at TransactionConfiguration.kt:141, outside LIVE")
    if module == "commons-spring-boot-starter":
        if not p.endswith(".kt"):
            return f.all("X.config")
        if stem == "AttoConverters":
            return f.all("P.bridge","Mixed registry").patch(CORE_CUTS[stem])
        if stem == "AttoR2dbcCustomConversionsAutoConfiguration":
            return f.all("X.dead","ConditionalOnMissingBean fallback. Node supplies its own R2dbcCustomConversions")
        if stem == "AttoConversionsAutoConfiguration":
            return f.all("P.bridge","Shared Spring conversion registration")
        need(stem in {"Extensions","AttoAutoConfiguration","AttoSchemas","AttoSpringDocOpenApiAutoConfiguration"},p)
        return f.all("X.api","HTTP codecs, client flow helpers or API schema support")
    if stem in UNUSED_CORE:
        return f.all(UNUSED_CORE[stem],"No required consumer after dropping client, backup and seed paths")
    if stem in SHARED:
        f.all("D.shared","Shared model, binary codec or JVM implementation for ledger, validation or peers")
    else:
        need(stem in POSSIBLE, p)
        f.all(POSSIBLE[stem],"Mixed support surface in common/JVM code")
    f.patch(CORE_CUTS.get(stem, []))
    f.mark(r"^(\s*@(?:file:)?Js|\s*@(?:file:)?OptIn\(ExperimentalJs|import kotlin\.js\.|import .*\.Js\w+)", "X.target", only="DP")
    f.mark(r"^\s*@(?:file:)?Jvm", "P.bridge", only="D")
    f.mark(r"^import .*?(?:Serializer|Descriptor|encoding|Serializable|\.Json|\.Jvm\w+)", "P.bridge", only="D")
    return f
