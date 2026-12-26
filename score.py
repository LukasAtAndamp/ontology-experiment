import json
import re
import sqlite3
import subprocess
import sys
import time

from prompts import DATABASE, GRAPH_STORES, HERE

SPARQL_PREFIXES = {
    "": "http://example.org/himalaya#", "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#", "xsd": "http://www.w3.org/2001/XMLSchema#",
    "owl": "http://www.w3.org/2002/07/owl#",
}


def score(question, reply, condition):
    query = last_code_block(reply)
    if "CANNOT_ANSWER" in query.upper():
        return "abstain", query, None
    try:
        got = result_rows(condition, query)
    except Exception as e:
        return "error", query, str(e)[:200]
    return ("correct" if same_result(run_sql(question["gold_sql"]), got) else "wrong"), query, None


def last_code_block(reply):
    blocks = re.findall(r"```(?:sql|sparql|answer|explore)?\s*(.*?)```", reply, re.S | re.I)
    return (blocks[-1] if blocks else reply).strip()


def result_rows(condition, query):
    if condition == "none":
        return answer_rows(query)
    if condition in GRAPH_STORES:
        return run_sparql(condition, query)
    return run_sql(query)


def answer_rows(answer):
    return [tuple(cell.strip() for cell in line.split("|")) for line in answer.strip().splitlines() if line.strip()]


def run_sql(query, timeout=20):
    con = sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True)
    deadline = time.time() + timeout
    con.set_progress_handler(lambda: 1 if time.time() > deadline else 0, 10000)
    return con.execute(query).fetchall()


def run_sparql(condition, query, timeout=60):
    out = subprocess.run([sys.executable, str(HERE / "kg_query.py"), str(GRAPH_STORES[condition])],
                         input=with_default_prefixes(query), capture_output=True, text=True, timeout=timeout)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip().splitlines()[-1] if out.stderr.strip() else "sparql failed")
    return json.loads(out.stdout)


def with_default_prefixes(query):
    missing = [f"PREFIX {p}: <{uri}>" for p, uri in SPARQL_PREFIXES.items()
               if not re.search(rf"PREFIX\s+{p}:", query, re.I)]
    return "\n".join(missing + [query])


def same_result(expected, got):
    if len(expected) != len(got):
        return False
    if not expected:
        return True
    got_columns = columns(got)
    return all(column in got_columns for column in columns(expected))


def columns(rows):
    return [sorted(normalize(row[i]) for row in rows) for i in range(len(rows[0]))]


def normalize(value):
    if value is None:
        return ""
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return number_text(value)
    text = str(value).strip().lower()
    try:
        return number_text(float(text))
    except ValueError:
        return text


def number_text(number):
    return str(int(number)) if number.is_integer() else f"{number:.2f}"


def first_rows(rows, n):
    more = f" … ({len(rows)} rows)" if len(rows) > n else ""
    return "; ".join(" | ".join(str(v) for v in row) for row in rows[:n]) + more
