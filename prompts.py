import os
import sqlite3
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOMAIN = HERE / "domains" / "himalaya"
DATABASE = HERE / "data" / "himalaya.db"
ONTOLOGY = os.environ.get("ONTOLOGY", "ontology_drafted.ttl")  # optional: another ontology file in DOMAIN, for follow-up runs
KG_STORE = "himalaya_kg" if ONTOLOGY == "ontology_drafted.ttl" else f"himalaya_kg_{Path(ONTOLOGY).stem}"
GRAPH_STORES = {"kg": HERE / "data" / KG_STORE, "kg_plain": HERE / "data" / "himalaya_kg_plain"}
CONDITIONS = ["none", "schema", "docs", "ontology", "kg_plain", "kg"]

SQL_SYSTEM = (
    "You translate questions into SQLite queries. Reply with exactly one SQL query "
    "in a ```sql code block and nothing else. Return only the columns the question asks for. "
    "If the database cannot answer the question, reply with ```sql\nSELECT 'CANNOT_ANSWER';\n```"
)
SPARQL_SYSTEM = (
    "You translate questions into SPARQL 1.1 queries. Reply with exactly one SPARQL query "
    "in a ```sparql code block and nothing else. Return only the variables the question asks for. "
    "If the graph cannot answer the question, reply with ```sparql\nSELECT (\"CANNOT_ANSWER\" AS ?x) {}\n```"
)
NO_DATABASE_SYSTEM = (
    "Answer the question from your own knowledge; you have no database. Reply with the answer only, in an "
    "```answer code block: one row per line, columns separated by |. If you don't know, reply with "
    "```answer\nCANNOT_ANSWER\n```"
)
EXPLORE_NUDGE = (" Use the exploratory queries: before the final query, check the actual values you rely on "
                 "(codes, labels, distinct values, whether an ID is unique) instead of assuming them.")

GRAPH_WITH_ONTOLOGY = """The data is an RDF knowledge graph, queried with SPARQL 1.1. Prefix : <http://example.org/himalaya#>.
Resources: peaks :peaks_<peakid> (a :Peak), expeditions :exped_<expid>_<year> (a :Expedition),
members :members_<expid>_<myear>_<membid> (a :Member).
Every non-NULL column of the original tables peaks, exped and members is a property :<column> holding the
column value as a literal (numbers as xsd:integer or xsd:decimal, text as plain strings; year, myear and
pyear are strings). Coded columns (season, mseason, pseason, host, phost, pstatus, termreason, deathtype,
injurytype, himal, region) are instead links to the code individuals of the ontology (e.g. :season :Season4),
which carry :code and rdfs:label. Row links: :expPeak (expedition -> peak), :memberExpedition
(member -> expedition), :memberPeak (member -> peak). The ontology below is loaded into the same graph."""
GRAPH_WITHOUT_ONTOLOGY = """The data is an RDF knowledge graph, queried with SPARQL 1.1. Prefix : <http://example.org/himalaya#>.
Resources: peaks :peaks_<peakid> (a :Peak), expeditions :exped_<expid>_<year> (a :Expedition),
members :members_<expid>_<myear>_<membid> (a :Member).
Every non-NULL column of the original tables peaks, exped and members is a property :<column> holding the
column value as a literal (numbers as xsd:integer or xsd:decimal, text as plain strings; year, myear and
pyear are strings). Row links: :expPeak (expedition -> peak), :memberExpedition (member -> expedition),
:memberPeak (member -> peak)."""


def system_prompt(condition, explore=0, nudge=False):
    if condition == "none":
        return NO_DATABASE_SYSTEM
    system = SPARQL_SYSTEM if condition in GRAPH_STORES else SQL_SYSTEM
    if explore:
        system += explore_instructions(explore, query_language(condition))
    if nudge:
        system += EXPLORE_NUDGE
    return system


def explore_instructions(n, language):
    return (f"\n\nBefore your final answer you may run up to {n} read-only exploratory {language} queries, one per reply: "
            f"reply with only an ```explore code block containing one query, and you get back its first 20 result rows. "
            f"When you are ready, reply with your final query in a ```{language.lower()} block as instructed.")


def query_language(condition):
    return "SPARQL" if condition in GRAPH_STORES else "SQL"


def user_prompt(condition, question):
    parts = [f"{title}:\n\n{text}" if title else text for title, text in context(condition)]
    return "\n\n".join(parts + [f"Question: {question}"])


def context(condition):
    if condition == "none":
        return []
    if condition == "schema":
        return [schema_part()]
    if condition == "docs":
        return [schema_part(), ("Documentation of this database", (DOMAIN / "docs.md").read_text())]
    if condition == "ontology":
        return [schema_part(), ("Ontology describing this database (Turtle)", ontology())]
    if condition == "kg_plain":
        return [(None, GRAPH_WITHOUT_ONTOLOGY), ("Sample triples", sample_triples("kg_plain"))]
    if condition == "kg":
        return [(None, GRAPH_WITH_ONTOLOGY), ("Ontology (Turtle)", ontology()), ("Sample triples", sample_triples("kg"))]
    raise ValueError(f"unknown condition: {condition}")


def schema_part():
    return "Database schema with sample rows", schema_with_sample_rows()


def ontology():
    return (DOMAIN / ONTOLOGY).read_text()


def schema_with_sample_rows():
    con = sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True)
    lines = []
    for table, create_sql in con.execute("SELECT name, sql FROM sqlite_master WHERE type='table' ORDER BY name"):
        cur = con.execute(f'SELECT * FROM "{table}" LIMIT 3')
        lines.append(create_sql + ";")
        lines.append(f"-- sample rows of {table}: " + " | ".join(d[0] for d in cur.description))
        lines += ["-- " + " | ".join("NULL" if v is None else str(v) for v in row) for row in cur.fetchall()]
        lines.append("")
    return "\n".join(lines)


def sample_triples(condition):
    return subprocess.run([sys.executable, str(HERE / "kg_query.py"), str(GRAPH_STORES[condition]), "--sample"],
                          capture_output=True, text=True, check=True).stdout
