"""Reproduce RFDS's one-card pass example with exact probabilities."""
import argparse
from fractions import Fraction as F


def evaluate(forced=False):
    # Positions 0 and 1 are the initial hand. Position 2 is drawn next.
    # A single unknown card is uniformly distributed among ten positions.
    states = [(pos, play, F(1, 20))
              for pos in range(10) for play in (F(3, 4), F(1, 4))]
    prior = sum(p for pos, _, p in states if pos < 2)
    passed = []
    for pos, play, p in states:
        response = play if pos < 2 and not forced else F(0)
        passed.append((pos, play, p * (1 - response)))
    evidence = sum(p for _, _, p in passed)
    posterior = [(pos, play, p / evidence) for pos, play, p in passed]
    # Both branches have resources and a valid target at the next decision.
    return {
        "Initial holding": prior,
        "First response": 1 - evidence,
        "Holding after pass": sum(p for pos, _, p in posterior if pos < 2),
        "Holding after draw": sum(p for pos, _, p in posterior if pos < 3),
        "Next response": sum(play * p for pos, play, p in posterior if pos < 3),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forced", action="store_true",
                        help="Give the opponent no resources at the first decision.")
    args = parser.parse_args()
    for name, probability in evaluate(args.forced).items():
        print(f"{name:24} {str(probability):>5}  {float(probability):7.2%}")
