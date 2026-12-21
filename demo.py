"""Two possible replies to each move. No external card data is required."""
from pathlib import Path
import sys, json
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts/runs/P08"))
from decide import decide

def problem():
    def action(name, scores):
        replies = [dict(id=key, evidence="illustrative utility", stop="horizon",
                        utility={"u:points":value})
                   for key, value in zip(["pass", "respond"], scores)]
        return dict(id=name, evidence="example menu", next=dict(kind="reply",edges=replies))
    tree = dict(kind="own", edges=[action("push", [3, 0]), action("hold", [1, 1])])
    return dict(abi="RFDS.P08.1", seat="A", observation="Two sites", complete=True,
                depth=2, goal="maximin", axes=["u:points"], worlds=[dict(id="one",tree=tree)])

if __name__ == "__main__":
    question = problem()
    result = decide(question)
    assert result["answer"] == "OPTIMAL", result
    choice = result["policies"][result["frontier"][0]]
    assert choice["policy"]["0"] == "hold"
    print("push -> 3 or 0 | hold -> 1 or 1")
    print("Best guaranteed result:", choice["policy"]["0"], choice["guarantee"])
    if "--full" in sys.argv:
        print(json.dumps(result, indent=2))
