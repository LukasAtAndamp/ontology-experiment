import json
import sys
from collections import Counter

from prompts import CONDITIONS
from questions import load_questions


def main(result_files):
    question_set = {q["id"]: q["set"] for q in load_questions()}
    records = [json.loads(line) for f in result_files for line in open(f)]
    scored = [r for r in records if "verdict" in r]
    verdicts = Counter((question_set[r["qid"]], r["model"], r["condition"], r["verdict"]) for r in scored)
    groups = sorted({key[:3] for key in verdicts}, key=lambda k: (k[0], k[1], CONDITIONS.index(k[2])))
    print("| set | model | condition | answers | correct | wrong (silent) | error or abstain (loud) |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for group in groups:
        correct, wrong, loud = (sum(verdicts[(*group, v)] for v in kind) for kind in (["correct"], ["wrong"], ["error", "abstain"]))
        n = correct + wrong + loud
        print(f"| {' | '.join(group)} | {n} | " + " | ".join(f"{100 * k / n:.0f}%" for k in (correct, wrong, loud)) + " |")
    print(f"\nCost reported by the CLI: ${sum(r.get('cost_usd') or 0 for r in scored):.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
