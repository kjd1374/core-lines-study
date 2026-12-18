"""MIT, Baljugalpi. Shared physical-line role vocabulary and rule engine."""
import re

REASONS = {
    "D.ledger": "Ledger/state transitions or state model",
    "D.validate": "Transaction, block, proof or vote validation",
    "D.consensus": "Consensus rules or voting",
    "D.p2p": "Peer transport, discovery or node-to-node messages",
    "D.sync": "Ledger synchronization and catch-up",
    "D.store": "Persistence, state reads or transactional writes",
    "D.run": "Required node startup, shutdown and runtime coordination",
    "D.shared": "First-party support shared by retained runtime paths",
    "D.vm": "Runtime execution of ledger programs",
    "P.shared": "Mixed utility, type or import surface. Exact live subset uncertain",
    "P.role": "Additional full-node role or alternate production path",
    "P.history": "Additional historical state or peer-serving path",
    "P.boundary": "Coupled to node operation. Necessity without ancillary services uncertain",
    "P.platform": "Target-specific runtime path or alternative backend",
    "P.version": "Additional first-party source variant used by locked versions",
    "P.contract": "First-party system-program source behind privileged compiled state",
    "P.fork": "Fork-maintained runtime path with mixed ownership or uncertain reachability",
    "P.legacy": "Historical rule or backward-compatibility route",
    "P.feature": "Possible live feature or conditional compilation path",
    "P.bridge": "Runtime binding or serialization support with a mixed consumer set",
    "P.instrument": "Instrumentation built into a retained runtime path",
    "X.api": "Application/client API, request or response adapter, client-only query or event",
    "X.wallet": "Wallet, account management, client signing or credential utility",
    "X.tool": "Separate command, developer tool, script or standalone utility",
    "X.example": "Example, tutorial, sample or demonstration",
    "X.test": "Test code, test harness, fuzzing or simulator",
    "X.fixture": "Fixture, vector, expected output or test input",
    "X.bench": "Benchmark, profiling or synthetic workload",
    "X.doc": "Documentation, prose, documentation expression or metadata",
    "X.ci": "CI or development environment",
    "X.build": "Build-time code, build recipe, code generator or compile-time-only macro",
    "X.package": "Packaging, distribution, deployment or installer",
    "X.config": "Configuration, manifest, lockfile, parameter file or configuration-only schema",
    "X.asset": "Non-source asset, data blob or precompiled payload",
    "X.seed": "Genesis allocation, seed data or generation of a different network",
    "X.migration": "Migrations, upgrade scripts or data conversion outside ongoing execution",
    "X.generated": "Generated code. See file evidence",
    "X.vendor": "Third-party, imported vendor subtree or externally maintained implementation",
    "X.dedup": "Same source already covered once. See retained path",
    "X.monitor": "Dedicated reporting, telemetry or health interface",
    "X.other": "Non-node role or separate service",
    "X.target": "Outside selected production target or network",
    "X.dead": "Unused helper, dead branch or disconnected path",
    "X.link": "Non-runtime Git link or symbolic link. See file evidence",
    "X.empty": "Empty content",
}


def need(ok, why):
    if not ok:
        raise ValueError(why)


class File:
    def __init__(self, key, path, text, record):
        self.key = key
        self.path = path
        self.name = path.rsplit("/",1)[-1]
        self.text = text
        self.lex = record
        self.lang = record["language"] if record else None
        self.n = len(text)
        self.reason = None
        self.mask = []
        self.evidence = []

    def note(self, item):
        if item and item not in self.evidence:
            self.evidence.append(item)

    def all(self, reason, note=None):
        need(reason in REASONS, reason)
        self.reason = reason
        self.mask = [reason] * self.n
        self.note(note)
        return self

    def span(self, reason, first, last=None, note=None):
        need(reason in REASONS and self.reason, reason)
        if last is None:
            last = first
        if last == -1:
            last = self.n
        need(1 <= first <= last <= self.n, f"{self.key}/{self.path} {first}-{last} vs {self.n}")
        self.mask[first-1:last] = [reason] * (last - first + 1)
        self.note(note)
        return self

    def cut(self, reason, specs, note=None):
        """One-based closed intervals, with * meaning through end of file."""
        for part in specs.split(","):
            if not re.fullmatch(r"\d+(?:-(?:\d+|\*))?", part):
                raise ValueError(part)
            left, _, right = part.partition("-")
            self.span(reason, int(left), -1 if right=="*" else int(right or left))
        self.note(note)
        return self

    def patch(self, items):
        for item in items:
            self.cut(*item)
        return self

    def mark(self, pattern, reason, start=1, end=None, only=None, flags=0):
        rx = re.compile(pattern, flags)
        for i in range(start, 1 + (self.n if end is None else end)):
            if (not only or self.mask[i-1][0] in only) and rx.search(self.text[i-1]):
                self.span(reason, i)
        return self
