"""RFDS.P08.1. One local problem in, one independently replayable certificate out."""
import json
import sys
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "P05"), str(ROOT)]
import scoring
from P06 import resource as schedule

ABI = "RFDS.P08.1"
MAX_NODES, MAX_POLICIES, MAX_VISITS = 4096, 1024, 250000


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def token(x):
    return type(x) is str and 0 < len(x) <= 256 and bool(x.strip())


def fields(x, required, optional=""):
    need(type(x) is dict and set(required.split()) <= x.keys() <=
         set((required + " " + optional).split()), "bad fields: " + required)


def prob(x):
    need(type(x) in (str, int) and len(str(x)) <= 32 and
         all(c in "0123456789/" for c in str(x)), "positive rational required")
    q = Fraction(x)
    need(0 < q <= 1, "nonpositive or excessive weight")
    return q


def group(items, weighted):
    need(type(items) is list and items, "empty branches")
    ids = [e["id"] for e in items]
    need(all(map(token, ids)) and len(ids) == len(set(ids)), "invalid or duplicate id")
    need(all(("p" in e) == weighted for e in items), "weight placement")
    if weighted:
        need(sum(prob(e["p"]) for e in items) == 1, "mass must sum to one")


def plan_view(s):
    return dict(line=list(s.line), energy=s.energy, ready=sorted(s.ready),
                covered=sorted(s.covered), gains=sorted(s.gains)) if s else None


def dominates(a, b):
    return all(x >= y for x, y in zip(a, b)) and a != b


def base():
    return dict(abi=ABI, scope="declared finite support only", label="UNRESOLVED",
                answer="UNKNOWN", forced_win="UNKNOWN", selected=[], policies=[],
                frontier=[], reasons=[], pruned=[], observations=[], nodes=[], roots=[])


class Search:
    def __init__(self, data):
        fields(data, "abi seat observation complete depth goal worlds",
               "state plan axes")
        need(data["abi"] == ABI and data["seat"] in ("A", "B") and
             token(data["observation"]), "ABI, observation or seat")
        need(data["complete"] is True, "incomplete support")
        self.depth = data["depth"]
        need(type(self.depth) is int and 1 <= self.depth <= 16, "depth bound")
        self.goal, self.seat = data["goal"], data["seat"]
        need(self.goal in ("win", "avoid", "maximin", "mean"), "objective")
        self.axes = data.get("axes", [])
        self.binary = self.goal in ("win", "avoid")
        need(type(self.axes) is list and all(map(token, self.axes)) and
             len(set(self.axes)) == len(self.axes) <= 12 and
             "u:" not in self.axes and (not self.axes) == self.binary, "objective axes")
        self.plan = data.get("plan")
        if "plan" in data:
            fields(self.plan, "slots energy held ready reach threats menu offers")
            p = self.plan
            need(type(p["reach"]) is dict and type(p["offers"]) is dict and
                 type(p["threats"]) is dict and all(type(x) is list for x in p["threats"].values())
                 and all(v in ("","L","R","LR") for v in p["reach"].values()), "plan shape")
            for key in ("menu","ready","held"):
                need(type(p[key]) is list and all(map(token,p[key])), "plan ids")
            for a in p["offers"].values():
                need(type(a["at"]) is list and all(map(token,a["use"])) and
                     ("gain" not in a or token(a["gain"])), "plan offer")
        s = schedule.start(self.plan) if self.plan is not None else None
        initial = data.get("state", {})
        fields(initial, "", "points marks owner deck trash turn draws burns triggers")
        state = scoring.State(**initial)
        need(all(type(x) is list for x in (state.points,state.deck,state.trash,state.draws,state.burns))
             and type(state.owner) is str and type(state.triggers) is int and state.triggers >= 0
             and type(state.marks) is list and all(type(x) is int and 0 <= x <= 999
                 for x in state.points), "state")
        state.validate()
        self.values(state, s, {k: 0 for k in self.axes if k.startswith("u:")})
        self.out = base()
        self.out.update(goal=self.goal, seat=self.seat, depth=self.depth,
                        axes=self.axes, observation=data["observation"], expanded_depth=0,
                        quantifier="exists pure observation policy; all worlds/replies/positive chance"
                        if self.goal != "mean" else
                        "pure policy; prior and chance mean; worst informed reply at each history per axis")
        self.nodes, self.obs = self.out["nodes"], self.out["observations"]
        self.keys, self.bindings = {}, {}
        self.visits = 0
        group(data["worlds"], self.goal == "mean")
        for w in data["worlds"]:
            fields(w, "id tree", "p")
            need(w["tree"]["kind"] == "own", "one common own decision required")
            self.out["roots"].append(len(self.nodes))
            self.build(w["tree"], state, s, (), 0, None,
                       dict(world=w["id"], p=w.get("p")))

    def values(self, state, plan, given):
        i = int(self.seat == "B")
        won = state.outcome.startswith(self.seat + ".")
        u = int(won) - int(not won and state.outcome != "open")
        need(type(given) is dict and set(given) == {k for k in self.axes if k.startswith("u:")}
             and all(type(x) is int and abs(x) <= 10**6 for x in given.values()), "utility")
        v = dict(result=u, points=state.points[i], margin=state.points[i]-state.points[1-i],
                 draws=state.draws[i], stock=state.deck[i], **given)
        if plan:
            v.update(energy=plan.energy, coverage=len(plan.covered), ready=len(plan.ready),
                     gains=len(plan.gains), L=int("L" in plan.covered), R=int("R" in plan.covered))
        return [v[k] for k in self.axes]

    def build(self, tree, state, plan, hist, depth, parent, step):
        need(len(self.nodes) < MAX_NODES, "node bound")
        idx = len(self.nodes)
        row = dict(parent=parent, step=step, after=asdict(state), plan=plan_view(plan))
        self.nodes.append(row)
        self.out["expanded_depth"] = max(self.out["expanded_depth"], depth)
        terminal = state.outcome != "open"
        if terminal:
            need(tree is None, "continuation after terminal")
        if tree is None or depth == self.depth:
            stop = "terminal" if terminal else step.get("stop", "depth" if depth == self.depth else "missing")
            if stop == "unknown":
                need(token(step.get("reason")), "unknown needs reason")
            row.update(stop=stop, known=stop in ("terminal", "horizon"))
            if row["known"]:
                win = state.outcome.startswith(self.seat + ".")
                safe = win or not terminal
                row.update(win=win, avoid=safe,
                           value=[int(win if self.goal == "win" else safe)] if self.binary
                           else self.values(state, plan, step.get("utility", {})))
            else:
                self.out["reasons"].append(dict(node=idx, cause=step.get("reason", stop)))
            return idx
        fields(tree, "kind edges")
        kind, edges = tree["kind"], tree["edges"]
        need(kind in ("own", "reply", "chance", "task"), "node kind")
        group(edges, kind == "chance")
        need(kind != "task" or len(edges) == 1, "task must be unique")
        row.update(kind=kind, children={})
        if kind == "own":
            if hist not in self.keys:
                self.keys[hist] = len(self.obs)
                self.obs.append(dict(history=[list(t) for t in hist], nodes=[]))
            oid = row["obs"] = self.keys[hist]
            self.obs[oid]["nodes"].append(idx)
        for edge in edges:
            fields(edge, "id evidence", "events next p signal offer stop reason utility")
            label = edge["id"]
            need(token(edge["evidence"]), "missing evidence")
            need("signal" not in edge or token(edge["signal"]), "signal")
            need("stop" not in edge or edge["stop"] in ("unknown", "horizon"), "stop")
            need(("reason" in edge) == (edge.get("stop") == "unknown"), "stop reason")
            need("next" not in edge or (type(edge["next"]) is dict and
                 not {"stop", "utility"}.intersection(edge)), "continuation")
            need("utility" not in edge or (not self.binary and edge.get("stop") != "unknown"),
                 "misplaced utility")
            events = edge.get("events", [])
            need(type(events) is list and all(token(e) for e in events), "events")
            t, trace = scoring.replay(state, events)
            need(len(trace) == len(events), "events after terminal")
            need(t.outcome == "open" or "stop" not in edge, "stop after terminal")
            need("utility" not in edge or t.outcome != "open" or edge.get("stop") == "horizon",
                 "utility requires a known leaf")
            next_plan = plan
            if "offer" in edge:
                need(kind == "own" and plan and token(edge["offer"]), "offer placement")
                next_plan = schedule.advance(self.plan, plan, edge["offer"])
            if kind == "own":
                key = (oid, label)
                need(self.bindings.setdefault(key, edge.get("offer")) == edge.get("offer"),
                     "ambiguous own cost")
            extra = [(kind, label)] if kind in ("own", "reply") else []
            extra.extend(("event", e) for e in events)
            if "signal" in edge:
                extra.append(("signal", edge["signal"]))
            action = {k:v for k,v in edge.items() if k != "next"}
            action["trace"] = trace
            row["children"][label] = self.build(edge.get("next"), t, next_plan,
                                                hist + tuple(extra), depth+1, idx, action)
        return idx

    def visit(self, idx, pi, pending, leaves):
        self.visits += 1
        need(self.visits <= MAX_VISITS, "visit bound")
        n = self.nodes[idx]
        if "stop" in n:
            leaves.append(idx)
            return n.get("value")
        if n["kind"] == "own":
            key = str(n["obs"])
            if key not in pi:
                pending.append(key)
                return None
            return self.visit(n["children"][pi[key]], pi, pending, leaves)
        ids = list(n["children"].values())
        vals = [self.visit(i, pi, pending, leaves) for i in ids]
        return self.combine(ids, vals, n["kind"] == "chance")

    def combine(self, ids, vals, weighted):
        if None in vals:
            return None
        if self.goal == "mean" and weighted:
            ps = [prob(self.nodes[i]["step"]["p"]) for i in ids]
            return [sum(p*x for p,x in zip(ps, col)) for col in zip(*vals)]
        return list(map(min, zip(*vals)))

    def enumerate(self, pi):
        leaves, pending = [], []
        ids = self.out["roots"]
        vals = [self.visit(i, pi, pending, leaves) for i in ids]
        if pending:
            key = pending[0]
            for choice in self.obs[int(key)]["common"]:
                self.enumerate({**pi, key:choice})
            return
        need(len(self.out["policies"]) < MAX_POLICIES, "policy bound")
        row = dict(policy=pi, leaves=leaves, unknown=[i for i in leaves if not self.nodes[i]["known"]])
        for flag in ("win", "avoid"):
            bad = [i for i in leaves if self.nodes[i].get(flag) is False]
            row[flag] = "NO" if bad else "UNKNOWN" if row["unknown"] else "YES"
            row[flag+"_counterexample"] = bad[0] if bad else None
        if not row["unknown"]:
            cols = list(zip(*(self.nodes[i]["value"] for i in leaves)))
            row["interval"] = [[min(c), max(c)] for c in cols]
            row["worst"] = [leaves[c.index(min(c))] for c in cols]
            row["guarantee"] = [str(x) for x in self.combine(ids, vals, True)]
        self.out["policies"].append(row)

    def solve(self):
        out = self.out
        for j, obs in enumerate(self.obs):
            menus = [set(self.nodes[i]["children"]) for i in obs["nodes"]]
            common = set.intersection(*menus)
            obs["common"] = sorted(common)
            for a in sorted(set.union(*menus)-common):
                out["pruned"].append(dict(obs=j, action=a, reason="absent at compatible node",
                                          witness=next(i for i in obs["nodes"]
                                                       if a not in self.nodes[i]["children"])))
            if not common:
                out["pruned"].append(dict(obs=j, reason="no executable continuation", nodes=obs["nodes"]))
        self.enumerate({})
        rows = out["policies"]
        out["visits"] = self.visits
        if not rows:
            out["reasons"].append("no observation-consistent policy")
            return out

        def exists(flag):
            return next(x for x in ("YES","UNKNOWN","NO") if any(r[flag] == x for r in rows))
        out["forced_win"] = exists("win")
        if self.binary:
            answer = out["answer"] = exists(self.goal)
            if answer != "UNKNOWN":
                out.update(label="PROVEN", selected=[i for i,r in enumerate(rows) if r[self.goal]=="YES"])
            return out
        if any(r["unknown"] for r in rows):
            return out
        v = [[Fraction(x) for x in r["guarantee"]] for r in rows]
        front = out["frontier"] = [i for i,x in enumerate(v) if not any(dominates(y,x) for y in v)]
        if any(v[i] != v[front[0]] for i in front):
            out["reasons"].append("incomparable Pareto frontier")
            return out
        out.update(selected=front, answer="OPTIMAL")
        def separated(i, j):
            return dominates([lo for lo,hi in rows[i]["interval"]],
                             [hi for lo,hi in rows[j]["interval"]])
        if len(rows)>1 and len(front)==1 and all(separated(front[0], j)
                                                  for j in range(len(rows)) if j != front[0]):
            out["label"] = "DOMINANT"
        else:
            out["label"] = "CONDITIONAL" if self.goal == "mean" else "ROBUST"
        return out


def failed(exc):
    out = base()
    out["reasons"].append("invalid or unsupported: " + str(exc)[:256])
    return out


def decide(data):
    try:
        return Search(data).solve()
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, ArithmeticError,
            RecursionError) as exc:
        return failed(exc)


def unique(pairs):
    need(len(dict(pairs)) == len(pairs), "duplicate key")
    return dict(pairs)


def reject_number(x):
    raise ValueError("integer or quoted fraction required")


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(2097153)
        need(len(raw) <= 2097152, "input bound")
        answer = decide(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique,
                                   parse_constant=reject_number, parse_float=reject_number))
    except (ValueError, RecursionError) as exc:
        answer = failed(exc)
    print(json.dumps(answer, sort_keys=True, separators=(",", ":"), allow_nan=False))
