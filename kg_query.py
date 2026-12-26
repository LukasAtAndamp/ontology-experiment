import json
import re
import sys

import pyoxigraph as ox

NS = "http://example.org/himalaya#"
SAMPLE_SUBJECTS = [f"<{NS}peaks_AMAD>", f"<{NS}exped_EVER20101_2020>", f"<{NS}members_EVER20101_2020_01>"]


def main(store_dir, sample=False):
    store = ox.Store.read_only(store_dir)
    print(sample_triples(store) if sample else json.dumps(run_query(store, sys.stdin.read())))


def run_query(store, query):
    result = store.query(query)
    if isinstance(result, bool):
        return [[result]]
    return [[None if s[v] is None else s[v].value for v in result.variables] for s in result]


def sample_triples(store):
    lines = []
    for subject in SAMPLE_SUBJECTS:
        for p, o in store.query(f"SELECT ?p ?o WHERE {{ {subject} ?p ?o }} LIMIT 40"):
            lines.append(shorten(f"{subject} {p} {o} ."))
        lines.append("")
    return "\n".join(lines)


def shorten(triple):
    triple = (triple.replace("http://www.w3.org/2001/XMLSchema#", "xsd:")
              .replace("http://www.w3.org/1999/02/22-rdf-syntax-ns#type", "rdf:type")
              .replace(NS, ":"))
    return re.sub(r"<((?::|xsd:|rdf:)[^>]*)>", r"\1", triple)


if __name__ == "__main__":
    main(sys.argv[1], sample="--sample" in sys.argv)
