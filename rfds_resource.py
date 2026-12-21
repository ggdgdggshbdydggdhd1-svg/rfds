"""Finite public scheduling model RFDS.P06.1. Only stdlib. Slot 1 starts first."""
import json
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "capabilities.json").read_text(encoding="utf8"))
IDLE = "-"


def case(name):
    """Resolve shallow overrides. Menu is the entire synthetic action space."""
    cfg = SPEC["cases"][name]
    base = SPEC["base"] if "like" not in cfg else case(cfg["like"])
    merged = dict(base, **{k:v for k,v in cfg.items() if k != "like"})
    return deepcopy(dict(merged, offers={k:SPEC["offers"][k] for k in merged["menu"]}))


def check(p):
    def need(ok):
        if not ok:
            raise ValueError("outside RFDS.P06.1")
    nat = lambda x: type(x) is int and x >= 0
    ids = lambda xs: (isinstance(xs, list) and all(type(x) is str and x for x in xs)
                      and len(set(xs)) == len(xs))
    need(nat(p["slots"]) and 1 <= p["slots"] <= 6 and nat(p["energy"]))
    need(ids(p["held"]) and ids(p["ready"]) and set(p["ready"]) <= set(p["held"]))
    need(ids(p["menu"]) and len(p["menu"]) <= 6 and IDLE not in p["menu"])
    need(set(p["menu"]) == set(p["offers"]) and set(p["threats"]) == {"L","R"})
    for lo, hi in p["threats"].values():
        need(nat(lo) and nat(hi) and 1 <= lo <= hi)
    for a in p["offers"].values():
        need(set(a) <= {"use","cost","site","at","gain","lag","effect"})
        need(ids(a["use"]) and a["use"] and nat(a["cost"]))
        need(all(p["reach"].get(u) in ("","L","R","LR") for u in a["use"]))
        need(nat(a.get("lag",0)) and type(a.get("effect",True)) is bool)
        need(all(nat(t) and t > 0 for t in a["at"]))
        if "gain" in a:
            need(type(a["gain"]) is str and a["gain"] and set(a) == {"gain","use","cost","at"})
        else:
            need(a.get("site") in p["threats"])


@dataclass(frozen=True)
class Plan:
    line: tuple
    energy: int
    ready: frozenset
    covered: frozenset = frozenset()
    gains: frozenset = frozenset()

    @property
    def vector(self):
        return self.covered, self.ready, self.energy, self.gains

    def dominates(self, other):
        return self.vector != other.vector and all(
            a >= b for a,b in zip(self.vector, other.vector))


def start(p):
    check(p)
    return Plan((), p["energy"], frozenset(p["ready"]))


def layers(p, s, key):
    """Evaluate the next offer in this prefix. Coverage credits fixed completions."""
    a = p["offers"][key]
    t, site, uses = len(s.line)+1, a.get("site"), set(a["use"])
    held = uses <= set(p["held"])
    payable = held and uses <= s.ready and a["cost"] <= s.energy
    legal = payable and t <= p["slots"] and t in a["at"]
    if site:
        lo, due = p["threats"][site]
        legal = legal and lo <= t and all(site in p["reach"][u] for u in uses)
        useful = site not in s.covered and a.get("effect",True) and t+a.get("lag",0) <= due
    else:
        useful = a["gain"] not in s.gains
    return held, payable, legal, legal and useful


def advance(p, s, key):
    if len(s.line) >= p["slots"]:
        raise ValueError("no slot left")
    line = s.line + (key,)
    if key == IDLE:
        return Plan(line, s.energy, s.ready, s.covered, s.gains)
    if key not in p["offers"]:
        raise ValueError("outside menu")
    _, _, legal, useful = layers(p,s,key)
    if not legal:
        raise ValueError("infeasible start")
    a = p["offers"][key]
    sites, gains = s.covered, s.gains
    if useful:
        if "site" in a:
            sites = sites | {a["site"]}
        else:
            gains = gains | {a["gain"]}
    return Plan(line,s.energy-a["cost"],s.ready.difference(a["use"]),sites,gains)


def schedules(p, prefix=()):
    """All legal words including deliberate idles and late or ineffective plays."""
    s = start(p)
    for key in prefix:
        s = advance(p,s,key)
    def visit(state):
        if len(state.line) == p["slots"]:
            yield state
            return
        for key in [IDLE] + p["menu"]:
            if key == IDLE or layers(p,state,key)[2]:
                yield from visit(advance(p,state,key))
    yield from visit(s)


def report(p, prefix=()):
    rows = list(schedules(p,prefix))
    best = max(rows, key=lambda s: len(s.covered))
    return dict(schedules=len(rows), full=sum(len(s.covered)==2 for s in rows),
                reachable=sorted(set().union(*(s.covered for s in rows))),
                independent=len(best.covered),
                starts=max(len(s.line)-s.line.count(IDLE) for s in rows),
                witness=best.line)


if __name__ == "__main__":
    for name in SPEC["cases"]:
        print(name, json.dumps(report(case(name))))
