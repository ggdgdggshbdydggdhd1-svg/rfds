# RFDS.P08.1 finite decision interface

For independent item authors and certificate reviewers. Scope is S00, the 2026-10-09 snapshot, two seats, two sites and target eight. Only the declared finite slice is evaluated.

## Transport

From the RFDS root run `python -B runs/P08/decide.py`. Send one UTF-8 JSON object on stdin, close the stream and read one JSON object on stdout. No filenames, randomness, network or external packages. Python callers can import `decide(data)` from that module. The root of `decision.schema.json` describes responses. Its `#/$defs/request` describes inputs. The semantic constraints below also apply. Compare parsed JSON, keeping array order. Duplicate keys, floats and nonfinite numbers are invalid. Use integers or quoted rational probabilities. CLI failures inside the supported parser return an UNRESOLVED envelope. Always check the label and reasons.

A request is one **common decision** across all possible worlds, with no true-world marker. Freeze the public support, objective, visible transcript, start witness, evidence registry, legal menus, reply and chance coverage, stop conditions and resource limits before solving. Separate roots with different initial observations. Exclude private deals, answer keys, optimality labels and private witness data. Evidence strings are opaque public references. They never affect the choice.

## Request fields

|Field|Meaning|
|---|---|
|abi|Literal RFDS.P08.1|
|seat|A or B, the decision maker throughout|
|observation|Stable identifier of the common visible history, including own private knowledge|
|complete|Boolean attestation of exhaustive world and legal branch support within the frozen slice. False yields no claim|
|depth|Maximum edges per path, 1 through 16. Each reply, task and chance branch consumes one edge|
|goal|win, avoid, maximin or mean|
|axes|Only for maximin or mean. Nonempty array of distinct metric names, at most 12|
|state|Optional common P05 public start projection|
|plan|Optional common P06 budget for the decision maker|
|worlds|Nonempty array. Each entry has unique id and tree, plus p exactly for mean|

All identifiers, evidence, signals and reasons are nonblank strings up to 256 characters. Use stable action IDs including targets, order, payment mode and other parameters that distinguish choices. Every tree starts with an own node. Worlds have positive support. For mean supply their exact probabilities summing to one. Other objectives use unweighted support. A prior can come from a frozen conditional model. Never infer an equal prior from missing data.

## Tree encoding

A node has `kind` and a nonempty `edges` array. Each edge requires a sibling-unique `id` and `evidence` for its legality, timing and effect. Supply any applicable optional fields below. Trees are nested directly, with no pointers or implied repeated turns.

|Kind|Branch semantics|
|---|---|
|own|Choose a common legal id across compatible histories|
|reply|Every legal opponent alternative, including pass where available. Public action id|
|chance|Positive-support alternatives. Every edge requires p and the probabilities must sum to one|
|task|Exactly one deterministic continuation|

|Optional edge field|Semantics|
|---|---|
|events|Ordered array of at most 32 public P05 tokens, default empty|
|offer|P06 commitment on an own edge, applied once to the decision maker's budget|
|signal|Additional observation visible to the decision maker after the events|
|next|Child node, exclusive with stop, reason and utility|
|stop|horizon for a witnessed open endpoint of the stated objective, or unknown with a required reason|
|utility|Integer map for custom axes at a known leaf, including verified terminals|
|p|Only on chance edges. Positive integer or quoted fraction, at most 32 characters|

An actual terminal ends the edge automatically. Omit stop and next. Trailing events or continuations after termination invalidate the request. An open edge without next or stop is incomplete. A depth cut before a child is unknown. An explicit horizon is a certified end of the bounded question. Never use it to mask a missing reply, a loop, an outstanding check or an unknown transition. Use stop unknown with reason for unsupported effects. Reject a whole support claim if any required legal alternatives are missing.

The remembered history starts at observation. Append own or reply id with kind, then every public event token in order, then the optional signal, all tagged by type. The order and grouping of silent chance and task steps are invisible. Only signal can expose a chance result beyond the public events. World ids, evidence, weights, utilities, node numbers and menu differences are invisible. No private action id may appear on a public reply. Factor hidden alternatives into world or chance support with a shared public reply. If an effect depends on a hidden card, encode its consequences and any revealed information in the tree. Same observed history requires the same own id and offer. The author must certify identical action meaning across histories. Distinct legal menus are intersected, with missing-action witnesses retained.

## Event and budget semantics

The start defaults to P05 State. Pair arrays index A then B. points, trash, draws and burns default to zero pairs, deck to two each, marks to empty strings, turn to A, triggers to zero. owner is a two-character L then R string over A, B and hyphen, initially both vacant. Each mark is empty, L, R or LR. Use nonnegative counts, start points at most 999 and deck plus trash at most 39 per seat. Start open. The author warrants valid setup, priority, windows, control, triggers and other event premises. The interpreter checks projected preconditions.

|Token pattern|Effect under runs/P05/scoring.py|
|---|---|
|K|Actual cleanup check|
|N followed by seat|Change turn and reset marks|
|seat then C, H or X then site|Conquer, hold or vacate. Site is L or R|
|seat then D, G or Q then amount|Draw, direct point gain or look. Decimal 1 through 39 without leading zeros|
|seat then I|Verified direct victory instruction only. Requires independent effect evidence|

Never encode a predicted winner as an instruction. Points alone do not assert a win. Replay applies the P05 ledger, replacement, burn and termination rules. Identity-sensitive recycle orders and extra windows require a separate supported expansion or unknown.

The optional plan object uses `runs/P06/resource.py` semantics. Supply slots (1 to 6), energy, held and ready ID arrays, reach by ID (empty, L, R or LR), threats by site (inclusive release and due pairs), menu (up to six offer IDs) and offers by ID. Each offer has a nonempty use array of unique source IDs, nonnegative cost and positive start-slot array at. Add either gain as a benefit ID or site with optional nonnegative lag and boolean effect. An offer consumes its slot, ready inputs and cost even if late. A hyphen offer spends one idle slot. Omitted offer spends no slot. Encode every allowed schedule explicitly and align horizons. There is no automatic refresh or conversion into points. Other action systems require external legality evidence.

## Objectives and certificate

* win asks for a verified own terminal by the declared endpoint. avoid asks for no opposing terminal through that endpoint. A witnessed open horizon satisfies only the latter. Each is existential over pure observation policies and universal over worlds, replies and positive chance. A single known counterexample refutes a policy even with other gaps. Unknown alone never refutes it.
* maximin maximizes componentwise minima across supported leaves. mean uses exact prior and chance averages with componentwise worst informed reply at each reply node. The opponent may condition on the entire history so far. These objectives use a single policy across worlds. They do not estimate match strength.
* Available axes, all maximized, are result (own win 1, open 0, loss -1), points, margin, draws, stock, and with plan, energy, ready, coverage, gains, L and R. Counts are for the acting seat, margin subtracts opposing points, L and R are timely service indicators. Custom axes start with `u:` and a nonempty suffix. Provide exactly those keys in utility at each known leaf with absolute values at most one million. Independently document and recompute the payoff formula. No implicit scalarization or terminal preference.

Use answer YES or NO for proven binary decisions, OPTIMAL for certified value choices, UNKNOWN otherwise. forced_win separately reports bounded existence. A numeric optimum need not force a win. selected and frontier index policies from zero. PROVEN denotes a decided binary claim. DOMINANT requires one policy whose leaf minima weakly exceed every rival's maxima with a strict gain per rival. Otherwise a unique best vector, allowing ties, is ROBUST under maximin or CONDITIONAL under mean. Incomparable vectors keep the Pareto frontier and return UNRESOLVED without a selection. Unsupported input, incomplete required comparisons or exhausted caps also return UNRESOLVED.

All references are zero-based. Each policy maps decimal observation indices to own ids on reached histories only. Only this map and the visible history are executable. The rest is an analyst certificate. Start at roots, follow children by the policy at own nodes and all children elsewhere. Check observations against history and common menus. Independently replay each incoming step, evidence, trace, after and plan using the frozen source. Verify leaves, unknown, win, avoid and counterexample indices. Walk parent links back to a root to recover a full line. interval gives per-axis reachable minima and maxima, worst gives minimizing leaf indices, guarantee gives exact rational strings for the objective. Binary intervals use the objective indicator. Check a negative answer by covering every feasible policy. Check a positive answer by replaying a selected policy across the entire support.

The search records pruned menu exclusions with witnesses and performs no heuristic action pruning. Expanded depth counts actual edges. Caps are 2 MiB stdin, 4096 expanded nodes including roots, 1024 reachable policies and 250000 traversal visits. A cap abort discards partial choices. Independent reviewers must also enforce the precommitted external budget. Verification of setup, completeness, observer validity and action evidence remains external.
