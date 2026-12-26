import json
import re
import subprocess

from prompts import DOMAIN, HERE, schema_with_sample_rows
from run import CLAUDE, CLAUDE_FLAGS

DRAFTER_MODEL = "sonnet"
SYSTEM = "You are an experienced ontology engineer. Reply with one Turtle document in a ```turtle code block and nothing else."
TASK = """Draft a compact OWL ontology in Turtle that describes the domain of the SQLite database below.
It will be given to an AI agent that writes SQL queries against this database, so it must explain
what the data means:
- classes for the main entities, with rdfs:comment saying which table holds them and what one row is;
- properties for the important columns, with domain/range and rdfs:comment naming the table.column;
- every coded value (integer codes, flags, identifiers with special meaning) as named individuals or
  annotations that give the code and its meaning;
- definitions of terms a question might use that are not obvious from the column names.
Keep it under about 300 lines. Use the prefix : for your own terms."""


def main():
    prompt = "\n\n".join([TASK, "Schema with sample rows:\n\n" + schema_with_sample_rows(),
                          "Existing documentation:\n\n" + (DOMAIN / "docs.md").read_text()])
    cmd = [*CLAUDE, "-p", "--model", DRAFTER_MODEL, "--system-prompt", SYSTEM, *CLAUDE_FLAGS]
    out = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=HERE, timeout=900)
    reply = json.loads(out.stdout).get("result") or ""
    blocks = re.findall(r"```(?:turtle|ttl)?\s*(.*?)```", reply, re.S)
    turtle = (blocks[-1] if blocks else reply).strip() + "\n"
    dest = DOMAIN / "ontology_drafted.ttl"
    dest.write_text(f"# Drafted by {DRAFTER_MODEL} via draft_ontology.py, unreviewed.\n" + turtle)
    print(f"{dest}: {len(turtle.splitlines())} lines")


if __name__ == "__main__":
    main()
